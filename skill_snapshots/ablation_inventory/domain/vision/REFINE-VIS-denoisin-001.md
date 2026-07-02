---
name: REFINE-VIS-denoisin-001
domain: vision
type: refinement_hint
evidence_count: 1
source_competitions:
- denoising-dirty-documents
status: domain
created: '2026-04-28'
hit_rate: 0.5
---

# unknown model micro-tuning on vision

High-value changes (KEPT):
  - [Tier 2] Train final submission model on ALL 115 images instead of 75%. Keep the current  (-0.0006)
  - [Tier 2] Extend TTA from 4-fold to full 8-fold geometric augmentation (add rot90, rot270, (-0.0001)

Low-value changes (REVERTED — do not revisit):
  - Switch U-Net from SSIM+MSE combined loss to pure MSE loss AND add residual learn
  - Replace single 75/25 train/val split with 5-fold CV ensemble: train 5 U-Net mode

Hit rate: 2/4 changes improved the score (50%)
Try these first: Train final submission model on ALL 115 , Extend TTA from 4-fold to full 8-fold ge
