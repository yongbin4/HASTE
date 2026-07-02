---
name: VIS-dog-bree-002
domain: vision
type: technique
evidence_count: 1
source_competitions:
- dog-breed-identification
status: candidate
created: '2026-04-30'
---

# Two-stage fine-tuning (frozen backbone then full) stabilizes ViT training on small datasets

The best prototype (phase0_1, DINOv2, 0.5454) used a two-stage approach: Stage 1 froze the backbone for 5 epochs training only the classification head at LR=1e-3, then Stage 2 unfroze and fine-tuned the full model with differential LRs (backbone 2e-6, head 1e-4). This outperformed single-stage differential LR training used in phase0_0 (EfficientNetV2, 0.4517) and phase0_2 (ConvNeXtV2, 0.4613). The frozen-then-unfreeze strategy prevents early catastrophic forgetting of pretrained features before the randomly initialized head has converged.
