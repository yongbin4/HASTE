---
name: TAB-tabular--003
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- tabular-playground-series-dec-2021
status: domain
created: '2026-04-25'
---

# TAB-tabular--003

# Deep MLP with Stochastic Weight Averaging can match gradient boosting on large tabular datasets

On tabular datasets with hundreds of thousands of rows, a well-architected MLP (multiple hidden layers with BatchNorm, dropout, AdamW + cosine-annealing LR, and Stochastic Weight Averaging in the final training epochs) can match or slightly exceed the best tuned gradient-boosting model. This makes it a strong standalone candidate — not just an ensemble component — when dataset size is large enough to support deep-learning optimization. Pair with boosting ensembles for further gains.
