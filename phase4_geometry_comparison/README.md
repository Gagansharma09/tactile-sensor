# Phase 4 — Geometry Comparison

## Overview

Compare three DIW-printed MWCNT/PDMS sensor geometries using **ML localization RMSE** as the primary metric — not just sensitivity (kPa⁻¹).

This framing is novel. Existing geometry comparison papers use sensitivity as the only metric. The geometry best for localization is NOT necessarily the most sensitive — that tension is the key finding.

---

## Geometries

### Design A — Woodpile (Baseline)
Your supervisor's paper geometry. Already fabricated and characterised.

```
Filament diameter : 600 µm
C-to-C spacing    : 800 µm  ← tighter than paper's ~1209 µm
Pore size         : ~200 µm
Layer height      : 400 µm
Layers            : 6
Overall pad       : 20 mm × 20 mm × 2.4 mm
```

### Design B — Concentric Circle Pattern (CCP)
Fingerprint-inspired. Novel with 6 wt% MWCNT/PDMS + NFC ink.
Not published with this specific ink formulation.

```
Outer diameter    : 20 mm
Ring spacing C-C  : 800 µm
Ring count        : 12 rings
Filament width    : 600 µm
Layer height      : 400 µm
Layers            : 2
```

### Design C — Grid-Wall Hierarchical (PWGM approximation)
Two-height structure: walls contact first (coarse sensing), then cell floor (fine sensing).
Two-stage response = wider linear range.

```
Cell size         : 2 mm × 2 mm
Wall width        : 600 µm
Wall height       : 1200 µm (3 layers)
Central feature   : 1 mm dia, 800 µm height
Overall pad       : 20 mm × 20 mm
Substrate layer   : 400 µm solid base
```

---

## Protocol

**Same pipeline for every geometry.** Only the sensor changes.

1. Fabricate batch (same ink, same print session)
2. Batch characterisation (1 hour)
3. Collect 1,250 labeled samples (same 5×5 grid, 5 forces, 10 reps)
4. Train identical model architectures (RF, XGBoost, MLP FP32, MLP INT8)
5. Evaluate on training grid + 5 unseen positions
6. Record all metrics

---

## Comparison Table (fill as experiments complete)

| Metric | Design A (Woodpile) | Design B (CCP) | Design C (Grid-Wall) |
|---|---|---|---|
| Sensitivity (kPa⁻¹) | 0.047 (paper) | TBD | TBD |
| R0 baseline (Ω) | ~6800 (paper) | TBD | TBD |
| RF RMSE X (mm) | TBD | TBD | TBD |
| RF RMSE Y (mm) | TBD | TBD | TBD |
| XGB RMSE X (mm) | TBD | TBD | TBD |
| MLP FP32 RMSE (mm) | TBD | TBD | TBD |
| MLP INT8 RMSE (mm) | TBD | TBD | TBD |
| Unseen-loc RMSE (mm) | TBD | TBD | TBD |
| Fabrication score | Easy | Medium | Hard |

---

## Key Research Question

**Does the geometry with highest sensitivity also give the lowest localization RMSE?**

Hypothesis: No. Sensitivity measures single-point response. Localization RMSE depends on spatial gradient across the sensor array — a different property. The CCP geometry may give lower RMSE despite similar or lower sensitivity, because its radially symmetric contact pattern gives better spatial discrimination between adjacent touch points.

This is the finding that makes Paper 2.
