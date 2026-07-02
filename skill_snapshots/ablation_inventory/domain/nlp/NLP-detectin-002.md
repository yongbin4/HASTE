---
name: NLP-detectin-002
domain: nlp
type: technique
evidence_count: 1
source_competitions:
- detecting-insults-in-social-commentary
status: domain
created: '2026-04-16'
---

# NLP-detectin-002

# Adversarial training (e.g., FGM) yields small but reliable gains on noisy or adversarial text

For text classification tasks where inputs contain deliberate obfuscation, adversarial noise, or user-generated perturbations, lightweight adversarial training methods like Fast Gradient Method applied to embedding layers during fine-tuning provide consistent small improvements on top of a strong transformer baseline. Cost is modest (one extra forward/backward per step) and the technique is worth trying once the baseline is tuned.
