---
name: VIS-siim-isi-003
domain: vision
type: technique
evidence_count: 1
source_competitions:
- siim-isic-melanoma-classification
status: candidate
created: '2026-04-30'
---

# Focal loss is a sound default for imbalanced binary medical image classification

SUCCESS: Using focal loss instead of standard binary cross-entropy was part of the initial working submission (AUC-ROC 0.9005). Melanoma classification has severe class imbalance (malignant cases are rare), and focal loss down-weights easy negatives to focus training on hard positives. This is a reliable baseline choice for any binary classification task with class imbalance ratios exceeding 10:1, which is common in medical imaging (disease detection, anomaly detection).
