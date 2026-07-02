---
name: TAB-random-a-003
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- random-acts-of-pizza
status: candidate
created: '2026-04-17'
---

# Handcrafted text features (sentiment, readability, politeness keywords) do not add value over TF-IDF/embedding features

In both experiment branches, adding domain-specific handcrafted text features (sentiment polarity via TextBlob, request length, politeness keywords, urgency markers) hurt performance: -0.0084 in branch 1 and -0.0083 in branch 2. These features are likely redundant with information already captured by TF-IDF/SVD or sentence-transformer representations, and adding them increases dimensionality without adding signal. This is a failure learning: avoid spending compute on manual text feature engineering when you already have dense text representations.
