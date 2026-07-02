---
name: GLOBAL-mlsp-201-004
domain: global
type: technique
evidence_count: 1
source_competitions:
- mlsp-2013-birds
status: candidate
created: '2026-04-24'
---

# Ensembling a fine-tuned deep model with a traditional feature pipeline provides modest but consistent gains

SUCCEEDED. Combining AST fine-tuned predictions with the traditional LightGBM feature-based pipeline improved AUC by +0.0086 (0.8190 → 0.8276). The gain is modest but consistent because the two model families capture complementary signal: AST learns spectro-temporal patterns end-to-end while LightGBM exploits hand-crafted summary statistics. This stacking pattern is reliable when the base models are architecturally diverse. However, a multi-seed AST ensemble (same architecture, different seeds) FAILED entirely, suggesting that diversity of model family matters more than diversity of random initialization for ensembling on small datasets.
