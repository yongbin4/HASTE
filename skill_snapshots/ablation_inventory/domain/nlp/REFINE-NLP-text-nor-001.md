---
name: REFINE-NLP-text-nor-001
domain: nlp
type: refinement_hint
evidence_count: 1
source_competitions:
- text-normalization-challenge-russian-language
status: domain
created: '2026-05-01'
hit_rate: 0.7142857142857143
---

# unknown model micro-tuning on nlp

High-value changes (KEPT):
  - [Tier 1] Insert the already-computed context_lookup as highest-priority Tier 0 in batch_p (+0.0031)
  - [Tier 1] Replace context-blind before_to_class mode mapping with XGBoost context-aware cl (+0.0018)
  - [Tier 1] Add context-aware disambiguation for ambiguous tokens. Currently the lookup uses (+0.0006)
  - [Tier 1] Add right-bigram (before, next_before) and trigram (prev_before, before, next_be (+0.0005)
  - [Tier 1] Add right-bigram context lookup (before, next_before) → after for ambiguous toke (+0.0003)

Low-value changes (REVERTED — do not revisit):
  - Train a semiotic class classifier (LightGBM on character n-gram + positional fea
  - Rebuild all lookup tables and retrain XGBoost using 100% of training data for te

Hit rate: 5/7 changes improved the score (71%)
Try these first: Insert the already-computed context_look, Replace context-blind before_to_class mo, Add context-aware disambiguation for amb
