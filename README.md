# Tactile Sensor Perception Pipeline

**End-to-End: Piezoelectric Baseline → 3D-Printed CNT/PDMS Array → FPGA INT8 Inference**

---

> **Institution:** Dr. B. R. Ambedkar National Institute of Technology, Jalandhar
> **Student:** Gagan Sharma — 23113024 — B.Tech Industrial Engineering
> **Supervisor:** Dr. Aviral Mishra — Dept. of Industrial Engineering
> **Project:** Minor Project Phase-II (2025–2026)
> **Reference:** Sidhu, Misra & Bhardwaj — *Nanoscale Advances* 2025 — DOI: 10.1039/d5na00796h

---

## Research Objective

Research Objective
Develop and validate a complete tactile pressure localization system by systematically characterizing the effect of sensor count, inter-sensor spacing, and microstructure geometry on localization accuracy, using machine learning models trained on labeled contact datasets collected from piezoelectric and 3D-printed CNT/PDMS piezoresistive sensor arrays.
The sensor fabrication and material characterization follow the methodology established by Sidhu, Misra and Bhardwaj (Nanoscale Advances 2025). This work focuses on the system-level study: optimal sensor placement, cross-matrix model generalization, and real-time FPGA edge inference for simultaneous (X, Y) contact localization.
---

## Pipeline Overview

```
Market Piezoelectric Sensor          Custom MWCNT/PDMS Sensor
        ↓                                      ↓
                                    Wheatstone Bridge + INA128
                                              ↓
   ESP32 ADC1                           STM32 ADC
   (GPIO32-35)                        (16 channels)
        ↓                                      ↓
   UART → Jupyter                      UART → Jupyter
        ↓                                      ↓
  Feature Engineering              Feature Engineering
  (8 features per event)           (8 features per event)
        ↓                                      ↓
 RF / XGBoost / MLP               RF / XGBoost / MLP INT8
        ↓                                      ↓
  (X, Y) prediction             (X, Y, Force) prediction
                                               ↓
                                    FPGA INT8 Deployment
                                  Cora Z7 + PYNQ-Z2
```

---

## Phase Status

| Phase | Description | Status |
|-------|-------------|--------|
| Phase 1 | Piezoelectric baseline — cardboard pad, pipeline validation | ✅ Complete |
| Phase 2 | Piezoelectric on acrylic — sensor spacing distance study | 🔄 In Progress |
| Phase 3 | FPGA INT8 MLP deployment — Cora Z7 + PYNQ-Z2 | ⏳ Planned |
| Phase 4 | CNT/PDMS piezoresistive sensors — 2×2 array | ⏳ Planned |
| Phase 5 | Geometry comparison — woodpile vs CCP vs grid-wall | ⏳ Planned |

---

## Phase 1 Results

**Dataset:** 583 events · 117 positions · 14×10 cm pad · 4 corner sensors

| Metric | Random Forest ★ | XGBoost |
|--------|----------------|---------|
| RMSE X | 16.78 mm | 17.50 mm |
| RMSE Y | 7.99 mm | 8.59 mm |
| Mean Error | 14.01 mm | 14.28 mm |
| Median Error | **9.07 mm** | 9.59 mm |
| Max Error | 67.72 mm | 71.04 mm |
| Under 1 cm | **53.8%** | 51.3% |
| Under 2 cm | **75.2%** | 72.6% |

**Random Forest selected as primary model.**
Accuracy is **7.7× better than random chance** at 1 cm threshold.

**Key finding:** S3 (bottom-left sensor) normalized response accounts for **46%** of Y-axis prediction importance.

---

## Repository Structure

```
tactile-sensor-pipeline/
│
├── phase1_piezoelectric/              ✅ Complete
│   ├── firmware/
│   │   └── piezo_grid_117.ino         ESP32 C firmware — flash this first
│   ├── data/
│   │   └── piezo_electric_4sensor_data.csv   583 labeled events
│   ├── results/
│   │   ├── chart1_model_comparison.png
│   │   ├── chart2_spatial.png
│   │   ├── chart3_response_profile.png
│   │   ├── results_eval.png
│   │   ├── response_map.png
│   │   ├── flowchart_esp32.png
│   │   ├── flowchart_datacollection.png
│   │   ├── flowchart_aimodel.png
│   │   ├── hardware_setup.png
│   │   └── live_demo.png
│   ├── train_and_evaluate.py          Train RF + XGBoost, save models
│   ├── live_predict.py                Real-time (X,Y) prediction with red dot
│   ├── piezo_grid_117.ipynb           Complete Jupyter notebook
│   └── README.md
│
├── phase2_acrylic_distance_study/     🔄 In Progress
│   ├── 2x2_distance_1/                Same spacing as Phase 1 baseline
│   ├── 2x2_distance_2/
│   ├── 2x2_distance_3/
│   ├── 2x2_distance_4/
│   ├── 3x3_distance_1/
│   ├── 3x3_distance_2/
│   ├── 3x3_distance_3/
│   ├── cross_matrix_tests/            Train 2×2 model, test on 3×3 pad
│   └── README.md
│
├── phase3_fpga_deployment/            ⏳ Planned
│   ├── train_mlp.py                   PyTorch MLP [8→32→16→3 outputs]
│   ├── quantize_int8.py               QAT INT8 quantization via brevitas
│   ├── export_onnx.py                 Export to ONNX for hls4ml
│   └── rtl/
│       └── ema_outlier_4ch.v          EMA outlier detection RTL (verified)
│
├── phase4_cnt_piezoresistive/         ⏳ Planned
│   ├── 2x2_woodpile/
│   ├── 2x2_ccp/
│   └── 2x2_gridwall/
│
├── phase5_geometry_comparison/        ⏳ Planned
│
├── docs/
│   └── research_log.md                Experiment-by-experiment log
│
└── README.md
```

