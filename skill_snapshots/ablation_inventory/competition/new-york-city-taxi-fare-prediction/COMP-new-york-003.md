---
name: COMP-new-york-003
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- new-york-city-taxi-fare-prediction
status: candidate
created: '2026-04-29'
---

# For NYC taxi fare, raw haversine distance and coordinate features dominate engineered location features

SUCCESS (by implication from failure of alternatives): The strong baseline of RMSE 3.5833 was achieved with straightforward features including raw coordinates and distance calculations. Attempts to add more sophisticated geographic features (grid-cell target encoding) did not improve on this. For taxi fare prediction specifically, the fare is primarily a function of distance traveled, and LightGBM can learn the distance-to-fare mapping directly from coordinates without elaborate spatial feature engineering. Competition-specific insight: NYC taxi fares follow a deterministic meter rate plus surcharges, so the signal is dominated by trip distance and time-of-day surcharges rather than neighborhood-level effects.
