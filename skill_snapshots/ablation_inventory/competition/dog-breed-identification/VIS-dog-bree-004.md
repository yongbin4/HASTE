---
name: VIS-dog-bree-004
domain: vision
type: technique
evidence_count: 1
source_competitions:
- dog-breed-identification
status: candidate
created: '2026-04-30'
---

# 5-fold cross-validation with ConvNeXt did not beat single-split DINOv2 prototype

Refinement t1_i1 used 5-fold StratifiedKFold with ConvNeXt-Large (score 0.5093) but still underperformed the single-split DINOv2 prototype (phase0_1, 0.5454). This suggests that for fine-grained classification, model architecture and pretraining quality matter more than ensemble robustness from k-fold averaging. When refining, prioritize iterating on the best-performing backbone (DINOv2) rather than adding cross-validation to a weaker architecture. Fold-averaging a worse model family cannot close the gap created by superior feature representations.
