---
name: VIS-plant-pa-004
domain: vision
type: technique
evidence_count: 1
source_competitions:
- plant-pathology-2020-fgvc7
status: candidate
created: '2026-04-27'
---

# Comprehensive augmentation (Mixup + CutMix + RandAugment) is critical for small image datasets

All successful experiments on this ~1800-image dataset used heavy augmentation. The best result (t1_i1, 0.9879) combined RandomResizedCrop, horizontal/vertical flips, ColorJitter, and RandAugment. The prototype SwinV2 (phase0_1, 0.9852) used Mixup (α=0.3), CutMix (α=1.0), and label smoothing (0.1). With only ~450 images per class, aggressive augmentation prevents overfitting and is a bigger lever than architecture choice — the gap between augmented models (0.9829-0.9879) and the potential for overfitting without augmentation is substantial. For any image classification task with <5k training images, budget augmentation strategy before architecture search.
