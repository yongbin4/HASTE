---
name: TAB-tabular--002
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- tabular-playground-series-dec-2021
status: candidate
created: '2026-04-25'
---

# Aspect trigonometric transforms and elevation interactions are high-value features for geospatial tabular tasks

SUCCESS: Engineering Aspect_sin/Aspect_cos (circular encoding), Elev×Aspect_sin, Elev×Aspect_cos, and Hydro_Euclidean pushed engineered features into the top-5 by LightGBM gain (Elev_x_Aspect_sin: 2.9M gain, Elev_x_Aspect_cos: 2.4M gain). Soil_Type_sum (aggregating 40 binary columns) reached 3.2M gain, second only to Elevation. The engineered GBDT ensemble reached 0.9621 CV versus 0.9616 baseline — a modest but consistent improvement. Applies to any tabular dataset with angular/directional features (aspect, wind direction, compass heading) or sets of one-hot columns that can be aggregated into a count feature.
