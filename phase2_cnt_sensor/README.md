# Phase 2 — Custom 3D-Printed MWCNT/PDMS Sensor

## Reference

Sidhu, Misra & Bhardwaj, *Nanoscale Advances* 2025  
DOI: 10.1039/d5na00796h

---

## 2.1 Ink Formulation (6 wt% MWCNT/PDMS — CNT-6)

### Materials

| Material | Supplier | Role |
|---|---|---|
| MWCNTs (≥98% purity, 10–15 nm dia, 3–10 µm length) | Ultra Nanotech Pvt. Ltd, India | Conductive filler |
| PDMS Sylgard 184 (base + curing agent) | Kevin Electrochem, India | Elastic matrix |
| Nanofibrillated cellulose (NFC) | Aritech Chemazone Pvt. Ltd, India | Dispersant |
| Isopropyl alcohol (IPA) | Loba Chemie Pvt. Ltd, India | Solvent |
| PET sheet | Local supplier | Substrate |

### Ink Preparation Steps

```
Step 1: Disperse NFC in IPA
        Sonicate 30 min at room temperature
        
Step 2: Add MWCNTs to IPA+NFC solution
        Ratio IPA:MWCNT = 50:1 by weight
        Sonicate 30 min  ← DO NOT exceed 30 min
        (excess sonication shortens MWCNT length, degrades conductivity)

Step 3: Add PDMS base polymer to IPA+NFC+MWCNT mixture
        Sonicate 30 min

Step 4: Magnetic stir at 75°C, 800 rpm
        Until IPA fully evaporated (typically 2–3 hours)
        Watch for thickening — stop when paste-like consistency

Step 5: Add curing agent to base polymer at 1:10 weight ratio
        Mix manually until uniform
        Load into 10 mL syringe immediately
```

### Key Rheological Properties (CNT-6)

| Property | Value | Significance |
|---|---|---|
| Power law index n | 0.43 | Strong shear-thinning — excellent DIW printability |
| Yield stress | 550 Pa | Within optimal DIW range (100–1000 Pa) |
| Storage modulus G' | > G'' at all frequencies | Dominant solid-like behavior — shape retention |
| Young's modulus | 3.61 MPa | 3× pristine PDMS |
| Tensile strength | 2.44 MPa | |
| Sensitivity | 0.047 kPa⁻¹ | 0–200 kPa range |

---

## 2.2 DIW Printing Parameters

```
Nozzle inner diameter : 600 µm (blunt tip)
Substrate             : PET sheet
Layer height          : 400 µm
Print speed           : 10–15 mm/s
Extrusion pressure    : calibrate to achieve continuous filament
Architecture          : porous woodpile (0°/90° alternating layers)
Layers                : 6 (alternating, each 400 µm)
Cure                  : 80°C, 2 hours
```

**G-code generation:** Use Cura (open source). Import STL from Fusion 360 geometry.

---

## 2.3 Electrical Connection Method

**Do NOT pinch or clamp wires directly to the CNT/PDMS body.**

### Correct Procedure

1. Before printing: place copper tape pads (5 mm × 15 mm) at each end of the sensor footprint on PET substrate
2. Print woodpile directly onto copper pads — first filament layer bonds during cure
3. After curing: apply silver paste (MG Chemicals 8331 or equivalent) at filament-to-copper junction
4. Silver paste cure: 2–4 hours at RT or 30 min at 60°C
5. Solder 28 AWG stranded wire to copper tape — not to silver paste, not to sensor body

**Why:** The clamping pressure of crocodile clips compresses the woodpile and shifts baseline resistance R0, contaminating ΔR/R0 signal. Silver paste fills micro-gaps at the junction, reducing contact resistance to 1–10 Ω (negligible vs sensor kΩ range).

---

## 2.4 Batch Characterisation Protocol

**One batch = sensors printed from same ink preparation, same print session.**

Characterise one representative sensor per batch. Do not characterise every sensor individually.

| Test | Procedure | Time |
|---|---|---|
| Baseline R0 | Measure all sensors with DMM6500, no load | 5 min |
| Sensitivity curve | Apply 50g, 100g, 200g, 300g, 500g to single sensor. Record ΔR/R0 | 30 min |
| Repeatability | 10 load-unload cycles at 200g. Check ΔR/R0 consistency | 20 min |

**Do NOT use the paper's characterization data as your array calibration.** The paper measures a single sensor under UTM compression. Your array involves lateral force distribution and inter-sensor coupling that single-sensor data cannot capture. Collect fresh data.

### Characterization CSV Format

```
load_g, R_ohm, dR_ohm, dR_R0, cycle_id, sensor_id
```

---

## 2.5 4-Sensor Array Configuration

```
Layout on 20mm × 20mm acrylic sheet:

    [S1]--------[S2]
     |    10mm   |
    [S3]--------[S4]
    
S1: top-left     (0mm, 10mm)
S2: top-right   (10mm, 10mm)
S3: bottom-left  (0mm,  0mm)
S4: bottom-right (10mm, 0mm)
```

8 copper tape pads total (2 per sensor). All 4 Wheatstone bridges run independently. 4 parallel INA128 channels — no multiplexer (MUX introduces settling time that corrupts fast transients).

---

## 2.6 Data Collection Protocol

Same protocol as Phase 1. See `data_collection/README.md`.

Key difference: sensor is MWCNT/PDMS piezoresistive (PPCR — resistance **increases** with force), not piezoelectric. ΔR/R0 will be positive under compression.

### Expected Signal Range

From paper (Fig. 10a):
- At 50g:  R increases from ~6800Ω to ~7100Ω  (ΔR/R0 ≈ 4%)
- At 100g: R increases to ~8500Ω               (ΔR/R0 ≈ 25%)
- At 200g: R increases to ~9500Ω               (ΔR/R0 ≈ 40%)

Set INA128 gain accordingly. With R0 ≈ 7kΩ and ΔR ≈ 2800Ω at max load, bridge output ΔV ≈ 3.3V × (ΔR/4R0) ≈ 330 mV. With G=10, output = 3.3V — clips. Use G=5 or R_G = 12.5 kΩ for this sensor range.
