---
name: TAB-tabular--003
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- tabular-playground-series-may-2022
status: candidate
created: '2026-04-30'
---

# KNN target features and row-wise statistical aggregations can hurt on large heterogeneous-feature tabular datasets

FAILURE: KNN target features using numerical features decreased AUC-ROC by -0.0013, and row-wise statistical aggregations (mean, std, min, max, median, skew) decreased it by -0.0002. For KNN: on 800K rows, the nearest-neighbor target mean likely introduced target leakage artifacts or noise — the feature space was too heterogeneous (mixed-type columns) for Euclidean distance to be meaningful. For row-wise stats: these aggregations assume features share a common scale/meaning (e.g., sensor readings, pixel values). When features are semantically distinct (as in most Kaggle tabular-playground datasets), row-wise stats are meaningless noise that increase dimensionality without adding signal. These techniques are more appropriate for homogeneous feature sets (e.g., time-series windows, spectral bands).
