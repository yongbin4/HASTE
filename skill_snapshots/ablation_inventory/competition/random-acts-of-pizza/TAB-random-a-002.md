---
name: TAB-random-a-002
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- random-acts-of-pizza
status: candidate
created: '2026-04-17'
---

# TF-IDF + SVD text features reliably boost tabular models; sentence-transformers offer marginal gains at high cost

TF-IDF with SVD dimensionality reduction consistently improved scores across both experiment branches: +0.0222 in branch 2 (0.6609→0.6831) and was part of the initial 0.7770 baseline in branch 1. Sentence-transformer embeddings (all-MiniLM-L6-v2) provided only marginal additional improvement (+0.0048 over TF-IDF SVD in branch 2) and outright failed in branch 1 (likely due to dependency/environment issues). For competitions where text is a secondary signal rather than the primary input, TF-IDF+SVD is the better cost/benefit tradeoff. Aggressive SVD dimension reduction (50→15 components) hurt performance (-0.0077), suggesting the text signal needs sufficient dimensionality to be useful.
