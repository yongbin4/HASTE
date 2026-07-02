---
name: VIS-siim-isi-004
domain: vision
type: technique
evidence_count: 1
source_competitions:
- siim-isic-melanoma-classification
status: candidate
created: '2026-04-30'
---

# CoarseDropout augmentation provides effective regularization for dermoscopy image classification

Prototype 0 used CoarseDropout (1-8 holes, 1-32px each, p=0.5) alongside standard geometric augmentations and achieved 0.9237 val AUC. Prototype 1 used color-space augmentations (RGBShift, HueSaturationValue) instead but no spatial dropout. CoarseDropout forces the model to learn from partial image context, which is particularly valuable for dermoscopy where diagnostic features (asymmetry, border irregularity, color variation) are spatially distributed. This acts as a form of occlusion-based regularization that complements standard geometric transforms. Supported by prototype 0 (0.9217).
