---
name: NLP-spooky-a-003
domain: nlp
type: technique
evidence_count: 1
source_competitions:
- spooky-author-identification
status: domain
created: '2026-04-22'
---

# NLP-spooky-a-003

# Layerwise learning rate decay (LLRD) and adversarial training (FGM) can hurt on small text classification datasets

FAILURE: LLRD with decay=0.85 regressed from 0.3097 to 0.3288 (+0.0190), and FGM adversarial training regressed from 0.3040 to 0.3173 (+0.0076). Both techniques are well-established for NLP fine-tuning but hurt here. Likely cause: with only ~19.6K rows and short text snippets, these regularization techniques over-constrain the model. LLRD forces lower layers to learn too slowly when the domain gap between pre-training and literary authorship style is significant. FGM perturbs embeddings in ways that may obscure subtle stylistic signals (punctuation, sentence rhythm) that are critical for authorship but fragile under perturbation. Watch for this pattern: when the classification signal is stylistic/surface-level rather than semantic, aggressive regularization that targets embedding robustness may destroy the signal.

**CONFLICT with NLP-detectin-002:** NLP-detectin-002 says FGM yields reliable gains on noisy or adversarial text. This learning shows FGM *hurts* on clean, stylistic text classification (author identification) with small datasets (<20K rows). Condition: FGM helps when the input text is inherently noisy or adversarial and the model benefits from input-space regularization. FGM hurts on clean, well-structured text where the classification signal is subtle (e.g., stylistic differences between authors) — the perturbations likely obscure the fine-grained features the model needs.
