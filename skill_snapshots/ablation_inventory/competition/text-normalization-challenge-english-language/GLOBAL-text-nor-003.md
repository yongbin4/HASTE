---
name: GLOBAL-text-nor-003
domain: global
type: technique
evidence_count: 1
source_competitions:
- text-normalization-challenge-english-language
status: candidate
created: '2026-04-30'
---

# Context-aware disambiguation has near-zero ROI at high base accuracy

FAILURE: Three separate attempts at context-aware disambiguation — trigram lookup (delta=-0.0000), a trained disambiguation classifier (FAILED), and class-trigram context (FAILED) — all failed to improve beyond 0.9939. At 99.4% accuracy the remaining errors are either genuinely ambiguous tokens with no consistent training signal, or rare tokens unseen in training. Context features fragment the data further, worsening the sparsity problem. This is a diminishing-returns pattern: when a simple memorization approach already captures >99% of cases, the residual errors are typically the hardest cases that require domain-specific rules (e.g., DATE normalization added +0.0001) rather than statistical disambiguation.
