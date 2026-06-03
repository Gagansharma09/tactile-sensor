# Tactile Pressure Localization System
### NIT Jalandhar Minor Project Phase-II | 2025-26

**Student:** Gagan Sharma (23113024) — B.Tech Industrial Engineering
**Supervisor:** Dr. Aviral Mishra — Dept. of Industrial Engineering

> End-to-end pipeline: 3D-printed MWCNT/PDMS sensor → Analog AFE
> → ESP32/STM32 ADC → ML Localization → FPGA INT8 Inference

---

## Current Status

| Phase | Description | Status |
|-------|-------------|--------|
| Phase 1 | Piezoelectric baseline on cardboard | ✅ Complete |
| Phase 2 | Piezoelectric on acrylic — distance study | 🔄 In Progress |
| Phase 3 | FPGA INT8 deployment | ⏳ Planned |
| Phase 4 | CNT/PDMS piezoresistive sensors | ⏳ Planned |
| Phase 5 | Geometry comparison | ⏳ Planned |

---

## Phase 1 Results (Achieved)

```
Dataset  : 583 events | 117 positions | 14×10cm pad | 4 sensors
RF RMSE X: 16.78 mm    RF RMSE Y: 7.99 mm
Mean err : 14.01 mm    Median err: 9.07 mm
Under 1cm: 53.8%       Under 2cm : 75.2%
Accuracy : 7.7× better than random chance
```

---

## Repository Structure

```
tactile-localization-system/
│
├── phase1_piezoelectric/          ✅ Complete
│   ├── firmware/                  ESP32 C code
│   ├── data/                      583 labeled events CSV
│   ├── results/                   Models + all plots
│   ├── train_and_evaluate.py      Train RF + XGBoost
│   ├── live_predict.py            Real-time prediction
│   └── README.md
│
├── phase2_acrylic_distance_study/ 🔄 In Progress
│   ├── 2x2_distance_1/
│   ├── 2x2_distance_2/
│   ├── 2x2_distance_3/
│   ├── 3x3_distance_1/
│   ├── 3x3_distance_2/
│   ├── cross_matrix_tests/
│   └── README.md
│
├── phase3_fpga_deployment/        ⏳ Planned
│   ├── train_mlp.py               PyTorch MLP training
│   ├── quantize_int8.py           QAT INT8 quantization
│   └── rtl/
│       └── ema_outlier_4ch.v      Outlier detection RTL
│
├── phase4_cnt_piezoresistive/     ⏳ Planned
│   ├── 2x2_woodpile/
│   ├── 2x2_ccp/
│   └── 2x2_gridwall/
│
├── phase5_geometry_comparison/    ⏳ Planned
│
├── firmware/
│   └── esp32_collector.ino        Universal collection firmware
│
└── docs/
    └── research_log.md            Experiment log
```

---

## Quick Start

```bash
# Clone
git clone https://github.com/YOUR_USERNAME/tactile-localization-system
cd tactile-localization-system

# Install dependencies
pip install scikit-learn xgboost joblib matplotlib \
            pandas numpy pyserial torch

# Run training on existing Phase 1 data
cd phase1_piezoelectric
python train_and_evaluate.py

# Run live prediction (ESP32 must be connected)
python live_predict.py
```

---

## Hardware Used

```
Phase 1-2 : ESP32 Dev Module (ADC1: GPIO32-35, 6 channels max)
Phase 3+  : STM32 Nucleo-F446RE (16 ADC channels, no MUX needed)
FPGA      : Xilinx Cora Z7-07S (Vitis HLS) + PYNQ-Z2 (hls4ml)
Sensors   : Piezoelectric discs (Phase 1-2)
            6wt% MWCNT/PDMS DIW-printed (Phase 4-5)
AFE       : Wheatstone bridge + INA128 (G=100) + Sallen-Key LPF 50Hz
```

---

## References

1. Sidhu, Misra & Bhardwaj — *Nanoscale Advances* 2025
   DOI: 10.1039/d5na00796h

2. Wang & Dou — *Sensors* 2026
   DOI: 10.3390/s26051559

---

## License

Private repository — All rights reserved.
Patent applications pending — IPO India.
