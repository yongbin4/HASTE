---
name: NLP-text-nor-001
domain: nlp
type: technique
evidence_count: 1
source_competitions:
- text-normalization-challenge-russian-language
status: candidate
created: '2026-05-01'
---

# Hierarchical lookup cascades dominate text normalization tasks

SUCCESS: For text normalization with massive training data (9.5M rows), a multi-tier lookup cascade (exact match → context-aware bigram/trigram → class-conditional mapping) massively outperformed ML classifiers. The context_lookup insertion alone gave +0.0031 (the single largest gain). The key insight is that text normalization is fundamentally a memorization+disambiguation problem, not a generalization problem — most test tokens appear verbatim in training. Prioritize exact-match retrieval over learned models. Applies to any task where the input space is finite and heavily covered by training data.
