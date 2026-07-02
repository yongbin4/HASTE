---
name: GLOBAL-nomad201-004
domain: global
type: technique
evidence_count: 1
source_competitions:
- nomad2018-predict-transparent-conductors
status: candidate
created: '2026-04-29'
---

# CatBoost's value depends on insertion strategy: replacing vs. adding matters

SUCCESS/FAILURE: CatBoost as a replacement for an existing model hurt the score (+0.0006, reverted), but CatBoost as an additive third member to an LGB+XGB ensemble helped (-0.0001, kept). The difference is that replacing removes proven diversity, while adding preserves it. When expanding ensembles, always add new models alongside existing ones rather than substituting. This is especially relevant when the existing blend is already well-calibrated — even a slightly better individual model can hurt if it removes a complementary weak learner.
