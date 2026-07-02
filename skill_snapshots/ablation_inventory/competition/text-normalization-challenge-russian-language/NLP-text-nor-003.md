---
name: NLP-text-nor-003
domain: nlp
type: technique
evidence_count: 1
source_competitions:
- text-normalization-challenge-russian-language
status: candidate
created: '2026-04-30'
---

# Sentence-context features provide a one-time boost for token classification but have diminishing returns

SUCCESS/FAILURE: Adding sentence-context features (prev/next token character patterns, sentence position) improved score by +0.01 (0.9405→0.9504). However, subsequent attempts to add MORE context features (context-conditioned lookup for ambiguous pairs at -0.0002, token-level class prior target encoding at -0.0002) all regressed. The first round of context captures the easy disambiguations; additional context features introduce noise or overfit to training-set-specific patterns. In token classification tasks, one round of simple neighbor features is worthwhile, but stacking more context has rapidly diminishing or negative returns.
