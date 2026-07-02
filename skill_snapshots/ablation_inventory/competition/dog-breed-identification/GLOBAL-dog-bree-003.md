---
name: GLOBAL-dog-bree-003
domain: global
type: technique
evidence_count: 1
source_competitions:
- dog-breed-identification
status: candidate
created: '2026-04-30'
---

# Complex training recipes (EMA + LLRD + Mixup/CutMix) increase failure risk without proportional gains

Refinement t1_i2 combined EVA-02-Large with EMA (decay=0.9998), layer-wise LR decay across 24 blocks, Mixup+CutMix with late-stage disable, and 30 epochs per fold — and FAILED entirely. Meanwhile, t1_i1 used simpler ConvNeXt-Large with basic differential LR and RandAugment for 15 epochs and succeeded (0.5093). Stacking too many regularization and optimization tricks introduces fragile hyperparameter interactions. When compute or debugging budget is limited, prefer fewer well-understood techniques over complex stacked recipes. This is especially risky when each fold multiplies the chance of encountering OOM or training instability.
