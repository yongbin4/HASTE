---
name: REFINE-TAB-mlsp-201-001
domain: tabular
type: refinement_hint
evidence_count: 1
source_competitions:
- mlsp-2013-birds
status: domain
created: '2026-04-29'
hit_rate: 0.5555555555555556
---

# unknown model micro-tuning on tabular

High-value changes (KEPT):
  - [Tier 1] Replace the LightGBM + frozen AST embeddings pipeline with end-to-end AST fine-t (+0.0635)
  - [Tier 1] Add frozen AST embeddings as features to the existing LightGBM pipeline. Load th (+0.0418)
  - [Tier 1] Add semi-supervised pseudo-labeling: use the current AST model's soft prediction (+0.0186)
  - [Tier 2] Replace fixed 10s audio truncation with full-recording multi-crop processing: du (+0.0038)
  - [Tier 1] Replace single LightGBM with a blended ensemble of 3 diverse models: (1) LightGB (+0.0014)

Low-value changes (REVERTED — do not revisit):
  - Replace BCEWithLogitsLoss with Asymmetric Loss (ASL) to address severe positive-
  - Add a second-stage stacking layer (Logistic Regression) that takes all 19 specie
  - Multi-seed averaging: train the full 10-fold AST pipeline with 3 independent ran
  - Ensemble AST with a second strong audio backbone (pretrained CNN14 from PANNs or

Hit rate: 5/9 changes improved the score (56%)
Try these first: Replace the LightGBM + frozen AST embedd, Add frozen AST embeddings as features to, Add semi-supervised pseudo-labeling: use
