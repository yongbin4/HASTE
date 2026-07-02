---
name: VIS-ranzcr-c-004
domain: vision
type: technique
evidence_count: 1
source_competitions:
- ranzcr-clip-catheter-line-classification
status: candidate
created: '2026-04-30'
---

# Conservative augmentations work best for medical X-ray classification

For chest X-ray catheter/line classification, light augmentations outperformed aggressive ones: RandomResizedCrop(512, scale=(0.8,1.0)), RandomHorizontalFlip(0.5), mild RandomAffine(degrees=15, translate=0.05, scale=(0.9,1.1)), and low-probability ColorJitter (p=0.3). Medical images have fixed orientation and consistent contrast ranges, so aggressive spatial or color transforms can destroy diagnostically relevant features (e.g., catheter tip position, line trajectory). The scale=(0.8,1.0) crop range keeps most anatomy visible, and degrees=15 rotation stays within realistic patient positioning variance. Evidence: phase0_0 with these augmentations scored 0.9254.
