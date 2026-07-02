---
name: TAB-mlsp-201-003
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- mlsp-2013-birds
status: candidate
created: '2026-04-29'
---

# Ensembling a weaker audio backbone with a stronger one degrades performance

FAILURE: Ensembling AST (strong) with CNN14/PANNs (weaker) dropped AUC by -0.0769 (from 0.9281 to 0.8512). The weaker model's predictions diluted the stronger model's signal rather than providing complementary information. On a 258-row dataset, there wasn't enough data to learn reliable ensemble weights, so the weaker model dragged down the average. Condition for failure: when one model is clearly dominant and data is too small to learn calibrated blending weights. Similarly, multi-seed averaging of the same architecture hurt by -0.0139 — with tiny data, seed variance adds noise rather than reducing it. Only ensemble models of comparable strength, or use stacking with sufficient held-out data for weight learning.
