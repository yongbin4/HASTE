---
name: GLOBAL-dogs-vs--004
domain: global
type: technique
evidence_count: 1
source_competitions:
- dogs-vs-cats-redux-kernels-edition
status: candidate
created: '2026-04-27'
---

# 5-fold CV adds reliability but rarely improves leaderboard score over a well-tuned single split

NEUTRAL: 5-fold CV on ConvNeXt-Large (0.0124, std 0.0028) marginally underperformed the single 75/25 split (0.0122) while taking 5x the compute (9,494s vs 1,834s). CV is valuable for score estimation confidence (the low std confirms the model is robust), but fold-averaging can introduce slight variance compared to a single model trained on the largest possible training portion. Strategy: use CV during prototyping to confirm stability, but for final submission, retrain the best config on a single large split or full training data. (Evidence: t1_i1 at 0.0124 vs phase0_0 at 0.0122.)
