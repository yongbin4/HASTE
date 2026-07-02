---
name: GLOBAL-text-nor-003
domain: global
type: technique
evidence_count: 1
source_competitions:
- text-normalization-challenge-russian-language
status: domain
created: '2026-05-01'
---

# GLOBAL-text-nor-003

# ML classifiers add value as fallback for edge cases in rule-dominated NLP pipelines, not as replacements

SUCCESS/FAILURE: When a deterministic lookup or rule system handles the majority of cases, a lightweight ML classifier (e.g., gradient-boosted trees with context features) yields gains only on the residual cases the rules cannot resolve. Deploying ML as a parallel or replacement system (e.g., predicting the same outputs the rules already cover) tends to hurt — it introduces noise where the rules are already correct. Design the ML component to trigger only on the subset of inputs that fall through the rule cascade.
