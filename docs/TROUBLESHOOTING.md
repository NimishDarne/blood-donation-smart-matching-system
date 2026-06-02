# Troubleshooting Guide

| Symptom | Cause | Resolution |
|---|---|---|
| Dashboard shows API request failed | Backend is not running or URL changed | Start `uvicorn main:app --reload`; verify `/health`. |
| No donors appear in Smart Matching | No donor passed all filters | Check blood compatibility, availability, and the 90-day interval. |
| Distances look different from driving routes | Geopy computes surface distance | Treat distance as prioritization, not travel-time navigation. |
| `/predict` returns HTTP 503 | No saved model exists | Run `python -m scripts.train_model`. |
| XGBoost fails to import | Dependency installation failed | Re-run `python -m pip install -r requirements.txt`. |
| SHAP explanation uses fallback | SHAP could not explain the installed tree version | Prediction still works; align SHAP/XGBoost versions for full SHAP output. |
| Sample loader inserts nothing | Database already contains data | Delete `data/blood_donation.db` only when intentionally resetting local data, then rerun setup. |
| SQLite database is locked | Another write transaction is holding the file | Stop duplicate backend processes and retry. |
| Validation returns HTTP 422 | A required field or format is invalid | Read the response `detail`; correct phone, email, blood group, or coordinate fields. |

## Log Location

Inspect `logs/blood_donation.log` for donor registration, request creation, generated matches, ML predictions, and database errors.
