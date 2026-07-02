---
name: REFINE-VIS-aerial-c-001
domain: vision
type: refinement_hint
evidence_count: 1
source_competitions:
- aerial-cactus-identification
status: domain
created: '2026-04-28'
hit_rate: 1.0
---

# unknown model micro-tuning on vision

High-value changes (KEPT):
  - [Tier 1] Switch from EfficientNet-B0 to ConvNeXt-Tiny at IMG_SIZE=128 with TTA. ConvNeXt  (+0.0055)
  - [Tier 1] Replace single 75/25 split with 5-fold stratified CV ensemble: train 5 Efficient (+0.0000)
  - [Tier 1] Add 8x Test-Time Augmentation (TTA) for test predictions: for each test image, g (+0.0000)

Hit rate: 3/3 changes improved the score (100%)
Try these first: Switch from EfficientNet-B0 to ConvNeXt-, Replace single 75/25 split with 5-fold s, Add 8x Test-Time Augmentation (TTA) for 
