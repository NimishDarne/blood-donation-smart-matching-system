# AI-Powered Blood Donation Smart Matching System

A portfolio-ready FastAPI and Streamlit project that helps emergency coordinators find suitable blood donors quickly. The system filters donors with medical compatibility and eligibility rules, ranks qualified donors by a transparent score, and predicts response likelihood with a separately trained ML model.

## Why This Project Matters

A donor directory is not enough during an emergency. Coordinators need to answer four questions quickly:

1. Can this donor's red cells be given to this patient?
2. Is the donor currently eligible and available?
3. How far away is the donor?
4. Which qualified donors are most likely to respond?

This project answers those questions without letting ML override transfusion rules.

## Features

- Donor registration, updates, deletion, and listing
- Emergency patient request creation and status tracking
- Complete ABO and Rh red-cell compatibility matrix
- Geopy geodesic distance calculation
- Explainable matching score with component breakdown
- Random Forest and XGBoost response-model comparison
- SHAP local explanations with graceful feature-importance fallback
- SQLite persistence for donors, requests, matches, predictions, and donation history
- Plotly analytics dashboard
- FastAPI Swagger docs at `/docs`
- Pytest unit, API, and integration tests

## Quick Start

From the `blood_donation_system` folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m scripts.init_db
python -m scripts.load_sample_data
python -m scripts.train_model
uvicorn main:app --reload
```

In a second activated terminal:

```powershell
streamlit run frontend/dashboard.py
```

Open:

- Dashboard: `http://localhost:8501`
- API docs: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

## Matching Score

Only compatible, available, donation-eligible donors are ranked.

| Factor | Maximum |
|---|---:|
| Blood compatibility | 25 |
| Distance within 100 km | 25 |
| Availability | 20 |
| Donation eligibility | 20 |
| Donation history | 10 |
| Total | 100 |

The score is intentionally simple enough to explain and tune. The ML response prediction is displayed separately because medical filtering must remain deterministic.

## Documentation

- [Architecture guide](docs/ARCHITECTURE.md)
- [Setup and run guide](docs/SETUP.md)
- [User guide](docs/USER_GUIDE.md)
- [API guide](docs/API_GUIDE.md)
- [Troubleshooting guide](docs/TROUBLESHOOTING.md)
- [Interview preparation](docs/INTERVIEW_GUIDE.md)
- [Teaching mode: every file explained](docs/FILE_GUIDE.md)

## Folder Structure

```text
blood_donation_system/
|-- app/
|   |-- api/          # FastAPI routes
|   |-- database/     # SQLite connection, schema, repositories
|   |-- ml/           # training, inference, SHAP explanations
|   |-- models/       # domain constants
|   |-- schemas/      # Pydantic validation models
|   |-- services/     # business rules and matching
|   `-- utils/        # configuration and logs
|-- data/             # samples and generated SQLite database
|-- docs/             # learning-oriented documentation
|-- frontend/         # Streamlit dashboard
|-- scripts/          # setup and model-training commands
|-- tests/            # pytest suite
|-- main.py           # FastAPI application
`-- requirements.txt
```

## Safety Note

This is an educational decision-support system, not a substitute for blood-bank screening, crossmatching, clinician judgment, or local donation regulations.
