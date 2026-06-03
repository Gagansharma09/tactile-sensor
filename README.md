<<<<<<< HEAD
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
=======
# Tactile Sensor Perception Pipeline
### End-to-End: Piezoelectric Baseline → 3D-Printed CNT/PDMS Array → FPGA INT8 Inference

**Institution:** Dr. B. R. Ambedkar National Institute of Technology, Jalandhar  
**Supervisor:** Dr. Aviral Mishra  
**Project:** Minor Project Phase-II (2025–2026)  
**Reference Paper:** Sidhu, Misra & Bhardwaj — *Nanoscale Advances* 2025, DOI: 10.1039/d5na00796h

---

## Research Objective

Design, fabricate, and validate a complete tactile sensing pipeline capable of simultaneously predicting **contact location (X, Y)** and **applied force (F)** in real time, deployed as an **INT8 quantized neural network on FPGA**.

The pipeline progresses through five phases:

```
Phase 1 → Market piezoelectric sensors (pipeline validation)
Phase 2 → Custom 3D-printed MWCNT/PDMS piezoresistive sensors
Phase 3 → FPGA INT8 MLP deployment (Cora Z7 + PYNQ-Z2)
Phase 4 → Geometry comparison (woodpile vs CCP vs grid-wall)
Phase 5 → Transfer learning across sensor geometries
>>>>>>> 9b1ad0721f9bd7665b7f2c068642aa9655cb0cbb
```

---

## Repository Structure

```
<<<<<<< HEAD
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
=======
tactile-sensor-pipeline/
│
├── phase1_piezoelectric/          # Market piezo sensors — pipeline validation
│   ├── hardware/                  # Wiring diagram, Wheatstone bridge schematic
│   ├── firmware/                  # ESP32 Arduino code
│   ├── data_collection/           # Collection scripts, raw CSV data
│   └── model/                     # Jupyter notebooks: RF, XGBoost, MLP training
│
├── phase2_cnt_sensor/             # Custom 3D-printed MWCNT/PDMS sensor
│   ├── fabrication/               # Ink formulation, DIW printing parameters
│   ├── afe_design/                # Wheatstone bridge + INA128 + LPF schematics
│   ├── characterization/          # Single-sensor batch characterization data
│   └── data_collection/           # 4-sensor 2×2 array, labeled CSV datasets
│
├── phase3_fpga_deployment/        # INT8 quantized MLP on FPGA
│   ├── cora_z7/                   # Vitis HLS manual inference engine
│   ├── pynq_z2/                   # hls4ml auto-generated HLS
│   └── rtl/                       # EMA outlier detection RTL (Verilog)
│
├── phase4_geometry_comparison/    # Three DIW geometries compared
│   ├── ccp/                       # Concentric circle pattern
│   ├── grid_wall/                 # Grid-wall hierarchical
│   └── results/                   # RMSE comparison tables
│
├── phase5_transfer_learning/      # Fine-tuning across geometries
│
├── results/                       # Final tables, figures, plots
│   └── figures/
│
├── docs/                          # Theory, protocol, research notes
└── tools/                         # Utility scripts
>>>>>>> 9b1ad0721f9bd7665b7f2c068642aa9655cb0cbb
```

---

## Quick Start

<<<<<<< HEAD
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
=======
### Dependencies

```bash
pip install numpy pandas scikit-learn xgboost torch brevitas hls4ml onnx matplotlib seaborn
```

### Phase 1 — Run the baseline pipeline (piezoelectric)

```bash
cd phase1_piezoelectric/data_collection
python collect_data.py --port /dev/ttyUSB0 --output ../data/raw_piezo.csv
cd ../model
jupyter notebook piezo_localization.ipynb
```

### Phase 2 — CNT sensor data collection

```bash
cd phase2_cnt_sensor/data_collection
python collect_array_data.py --port /dev/ttyUSB0 --grid 5 --forces 50,100,200,300,500 --reps 10
```

### Phase 3 — Train and quantize MLP

```bash
cd phase3_fpga_deployment
python train_mlp.py --data ../phase2_cnt_sensor/data_collection/array_data.csv
python quantize_int8.py --model checkpoints/mlp_fp32.pth
python export_onnx.py --model checkpoints/mlp_int8.pth
>>>>>>> 9b1ad0721f9bd7665b7f2c068642aa9655cb0cbb
```

---

<<<<<<< HEAD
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
=======
## Hardware Overview

| Component | Specification |
|---|---|
| Sensor material | 6 wt% MWCNT/PDMS, DIW woodpile |
| Nozzle diameter | 600 µm |
| Cure | 80°C, 2 hours on PET substrate |
| Pore size | ~609 µm (from paper SEM) |
| Sensitivity | 0.047 kPa⁻¹ (0–200 kPa range) |
| Signal conditioning | Wheatstone bridge + INA128 (G=100) |
| Anti-aliasing filter | 2nd-order Sallen-Key LPF, 50 Hz |
| ADC | ESP32 12-bit, 100 Hz, ADC1 only |
| FPGA (manual HLS) | Xilinx Cora Z7-07S, 125 MHz |
| FPGA (auto HLS) | PYNQ-Z2 + hls4ml |

## Electrical Connections — CNT/PDMS Sensor

Wires are **not pinched** into the structure. Correct method:

1. Place copper tape pads (5 mm × 15 mm) on PET substrate **before** printing
2. Print woodpile directly onto copper pads — first filament bonds during cure
3. Apply silver paste at the filament-to-copper junction after curing
4. Let silver paste cure (2–4 hours RT or 30 min at 60°C)
5. Solder 28 AWG stranded wire to copper tape only — never to the sensor body

---

## Key Results (to be filled as experiments complete)

| Geometry | Sensitivity (kPa⁻¹) | RF RMSE (mm) | MLP FP32 (mm) | INT8 (mm) |
|---|---|---|---|---|
| Woodpile 800 µm | 0.047 (paper) | TBD | TBD | TBD |
| CCP 800 µm | TBD | TBD | TBD | TBD |
| Grid-wall PWGM | TBD | TBD | TBD | TBD |

---

## Publications

- Paper 1 (in preparation): End-to-end tactile perception pipeline — IEEE Sensors Journal / IEEE Embedded Systems Letters
- Paper 2 (planned): Geometry-dependent localization accuracy — Nanoscale Advances
>>>>>>> 9b1ad0721f9bd7665b7f2c068642aa9655cb0cbb

---

## License

<<<<<<< HEAD
Private repository — All rights reserved.
Patent applications pending — IPO India.
=======
Private repository. All rights reserved.  
© 2025–2026 NIT Jalandhar — Tactile Sensing Research Group
>>>>>>> 9b1ad0721f9bd7665b7f2c068642aa9655cb0cbb
