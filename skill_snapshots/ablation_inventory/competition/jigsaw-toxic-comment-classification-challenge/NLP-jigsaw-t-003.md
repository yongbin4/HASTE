---
name: NLP-jigsaw-t-003
domain: nlp
type: technique
evidence_count: 1
source_competitions:
- jigsaw-toxic-comment-classification-challenge
status: candidate
created: '2026-04-27'
---

# FGM adversarial training does not help when transformer fine-tuning already achieves high ROC AUC

Adding Fast Gradient Method (FGM) adversarial training to the DeBERTa-v3-base pipeline decreased mean column-wise ROC AUC from 0.9925 to 0.9922 (delta=-0.0003). At scores above ~0.99 on this metric, the model is already well-calibrated on the validation set and adversarial perturbations likely push decision boundaries in unhelpful directions or introduce slight overfitting to perturbed examples. FGM may still help in lower-scoring regimes or when the model is underfitting, but when you're already at 99%+ AUC, the marginal gains from adversarial training are negligible or negative. Avoid this technique as a late-stage refinement when scores are already saturated.
