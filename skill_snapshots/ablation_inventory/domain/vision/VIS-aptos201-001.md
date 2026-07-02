---
name: VIS-aptos201-001
domain: vision
type: technique
evidence_count: 1
source_competitions:
- aptos2019-blindness-detection
status: domain
created: '2026-04-27'
---

# Ordinal/regression formulations beat standard classification for severity grading tasks

SUCCESS: For the diabetic retinopathy severity grading task (5 ordinal levels 0-4), treating the problem as regression (SmoothL1Loss mapping to continuous [0,4]) or ordinal regression (CORAL with cumulative binary targets) significantly outperformed standard multiclass cross-entropy classification. Phase0_0 (CORAL) scored 0.9202 and phase0_2 (regression) scored 0.9243, while phase0_1 (cross-entropy classification with Swin Transformer) dropped to 0.8826 despite using a larger model, EMA, Mixup, and label smoothing. The cross-entropy approach discards the ordinal relationship between classes, which is critical when the evaluation metric (quadratic weighted kappa) penalizes predictions proportionally to their distance from the true label. FAILURE: Standard multiclass classification with cross-entropy lost ~0.04 QWK even with a more powerful backbone and sophisticated training tricks. This applies whenever labels have a natural ordering and the metric is distance-sensitive (QWK, MAE, ordinal metrics).
