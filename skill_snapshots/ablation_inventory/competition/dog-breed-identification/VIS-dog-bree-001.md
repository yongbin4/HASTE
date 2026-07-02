---
name: VIS-dog-bree-001
domain: vision
type: technique
evidence_count: 1
source_competitions:
- dog-breed-identification
status: candidate
created: '2026-04-30'
---

# DINOv2 self-supervised ViT outperforms supervised CNNs for fine-grained image classification

DINOv2 ViT-L/14 (phase0_1, score 0.5454) significantly outperformed EfficientNetV2-Large (phase0_0, 0.4517), ConvNeXtV2-Large (phase0_2, 0.4613), and ConvNeXt-Large with 5-fold CV (t1_i1, 0.5093). Self-supervised pretraining on large diverse datasets (LVD-142M) produces features that transfer especially well to fine-grained recognition tasks like breed identification, where subtle texture and shape differences matter. Prefer DINOv2 or similar self-supervised ViTs over supervised-pretrained models when the task requires discriminating visually similar categories.
