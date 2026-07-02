---
name: NLP-text-nor-004
domain: nlp
type: technique
evidence_count: 1
source_competitions:
- text-normalization-challenge-russian-language
status: candidate
created: '2026-04-30'
---

# Target encoding and top-K class search are traps on high-cardinality text normalization

FAILURE: Target encoding (class priors per token) was reverted at -0.0002, and predict_proba top-K class search crashed outright. With 16 semiotic classes and tokens that map near-deterministically to one class, target encoding leaks the label without adding generalizable signal — it's a noisy proxy for what the lookup table already provides exactly. Top-K search multiplied inference cost and introduced spurious normalizations from unlikely classes. These techniques work when class boundaries are genuinely uncertain; they backfire when the true mapping is near-deterministic and the model's job is to be decisive, not exploratory.
