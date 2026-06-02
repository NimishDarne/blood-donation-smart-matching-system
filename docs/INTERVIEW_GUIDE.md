# Interview Preparation Guide

## Explain the Project in 60 Seconds

This system helps emergency coordinators rank blood donors. FastAPI accepts donors and patient requests, SQLite stores auditable data, and a deterministic service filters by red-cell compatibility, availability, and donation interval. Qualified donors receive a transparent distance-aware score. A separate Random Forest or XGBoost model predicts response likelihood, with SHAP explanations. Streamlit exposes the workflow and Plotly analytics.

## Common Questions

### Why not use ML for compatibility?

Compatibility is a known safety rule, not a pattern to learn. It must be deterministic, testable, and auditable.

### Why are matching and prediction separate?

Matching answers whether a donor is suitable. Prediction answers whether the suitable donor is likely to respond. Keeping them separate prevents behavior prediction from bypassing medical constraints.

### Why SQLite?

It is simple, portable, and sufficient for a portfolio prototype. A production deployment with many concurrent writers would move to PostgreSQL.

### Why Geopy?

It computes an ellipsoid-aware geodesic distance from latitude and longitude. It is a practical first approximation, although production dispatch may use travel-time routing.

### Why select the model by F1 score?

Response prediction balances missed responsive donors and wasted outreach. F1 considers both precision and recall. In a real deployment, the metric choice should reflect operational cost.

### Why SHAP?

It explains feature contributions for an individual prediction. That helps coordinators understand whether availability, distance, or donation history influenced the estimate.

### What would you add in production?

Authentication, role-based access, encrypted sensitive fields, consent tracking, notification integrations, routing travel times, PostgreSQL, migrations, monitoring, and jurisdiction-specific eligibility rules.

## Common Developer Mistakes

- Treating AB+ as a universal donor instead of a universal red-cell recipient
- Ranking unavailable or recently donated donors
- Mixing road distance with geodesic distance
- Letting model output bypass medical rules
- Hardcoding secrets or storing sensitive data without a security plan
- Claiming synthetic model metrics represent clinical performance
