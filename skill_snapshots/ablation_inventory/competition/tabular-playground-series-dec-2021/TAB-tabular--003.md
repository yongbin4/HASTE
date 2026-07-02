---
name: TAB-tabular--003
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- tabular-playground-series-dec-2021
status: candidate
created: '2026-04-25'
---

# Deep learning MLP with SWA can match or slightly beat gradient boosting on very large tabular datasets

SUCCESS: A 5-layer MLP (512→512→256→128→7) with BatchNorm, dropout, AdamW + CosineAnnealing LR, and Stochastic Weight Averaging (starting epoch 150/200) scored 0.9624 CV — the best result across all experiments, beating the tuned GBDT ensemble at 0.9616-0.9621. Key enablers: large dataset (3.6M rows), GPU-optimized batch size (4096), StandardScaler on continuous features only. However, the margin was small (+0.0003 to +0.0008) and required more engineering and compute than the boosting approach. On datasets with >1M rows and many continuous features, neural networks become competitive with boosted trees, but the ROI is marginal — better used as a diversity source in a final blend than as the sole model.
