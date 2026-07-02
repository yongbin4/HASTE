---
name: GLOBAL-denoisin-003
domain: global
type: technique
evidence_count: 1
source_competitions:
- denoising-dirty-documents
status: candidate
created: '2026-04-28'
---

# Training on full dataset instead of held-out split improves final submission for small datasets

SUCCESS: Training the final submission model on all 115 images instead of a 75/25 split improved RMSE from 0.0129 to 0.0122 (delta -0.0006). With only 115 samples, withholding 25% for validation loses significant training signal. The key is to first validate your architecture/hyperparameters on a split, then retrain on everything for the final submission. This yielded a measurable gain here and is especially important when N < 500.
