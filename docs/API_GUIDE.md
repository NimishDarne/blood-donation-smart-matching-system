# API Guide

Base URL: `http://127.0.0.1:8000`

Interactive Swagger documentation: `GET /docs`

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Check API health |
| POST | `/donors` | Register a donor |
| GET | `/donors` | List donors |
| GET | `/donors/{id}` | View one donor |
| PUT | `/donors/{id}` | Update donor fields |
| DELETE | `/donors/{id}` | Delete a donor |
| POST | `/requests` | Create a patient blood request |
| GET | `/requests` | List patient requests |
| PUT | `/requests/{id}/status` | Update request status |
| POST | `/match` | Rank qualified donors |
| GET | `/compatibility-matrix` | View all red-cell rules |
| GET | `/analytics` | Retrieve dashboard aggregates |
| POST | `/predict` | Predict donor response likelihood |

## Match Example

```powershell
Invoke-RestMethod -Method POST `
  -Uri http://127.0.0.1:8000/match `
  -ContentType application/json `
  -Body '{"request_id":1,"limit":5}'
```

The response includes donor identity, distance, total score, component scores, and a readable explanation.

## Prediction Example

```powershell
Invoke-RestMethod -Method POST `
  -Uri http://127.0.0.1:8000/predict `
  -ContentType application/json `
  -Body '{"age":30,"blood_group":"O+","distance":8,"previous_donations":3,"availability":true,"days_since_last_donation":120}'
```

## Status Codes

| Code | Meaning |
|---:|---|
| 200 | Successful read, update, match, or prediction |
| 201 | Donor or request created |
| 404 | Requested donor or patient request does not exist |
| 422 | Input validation failed |
| 503 | Train the response model before predicting |
| 500 | Database failure; inspect logs |
