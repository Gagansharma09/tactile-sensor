# Phase 2 Results — 2×2 Piezoelectric Array on Acrylic
## NIT Jalandhar Minor Project Phase-II | June 2026
**Student:** Gagan Sharma (23113024) | **Supervisor:** Dr. Aviral Mishra

---

## Experiment Configuration

| Parameter | Value |
|-----------|-------|
| Array type | 2×2 piezoelectric disc sensors |
| Substrate | 15×15cm acrylic sheet |
| Sensor positions | 4 corners: (0,0) (15,0) (0,15) (15,15) cm |
| Active sensing area | 15×15cm |
| Grid spacing | 10mm |
| Grid size | 15×15 = 225 points |
| Sweeps collected | 4 (sweeps 2–5, independent) |
| Total events | 900 |
| MCU | ESP32 (GPIO 32,33,34,35) |
| ADC resolution | 12-bit (0–4095) |
| Circuit | RED→ADC, BLACK→GND, resistor ADC→GND |
| ML model | Random Forest (300 trees, sklearn) |

---

## Model Performance

| Metric | Value |
|--------|-------|
| RMSE X | **3.30 mm** |
| RMSE Y | **3.38 mm** |
| Mean error | **4.04 mm** |
| Median error | **3.57 mm** |
| Under 1cm | **97.8%** |
| Under 2cm | **100.0%** |

### Regional Accuracy
| Region | Mean Error |
|--------|-----------|
| Centre (4–10cm zone) | 2.98 mm |
| Corner regions | 4.43 mm |
| Overall | 4.04 mm |

---

## Sensor Performance Summary

| Sensor | Position | Mean ADC | Max ADC | Decay Ratio | Corr X | Corr Y |
|--------|----------|----------|---------|-------------|--------|--------|
| S1 | Top-Left (0,0) | 142 | 2354 | 4.0× | -0.060 | -0.250 |
| S2 | Top-Right (15,0) | 561 | 4095 | 0.9× | 0.291 | 0.114 |
| S3 | Bot-Left (0,15) | 1233 | 4095 | 3.2× | 0.084 | 0.491 |
| S4 | Bot-Right (15,15) | 1345 | 4095 | 1.3× | 0.004 | 0.096 |

### Feature Importance (RF Model)
| Feature | Importance |
|---------|-----------|
| s3 (raw ADC) | 33.2% |
| r12 (n1/n2 ratio) | 8.4% |
| r24 (n2/n4 ratio) | 7.3% |
| cy (centroid Y) | 5.6% |
| r13 (n1/n3 ratio) | 4.9% |

---

## Key Findings

1. **S3 dominates prediction** (33.2% importance) — strongest signal (mean 1233 ADC), best spatial gradient (3.2× decay near-to-far), drives Y-axis localization

2. **Acrylic substrate outperforms cardboard** significantly:
   - Phase 1 cardboard: median 9.07mm, 53.8% under 1cm
   - Phase 2 acrylic: median 3.57mm, 97.8% under 1cm
   - Acrylic transmits vibration more uniformly

3. **S1 underperforms** (mean only 142 ADC vs 1233 for S3) — possible mounting issue, solder contact or insufficient flex at that corner

4. **S2 shows no spatial decay** (0.9× ratio) — picks up vibration uniformly from whole sheet. This is a calibration/mounting anomaly worth investigating

5. **Centre accuracy (2.98mm) better than corners (4.43mm)** — opposite to typical tactile array behaviour. Indicates good vibration propagation through acrylic to all 4 sensors

---

## Comparison With Literature

| System | Sensors | Error | Method |
|--------|---------|-------|--------|
| Science Advances 2025 | 23 CNT/PDMS | 0.73mm | Transformer DL |
| **Our Phase 2 (2×2)** | **4 piezoelectric** | **3.57mm** | **Random Forest** |
| Our Phase 1 (2×2) | 4 piezoelectric | 9.07mm | Random Forest |

---

## Files in This Directory

```
data/
  sweep_2.csv              ← 225 events, sweep 2
  sweep_3.csv              ← 225 events, sweep 3
  sweep_4.csv              ← 225 events, sweep 4
  sweep_5.csv              ← 225 events, sweep 5
  combined_sweeps2to5.csv  ← 900 events combined

models/
  model_rf_x.pkl           ← RF model for X prediction
  model_rf_y.pkl           ← RF model for Y prediction

figures/
  model_results.png        ← Error map + histogram + predicted vs actual
  fig1_sensor_maps.png     ← Per-sensor ADC signal heatmaps
  fig2_decay.png           ← Signal decay vs distance per sensor
  fig3_accuracy.png        ← Regional accuracy + CDF
  fig4_dominance.png       ← Sensor dominance zones
  fig5_consistency.png     ← Sweep-to-sweep consistency
```

---

## Next Steps

- [ ] Collect 3×3 array data (9 sensors, same 15×15cm sheet)
- [ ] Collect 4×4 array data (16 sensors)
- [ ] Compare RMSE across 2×2, 3×3, 4×4
- [ ] Derive empirical formula: RMSE = f(N_sensors)
- [ ] Fix S1 mounting — investigate weak signal
- [ ] Investigate S2 anomalous uniform response

---

*Generated: June 2026 | NIT Jalandhar*
