---
name: VIS-denoisin-002
domain: vision
type: technique
evidence_count: 1
source_competitions:
- denoising-dirty-documents
status: candidate
created: '2026-04-28'
---

# Pure MSE loss outperformed by combined SSIM+MSE for denoising

FAILURE: Switching from SSIM+MSE combined loss to pure MSE loss (along with adding residual learning) hurt performance significantly (RMSE 0.0154 vs 0.0129, delta +0.0025). The SSIM component helps the model preserve structural/perceptual quality that MSE alone misses — MSE treats all pixel errors equally, while SSIM penalizes structural distortions more heavily. For image restoration tasks (denoising, super-resolution, inpainting), always include a perceptual or structural loss component alongside MSE. This is likely to fail again whenever the task requires preserving edges, textures, or document structure.
