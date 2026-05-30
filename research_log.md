# Research Log — Tactile Sensor Perception Pipeline

Living document. Update after every experiment session.

---

## Log Format

Each entry:
```
### DATE — Session title
**Status:** [planned / in-progress / done / blocked]
**What was done:**
**Results:**
**Errors encountered:**
**How resolved:**
**Next step:**
```

---

## Phase 1 — Piezoelectric Pipeline

### [DATE TBD] — ESP32 ADC chain validation
**Status:** planned  
**What was done:** —  
**Results:** —  
**Errors encountered:** —  
**How resolved:** —  
**Next step:** Wire single piezoelectric disc, verify ADC reads at 100 Hz

---

### [DATE TBD] — Wheatstone bridge + INA128 gain calibration
**Status:** planned  
**What was done:** —  
**Results:** —  
**Errors encountered:** —  
**How resolved:** —  
**Next step:** —

---

### [DATE TBD] — 4-sensor array data collection (Phase 1)
**Status:** planned  
**What was done:** —  
**Results:** —  
**Dataset size collected:** —  
**Errors:** —  
**Next step:** Model training

---

### [DATE TBD] — RF + XGBoost + MLP training (Phase 1)
**Status:** planned  
**What was done:** —  
**Results:**

| Model | RMSE X (mm) | RMSE Y (mm) | Force MAE (g) |
|---|---|---|---|
| Random Forest | — | — | — |
| XGBoost | — | — | — |
| MLP FP32 | — | — | — |

**Unseen-location test:**

| Position | True (X,Y) | Predicted (X,Y) | Error (mm) |
|---|---|---|---|
| — | — | — | — |

**Gate check:** [ ] RMSE < 5mm [ ] Unseen RMSE < 6mm [ ] No center bias

---

## Phase 2 — CNT/PDMS Sensor

### [DATE TBD] — Ink preparation (CNT-6 batch 1)
**Status:** planned  
**What was done:** —  
**Observations:** —  
**IPA evaporation time:** —  
**Final ink consistency:** —  
**Next step:** DIW printing

---

### [DATE TBD] — DIW printing (woodpile batch 1)
**Status:** planned  
**Print parameters used:** —  
**Observations (shape fidelity, spreading):** —  
**SEM/optical check:** —  
**Batch R0 measurements:**

| Sensor | R0 (Ω) |
|---|---|
| S1 | — |
| S2 | — |
| S3 | — |
| S4 | — |

---

### [DATE TBD] — Batch characterisation
**Status:** planned  
**Sensitivity curve:**

| Load (g) | R (Ω) | ΔR/R0 |
|---|---|---|
| 0 (baseline) | — | 0 |
| 50 | — | — |
| 100 | — | — |
| 200 | — | — |
| 300 | — | — |
| 500 | — | — |

**Sensitivity (kPa⁻¹):** —  
**Compare to paper value (0.047 kPa⁻¹):** —

---

### [DATE TBD] — 4-sensor array data collection (Phase 2)
**Status:** planned  
**Dataset:** —  
**Notes on signal quality:** —

---

## Phase 3 — FPGA Deployment

### [DATE TBD] — MLP training on CNT/PDMS data
**Status:** planned  
**Results:**

| Model | RMSE X | RMSE Y | Force MAE | Unseen RMSE |
|---|---|---|---|---|
| RF | — | — | — | — |
| XGBoost | — | — | — | — |
| MLP FP32 | — | — | — | — |
| MLP INT8 | — | — | — | — |

---

### [DATE TBD] — PYNQ-Z2 hls4ml deployment
**Status:** planned  
**Inference latency:** —  
**LUT%:** —  **DSP%:** —  **Power:** —  
**INT8 vs FP32 RMSE delta:** —

---

### [DATE TBD] — Cora Z7 Vitis HLS deployment
**Status:** planned  
**Inference latency:** —  
**LUT%:** —  **DSP%:** —  **Power:** —

---

## Phase 4 — Geometry Comparison

### [DATE TBD] — CCP sensor fabrication
**Status:** planned

### [DATE TBD] — Grid-wall sensor fabrication
**Status:** planned

### [DATE TBD] — Geometry comparison results
**Status:** planned

---

## Phase 5 — Transfer Learning

### [DATE TBD] — Fine-tune A→B (10% data)
**Status:** planned  
**Full Model B RMSE:** —  
**Fine-tuned RMSE:** —  
**Data reduction:** 90% (1125 fewer samples)  
**Within 15% of full model?:** —

---

## Known Issues / Open Questions

| # | Issue | Status | Resolution |
|---|---|---|---|
| 1 | INA128 gain needs adjustment for CNT-6 high R0 range | open | Use G=5, R_G=12.5kΩ |
| 2 | ESP32 ADC1 nonlinearity at low voltages (< 150mV) | open | Use bridge to stay above 500mV output |
| 3 | Silver paste cure time at room temperature | open | Test 2h vs 4h |

---

## References

1. Sidhu, Misra & Bhardwaj — *Nanoscale Advances* 2025, DOI: 10.1039/d5na00796h
2. INA128 datasheet — Texas Instruments
3. ESP32 ADC characterization — Espressif Systems Technical Reference
4. hls4ml documentation — https://fastmachinelearning.org/hls4ml
