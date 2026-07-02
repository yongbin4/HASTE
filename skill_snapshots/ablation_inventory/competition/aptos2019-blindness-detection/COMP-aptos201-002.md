---
name: COMP-aptos201-002
domain: vision
type: technique
evidence_count: 1
source_competitions:
- aptos2019-blindness-detection
status: candidate
created: '2026-04-29'
---

# Ben Graham preprocessing is essential for retinal fundus image competitions

SUCCESS: Circle cropping (to remove black borders) combined with Gaussian contrast normalization (subtract Gaussian-blurred image, add 128) was used in all top-scoring approaches (phase0_0: 0.9202, phase0_2: 0.9243, t1_i1: 0.9308). This normalizes illumination variation across clinical cameras and centers/scales the retinal disc consistently. The only approach that didn't use it (phase0_1: Swin with standard augmentation) scored worst at 0.8826, though confounded by also using cross-entropy loss. Applies to retinal fundus imaging tasks (diabetic retinopathy, glaucoma, etc.). May generalize to other circular medical imaging modalities.
