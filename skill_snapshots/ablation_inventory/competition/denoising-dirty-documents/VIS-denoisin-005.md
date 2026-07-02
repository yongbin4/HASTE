---
name: VIS-denoisin-005
domain: vision
type: technique
evidence_count: 1
source_competitions:
- denoising-dirty-documents
status: candidate
created: '2026-04-28'
---

# Extensive TTA (8-fold geometric) yields diminishing returns over basic 4-fold TTA for denoising

SUCCESS (marginal): Extending TTA from 4-fold (identity, hflip, vflip, hflip+vflip) to full 8-fold geometric augmentation (adding rot90, rot270, and their flips) gave only a tiny improvement (delta -0.0001). The 4 basic flips already capture most of the variance reduction. The additional 90/270 rotations add compute cost (double the inference passes) for negligible gain. For document denoising where noise is roughly isotropic, 4-fold flip-based TTA is sufficient. Reserve 8-fold TTA for tasks where rotational symmetry is strongly present (e.g., satellite imagery, microscopy).
