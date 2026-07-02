---
name: VIS-histopat-002
domain: vision
type: technique
evidence_count: 1
source_competitions:
- histopathologic-cancer-detection
status: candidate
created: '2026-04-27'
---

# Higher input resolution yields outsized gains on pathology/microscopy tasks

SUCCESS: Increasing resolution from 224→256 correlated with +0.0007 AUC (phase0_1→phase0_2), and 224→384 gave +0.0014 AUC within the K-fold runs (t1_i1→t1_i2). Histopathology tiles contain diagnostically-relevant micro-structures (mitotic figures, nuclear morphology) that are lost at lower resolutions. The tradeoff is compute: phase0_2 at 256px took 3x longer than phase0_0 at 224px, and t1_i2 at 384px took 5x longer than t1_i1 at 224px. For competitions with tight time budgets, 256px is the best cost/quality sweet spot; go to 384 only in refinement when compute allows.
