# Research Log
## Tactile Pressure Localization System
**NIT Jalandhar Minor Project Phase-II | Gagan Sharma (23113024)**

---

## 2025-26 Experiment Log

---

### Experiment 1 — Piezoelectric Baseline on Cardboard
**Date:** May–June 2026
**Status:** ✅ Complete

**Setup:**
- 4 piezoelectric discs, 2×2 corner array
- Pad: 14cm × 10cm cardboard with grid lines
- Grid: 13×9 = 117 positions × 5 taps = 585 events
- Circuit: 10kΩ series + 330kΩ bleed per channel
- MCU: ESP32 ADC1, GPIO32–35

**Results:**
| Model | RMSE X | RMSE Y | Mean Error | Median | <1cm |
|-------|--------|--------|------------|--------|------|
| RF    | 16.78mm | 7.99mm | 14.01mm | 9.07mm | 53.8% |
| XGB   | 17.50mm | 8.59mm | 14.28mm | 9.59mm | 51.3% |

**Key Findings:**
- Random Forest outperforms XGBoost on all metrics
- S3 (bottom-left) drives 46% of Y-axis prediction
- Centre region: 3.78mm mean error
- Corner region: 9.66mm mean error (4-sensor fundamental limit)
- Pipeline fully validated end-to-end

**Files:**
- `phase1_piezoelectric/data/piezo_electric_4sensor_data.csv`
- `phase1_piezoelectric/results/model_rf.pkl`
- `phase1_piezoelectric/results/model_xgb.pkl`

---

### Experiment 2 — Piezoelectric on Acrylic, Distance Study
**Date:** June 2026 onwards
**Status:** 🔄 In Progress

**Plan:**
- Move to 15×15cm acrylic sheet
- Test 4 different sensor spacings for 2×2 array
- Find optimal spacing that minimizes localization RMSE
- Then repeat for 3×3 and 4×4 arrays

**Spacings to test (2×2):**
- [ ] Distance 1: same as Phase 1 (corners only)
- [ ] Distance 2: 80% of max spacing
- [ ] Distance 3: 60% of max spacing
- [ ] Distance 4: 40% of max spacing

**Pending results...**

---

## Notes and Observations

- ADC2 pins on ESP32 must never be used (WiFi conflict)
- S3 wire connection most critical — drives Y prediction
- Gentle taps produce cleaner data than hard impacts
- 330kΩ bleed resistor adequate substitute for 1MΩ
- Close Arduino Serial Monitor before running Jupyter

---

## Hardware Notes

```
Current MCU  : ESP32 (max 6 ADC1 channels)
Planned MCU  : STM32 Nucleo-F446RE (16 channels, no MUX)
               Buy when moving to 3×3 array
FPGA target  : Cora Z7-07S (Vitis HLS manual)
               PYNQ-Z2 (hls4ml auto)
```
