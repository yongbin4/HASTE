---
name: VIS-aptos201-004
domain: vision
type: technique
evidence_count: 1
source_competitions:
- aptos2019-blindness-detection
status: domain
created: '2026-04-29'
---

# VIS-aptos201-004

# Optimized decision thresholds are critical when converting continuous predictions to ordinal classes under QWK

When using regression or ordinal encoding for severity/grading tasks evaluated by quadratic-weighted kappa, naive rounding to integer boundaries (0.5, 1.5, 2.5, ...) leaves significant performance on the table. Use Nelder-Mead or similar optimization to find optimal decision boundaries on a validation set. The optimal thresholds are typically asymmetric and data-dependent, and this post-processing step can yield meaningful QWK gains at near-zero compute cost.
