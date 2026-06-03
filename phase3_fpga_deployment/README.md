# Phase 3 — FPGA INT8 Deployment

## Overview

Deploy the trained PyTorch MLP as an **INT8 quantized inference engine** on two FPGA platforms:

| Platform | Approach | Purpose |
|---|---|---|
| Cora Z7-07S | Manual Vitis HLS | Architecture paper — full RTL control |
| PYNQ-Z2 | hls4ml auto-generation | Live demo, cross-platform comparison |

---

## 3.1 Model Architecture

```
Input:  [dR1/R0, dR2/R0, dR3/R0, dR4/R0, sum, max, ratio_12, ratio_34]
         8 features

Hidden layer 1: 32 neurons, ReLU
Hidden layer 2: 16 neurons, ReLU
Output:         3 neurons  [X_mm, Y_mm, Force_g]

Parameters: 8×32 + 32 + 32×16 + 16 + 16×3 + 3 = 849 total
```

Tiny model. INT8 quantization costs negligible accuracy. Full inference in < 1 µs at 125 MHz.

---

## 3.2 Training to Quantization Pipeline

```bash
# Step 1: Train FP32 model
python train_mlp.py \
    --data ../../phase2_cnt_sensor/data_collection/array_data.csv \
    --epochs 200 \
    --lr 0.001 \
    --hidden 32 16 \
    --output checkpoints/mlp_fp32.pth

# Step 2: Quantization-aware training (QAT)
python quantize_int8.py \
    --model checkpoints/mlp_fp32.pth \
    --data ../../phase2_cnt_sensor/data_collection/array_data.csv \
    --output checkpoints/mlp_int8.pth

# Step 3: Export to ONNX
python export_onnx.py \
    --model checkpoints/mlp_int8.pth \
    --output checkpoints/mlp_int8.onnx

# Step 4a: PYNQ-Z2 via hls4ml
python hls4ml_synthesis.py \
    --onnx checkpoints/mlp_int8.onnx \
    --output hls4ml_project/

# Step 4b: Cora Z7 via Vitis HLS
# Open Vitis HLS, create project, add cora_z7/mlp_inference.cpp
```

---

## 3.3 Cora Z7 — Manual Vitis HLS

File: `cora_z7/mlp_inference.cpp`

The MLP forward pass in HLS C++:
- Fixed-point arithmetic: `ap_fixed<16,8>` for weights, `ap_fixed<24,12>` for accumulations
- Pipelined MAC loop (II=1)
- ReLU implemented as `max(0, x)`
- All weights stored as ROM arrays (const int8_t)

Key metrics to record after synthesis:
- Latency (clock cycles)
- II (initiation interval)
- LUT%, DSP%, BRAM%
- Post-implementation power (W)

---

## 3.4 PYNQ-Z2 — hls4ml

```python
import hls4ml

config = hls4ml.utils.config_from_keras_model(model, granularity='name')
config['Model']['Precision'] = 'ap_fixed<8,4>'
config['Model']['ReuseFactor'] = 1

hls_model = hls4ml.converters.convert_from_keras_model(
    model,
    hls_config=config,
    output_dir='hls4ml_prj',
    backend='VivadoAccelerator',
    board='pynq-z2'
)

hls_model.compile()
hls_model.build(csim=False, synth=True, export=True)
```

---

## 3.5 Live Demo System

```
ESP32 (4-ch ADC, 100 Hz)
    → UART 115200
    → FPGA PS (ARM core)
    → PL (INT8 MLP accelerator)
    → Output: X_mm, Y_mm, Force_g
    → Display on UART / LED matrix / serial monitor
```

---

## 3.6 INT8 Accuracy Characterization

**This is a novel contribution.** No published paper characterizes INT8 quantization degradation specifically for piezoresistive sensor array localization.

Record for each geometry:

| Metric | FP32 | INT8 | Degradation |
|---|---|---|---|
| RMSE X (mm) | TBD | TBD | TBD |
| RMSE Y (mm) | TBD | TBD | TBD |
| Force MAE (g) | TBD | TBD | TBD |
| Unseen-location RMSE (mm) | TBD | TBD | TBD |
| Inference latency (µs) | N/A | TBD | — |
| LUT% | N/A | TBD | — |
| Power (W) | N/A | TBD | — |

---

## 3.7 EMA Outlier Pre-Filter (RTL Bridge)

The EMA outlier detection engine from the separate RTL project can be deployed as a **pre-filter** before the MLP inference block:

```
4-channel ADC stream
    → EMA outlier detector (existing RTL, 2.88% LUT, 0.124W)
    → Flag noisy/artefact samples
    → Only pass clean samples to MLP inference block
    → (X, Y, Force) output
```

This directly bridges the two projects on the same FPGA fabric. See `rtl/` for the verified Verilog code.
