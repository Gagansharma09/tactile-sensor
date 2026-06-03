"""
quantize_int8.py
Quantization-aware training (QAT) to convert FP32 MLP to INT8.
Exports to ONNX for hls4ml or manual HLS deployment.

Usage:
    python quantize_int8.py \
        --model checkpoints/woodpile_mlp_fp32.pth \
        --data ../../phase2_cnt_sensor/data_collection/array_data.csv \
        --geometry woodpile
"""

import argparse
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.quantization import quantize_dynamic, QuantStub, DeQuantStub, \
    prepare_qat, convert, get_default_qat_qconfig
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from train_mlp import TactileMLP, make_features, make_targets


# ============================================================
# QAT-READY MODEL
# ============================================================

class TactileMLP_QAT(nn.Module):
    """Same as TactileMLP but with QuantStub/DeQuantStub for QAT."""
    def __init__(self):
        super().__init__()
        self.quant   = QuantStub()
        self.layer1  = nn.Sequential(nn.Linear(8, 32), nn.ReLU())
        self.layer2  = nn.Sequential(nn.Linear(32, 16), nn.ReLU())
        self.output  = nn.Linear(16, 3)
        self.dequant = DeQuantStub()

    def forward(self, x):
        x = self.quant(x)
        x = self.layer1(x)
        x = self.layer2(x)
        x = self.output(x)
        return self.dequant(x)

    def fuse_model(self):
        # Fuse Linear+ReLU for better quantization
        torch.quantization.fuse_modules(self.layer1, ['0', '1'], inplace=True)
        torch.quantization.fuse_modules(self.layer2, ['0', '1'], inplace=True)


# ============================================================
# MAIN
# ============================================================

def main(args):
    os.makedirs("checkpoints", exist_ok=True)

    # Load data
    df  = pd.read_csv(args.data, comment="#")
    X   = make_features(df)
    y   = make_targets(df)

    norm = np.load(f"checkpoints/{args.geometry}_ynorm.npy")
    y_mean, y_std = norm[0], norm[1]
    y_norm = (y - y_mean) / y_std

    X_t = torch.tensor(X)
    y_t = torch.tensor(y_norm)

    # ── Load FP32 weights into QAT model ──────────────────
    qat_model = TactileMLP_QAT()

    # Copy weights from FP32 model
    fp32 = TactileMLP()
    fp32.load_state_dict(torch.load(args.model, map_location="cpu"))

    qat_model.layer1[0].weight.data = fp32.layer1[0].weight.data.clone()
    qat_model.layer1[0].bias.data   = fp32.layer1[0].bias.data.clone()
    qat_model.layer2[0].weight.data = fp32.layer2[0].weight.data.clone()
    qat_model.layer2[0].bias.data   = fp32.layer2[0].bias.data.clone()
    qat_model.output.weight.data    = fp32.output.weight.data.clone()
    qat_model.output.bias.data      = fp32.output.bias.data.clone()

    # ── QAT setup ─────────────────────────────────────────
    qat_model.fuse_model()
    qat_model.qconfig = get_default_qat_qconfig("fbgemm")
    prepare_qat(qat_model, inplace=True)

    # Fine-tune with quantization observers active
    optimizer = torch.optim.Adam(qat_model.parameters(), lr=1e-4)
    loss_fn   = nn.MSELoss()
    loader    = torch.utils.data.DataLoader(
        torch.utils.data.TensorDataset(X_t, y_t),
        batch_size=64, shuffle=True
    )

    print("QAT fine-tuning...")
    for epoch in range(1, args.qat_epochs + 1):
        qat_model.train()
        total_loss = 0
        for xb, yb in loader:
            optimizer.zero_grad()
            loss = loss_fn(qat_model(xb), yb)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
        if epoch % 10 == 0:
            print(f"  Epoch {epoch:3d} | loss={total_loss/len(loader):.5f}")

    # ── Convert to INT8 ────────────────────────────────────
    qat_model.eval()
    int8_model = convert(qat_model)

    # ── Evaluate INT8 ──────────────────────────────────────
    with torch.no_grad():
        pred_norm = int8_model(X_t).numpy()
    pred = pred_norm * y_std + y_mean
    rmse_xyz = np.sqrt(np.mean((pred - y) ** 2, axis=0))
    print(f"\nINT8 RMSE  X={rmse_xyz[0]:.2f}mm  Y={rmse_xyz[1]:.2f}mm  F={rmse_xyz[2]:.1f}g")

    # ── Save INT8 model ────────────────────────────────────
    out_path = f"checkpoints/{args.geometry}_mlp_int8.pth"
    torch.save(int8_model.state_dict(), out_path)
    print(f"Saved INT8 model: {out_path}")

    # ── Export to ONNX ─────────────────────────────────────
    # Note: PyTorch INT8 → ONNX has limitations.
    # Export FP32 model to ONNX for hls4ml, then set precision in hls4ml config.
    onnx_path = f"checkpoints/{args.geometry}_mlp_fp32.onnx"
    dummy = torch.randn(1, 8)
    torch.onnx.export(fp32, dummy, onnx_path,
                      input_names=["features"],
                      output_names=["predictions"],
                      dynamic_axes={"features": {0: "batch"}},
                      opset_version=11)
    print(f"Exported FP32 ONNX for hls4ml: {onnx_path}")
    print("Set ap_fixed<8,4> precision in hls4ml config for INT8 equivalent.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model",      required=True)
    parser.add_argument("--data",       required=True)
    parser.add_argument("--geometry",   default="woodpile")
    parser.add_argument("--qat_epochs", type=int, default=50)
    args = parser.parse_args()
    main(args)
