---
name: GLOBAL-plant-pa-002
domain: global
type: technique
evidence_count: 1
source_competitions:
- plant-pathology-2020-fgvc7
status: candidate
created: '2026-04-27'
---

# Multi-backbone ensemble training can exceed time/resource budgets and fail silently

The t1_i2 experiment attempted a 2-backbone ensemble (ConvNeXt-Large 384px + EfficientNetV2-L 480px) with 10-fold CV each. It ran for 5+ hours but never completed — EfficientNetV2-L only finished 6 of 10 folds before the experiment timed out, so no results.json or submission was generated. The failure was silent: individual fold models were saved but the aggregation step never ran. When budget is limited, a single strong backbone with full CV is safer than splitting compute across multiple backbones that may not all finish. If attempting multi-backbone ensembles, implement checkpointing so partial results can still produce a valid submission, or estimate total training time upfront (folds × backbones × epochs) and verify it fits within the time budget.
