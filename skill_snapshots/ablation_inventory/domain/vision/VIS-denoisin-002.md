---
name: VIS-denoisin-002
domain: vision
type: technique
evidence_count: 1
source_competitions:
- denoising-dirty-documents
status: domain
created: '2026-04-28'
---

# VIS-denoisin-002

# Combining structural/perceptual loss with pixel-wise loss improves image restoration quality

FAILURE (of pure pixel-wise loss): For image restoration and reconstruction tasks, pure pixel-wise losses (MSE/L1) underperform combined losses that include a structural or perceptual component (e.g., SSIM, perceptual/VGG loss). Pixel-wise losses alone produce blurry outputs that minimize average error but miss structural and perceptual fidelity. Adding SSIM or similar terms guides the model toward preserving edges, textures, and local contrast.
