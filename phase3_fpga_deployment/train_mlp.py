"""
train_mlp.py
Train RF, XGBoost, and PyTorch MLP on tactile sensor array data.
Works for both Phase 1 (piezoelectric) and Phase 2 (CNT/PDMS).

Usage:
    python train_mlp.py --data path/to/array_data.csv --geometry woodpile
    python train_mlp.py --data path/to/array_data.csv --geometry ccp --transfer_from checkpoints/woodpile_mlp_fp32.pth
"""

import argparse
import os
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import train_test_split
import xgboost as xgb
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset
import joblib
import json


# ============================================================
# FEATURE ENGINEERING
# ============================================================

def make_features(df: pd.DataFrame) -> np.ndarray:
    """
    Build 8-feature vector from 4-channel resistance readings.
    Works on both raw ADC and pre-computed dR/R0 columns.
    """
    # Prefer pre-computed dR/R0 if available
    if "dR1R0" in df.columns:
        ch = df[["dR1R0", "dR2R0", "dR3R0", "dR4R0"]].values
    else:
        # Compute from raw ADC — baseline subtracted and normalized
        raw = df[["ch1", "ch2", "ch3", "ch4"]].values.astype(float)
        baseline = raw.mean(axis=0)  # simple per-column mean as baseline
        ch = (raw - baseline) / (baseline + 1e-9)

    ch1, ch2, ch3, ch4 = ch[:, 0], ch[:, 1], ch[:, 2], ch[:, 3]

    feat = np.column_stack([
        ch1, ch2, ch3, ch4,
        ch1 + ch2 + ch3 + ch4,                       # total response
        np.max(ch, axis=1),                            # dominant sensor
        ch1 / (ch2 + 1e-6),                           # spatial ratio 1
        ch3 / (ch4 + 1e-6),                           # spatial ratio 2
    ])
    return feat.astype(np.float32)


def make_targets(df: pd.DataFrame) -> np.ndarray:
    return df[["true_x", "true_y", "force_g"]].values.astype(np.float32)


# ============================================================
# PYTORCH MLP
# ============================================================

class TactileMLP(nn.Module):
    def __init__(self, in_features=8, h1=32, h2=16, out=3):
        super().__init__()
        self.layer1 = nn.Sequential(nn.Linear(in_features, h1), nn.ReLU())
        self.layer2 = nn.Sequential(nn.Linear(h1, h2), nn.ReLU())
        self.output = nn.Linear(h2, out)

    def forward(self, x):
        x = self.layer1(x)
        x = self.layer2(x)
        return self.output(x)


# ============================================================
# TRAINING HELPERS
# ============================================================

def train_torch(model, X_train, y_train, X_val, y_val,
                epochs=200, lr=1e-3, batch_size=64, device="cpu"):
    model = model.to(device)
    optimizer = torch.optim.Adam(
        filter(lambda p: p.requires_grad, model.parameters()), lr=lr
    )
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, patience=20, factor=0.5)
    loss_fn = nn.MSELoss()

    X_t = torch.tensor(X_train).to(device)
    y_t = torch.tensor(y_train).to(device)
    X_v = torch.tensor(X_val).to(device)
    y_v = torch.tensor(y_val).to(device)

    loader = DataLoader(TensorDataset(X_t, y_t), batch_size=batch_size, shuffle=True)

    best_val = float("inf")
    best_state = None

    for epoch in range(1, epochs + 1):
        model.train()
        for xb, yb in loader:
            optimizer.zero_grad()
            loss_fn(model(xb), yb).backward()
            optimizer.step()

        model.eval()
        with torch.no_grad():
            val_loss = loss_fn(model(X_v), y_v).item()

        scheduler.step(val_loss)

        if val_loss < best_val:
            best_val = val_loss
            best_state = {k: v.clone() for k, v in model.state_dict().items()}

        if epoch % 50 == 0:
            print(f"  Epoch {epoch:3d} | val_loss={val_loss:.4f}")

    model.load_state_dict(best_state)
    return model


def rmse(y_true, y_pred, axis=None):
    return np.sqrt(mean_squared_error(y_true, y_pred, multioutput="raw_values"))


# ============================================================
# MAIN
# ============================================================

