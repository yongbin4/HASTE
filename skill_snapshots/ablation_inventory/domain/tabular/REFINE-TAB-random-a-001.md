---
name: REFINE-TAB-random-a-001
domain: tabular
type: refinement_hint
evidence_count: 1
source_competitions:
- random-acts-of-pizza
status: domain
created: '2026-04-17'
hit_rate: 0.4
---

# unknown model micro-tuning on tabular

High-value changes (KEPT):
  - [Tier 1] Add TF-IDF SVD text features from request_text_edit_aware (50 components) and re (+0.0222)
  - [Tier 1] Add CatBoost as a second model with native categorical feature handling (no labe (+0.0146)
  - [Tier 1] Replace TF-IDF SVD text features with sentence-transformer (all-MiniLM-L6-v2) em (+0.0048)
  - [Tier 1] Apply PCA dimensionality reduction specifically to the 768 sentence-transformer  (+0.0010)

Low-value changes (REVERTED — do not revisit):
  - Remove the leaky giver_username_if_known feature, add XGBoost as a third model i
  - Aggressively reduce SVD dimensionality (text: 50→15, title: 30→8) and increase m
  - Add domain-specific handcrafted text features: sentiment polarity (TextBlob), re
  - Engineer ratio/interaction features from existing numerical columns and extract 
  - Remove target-leaking feature giver_username_if_known and apply PCA to reduce 76

Hit rate: 4/10 changes improved the score (40%)
Try these first: Add TF-IDF SVD text features from reques, Add CatBoost as a second model with nati, Replace TF-IDF SVD text features with se
