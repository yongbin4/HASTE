---
name: GLOBAL-text-nor-002
domain: global
type: technique
evidence_count: 1
source_competitions:
- text-normalization-challenge-russian-language
status: domain
created: '2026-04-30'
---

# GLOBAL-text-nor-002

# When the target function is largely deterministic, lookup/rule engineering beats model improvements

On tasks where most inputs map one-to-one (or few-to-one) to outputs, building better lookup cascades yields far greater returns than improving the ML fallback component. Once a high-coverage lookup table is in place, the ML model only handles a small residual of genuinely ambiguous cases — feature engineering, model swaps, and hyperparameter tuning on that residual will plateau quickly. Invest engineering time in expanding rule/lookup coverage rather than in model sophistication.
