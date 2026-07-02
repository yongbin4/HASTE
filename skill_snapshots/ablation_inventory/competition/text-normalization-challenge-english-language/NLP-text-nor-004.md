---
name: NLP-text-nor-004
domain: nlp
type: technique
evidence_count: 1
source_competitions:
- text-normalization-challenge-english-language
status: candidate
created: '2026-04-30'
---

# Data-driven class prediction massively outperforms regex heuristics

SUCCESS: Replacing a hand-crafted regex-based detect_class() with a data-driven class predictor trained on the labeled data improved accuracy by +0.0072 (0.9840 → 0.9912). Regex patterns for semiotic classes (DATE, CARDINAL, MONEY, etc.) miss edge cases and misclassify ambiguous tokens. Training data provides far better class boundaries because it captures the actual distribution of how annotators labeled tokens. Applies broadly to any pipeline where a rule-based classification step feeds into a downstream lookup or rule engine — replacing it with a data-driven classifier is a high-leverage improvement.
