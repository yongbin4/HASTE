---
name: VIS-aptos201-001
domain: vision
type: technique
evidence_count: 1
source_competitions:
- aptos2019-blindness-detection
status: candidate
created: '2026-04-29'
---

# Ordinal/regression formulations dramatically outperform classification for severity grading with QWK metric

SUCCESS: When the target is ordinal (severity levels 0-4) and the metric is quadratic-weighted kappa, treating the problem as regression or using CORAL ordinal encoding far outperforms standard cross-entropy classification. EfficientNet-B4 with CORAL scored 0.9202 and ConvNeXt-V2 with SmoothL1 regression scored 0.9243, while Swin Transformer Base with cross-entropy + label smoothing + Mixup scored only 0.8826 — a gap of ~0.04 QWK despite the Swin being a larger model (88M vs 19M params). QWK penalizes predictions proportional to squared distance from the true label, so the loss function must encode ordinal relationships. Cross-entropy treats all misclassifications equally. Applies to any ordinal classification task evaluated with distance-sensitive metrics (QWK, MAE, ordinal accuracy). Does NOT apply when classes are nominal with no ordering.
