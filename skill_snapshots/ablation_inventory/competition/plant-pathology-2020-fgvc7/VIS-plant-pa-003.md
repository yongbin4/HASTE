---
name: VIS-plant-pa-003
domain: vision
type: technique
evidence_count: 1
source_competitions:
- plant-pathology-2020-fgvc7
status: candidate
created: '2026-04-27'
---

# Frozen foundation model features (DINOv2) underperform fine-tuned models on small specialized datasets

DINOv2 ViT-G/14 with frozen features and a trainable head scored 0.9829 (phase0_2), the lowest of the three prototypes — below even LightGBM on tabular features (0.9840) and SwinV2 fine-tuned (0.9852). For domain-specific tasks like plant disease classification where the visual features (leaf lesions, rust patterns) differ significantly from ImageNet pretraining, fine-tuning the backbone is important. Frozen feature extraction is fastest (358s vs 528s for SwinV2) but sacrifices accuracy on specialized visual domains. Use frozen features only for rapid prototyping or when compute is extremely limited; always fine-tune for final submissions.
