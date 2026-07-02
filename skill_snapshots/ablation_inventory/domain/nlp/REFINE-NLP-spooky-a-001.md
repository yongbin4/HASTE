---
name: REFINE-NLP-spooky-a-001
domain: nlp
type: refinement_hint
evidence_count: 1
source_competitions:
- spooky-author-identification
status: domain
created: '2026-04-22'
hit_rate: 0.5714285714285714
---

# unknown model micro-tuning on nlp

High-value changes (KEPT):
  - [Tier 1] Add a second transformer backbone (roberta-large) fine-tuned independently with  (-0.0215)
  - [Tier 1] Switch backbone from DeBERTa-v3-base to DeBERTa-v3-large for higher capacity on  (-0.0170)
  - [Tier 1] Add a stylometric TF-IDF + LightGBM model and blend its OOF predictions with DeB (-0.0118)
  - [Tier 1] Replace single-dropout classification head with Multi-Sample Dropout (K=5 indepe (-0.0057)

Low-value changes (REVERTED — do not revisit):
  - Add layerwise learning rate decay (LLRD) with decay factor 0.85 to DeBERTa-v3-la
  - Add FGM (Fast Gradient Method) adversarial training to the DeBERTa-v3-large trai
  - Add character n-gram TF-IDF (2-6 grams) + LightGBM as a third ensemble component

Hit rate: 4/7 changes improved the score (57%)
Try these first: Add a second transformer backbone (rober, Switch backbone from DeBERTa-v3-base to , Add a stylometric TF-IDF + LightGBM mode
