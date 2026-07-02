---
name: NLP-text-nor-002
domain: nlp
type: technique
evidence_count: 1
source_competitions:
- text-normalization-challenge-russian-language
status: candidate
created: '2026-05-01'
---

# N-gram context windows resolve ambiguous token mappings

SUCCESS: When a token maps to multiple normalizations depending on context, right-bigram (before, next_before) and trigram (prev_before, before, next_before) lookups provided incremental but consistent gains (+0.0003 and +0.0005 respectively). The diminishing returns suggest bigram context captures most disambiguating signal; trigrams add little. For NLP tasks with ambiguous token-level mappings, invest in bigram context first and only add wider windows if validation shows headroom.
