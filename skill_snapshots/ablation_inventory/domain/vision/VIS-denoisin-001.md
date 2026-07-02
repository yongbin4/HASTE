---
name: VIS-denoisin-001
domain: vision
type: technique
evidence_count: 1
source_competitions:
- denoising-dirty-documents
status: domain
created: '2026-04-28'
---

# VIS-denoisin-001

# Encoder-decoder architectures with skip connections are preferred for dense pixel-level prediction tasks

SUCCESS: For tasks requiring pixel-level output (denoising, inpainting, segmentation-like restoration), U-Net-style encoder-decoder architectures with skip connections outperform plain feed-forward networks (e.g., DnCNN). Skip connections preserve fine spatial detail while the encoder-decoder structure captures multi-scale context. Default to U-Net variants for any image-in/image-out regression task.
