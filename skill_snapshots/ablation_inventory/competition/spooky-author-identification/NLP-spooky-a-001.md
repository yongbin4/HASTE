---
name: NLP-spooky-a-001
domain: nlp
type: technique
evidence_count: 1
source_competitions:
- spooky-author-identification
status: candidate
created: '2026-04-22'
---

# Multi-model transformer ensemble with stylometric TF-IDF is highly effective for author identification

SUCCESS: Ensembling DeBERTa-v3-large + RoBERTa-large transformers with a stylometric TF-IDF+LightGBM model yielded the best score (0.2528). The key insight is that transformers capture semantic/contextual patterns while TF-IDF captures surface-level stylistic features (word choice frequencies, punctuation habits) that are orthogonal signals for authorship attribution. Adding RoBERTa-large as a second transformer backbone gave a large -0.0215 improvement, suggesting that different pre-training objectives (MLM vs MLM) on different corpora capture complementary linguistic features. However, adding a third n-gram TF-IDF model (+0.0093 regression) and ELECTRA (failed) showed diminishing/negative returns — ensemble diversity has limits, and weaker components dilute strong ones.
