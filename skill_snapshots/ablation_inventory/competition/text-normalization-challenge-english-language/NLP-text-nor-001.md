---
name: NLP-text-nor-001
domain: nlp
type: technique
evidence_count: 1
source_competitions:
- text-normalization-challenge-english-language
status: candidate
created: '2026-04-30'
---

# Lookup tables dominate ML models for text normalization

SUCCESS: A pure rule-based normalizer with a simple (class, before) → after lookup table built from training data scored 0.9939, while an XGBoost-based approach failed entirely. Text normalization is highly deterministic — most input tokens map to the same output every time — so a frequency-based lookup table captures the mapping nearly perfectly with zero training time. ML models add noise and complexity without benefit when the underlying function is essentially a dictionary. Applies to any task where the input→output mapping is predominantly one-to-one and memorizable from training data (e.g., transliteration, spelling correction, entity canonicalization).
