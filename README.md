# Tactile Pressure Localization System
### NIT Jalandhar — Minor Project Phase-II (2025–26)

**Student:** Gagan Sharma (23113024)  
**Supervisor:** Dr. Aviral Mishra  
**Department:** Industrial & Production Engineering, NIT Jalandhar  
**Reference Paper:** Sidhu, Misra & Bhardwaj — *Nanoscale Advances* 2025, DOI: [10.1039/d5na00796h](https://doi.org/10.1039/d5na00796h)

---

## What This Project Does

A complete end-to-end system for localizing the position of a pressure tap on an acrylic pad using sparse sensor arrays and machine learning. The system answers:

> **"How does localization accuracy (RMSE) change as we vary sensor count and spacing on a fixed-size pad?"**

No published paper has answered this question. This is the core research gap.

---

## Project Phases

```
Phase 1 (Complete)
└── 2×2 piezoelectric on 14×10cm cardboard
    ├── 583 events, 13×9 grid
    ├── Random Forest: median error 9.07mm
    └── Baseline established

Phase 2 (In Progress)
└── Systematic study: 2×2, 3×3, 4×4 on 15×15cm acrylic
    ├── 3 array sizes × 3 spacings = 9 configurations
    ├── STM32 Nucleo H7A3ZI-Q firmware
    ├── 5 independent sweep cycles per configuration
    └── Goal: empirical RMSE vs sensor count/spacing formula

Phase 3 (Planned)
└── CNT/PDMS DIW piezoresistive sensors
    ├── Dr. Mishra's fabrication protocol (Nanoscale Advances 2025)
    ├── Same array configurations as Phase 2
    └── Goal: validate formula transfers across sensor types

Phase 4 (Planned)
└── FPGA embedded deployment
    ├── Xilinx Cora Z7 — Vitis HLS (manual)
    ├── PYNQ-Z2 — hls4ml (automated)
    └── Goal: INT8 real-time inference <1ms latency
```

---

## Repository Structure

```
tactile-sensor/
├── README.md                    ← This file
├── LITERATURE_REVIEW.md         ← Paper summaries + research gaps
├── RESEARCH_GAPS.md             ← Gap analysis + positioning
├── EXPERIMENT_LOG.md            ← Data collection progress
│
├── firmware/
│   ├── tactile_stm32_final.ino  ← STM32 H7A3ZI-Q Arduino firmware
│   └── tactile_esp32.ino        ← ESP32 firmware (Phase 1)
│
├── notebooks/
│   ├── cell1_config.py          ← Jupyter Cell 1: configuration
│   ├── jupyter_collection.py    ← Jupyter Cells 1-5: full collection
│   └── analysis/
│       ├── phase1_analysis.ipynb
│       └── phase2_analysis.ipynb (in progress)
│
├── data/
│   ├── phase1_piezoelectric/
│   │   └── piezo_electric_4sensor_data.csv
│   └── phase2_piezoelectric/    ← being collected now
│       ├── exp1_2x2_15x15cm/
│       ├── exp2_3x3_15x15cm/
│       └── exp3_4x4_15x15cm/
│
├── models/
│   ├── piezo_electric_4sensor_model_rf.pkl
│   └── piezo_electric_4sensor_model_xgb.pkl
│
├── results/
│   ├── phase1_charts/
│   └── phase2_charts/ (in progress)
│
└── docs/
    ├── report/                  ← LaTeX PDF report
    └── presentation/            ← 13-slide PPT
```

---

## Hardware Setup

### Phase 1 (Complete)
| Component | Specification |
|-----------|--------------|
| MCU | ESP32 (ADC1 GPIO32–35) |
| Sensors | 4× piezoelectric disc |
| Substrate | 14×10cm cardboard |
| Circuit | 10kΩ series + 330kΩ bleed per channel |
| Interface | UART 115200 baud → pyserial → Jupyter |

### Phase 2 (Current)
| Component | Specification |
|-----------|--------------|
| MCU | STM32 Nucleo H7A3ZI-Q (Arduino IDE + STM32duino) |
| Sensors | 4/9/16× piezoelectric disc |
| Substrate | 15×15cm acrylic sheet |
| Circuit | Sensor RED → ADC pin, BLACK → GND, 1MΩ bleed |
| Upload | Mass Storage (NOD_H7A3ZIQ drive) |
| ADC | 12-bit, 0–4095, 3.3V reference |

### Pin Mapping — STM32 Phase 2 (2×2)
```
S1 (top-left)     → A0 (CN9)
S2 (top-right)    → A1 (CN9)
S3 (bottom-left)  → A2 (CN9)
S4 (bottom-right) → A3 (CN9)
GND               → CN8 pin 6 or 7
```

---

## Phase 1 Results

| Metric | Random Forest | XGBoost |
|--------|--------------|---------|
| RMSE X | 16.78mm | 17.50mm |
| RMSE Y | 7.99mm | 8.59mm |
| Mean Error | 14.01mm | 14.28mm |
| Median Error | **9.07mm** | 9.48mm |
| Under 1cm | **53.8%** | 51.2% |
| Under 2cm | 75.2% | 73.1% |
| vs Random Baseline | **7.7×** better | 7.4× better |

**Random Forest selected as primary model.**  
8 engineered features: s1, s2, s3, s4, sum, max, s2/s1, s3/(s4+ε)

---

## Expected Phase 2 Results

Based on physics and literature:

| Configuration | Predicted Mean Error |
|--------------|---------------------|
| 2×2 at 15cm spacing | ~20–30mm |
| 2×2 at 10cm spacing | ~12–18mm |
| 2×2 at 5cm spacing | ~8–12mm |
| 3×3 at 15cm spacing | ~10–15mm |
| 3×3 at 10cm spacing | ~6–10mm |
| 4×4 at 15cm spacing | ~5–8mm |

**Core hypothesis:** RMSE decreases as sensor count increases (more gradient information) and as spacing decreases (sensors closer to each measurement point).

---

## Key Literature — 5 Papers (2024–2025)

See [LITERATURE_REVIEW.md](./LITERATURE_REVIEW.md) for full summaries.

| Paper | Journal | Year | Key Finding | Gap Left |
|-------|---------|------|-------------|---------|
| Super-resolution SR arrays | Science Advances | 2025 | 0.73mm with 23 sensors + deep learning | Never varied sensor count |
| ML for large-area flexible sensors | ACS AMI | 2024 | ML exceeds sensor count in resolution | No spacing formula |
| Cross-striped nanocarbon PRSA | Biosensors | 2024 | Crosstalk increases as spacing decreases | Dense arrays only |
| DIW MWCNT/PDMS sensors | Nanoscale Advances | 2025 | 6 wt% CNT optimal for printability | No localization array |
| Capacitive array + ML | Sensors | 2025 | Real-time localization for prosthetics | Capacitive only, no spacing study |

**The gap no paper fills:** Empirical formula for RMSE vs sensor count and spacing in sparse piezoresistive arrays.

---

## Planned Publications

| Paper | Target Journal | Submission | Core Finding |
|-------|---------------|------------|-------------|
| Paper 1 | IEEE TIM (IF 5.6) | Oct 2026 | RMSE = f(N, d) empirical formula |
| Paper 2 | Nanoscale Advances | Jan 2027 | Formula validates for CNT/PDMS sensors |
| Paper 3 | IEEE Sensors Letters | Mar 2027 | FPGA INT8 real-time deployment |

---

## Patent Strategy

5 provisional patents to be filed at IPO India before September 2026 (~₹1,750 each, student rate, Form 1+2+28).

---

## Data Collection Protocol

- **Method:** 5 independent sweep cycles per configuration
- **Why independent sweeps:** Eliminates hand-memory bias, gives true replicates
- **Grid spacing:** 10mm
- **Points per sweep:** 256 (16×16 grid, 15×15cm active area)
- **Total events per config:** 1280

---

## How to Run

### Firmware
```
1. Open firmware/tactile_stm32_final.ino in Arduino IDE
2. Tools → Board → Nucleo-144
3. Tools → Board Part Number → NUCLEO-H7A3ZI-Q
4. Tools → Upload Method → Mass Storage
5. Press RESET on board then Upload
```

### Data Collection
```python
# In Jupyter notebook
# Cell 1: configuration
# Cell 2: connect STM32
# Cell 3: run 5 times (one sweep each)
# Cell 4: combine sweeps
# Cell 5: disconnect
```

### Serial Monitor Commands
```
CAL     → recalibrate baselines
START   → begin collection
STOP    → pause
RESUME  → continue
STATUS  → print current state
```

---

## Contact

**Gagan Sharma** — 23113024  
B.Tech Industrial Engineering, NIT Jalandhar  
GitHub: [github.com/Gagansharma09/tactile-sensor](https://github.com/Gagansharma09/tactile-sensor)

**Supervisor:** Dr. Aviral Mishra  
Department of Industrial & Production Engineering  
NIT Jalandhar

---

*Phase-II in progress — June 2026*
