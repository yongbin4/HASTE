---
name: GLOBAL-histopat-003
domain: global
type: technique
evidence_count: 1
source_competitions:
- histopathologic-cancer-detection
status: candidate
created: '2026-04-27'
---

# K-fold CV refinement can score lower than single-split prototypes when model capacity is reduced

FAILURE: Both refinement runs (t1_i1=0.9921, t1_i2=0.9935) scored below the best prototype (phase0_2=0.9970) despite using 5-fold CV ensembling and TTA. Two factors contributed: (1) refinement used smaller models (ConvNeXt-Small/Base) vs prototype's Swin-V2 Base, and (2) only 6 epochs per fold vs 8 epochs in prototypes. The lesson: when graduating from prototype to refinement, preserve or upgrade the best-performing architecture and training budget. Switching to a smaller model to fit K-fold compute constraints defeats the purpose. Better to run fewer folds (3 instead of 5) with the winning architecture than 5 folds with a downgraded model.
