---
name: GLOBAL-aptos201-005
domain: global
type: technique
evidence_count: 1
source_competitions:
- aptos2019-blindness-detection
status: candidate
created: '2026-04-29'
---

# 10-fold CV ensemble provides reliable +0.5-1% QWK over single-split but at 5x compute cost

SUCCESS: Moving from single 75/25 split (ConvNeXt-V2: 0.9243) to 10-fold StratifiedKFold with the same architecture (0.9308) gave +0.0065 QWK improvement with CV std=0.0083 confirming stability. However, training time went from 7,433s to 39,307s (~5.3x). The final test submission scored 0.9034 — below the gold medal threshold of 0.9305 despite the CV score suggesting it should be close. The gap between CV (0.9308) and test (0.9034) suggests possible train/test distribution shift in this competition. For future competitions: K-fold is worth the compute when you're near a medal boundary, but watch for CV-test gaps that signal distribution shift.
