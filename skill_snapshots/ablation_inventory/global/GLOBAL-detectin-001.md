---
name: GLOBAL-detectin-001
domain: global
type: technique
evidence_count: 1
source_competitions:
- detecting-insults-in-social-commentary
status: global
created: '2026-04-16'
---

# GLOBAL-detectin-001

# Chance-level scores during fine-tuning usually indicate a training bug, not a model limitation

When a fine-tuned model produces exactly chance-level performance (e.g., AUC 0.5 for binary classification, accuracy = 1/num_classes), the first hypothesis should be a training configuration bug — most commonly a learning rate outside the viable range for the backbone — not that the model or data is fundamentally unsuitable. Diagnose by checking training loss trajectory and sweeping LR across the backbone's standard fine-tuning range before abandoning the approach.
