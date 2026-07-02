---
name: VIS-aerial-c-001
domain: vision
type: technique
evidence_count: 1
source_competitions:
- aerial-cactus-identification
status: global
created: '2026-04-16'
---

# VIS-aerial-c-001

Match input resolution to the backbone's pretraining resolution before tuning architecture or ensembling. When the native input is much smaller than what the pretrained model expects, upscaling to the pretraining resolution often produces a larger gain than any downstream architectural or ensembling change. Check and align input resolution as a first-pass intervention.
