# Setup and Run Guide

Run every command from the `blood_donation_system` folder.

## 1. Create a Virtual Environment

```powershell
python -m venv .venv
```

This creates an isolated Python environment. Expected output: no output and a new `.venv` folder.

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Expected prompt prefix: `(.venv)`.

## 2. Install Dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

This installs FastAPI, Streamlit, SQLite-facing Python code, scikit-learn, XGBoost, SHAP, Geopy, Plotly, and Pytest. Expected final lines include successful installation messages.

## 3. Initialize SQLite

```powershell
python -m scripts.init_db
```

Expected output:

```text
Database initialized at ...\data\blood_donation.db
```

## 4. Load Samples

```powershell
python -m scripts.load_sample_data
```

Expected first-run output:

```text
Loaded 8 donors and 2 requests
```

Repeating the command is safe and reports zero inserted records.

## 5. Train the ML Model

```powershell
python -m scripts.train_model
```

This creates `data/response_training.csv`, compares Random Forest with XGBoost, and writes the selected artifact to `models/response_model.joblib`. Expected output begins with `Training complete`.

## 6. Start FastAPI

```powershell
uvicorn main:app --reload
```

Expected output includes:

```text
Uvicorn running on http://127.0.0.1:8000
```

Verify it:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

Expected result: `status healthy`.

## 7. Start Streamlit

Open a second activated terminal:

```powershell
streamlit run frontend/dashboard.py
```

Expected output includes `Local URL: http://localhost:8501`.

## 8. Test Donor Matching

Open `http://localhost:8501`, choose **Smart Matching**, select a sample request, and click **Find best donors**. The table shows ranked qualified donors, distances, explanations, and score breakdowns.

## 9. Verify APIs

Open `http://127.0.0.1:8000/docs`. Swagger UI allows interactive calls to every endpoint.

## 10. Run Tests

```powershell
pytest --cov=app --cov-report=term-missing
```

Expected output: passing tests and a coverage table.

## Common Setup Errors

| Error | Fix |
|---|---|
| `python` is not recognized | Install Python 3.12 and reopen PowerShell. |
| Script execution is disabled | Run `Set-ExecutionPolicy -Scope Process Bypass`, then activate again. |
| `ModuleNotFoundError: app` | Run commands from the `blood_donation_system` folder. |
| Port 8000 is in use | Run `uvicorn main:app --reload --port 8001` and set `BLOOD_DONATION_API_URL=http://127.0.0.1:8001`. |
| Prediction returns HTTP 503 | Run `python -m scripts.train_model`. |
