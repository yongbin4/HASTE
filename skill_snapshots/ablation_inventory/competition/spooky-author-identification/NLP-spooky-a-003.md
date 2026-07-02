---
name: NLP-spooky-a-003
domain: nlp
type: technique
evidence_count: 1
source_competitions:
- spooky-author-identification
status: candidate
created: '2026-04-22'
---

# Layerwise learning rate decay (LLRD) and adversarial training (FGM) can hurt on small text classification datasets

FAILURE: LLRD with decay=0.85 regressed from 0.3097 to 0.3288 (+0.0190), and FGM adversarial training regressed from 0.3040 to 0.3173 (+0.0076). Both techniques are well-established for NLP fine-tuning but hurt here. Likely cause: with only ~19.6K rows and short text snippets, these regularization techniques over-constrain the model. LLRD forces lower layers to learn too slowly when the domain gap between pre-training and literary authorship style is significant. FGM perturbs embeddings in ways that may obscure subtle stylistic signals (punctuation, sentence rhythm) that are critical for authorship but fragile under perturbation. Watch for this pattern: when the classification signal is stylistic/surface-level rather than semantic, aggressive regularization that targets embedding robustness may destroy the signal.
