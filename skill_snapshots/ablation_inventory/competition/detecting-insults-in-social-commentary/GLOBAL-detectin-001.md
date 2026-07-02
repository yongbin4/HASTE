---
name: GLOBAL-detectin-001
domain: global
type: technique
evidence_count: 1
source_competitions:
- detecting-insults-in-social-commentary
status: candidate
created: '2026-04-16'
---

# Transformer fine-tuning silently collapses to AUC 0.5 with wrong LR — treat chance-level scores as a training bug, not a model limitation

The first DeBERTa-v3-base run produced exactly 0.5000 AUC (random). Raising LR to the standard transformer fine-tuning range recovered +0.4470 to 0.9470. Later, R-Drop (0.5203) and the first MLM/TAPT attempt (0.5000) also collapsed to chance — same failure mode, different trigger. Pattern: when a transformer classifier returns ~0.5 AUC on a binary task, it is almost never 'the model is bad' — it is a training failure (bad LR, broken loss, AMP/loss-scaling interaction, or head not actually training). Future runs: if AUC ≈ 0.5, debug the training loop before trying new architectures or features. This cost us multiple wasted Tier-1 slots.