---

## Quick Start

### Install dependencies

```bash
pip install scikit-learn xgboost joblib matplotlib \
            pandas numpy pyserial torch brevitas onnx hls4ml
```

### Phase 1 — Train on existing data

```bash
cd phase1_piezoelectric
python train_and_evaluate.py
```

### Phase 1 — Live prediction (ESP32 must be connected)

```bash
# Close Arduino Serial Monitor first
python live_predict.py
```

### Phase 1 — Collect fresh data

Flash `firmware/piezo_grid_117.ino` to ESP32, then:

```bash
jupyter notebook piezo_grid_117.ipynb
```

---

## Hardware

| Component | Specification |
|-----------|---------------|
| Sensor (Phase 1–2) | Market piezoelectric discs |
| Sensor (Phase 4–5) | 6 wt% MWCNT/PDMS, DIW woodpile, 600 µm nozzle |
| Sensitivity | 0.047 kPa⁻¹ (0–200 kPa range) |
| Cure | 80°C × 2 hours on PET substrate |
| MCU (Phase 1–2) | ESP32 Dev Module — ADC1 only (GPIO32–35) |
| MCU (Phase 3+) | STM32 Nucleo-F446RE — 16 ADC channels |
| Signal conditioning | Wheatstone bridge + INA128 (G=100) + Sallen-Key LPF 50 Hz |
| FPGA (manual HLS) | Xilinx Cora Z7-07S, 125 MHz, Vitis HLS |
| FPGA (auto HLS) | PYNQ-Z2 + hls4ml |

### Sensor Pin Mapping (Phase 1)

| Sensor | Position | ESP32 Pin | ADC Channel |
|--------|----------|-----------|-------------|
| S1 | Top-left (0, 0) | GPIO32 | ADC1_CH4 |
| S2 | Top-right (10, 0) | GPIO33 | ADC1_CH5 |
| S3 | Bottom-left (0, 14) | GPIO34 | ADC1_CH6 |
| S4 | Bottom-right (10, 14) | GPIO35 | ADC1_CH7 |

---

## Key Results Table (Updated as Experiments Complete)

| Geometry | Array | Spacing | RF RMSE (mm) | MLP FP32 (mm) | INT8 (mm) |
|----------|-------|---------|--------------|---------------|-----------|
| Piezoelectric | 2×2 | Cardboard corners | 14.01 (mean) | TBD | TBD |
| Piezoelectric | 2×2 | Acrylic dist-1 | TBD | TBD | TBD |
| Piezoelectric | 3×3 | Acrylic dist-1 | TBD | TBD | TBD |
| Woodpile 800 µm | 2×2 | Optimal | TBD | TBD | TBD |
| CCP 800 µm | 2×2 | Optimal | TBD | TBD | TBD |
| Grid-wall PWGM | 2×2 | Optimal | TBD | TBD | TBD |

---

## CNT/PDMS Sensor Electrical Connection Method

Wires are **never pinched** into the sensor body. Correct procedure:

1. Place copper tape pads (5 mm × 15 mm) on PET substrate **before** printing
2. Print woodpile directly onto copper pads — first filament bonds electrically during cure
3. Apply silver paste at filament-to-copper junction after curing
4. Cure silver paste at room temperature 2–4 hours or 60°C for 30 minutes
5. Solder 28 AWG stranded wire to copper tape **only** — never to sensor body or paste

---

## Publications (In Preparation)

- **Paper 1:** End-to-end tactile localization pipeline with optimal sensor spacing study — *IEEE Transactions on Instrumentation and Measurement*
- **Paper 2:** Geometry-dependent localization accuracy in DIW CNT/PDMS arrays — *Nanoscale Advances*
- **Paper 3:** INT8 quantization characterization for piezoresistive tactile localization — *IEEE Sensors Letters*

---

## Patents (Provisional — Filing Planned September 2026)

- P1: Optimal sensor spacing method for tactile localization arrays
- P2: Cross-matrix model generalization method
- P3: Sensor-agnostic localization pipeline
- P4: DIW CNT/PDMS array with optimized geometry
- P5: FPGA INT8 real-time tactile system

---

## References

1. Sidhu, J.S., Misra, A. & Bhardwaj, A. *Nanoscale Advances* (2025). DOI: 10.1039/d5na00796h
2. Wang, Z. & Dou, X. *Sensors* 26, 1559 (2026). DOI: 10.3390/s26051559
3. Tang, Z. et al. *ACS Applied Materials & Interfaces* 12(25), 28669 (2020)
4. Fekiri, C. et al. *IJPEM* 23(4), 453 (2022)

---

## License

Private repository — All rights reserved.
Patent applications pending — IPO India — © 2025–2026 NIT Jalandhar Tactile Sensing Research Group
© 2025–2026 NIT Jalandhar — Tactile Sensing Research Group
>>>>>>> 9b1ad0721f9bd7665b7f2c068642aa9655cb0cbb
