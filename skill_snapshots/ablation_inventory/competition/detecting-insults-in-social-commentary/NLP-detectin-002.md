---
name: NLP-detectin-002
domain: nlp
type: technique
evidence_count: 1
source_competitions:
- detecting-insults-in-social-commentary
status: candidate
created: '2026-04-16'
---

# FGM adversarial training gives small but reliable gains on noisy/adversarial text

Adding Fast Gradient Method adversarial training on top of DeBERTa-v3-base was the single best-kept technique: 0.9470 → 0.9525 (+0.0055). Insult/toxicity text contains deliberate obfuscation and adversarial noise, so perturbing embeddings during training is a natural fit. Cheap to add (one extra backward pass per step) and the gain held across later experiments. Worth trying first on any noisy/short-text NLP classification task before more exotic methods. Contrast with R-Drop, which targets a different robustness axis and destroyed this run.
