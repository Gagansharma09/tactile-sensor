# Tactile Pressure Localization System
### NIT Jalandhar — Minor Project Phase-II (2025–26)

**Student:** Gagan Sharma (23113024)  
**Supervisor:** Dr. Aviral Mishra  
**Department:** Industrial & Production Engineering, NIT Jalandhar  
**Reference Paper:** Sidhu, Misra & Bhardwaj — *Nanoscale Advances* 2025 · [DOI: 10.1039/d5na00796h](https://doi.org/10.1039/d5na00796h)

---

## What This Project Does

A complete pipeline for localizing the position of a pressure tap on a sensor pad using sparse piezoelectric arrays and classical machine learning. The system answers:

> **"How does localization accuracy (RMSE) change as sensor count and spacing vary on a fixed-size pad?"**

No published paper has answered this systematically. This is the core research contribution.

---

## Results Summary

### Phase 1 — 2×2 on Cardboard (Complete ✅)

| Metric | Random Forest | XGBoost |
|--------|--------------|---------|
| RMSE X | 16.78 mm | 17.50 mm |
| RMSE Y | 7.99 mm | 8.59 mm |
| **Median Error** | **9.07 mm** | 9.48 mm |
| Under 1cm | 53.8% | 51.2% |
| Under 2cm | 75.2% | 73.1% |

### Phase 2 — 2×2 on Acrylic (Complete ✅)

| Metric | Value |
|--------|-------|
| RMSE X | **3.30 mm** |
| RMSE Y | **3.38 mm** |
| **Median Error** | **3.57 mm** |
| Under 1cm | **97.8%** |
| Under 2cm | **100.0%** |

**2.5× improvement over Phase 1** — acrylic transmits vibration better than cardboard.

### Phase 2 vs Literature

| System | Sensors | Median Error | Method |
|--------|---------|-------------|--------|
| Science Advances 2025 | 23 CNT/PDMS | 0.73 mm | Transformer DL |
| **Ours Phase 2 (2×2)** | **4 piezoelectric** | **3.57 mm** | **Random Forest** |
| Ours Phase 1 (2×2) | 4 piezoelectric | 9.07 mm | Random Forest |

---

## Phase 2 Key Findings

```
S3 (bottom-left) dominates prediction — 33.2% feature importance
  → Mean ADC 1233 counts, decay ratio 3.2×
  → Best spatial gradient across the pad

Centre accuracy (2.98mm) better than corners (4.43mm)
  → Acrylic propagates vibration uniformly to all sensors
  → Multiple sensors contribute at centre positions

S1 underperforms — mean only 142 ADC vs 1233 for S3
  → Mounting improvement needed for next experiment
```

---

## Phase 2 Figures

| Figure | Description |
|--------|-------------|
| ![Sensor Maps](results/phase2_2x2_acrylic/figures/fig1_sensor_maps.png) | Per-sensor ADC signal heatmaps |
| ![Decay](results/phase2_2x2_acrylic/figures/fig2_decay.png) | Signal decay vs distance from sensor |
| ![Accuracy](results/phase2_2x2_acrylic/figures/fig3_accuracy.png) | Regional accuracy + cumulative CDF |
| ![Dominance](results/phase2_2x2_acrylic/figures/fig4_dominance.png) | Sensor dominance zones |
| ![Consistency](results/phase2_2x2_acrylic/figures/fig5_consistency.png) | Sweep-to-sweep consistency |

---

## Project Phases

```
Phase 1 (Complete ✅)
└── 2×2 piezoelectric on 14×10cm cardboard
    ├── 583 events, 13×9 grid
    ├── Random Forest: median 9.07mm
    └── Baseline established

Phase 2 (In Progress 🔄)
├── 2×2 on 15×15cm acrylic ✅ median 3.57mm
├── 3×3 on 15×15cm acrylic ← next
└── 4×4 on 15×15cm acrylic ← planned

Phase 3 (Planned)
└── CNT/PDMS DIW piezoresistive sensors
    same array configurations

Phase 4 (Planned)
└── FPGA INT8 deployment — Cora Z7 + PYNQ-Z2
```

---

## Repository Structure

```
tactile-sensor/
├── README.md
├── LITERATURE_REVIEW.md
├── RESEARCH_GAPS.md
│
├── firmware/
│   ├── tactile_esp32_v2.ino      ← ESP32 firmware (Phase 2)
│   └── tactile_stm32_final.ino   ← STM32 firmware
│
├── notebooks/
│   ├── jupyter_fixed_v2.py       ← Data collection (5 cells)
│   └── analysis/
│
├── results/
│   ├── phase1_cardboard/
│   │   └── model_results.png
│   └── phase2_2x2_acrylic/
│       ├── PHASE2_RESULTS.md
│       ├── data/
│       │   ├── sweep_2.csv
│       │   ├── sweep_3.csv
│       │   ├── sweep_4.csv
│       │   ├── sweep_5.csv
│       │   └── combined_sweeps2to5.csv
│       ├── models/
│       │   ├── model_rf_x.pkl
│       │   └── model_rf_y.pkl
│       └── figures/
│           ├── model_results.png
│           ├── fig1_sensor_maps.png
│           ├── fig2_decay.png
│           ├── fig3_accuracy.png
│           ├── fig4_dominance.png
│           └── fig5_consistency.png
│
└── docs/
    └── report/
```

---

## Hardware Setup

### Phase 2 (Current)
| Component | Details |
|-----------|---------|
| MCU | ESP32 (ADC1 GPIO 32–35) |
| Sensors | 4× piezoelectric disc |
| Substrate | 15×15cm acrylic sheet |
| Mounting | Cardboard underlayer for flex |
| Circuit | RED→ADC, BLACK→GND, resistor ADC→GND |
| ADC | 12-bit, 0–4095, 3.3V |

### Pin Mapping
```
S1 top-left     → GPIO32
S2 top-right    → GPIO33
S3 bottom-left  → GPIO34
S4 bottom-right → GPIO35
GND             → GND
```

---

## Literature — 5 Key Papers (2024–2025)

| Paper | Journal | Year | Gap Left |
|-------|---------|------|---------|
| Super-resolution sparse arrays | Science Advances | 2025 | No sensor count variation |
| ML for large-area tactile | ACS AMI | 2024 | No spacing formula |
| Cross-striped nanocarbon PRSA | Biosensors | 2024 | Dense arrays only |
| DIW MWCNT/PDMS sensors | Nanoscale Advances | 2025 | No localization array |
| Capacitive array + ML | Sensors | 2025 | Different sensor type |

**Gap our work fills:** First empirical RMSE vs sensor count/spacing formula for sparse piezoresistive arrays.

---

## Planned Publications

| Paper | Target | Date | Finding |
|-------|--------|------|---------|
| Paper 1 | IEEE TIM (IF 5.6) | Oct 2026 | RMSE = f(N, d) formula |
| Paper 2 | Nanoscale Advances | Jan 2027 | CNT/PDMS validation |
| Paper 3 | IEEE Sensors Letters | Mar 2027 | FPGA INT8 deployment |

---

## How To Run

### Firmware
```
1. Open firmware/tactile_esp32_v2.ino in Arduino IDE
2. Tools → Board → ESP32 Dev Module
3. Tools → Port → /dev/cu.usbserial-0001
4. Upload
```

### Data Collection
```python
# Jupyter — run cells in order
# Cell 1: config
# Cell 2: connect ESP32
# Cell 3: run 5× (one sweep each, auto-saves every tap)
# Cell 4: combine sweeps
# Cell 5: train Random Forest
```

### Serial Commands
```
CAL     → recalibrate baselines
START   → begin collection
STOP    → pause
RESUME  → continue
STATUS  → print state
```

---

**Contact:** Gagan Sharma · 23113024 · NIT Jalandhar  
**GitHub:** [github.com/Gagansharma09/tactile-sensor](https://github.com/Gagansharma09/tactile-sensor)

*Phase 2 complete · June 2026*
