---
name: TAB-random-a-002
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- random-acts-of-pizza
status: domain
created: '2026-04-17'
---

# TAB-random-a-002

# TF-IDF + SVD is the best cost/accuracy tradeoff for text features in tabular pipelines; sentence-transformer embeddings offer marginal gains at high compute cost

For tabular tasks with free-text columns, TF-IDF vectorization followed by SVD (50–100 components) consistently improves scores and is cheap to compute. Sentence-transformer embeddings (768-dim) provide only marginal additional lift while adding significant latency and memory overhead. Default to TF-IDF+SVD unless the task is primarily NLP-driven.
