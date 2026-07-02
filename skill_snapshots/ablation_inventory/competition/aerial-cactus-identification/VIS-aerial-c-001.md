---
name: VIS-aerial-c-001
domain: vision
type: technique
evidence_count: 1
source_competitions:
- aerial-cactus-identification
status: candidate
created: '2026-04-28'
---

# Small-image binary classification saturates quickly with pretrained CNNs

On aerial-cactus-identification (32x32 images, binary classification, 17K samples, AUC-ROC metric), EfficientNet-B0 pretrained on ImageNet achieved a perfect 1.0000 AUC-ROC on the very first baseline experiment. Subsequent techniques — TTA (8x augmentations), 5-fold stratified CV ensemble, and upgrading to ConvNeXt-Tiny — all produced 1.0000 as well, meaning they added zero marginal improvement. When a task has low visual complexity (small resolution, binary labels, large dataset relative to complexity), a simple pretrained CNN baseline will likely saturate the metric immediately. In such cases, skip elaborate ensembling/TTA/architecture searches and submit the baseline early to save compute. Watch for this pattern: binary task + small images + large N + simple visual distinction = fast saturation.
