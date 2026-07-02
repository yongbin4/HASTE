---
name: REFINE-NLP-detectin-001
domain: nlp
type: refinement_hint
evidence_count: 1
source_competitions:
- detecting-insults-in-social-commentary
status: domain
created: '2026-04-16'
hit_rate: 0.4166666666666667
---

# unknown model micro-tuning on nlp

High-value changes (KEPT):
  - [Tier 1] Fix the broken fine-tuning by raising the learning rate to the standard DeBERTa- (+0.4470)
  - [Tier 1] Add FGM (Fast Gradient Method) adversarial training to the existing DeBERTa-v3-b (+0.0055)
  - [Tier 1] Task-Adaptive Pretraining (TAPT): continue MLM pretraining of toxic-bert on the  (+0.0035)
  - [Tier 1] Add a de-obfuscation preprocessing pass before tokenization to align inputs with (+0.0031)
  - [Tier 1] Fine-tune the offensive-language-pretrained transformer end-to-end with a classi (+0.0029)

Low-value changes (REVERTED — do not revisit):
  - Swap backbone from deberta-v3-base to deberta-v3-large with batch_size=8, grad_a
  - Ensemble the existing DeBERTa-v3-base OOF/test probabilities with a char+word n-
  - Replace the microsoft/deberta-v3-base backbone with unitary/toxic-bert, a BERT-b
  - Add a task-adaptive MLM pretraining stage on train+test comments before the exis
  - Add R-Drop consistency regularization to the DeBERTa-v3-base + FGM training loop

Hit rate: 5/12 changes improved the score (42%)
Try these first: Fix the broken fine-tuning by raising th, Add FGM (Fast Gradient Method) adversari, Task-Adaptive Pretraining (TAPT): contin
