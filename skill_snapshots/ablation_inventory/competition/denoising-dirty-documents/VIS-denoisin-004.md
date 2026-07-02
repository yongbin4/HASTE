---
name: VIS-denoisin-004
domain: vision
type: technique
evidence_count: 1
source_competitions:
- denoising-dirty-documents
status: candidate
created: '2026-04-28'
---

# 5-fold CV ensemble did not help for image denoising with small datasets

FAILURE: Replacing a single train/val split with a 5-fold CV ensemble of U-Net models worsened RMSE (0.0137 vs 0.0129, delta +0.0009). With only 115 images, each fold trains on ~92 images — too few for a deep model to converge well. The ensemble averages 5 underfitted models rather than benefiting from diversity. For small image datasets with deep architectures, a single well-trained model on maximum data beats an ensemble of data-starved models. CV ensembles are more effective when per-fold training sets are large enough for the model to converge properly.
