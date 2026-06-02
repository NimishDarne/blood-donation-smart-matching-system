# Architecture Guide

## Design Principles

The application uses a small layered architecture. API handlers validate and translate HTTP traffic. Services own business rules. Repositories own SQL. SQLite stores auditable records. The Streamlit frontend talks only to FastAPI.

## Architecture Diagram

```mermaid
flowchart LR
    U["Coordinator"] --> UI["Streamlit dashboard"]
    UI --> API["FastAPI routes"]
    API --> DS["Donor and request services"]
    API --> MS["Matching service"]
    API --> PS["Prediction service"]
    API --> AS["Analytics service"]
    DS --> R["SQLite repositories"]
    MS --> C["Compatibility rules"]
    MS --> G["Geopy distance"]
    MS --> R
    PS --> M["Selected RF or XGBoost model"]
    PS --> S["SHAP explainer"]
    PS --> R
    AS --> R
    R --> DB[("SQLite")]
```

## Emergency Match Data Flow

```mermaid
sequenceDiagram
    actor User as Coordinator
    participant UI as Streamlit
    participant API as POST /match
    participant Match as MatchingService
    participant Repo as Repositories
    participant DB as SQLite

    User->>UI: Choose patient request
    UI->>API: request_id and limit
    API->>Match: rank(request_id, limit)
    Match->>Repo: Load request and donors
    Repo->>DB: SELECT records
    DB-->>Repo: Rows
    Match->>Match: Filter compatibility, availability, eligibility
    Match->>Match: Calculate geodesic distance and score
    Match->>Repo: Replace persisted ranking
    Repo->>DB: INSERT matches
    Match-->>API: Ranked donors with breakdown
    API-->>UI: JSON recommendations
```

## Database Schema

```mermaid
erDiagram
    DONORS ||--o{ MATCHES : recommended_for
    PATIENT_REQUESTS ||--o{ MATCHES : receives
    DONORS ||--o{ PREDICTIONS : evaluated_by
    PATIENT_REQUESTS ||--o{ PREDICTIONS : contextualizes
    DONORS ||--o{ DONATION_HISTORY : has

    DONORS {
        int id PK
        string blood_group
        float latitude
        float longitude
        date last_donation_date
        bool availability_status
        int previous_donations
    }
    PATIENT_REQUESTS {
        int id PK
        string blood_group_required
        int units
        string urgency_level
        string status
        float latitude
        float longitude
    }
    MATCHES {
        int id PK
        int request_id FK
        int donor_id FK
        float score
        float distance_km
        string explanation
    }
    PREDICTIONS {
        int id PK
        int donor_id FK
        int request_id FK
        float probability
        int prediction
    }
    DONATION_HISTORY {
        int id PK
        int donor_id FK
        date donation_date
        int units
    }
```

`matches` and `predictions` are deliberately separate. A match means a donor is medically and operationally suitable. A prediction estimates whether that suitable donor is likely to respond.

## Compatibility Rules

The engine models red-cell donation:

| Donor | Compatible recipients |
|---|---|
| O- | Every group |
| O+ | O+, A+, B+, AB+ |
| A- | A-, A+, AB-, AB+ |
| A+ | A+, AB+ |
| B- | B-, B+, AB-, AB+ |
| B+ | B+, AB+ |
| AB- | AB-, AB+ |
| AB+ | AB+ |

O- is the universal red-cell donor. AB+ is the universal red-cell recipient. Plasma compatibility is different and is outside this project's scope.

## Distance Calculation

`geopy.distance.geodesic` estimates surface distance between latitude/longitude pairs using an ellipsoidal Earth model. This is more realistic than a flat-map calculation. It is straight-line geodesic distance, not road travel time.

## Error Handling and Logs

Pydantic rejects malformed payloads with HTTP `422`. Missing resources return HTTP `404`. Missing model artifacts return HTTP `503`. SQLite failures are logged and converted into a user-friendly HTTP `500`. Rotating logs are written to `logs/blood_donation.log`.
