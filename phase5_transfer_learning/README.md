# Phase 5 — Transfer Learning Across Sensor Geometries

## Core Question

After fully training Model A on Design A (woodpile, 1,250 samples), can it be **fine-tuned** to Design B or C using only **10% of the new geometry's data (125 samples)**?

If yes: future sensor designs need 90% less data collection — directly patentable and publishable.

---

## Why This Works (Hypothesis)

The bottom layers of the MLP learn general features: how resistance gradients across 4 sensors correlate with spatial position. These features are geometry-independent.

The top layers learn geometry-specific mappings: the exact transfer function from resistance space to (X, Y, F) space for that particular microstructure.

Freezing bottom layers and fine-tuning only the top layers should allow adaptation to a new geometry with minimal data.

---

## Experiment Protocol

### Setup

```python
# Step 1: Train full Model A on Design A (1,250 samples)
model_A = train_mlp(dataset_A)  # FP32, full training

# Step 2: Fine-tune to Design B with 10% data
model_A_to_B = deepcopy(model_A)

# Freeze first hidden layer
for param in model_A_to_B.layer1.parameters():
    param.requires_grad = False

# Fine-tune layer 2 and output on 125 samples from Design B
optimizer = Adam(filter(lambda p: p.requires_grad, model_A_to_B.parameters()), lr=1e-4)
train(model_A_to_B, dataset_B_10pct, optimizer, epochs=50)
```

### Variants to Test

| Experiment | Source | Target | Train samples | Expected RMSE |
|---|---|---|---|---|
| Full Model B | Design B | Design B | 1,250 | Baseline |
| Fine-tune A→B (5%) | Design A→B | Design B | 63 | ? |
| Fine-tune A→B (10%) | Design A→B | Design B | 125 | ? |
| Fine-tune A→B (20%) | Design A→B | Design B | 250 | ? |
| Fine-tune A→C (10%) | Design A→C | Design C | 125 | ? |
| Fine-tune B→C (10%) | Design B→C | Design C | 125 | ? |

---

## Research Questions

**RQ1:** Does Model A fine-tune to Design B with 10% data and match full Model B accuracy (within 15%)?

**RQ2:** Is woodpile a better "pre-training source" than CCP for cross-geometry transfer?
(Woodpile's orthogonal filament pattern may capture more general spatial features)

**RQ3:** Does transfer learning degrade more than INT8 quantization?
Which is the bigger accuracy bottleneck in a resource-constrained deployment?

**RQ4:** What is the minimum fine-tuning dataset size that gives acceptable RMSE?
(Find the knee point in the fine-tune samples vs RMSE curve)

---

## Results Table (fill as experiments complete)

| Experiment | RMSE (mm) | vs Full Model | Samples needed |
|---|---|---|---|
| Full Model B | TBD | 100% (baseline) | 1,250 |
| Fine-tune A→B 5% | TBD | TBD% | 63 |
| Fine-tune A→B 10% | TBD | TBD% | 125 |
| Fine-tune A→B 20% | TBD | TBD% | 250 |
| Full Model C | TBD | 100% (baseline) | 1,250 |
| Fine-tune A→C 10% | TBD | TBD% | 125 |

---

## Publication Target

If fine-tuning at 10% matches full training within 15% RMSE:
→ Paper: "Low-Data Cross-Geometry Transfer Learning for DIW-Printed Piezoresistive Tactile Arrays"
→ Target: *IEEE Sensors Letters* or *npj Flexible Electronics*

If the result is negative (fine-tuning fails):
→ This is also publishable — explains WHY geometries require independent models
→ Reframe as: "Geometry-Specific Signal Manifolds Preclude Transfer Learning in CNT/PDMS Tactile Arrays"
→ The negative result is still a novel finding — nobody has tested this
