# API Contract (finalized — matches actual backend implementation)

## GET /households/{id}/usage
Response:
```json
{
  "household_id": 1,
  "zone_name": "Soweto",
  "readings": [
    { "reading_type": "electricity", "value": 12.5, "unit": "kWh", "source": "seed", "recorded_at": "2026-07-08T00:00:00Z" }
  ]
}
```

## GET /municipalities/{id}/kpis
Response:
```json
{
  "municipality_id": 1,
  "name": "City of Johannesburg",
  "peak_demand_kwh": 842.0,
  "water_stress_index": 0.62,
  "recycling_rate_pct": 38.5,
  "household_count": 4
}
```

## GET /municipalities/{id}/zones
Response — GeoJSON FeatureCollection (one point per zone per category):
```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "geometry": { "type": "Point", "coordinates": [27.9012, -26.2485] },
      "properties": {
        "id": "Soweto-electricity",
        "name": "Soweto",
        "category": "electricity",
        "severity": 0.55,
        "value": 16.4,
        "unit": "kWh"
      }
    }
  ]
}
```

## POST /recommendations
Request:
```json
{ "household_id": 1 }
```
Response — array, one entry per category with usage data:
```json
[
  {
    "id": 12,
    "household_id": 1,
    "category": "electricity",
    "recommendation_text": "Your predicted electricity use for tomorrow is 14.2 kWh...",
    "confidence_score": 0.81,
    "evidence_source": "Based on your last 7 recorded electricity readings (zone: Soweto)",
    "created_at": "2026-07-14T10:00:00Z"
  }
]
```

## POST /recommendations/feedback
Request:
```json
{ "recommendation_id": 12, "feedback": "useful" }
```
Response:
```json
{ "status": "updated", "recommendation_id": 12, "feedback": "useful" }
```

---
**Note for Phase 1 (AI agents):** these response shapes are locked. When the
Prediction Agent, Computer Vision Agent, and Recommendation Agent replace the
rule-based stubs, they must populate the exact same fields — that's what makes
the swap a drop-in change rather than a frontend rewrite.
