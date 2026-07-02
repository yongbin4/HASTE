---
name: VIS-histopat-005
domain: vision
type: technique
evidence_count: 1
source_competitions:
- histopathologic-cancer-detection
status: candidate
created: '2026-04-27'
---

# RandAugment + RandomErasing outperforms hand-picked augmentation for histopathology

SUCCESS: phase0_2 (0.9970) used RandAugment(num_ops=2, magnitude=9) + RandomErasing(p=0.15) while phase0_1 (0.9963) used hand-picked ColorJitter + Mixup. Both used standard flips/rotations. The automated augmentation search in RandAugment finds combinations that manual selection misses, and RandomErasing acts as a dropout-like spatial regularizer forcing the model to use distributed features rather than relying on single discriminative regions. This is especially valuable in pathology where the cancer signal can be localized to a small subregion of the tile. Applies broadly to any vision task with localized features.
