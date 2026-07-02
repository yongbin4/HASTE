---
name: VIS-siim-isi-001
domain: vision
type: technique
evidence_count: 1
source_competitions:
- siim-isic-melanoma-classification
status: candidate
created: '2026-04-30'
---

# EfficientNetV2-L is a strong backbone for medical image binary classification

SUCCESS: Upgrading from EfficientNet-B5 (30M params) to EfficientNetV2-L (118M params) improved AUC-ROC from 0.9005 to 0.9236 (+0.0231) on melanoma classification. The larger model's additional capacity was beneficial despite the relatively modest dataset size (33K rows), likely because dermoscopy images contain fine-grained texture and color patterns that reward deeper feature hierarchies. This suggests that for medical image classification tasks with high-resolution inputs, larger EfficientNetV2 variants are worth the compute tradeoff. Condition: dataset must be large enough (>10K samples) to avoid overfitting with 118M params.
