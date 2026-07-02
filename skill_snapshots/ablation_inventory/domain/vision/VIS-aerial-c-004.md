---
name: VIS-aerial-c-004
domain: vision
type: technique
evidence_count: 1
source_competitions:
- aerial-cactus-identification
status: domain
created: '2026-04-16'
---

# VIS-aerial-c-004

TTA has diminishing returns and can regress performance once views include transformations the model was not trained to handle. Views matching training-time augmentations (e.g., flips) are safe; views introducing unseen orientations (e.g., 90°/270° rotations) can hurt. Prefer a small TTA set aligned with training augmentations over exhaustive view expansion.
