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
```

---

## Repository Structure

```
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
```

---

## Quick Start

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
```

---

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

---

## License

Private repository. All rights reserved.  
© 2025–2026 NIT Jalandhar — Tactile Sensing Research Group
