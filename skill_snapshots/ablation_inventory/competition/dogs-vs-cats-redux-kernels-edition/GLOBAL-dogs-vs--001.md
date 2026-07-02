---
name: GLOBAL-dogs-vs--001
domain: global
type: technique
evidence_count: 1
source_competitions:
- dogs-vs-cats-redux-kernels-edition
status: candidate
created: '2026-04-27'
---

# Ensembling a strong model with a weaker model can degrade performance

FAILURE: Combining ConvNeXt-Large (CV 0.0122) with EfficientNetV2-L (CV 0.0211) via geometric mean produced 0.0211 — matching the weaker model, not improving on the stronger one. The geometric mean emphasizes lower probabilities, so the weaker model's miscalibrated predictions dominated. Ensemble gains require components of similar strength that make uncorrelated errors. When one model is clearly dominant, ensembling adds noise and wastes 2x compute. Before ensembling, verify that (a) individual model scores are within ~20% of each other and (b) error correlation is low. If not, spend the compute budget on tuning the best single model instead. (Evidence: t1_i2 at 0.0211 vs phase0_0 at 0.0122; 22,421s runtime for a worse result.)
