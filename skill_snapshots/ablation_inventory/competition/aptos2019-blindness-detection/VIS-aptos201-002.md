---
name: VIS-aptos201-002
domain: vision
type: technique
evidence_count: 1
source_competitions:
- aptos2019-blindness-detection
status: candidate
created: '2026-04-27'
---

# Ben Graham preprocessing is essential for retinal fundus image competitions

SUCCESS: Circle cropping (removing black borders) combined with Ben Graham's local contrast normalization (subtract Gaussian-blurred version, add 128) consistently improved scores across experiments. Phase0_2 (0.9243) and t1_i1 (0.9308) both used this preprocessing and outperformed phase0_1 (0.8826) which only used circle cropping without contrast enhancement. The technique normalizes illumination variation across different clinical cameras and imaging conditions, which is a major source of noise in retinal imaging datasets. This is a well-known technique from the original Kaggle diabetic retinopathy competition that transfers to any fundus photography task.
