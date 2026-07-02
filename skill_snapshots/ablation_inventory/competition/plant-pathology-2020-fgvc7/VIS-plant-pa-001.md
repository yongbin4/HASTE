---
name: VIS-plant-pa-001
domain: vision
type: technique
evidence_count: 1
source_competitions:
- plant-pathology-2020-fgvc7
status: candidate
created: '2026-04-27'
---

# ConvNeXt-Large with 10-fold stratified CV is a strong default for small-dataset image classification

ConvNeXt-Large (convnext_large.fb_in22k_ft_in1k_384) at 384px with 10-fold StratifiedKFold scored 0.9879 CV ROC-AUC (t1_i1), beating all prototype approaches: SwinV2 (0.9852, phase0_1), LightGBM on tabular features (0.9840, phase0_0), and DINOv2 frozen features (0.9829, phase0_2). The key was combining a strong ImageNet-22k pretrained backbone with proper cross-validation and differential learning rates (backbone 1e-5, head 1e-3). On the test set this yielded 0.9963 — gold medal. For small image classification datasets (~1800 images, 4 classes), ConvNeXt-Large with proper CV is a reliable architecture choice that outperforms both ViT variants and frozen foundation model features.
