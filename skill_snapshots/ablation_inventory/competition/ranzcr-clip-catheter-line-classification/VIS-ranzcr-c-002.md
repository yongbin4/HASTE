---
name: VIS-ranzcr-c-002
domain: vision
type: technique
evidence_count: 1
source_competitions:
- ranzcr-clip-catheter-line-classification
status: candidate
created: '2026-04-30'
---

# Differential learning rates are critical for fine-tuning pretrained vision models

Setting the backbone learning rate 10x lower than the classification head (1e-5 vs 1e-4) was part of the winning recipe in this competition. This prevents catastrophic forgetting of pretrained features while allowing the new head to adapt quickly. The approach used AdamW with separate parameter groups. Without this, fine-tuning a large model like EfficientNet-B5 on a relatively small medical dataset (~30k images) risks overfitting or destroying useful pretrained representations. Evidence: the EfficientNet-B5 prototype with this setup outperformed the tabular baseline by a large margin.
