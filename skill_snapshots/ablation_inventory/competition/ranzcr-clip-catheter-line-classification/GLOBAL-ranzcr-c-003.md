---
name: GLOBAL-ranzcr-c-003
domain: global
type: technique
evidence_count: 1
source_competitions:
- ranzcr-clip-catheter-line-classification
status: candidate
created: '2026-04-30'
---

# LightGBM on tabular metadata can serve as a fast diagnostic baseline even for image competitions

A LightGBM model trained only on structured metadata (no image pixels) achieved 0.8537 on this multi-label medical imaging task. While substantially below the vision approach, it ran ~37% faster (2344s vs 3214s) and required no GPU. This is useful as a quick sanity check: if a tabular baseline scores surprisingly high, it signals label leakage or metadata-heavy signal. In this case the moderate tabular score confirmed the labels genuinely depend on image content. Use tabular baselines as a 30-minute diagnostic before committing to expensive vision training. Evidence: phase0_1 (LightGBM) vs phase0_0 (EfficientNet-B5).
