# Phase 1 — Piezoelectric Baseline Pipeline

**NIT Jalandhar Minor Project Phase-II 2025-26**
**Student:** Gagan Sharma (23113024) | **Supervisor:** Dr. Aviral Mishra

---

## What This Phase Does

Validates the complete ML localization pipeline using market
piezoelectric sensors BEFORE fabricating custom CNT/PDMS sensors.
Same code, same features, same models — only sensor changes in Phase 2.

---

## Results Achieved

| Metric | Random Forest ★ | XGBoost |
|--------|----------------|---------|
| RMSE X | 16.78 mm | 17.50 mm |
| RMSE Y | 7.99 mm | 8.59 mm |
| Mean Error | 14.01 mm | 14.28 mm |
| Median Error | 9.07 mm | 9.59 mm |
| % under 1cm | 53.8% | 51.3% |
| % under 2cm | 75.2% | 72.6% |

**Random Forest selected as primary model.**
7.7× better than random chance at 1cm threshold.

---

## Hardware

```
S1 top-left     → GPIO32 (ADC1_CH4)
S2 top-right    → GPIO33 (ADC1_CH5)
S3 bottom-left  → GPIO34 (ADC1_CH6)
S4 bottom-right → GPIO35 (ADC1_CH7)

Per sensor: 10kΩ series + 330kΩ bleed to GND
Pad: 14cm × 10cm cardboard
Grid: 13 rows × 9 cols = 117 points × 5 taps = 585 events
```

---

## Key Finding

S3 (bottom-left) normalized response accounts for **46%** of
Y-axis prediction importance. S2+S4 jointly drive **56%** of
X-axis prediction. This guides sensor placement in future arrays.

---

## File Structure

```
phase1_piezoelectric/
├── firmware/
│   └── piezo_grid_117.ino      ← Flash this to ESP32
├── data/
│   └── piezo_electric_4sensor_data.csv  ← 583 labeled events
├── results/
│   ├── model_rf.pkl            ← Trained Random Forest
│   ├── model_xgb.pkl           ← Trained XGBoost
│   ├── chart1_model_comparison.png
│   ├── chart2_spatial.png
│   ├── chart3_response_profile.png
│   ├── results_eval.png
│   ├── response_map.png
│   ├── flowchart_esp32.png
│   ├── flowchart_datacollection.png
│   ├── flowchart_aimodel.png
│   ├── hardware_setup.png
│   └── live_demo.png
├── train_and_evaluate.py       ← Train models from CSV
├── live_predict.py             ← Real-time prediction demo
└── piezo_grid_117.ipynb        ← Complete Jupyter notebook
```

---

## How to Run

### Step 1 — Flash firmware
Open `firmware/piezo_grid_117.ino` in Arduino IDE.
Select board: ESP32 Dev Module.
Flash to ESP32.

### Step 2 — Collect data (skip if using existing CSV)
```python
# In Jupyter — run piezo_grid_117.ipynb
# Or run data collection cell directly
```

### Step 3 — Train models
```bash
pip install scikit-learn xgboost joblib matplotlib pandas numpy pyserial
python train_and_evaluate.py
```

### Step 4 — Live prediction
```bash
# Close Arduino Serial Monitor first
python live_predict.py
```

---

## Dependencies

```bash
pip install scikit-learn xgboost joblib matplotlib \
            pandas numpy pyserial
```
