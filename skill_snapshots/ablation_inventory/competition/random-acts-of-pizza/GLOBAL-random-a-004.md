---
name: GLOBAL-random-a-004
domain: global
type: technique
evidence_count: 1
source_competitions:
- random-acts-of-pizza
status: candidate
created: '2026-04-17'
---

# Target-leaking features can inflate CV scores dramatically; removing them may drop CV but improve real generalization

The feature giver_username_if_known was identified as target-leaking (it's populated only when pizza was given, directly encoding the label). Branch 1 initially included it, achieving 0.79+ CV scores. Branch 2 properly removed it and used StratifiedKFold instead of TimeSeriesSplit, establishing a more honest 0.66 baseline. Attempting to remove the leaky feature in branch 1 (experiment 3) caused a -0.1046 drop, confirming how much the model relied on it. Lesson: always audit features for target leakage before trusting CV scores, especially features that reference the outcome (e.g., 'giver' in a 'did someone give pizza' task).
