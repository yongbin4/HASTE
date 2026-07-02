---
name: GLOBAL-siim-isi-004
domain: global
type: technique
evidence_count: 1
source_competitions:
- siim-isic-melanoma-classification
status: candidate
created: '2026-04-30'
---

# Start with a proven mid-size backbone before scaling up

SUCCESS: The strategy of first establishing a working baseline with EfficientNet-B5 (mid-size, 30M params, known reliable) and then scaling to EfficientNetV2-L proved effective. The B5 baseline confirmed the training pipeline worked (0.9005 AUC-ROC) before investing compute in the larger model. This two-step approach — validate pipeline with a smaller model, then scale — avoids wasting time debugging training issues at large scale. If the initial large model (EVA-02) had been the only attempt, the entire competition would have scored 0.
