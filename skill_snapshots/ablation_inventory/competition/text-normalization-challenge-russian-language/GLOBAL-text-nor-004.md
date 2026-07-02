---
name: GLOBAL-text-nor-004
domain: global
type: technique
evidence_count: 1
source_competitions:
- text-normalization-challenge-russian-language
status: candidate
created: '2026-05-01'
---

# Retraining on 100% data can regress when lookup tables are the core strategy

FAILURE: Rebuilding all lookup tables and retraining XGBoost on 100% training data (instead of the CV split) yielded no improvement and was reverted. Likely cause: the CV fold already provided sufficient coverage for lookup tables (9.5M rows means even 80% covers nearly all tokens), and removing the held-out validation set eliminated the ability to tune fallback thresholds properly. For lookup-dominated pipelines on large datasets, the marginal coverage gain from 100% data is negligible and you lose calibration signal.
