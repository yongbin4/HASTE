---
name: TAB-new-york-004
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- new-york-city-taxi-fare-prediction
status: domain
created: '2026-04-29'
---

# TAB-new-york-004

# On near-deterministic regression targets, a tuned GBDT baseline resists improvement from marginal feature engineering

FAILURE PATTERN: When the target variable is governed by a mostly deterministic process (e.g. formula-driven pricing, physics-based measurements), gradient boosting with basic features captures nearly all learnable signal. Additional feature engineering—especially high-cardinality encodings or interaction terms—tends to add noise rather than signal, producing small but consistent score regressions. In this regime, shift effort from feature engineering to hyperparameter tuning, data cleaning, or ensembling diverse model families instead.