def main(args):
    os.makedirs("checkpoints", exist_ok=True)
    os.makedirs("results", exist_ok=True)

    # ── Load data ──────────────────────────────────────────
    print(f"\nLoading: {args.data}")
    df = pd.read_csv(args.data, comment="#")
    print(f"  Rows: {len(df)}")

    X = make_features(df)
    y = make_targets(df)

    # Normalize targets for training stability
    y_mean = y.mean(axis=0)
    y_std  = y.std(axis=0) + 1e-9

    # Split: 80% train, 20% val (stratify by position)
    X_tr, X_val, y_tr, y_val = train_test_split(X, y, test_size=0.2, random_state=42)

    print(f"  Train: {len(X_tr)}  Val: {len(X_val)}")

    results = {}

    # ── Random Forest ──────────────────────────────────────
    print("\n[1/3] Training Random Forest...")
    rf = MultiOutputRegressor(
        RandomForestRegressor(n_estimators=200, max_depth=20, n_jobs=-1, random_state=42)
    )
    rf.fit(X_tr, y_tr)
    y_pred_rf = rf.predict(X_val)
    rf_rmse = rmse(y_val, y_pred_rf)
    print(f"  RMSE  X={rf_rmse[0]:.2f}mm  Y={rf_rmse[1]:.2f}mm  F={rf_rmse[2]:.1f}g")
    joblib.dump(rf, f"checkpoints/{args.geometry}_rf.pkl")
    results["rf"] = {"rmse_x": rf_rmse[0], "rmse_y": rf_rmse[1], "rmse_f": rf_rmse[2]}

    # ── XGBoost ────────────────────────────────────────────
    print("\n[2/3] Training XGBoost...")
    xgb_models = []
    xgb_rmse_list = []
    for i, label in enumerate(["X", "Y", "F"]):
        m = xgb.XGBRegressor(n_estimators=300, max_depth=6, learning_rate=0.05,
                              n_jobs=-1, random_state=42, verbosity=0)
        m.fit(X_tr, y_tr[:, i], eval_set=[(X_val, y_val[:, i])], verbose=False)
        pred = m.predict(X_val)
        r = np.sqrt(mean_squared_error(y_val[:, i], pred))
        xgb_rmse_list.append(r)
        xgb_models.append(m)
        joblib.dump(m, f"checkpoints/{args.geometry}_xgb_{label}.pkl")
    print(f"  RMSE  X={xgb_rmse_list[0]:.2f}mm  Y={xgb_rmse_list[1]:.2f}mm  F={xgb_rmse_list[2]:.1f}g")
    results["xgb"] = {"rmse_x": xgb_rmse_list[0], "rmse_y": xgb_rmse_list[1], "rmse_f": xgb_rmse_list[2]}

    # ── PyTorch MLP ────────────────────────────────────────
    print("\n[3/3] Training PyTorch MLP...")
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"  Device: {device}")

    mlp = TactileMLP()

    # Optional: load pretrained weights for transfer learning
    if args.transfer_from and os.path.isfile(args.transfer_from):
        print(f"  Transfer learning from: {args.transfer_from}")
        mlp.load_state_dict(torch.load(args.transfer_from, map_location="cpu"))
        # Freeze layer1 for fine-tuning
        for param in mlp.layer1.parameters():
            param.requires_grad = False
        print("  layer1 frozen — fine-tuning layer2 + output only")

    # Normalize
    y_tr_norm  = (y_tr  - y_mean) / y_std
    y_val_norm = (y_val - y_mean) / y_std

    mlp = train_torch(mlp, X_tr, y_tr_norm, X_val, y_val_norm,
                      epochs=args.epochs, lr=args.lr, device=device)

    # Evaluate (denormalize)
    mlp.eval()
    with torch.no_grad():
        pred_norm = mlp(torch.tensor(X_val)).numpy()
    pred = pred_norm * y_std + y_mean
    mlp_rmse = rmse(y_val, pred)
    print(f"  RMSE  X={mlp_rmse[0]:.2f}mm  Y={mlp_rmse[1]:.2f}mm  F={mlp_rmse[2]:.1f}g")

    suffix = "ft" if args.transfer_from else "fp32"
    torch.save(mlp.state_dict(), f"checkpoints/{args.geometry}_mlp_{suffix}.pth")
    np.save(f"checkpoints/{args.geometry}_ynorm.npy", np.array([y_mean, y_std]))
    results["mlp_fp32"] = {"rmse_x": mlp_rmse[0], "rmse_y": mlp_rmse[1], "rmse_f": mlp_rmse[2]}

    # ── Save results ───────────────────────────────────────
    out_path = f"results/{args.geometry}_metrics.json"
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to: {out_path}")

    print("\n===== SUMMARY =====")
    for model_name, m in results.items():
        print(f"{model_name:12s}  X={m['rmse_x']:.2f}mm  Y={m['rmse_y']:.2f}mm  F={m['rmse_f']:.1f}g")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data",          required=True)
    parser.add_argument("--geometry",      default="woodpile",
                        choices=["woodpile", "ccp", "grid_wall", "piezo"])
    parser.add_argument("--epochs",        type=int, default=200)
    parser.add_argument("--lr",            type=float, default=1e-3)
    parser.add_argument("--transfer_from", default=None,
                        help="Path to pretrained .pth for transfer learning")
    args = parser.parse_args()
    main(args)
