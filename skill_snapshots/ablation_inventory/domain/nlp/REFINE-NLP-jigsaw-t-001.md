---
name: REFINE-NLP-jigsaw-t-001
domain: nlp
type: refinement_hint
evidence_count: 1
source_competitions:
- jigsaw-toxic-comment-classification-challenge
status: domain
created: '2026-04-27'
hit_rate: 0.5
---

# unknown model micro-tuning on nlp

High-value changes (KEPT):
  - [Tier 1] Fine-tune microsoft/deberta-v3-base (184M params, NOT -large as in Iter 1) with  (+0.0119)

Low-value changes (REVERTED — do not revisit):
  - Add Fast Gradient Method (FGM) adversarial training to the DeBERTa-v3-base fine-

Hit rate: 1/2 changes improved the score (50%)
Try these first: Fine-tune microsoft/deberta-v3-base (184
