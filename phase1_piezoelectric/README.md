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


# Phase 2 — Piezoelectric Array on Acrylic
## NIT Jalandhar Minor Project Phase-II 2025-26
**Student:** Gagan Sharma (23113024) | **Supervisor:** Dr. Aviral Mishra

---

## What This Phase Does

Systematically studies how localization accuracy changes with sensor array size and spacing on a rigid acrylic substrate. Uses the same pipeline as Phase 1 but on a better substrate to characterize the fundamental relationship between sensor configuration and RMSE.

---

## Results Achieved

| Metric | Value |
|--------|-------|
| RMSE X | **3.30 mm** |
| RMSE Y | **3.38 mm** |
| Mean Error | **4.04 mm** |
| Median Error | **3.57 mm** |
| Under 1cm | **97.8%** |
| Under 2cm | **100.0%** |

**2.5× improvement over Phase 1** (9.07mm → 3.57mm median error)

---

## Hardware

```
S1 top-left     → GPIO32 (ADC1)
S2 top-right    → GPIO33 (ADC1)
S3 bottom-left  → GPIO34 (ADC1)
S4 bottom-right → GPIO35 (ADC1)

Circuit: RED wire → ADC pin, BLACK wire → GND
         Resistor between ADC pin and GND
Substrate: 15×15cm acrylic sheet
Mounting:  Cardboard underlayer for sensor flex
MCU: ESP32 Dev Module
ADC: 12-bit (0-4095), 3.3V reference
```

---

## Key Findings

```
1. S3 (bottom-left) dominates — 33.2% feature importance
   Mean ADC 1233, decay ratio 3.2× near-to-far
   Best spatial gradient across pad

2. Acrylic significantly better than cardboard
   Uniform vibration transmission to all 4 sensors
   Centre accuracy 2.98mm, corners 4.43mm

3. S1 underperforms (mean 142 ADC vs 1233 for S3)
   Mounting improvement needed

4. 97.8% under 1cm with only 4 sensors
   Remarkable for sparse 2×2 corner array
```

---

## Sensor Performance

| Sensor | Position | Mean ADC | Decay Ratio | Feature Importance |
|--------|----------|----------|-------------|-------------------|
| S1 | Top-Left | 142 | 4.0× | Low |
| S2 | Top-Right | 561 | 0.9× | Moderate |
| S3 | Bottom-Left | **1233** | **3.2×** | **33.2%** |
| S4 | Bottom-Right | 1345 | 1.3× | Moderate |

---

## File Structure

```
phase2_piezoelectric/
├── firmware/
│   └── tactile_esp32_v2.ino     ← Flash to ESP32
├── notebooks/
│   └── jupyter_fixed_v2.py      ← Data collection (5 cells)
├── data/
│   ├── sweep_2.csv              ← 225 events sweep 2
│   ├── sweep_3.csv              ← 225 events sweep 3
│   ├── sweep_4.csv              ← 225 events sweep 4
│   ├── sweep_5.csv              ← 225 events sweep 5
│   └── combined_sweeps2to5.csv  ← 900 events combined
├── models/
│   ├── model_rf_x.pkl           ← RF model X axis
│   └── model_rf_y.pkl           ← RF model Y axis
├── results/
│   └── figures/
│       ├── model_results.png        ← Error map + histogram
│       ├── fig1_sensor_maps.png     ← Per-sensor heatmaps
│       ├── fig2_decay.png           ← Signal decay curves
│       ├── fig3_accuracy.png        ← Regional accuracy
│       ├── fig4_dominance.png       ← Sensor dominance zones
│       └── fig5_consistency.png     ← Sweep consistency
└── PHASE2_RESULTS.md            ← Full analysis report
```

---

## How to Run

**Step 1 — Flash firmware**
```
Open firmware/tactile_esp32_v2.ino in Arduino IDE
Tools → Board → ESP32 Dev Module
Tools → Port → your ESP32 port
Upload
```

**Step 2 — Collect data**
```python
# Open notebooks/jupyter_fixed_v2.py in Jupyter
# Run Cell 1: config
# Run Cell 2: connect ESP32
# Run Cell 3: 5 times (one sweep each — auto-saves every tap)
# Run Cell 4: combine sweeps
# Run Cell 5: train model
```

**Step 3 — Train model on existing data**
```python
import pandas as pd
import glob
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
import numpy as np
import pickle

files = sorted(glob.glob('data/sweep_*.csv'))
df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)

eps = 1e-6
df['s_sum']   = df['s1']+df['s2']+df['s3']+df['s4']
df['s_max']   = df[['s1','s2','s3','s4']].max(axis=1)
df['s_range'] = df['s_max'] - df[['s1','s2','s3','s4']].min(axis=1)
tot = df['n1']+df['n2']+df['n3']+df['n4']+eps
df['r12'] = df['n1']/(df['n2']+eps)
df['r34'] = df['n3']/(df['n4']+eps)
df['r13'] = df['n1']/(df['n3']+eps)
df['r24'] = df['n2']/(df['n4']+eps)
df['cx']  = (df['n2']+df['n4'])/tot
df['cy']  = (df['n3']+df['n4'])/tot

features = ['s1','s2','s3','s4','n1','n2','n3','n4',
            's_sum','s_max','s_range',
            'r12','r34','r13','r24','cx','cy']

X  = df[features].values
yx = df['x_cm'].values
yy = df['y_cm'].values

X_tr,X_te,yx_tr,yx_te,yy_tr,yy_te = train_test_split(
    X, yx, yy, test_size=0.2, random_state=42)

rf_x = RandomForestRegressor(n_estimators=300, random_state=42, n_jobs=-1)
rf_y = RandomForestRegressor(n_estimators=300, random_state=42, n_jobs=-1)
rf_x.fit(X_tr, yx_tr)
rf_y.fit(X_tr, yy_tr)

errors = np.sqrt(
    (rf_x.predict(X_te)-yx_te)**2 +
    (rf_y.predict(X_te)-yy_te)**2)

print(f"Median error : {np.median(errors):.2f} mm")
print(f"Under 1cm   : {np.mean(errors<10)*100:.1f}%")
```

**Step 4 — Live prediction**
```python
# Run Cell 6 in jupyter_fixed_v2.py
# Tap anywhere on pad — red dot shows predicted position
```

---

## Dependencies

```bash
pip install scikit-learn matplotlib pandas numpy pyserial
```

---

## Comparison Phase 1 vs Phase 2

| Metric | Phase 1 Cardboard | Phase 2 Acrylic | Improvement |
|--------|------------------|-----------------|-------------|
| Median Error | 9.07 mm | **3.57 mm** | **2.5×** |
| Under 1cm | 53.8% | **97.8%** | **1.8×** |
| Substrate | Cardboard | Acrylic | Better vibration |
| Grid | 13×9=117 pts | 15×15=225 pts | More coverage |

---

## Next — Phase 2b (Planned)

```
3×3 array (9 sensors) on same 15×15cm acrylic
4×4 array (16 sensors) on same 15×15cm acrylic
Compare RMSE across 2×2, 3×3, 4×4
Derive empirical formula: RMSE = f(N_sensors, spacing)
```

---

*Phase 2 — 2×2 array complete · June 2026 · NIT Jalandhar*
