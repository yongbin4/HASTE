---
name: VIS-aptos201-004
domain: vision
type: technique
evidence_count: 1
source_competitions:
- aptos2019-blindness-detection
status: candidate
created: '2026-04-29'
---

# Nelder-Mead threshold optimization is critical for converting continuous predictions to ordinal classes under QWK

SUCCESS: Both top approaches (ConvNeXt-V2 regression and CORAL) used Nelder-Mead optimization to find optimal decision boundaries rather than naive rounding at 0.5/1.5/2.5/3.5. The optimized thresholds were notably asymmetric (0.536, 1.458, 2.401, 3.441), reflecting the class imbalance (class 0: 49.4%, class 3: 5.3%). This is essentially free performance — it runs in seconds on validation predictions and can yield +0.01-0.03 QWK. Applies to any ordinal task where predictions are continuous and evaluation is QWK or similar. Always optimize thresholds on a held-out set or OOF predictions, never on test.
