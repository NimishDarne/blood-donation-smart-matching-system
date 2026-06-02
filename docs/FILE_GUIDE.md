# Teaching Mode: Every File Explained

Each row answers: why the file exists, what it does, how it works, how it interacts with the project, an interview question, and a common mistake.

## Entry Points and Configuration

| File | Why, what, and how | Interactions | Interview question | Common mistake |
|---|---|---|---|---|
| `main.py` | Creates the FastAPI app, initializes SQLite during lifespan startup, and maps database failures to readable HTTP errors. | Includes `app.api.routes`; calls database and logging setup. | Why use FastAPI lifespan instead of module-level setup? | Starting the API without initializing the schema. |
| `requirements.txt` | Pins compatible dependency ranges for runtime, ML, visualization, and tests. | Used by `pip install`. | Why pin ranges? | Leaving out `httpx`, which FastAPI tests need. |
| `.gitignore` | Keeps environments, generated databases, logs, model artifacts, and coverage files out of Git. | Protects the repository from runtime noise. | Which artifacts should be regenerated? | Committing personal or generated database files. |
| `pytest.ini` | Tells pytest where tests live and keeps output concise. | Loaded automatically by `pytest`. | Why centralize pytest options? | Running tests from the wrong folder. |
| `app/utils/config.py` | Centralizes paths, environment overrides, and matching constants. It creates runtime directories on demand. | Imported by DB, ML, frontend, and logging modules. | Why centralize the 90-day rule? | Duplicating policy values across services. |
| `app/utils/logging_config.py` | Configures console and rotating-file logs once. | Called by `main.py`; writes `logs/blood_donation.log`. | Why use rotating logs? | Adding duplicate handlers on every import. |

## Database Layer

| File | Why, what, and how | Interactions | Interview question | Common mistake |
|---|---|---|---|---|
| `app/database/connection.py` | Opens SQLite connections with row dictionaries and foreign keys enabled. Its context manager commits or rolls back transactions. | Used by schema initialization and repositories. | Why enable foreign keys per SQLite connection? | Forgetting rollback on errors. |
| `app/database/init_db.py` | Defines tables and indexes with idempotent `CREATE IF NOT EXISTS` statements. | Called by API startup and setup scripts. | Why add indexes for blood group and status? | Storing matches without foreign keys. |
| `app/database/repository.py` | Contains SQL for donors, requests, matches, predictions, analytics, and history. Serializes dates and booleans consistently. | Called by services; depends on connection context manager. | Why keep SQL out of route handlers? | Building SQL keys from unvalidated external input. |

## Domain and Schemas

| File | Why, what, and how | Interactions | Interview question | Common mistake |
|---|---|---|---|---|
| `app/models/domain.py` | Holds allowed blood groups, urgency levels, statuses, and gender values. | Used by schemas, compatibility rules, and Streamlit. | Why use shared constants? | Letting API and UI accept different enums. |
| `app/schemas/common.py` | Shares phone/email validation, enum normalization, a simple response model, and Pydantic v1/v2 dumping. | Used by all schema modules and services. | Why validate at the API boundary? | Assuming frontend validation is sufficient. |
| `app/schemas/donor.py` | Defines validated donor creation, partial update, and output models. | Consumed by routes and `DonorService`. | Why separate create and update schemas? | Requiring every field during a partial update. |
| `app/schemas/request.py` | Defines validated patient-request creation, lifecycle update, and output models. | Consumed by routes and `RequestService`. | Why store hospital coordinates? | Trying to rank distance from a city string alone. |
| `app/schemas/match.py` | Defines ranking payloads/results and response-prediction features/results. | Used by matching routes and ML inference. | Why expose a score breakdown? | Returning an unexplained ranking. |

## Business Services

| File | Why, what, and how | Interactions | Interview question | Common mistake |
|---|---|---|---|---|
| `app/services/compatibility.py` | Encodes complete red-cell ABO/Rh rules as a donor-to-recipient map and generates a full matrix. | Called by matching and the compatibility endpoint. | Is AB+ universal for donation or receipt? | Accidentally using plasma rules for red cells. |
| `app/services/distance.py` | Wraps Geopy geodesic calculation and rounds kilometers for display. | Called by matching score calculation. | How does geodesic distance differ from road time? | Claiming it predicts travel time. |
| `app/services/donor_service.py` | Coordinates donor CRUD with audit logs. | Uses donor schemas and repository. | Why have a service for simple CRUD? | Putting logging and business rules in routes. |
| `app/services/request_service.py` | Coordinates request creation and lifecycle changes with audit logs. | Uses request schemas and repository. | How would status transitions become stricter? | Allowing arbitrary status strings. |
| `app/services/matching.py` | Filters incompatible, unavailable, and ineligible donors; calculates distance and transparent score; stores ranking. | Uses repositories, compatibility, distance, and settings. | Why use hard filters before ranking? | Giving a high score to an unsuitable donor. |
| `app/services/analytics.py` | Gives dashboard code a stable aggregate-data boundary. | Uses analytics repository and API route. | Why isolate analytics queries? | Running dashboard SQL directly from Streamlit. |

## Machine Learning

| File | Why, what, and how | Interactions | Interview question | Common mistake |
|---|---|---|---|---|
| `app/ml/train.py` | Generates reproducible synthetic educational data, preprocesses it, compares Random Forest and XGBoost, selects by F1, and saves a bundle. | Used by `scripts/train_model.py`; output is loaded by inference. | Why use a pipeline? | Applying different preprocessing during training and inference. |
| `app/ml/predict.py` | Loads the selected bundle, predicts response probability, explains it, and records an audit row. | Called by `/predict`; uses SHAP helper and repository. | Why return probability as well as a label? | Pretending synthetic-data predictions are clinical facts. |
| `app/ml/explain.py` | Runs SHAP tree explanations and falls back to tree feature importances when library versions are incompatible. | Called by prediction service. | What does a SHAP contribution mean? | Treating global feature importance as a local explanation. |

## API and Frontend

| File | Why, what, and how | Interactions | Interview question | Common mistake |
|---|---|---|---|---|
| `app/api/routes.py` | Declares REST endpoints, response models, and HTTP errors. Handlers delegate to services. | Included by `main.py`; calls services and ML prediction. | Why keep handlers thin? | Writing SQL inside API endpoints. |
| `frontend/dashboard.py` | Implements six Streamlit pages, API calls, forms, tables, and Plotly charts. | Calls FastAPI using `BLOOD_DONATION_API_URL`. | Why should Streamlit call the API instead of SQLite? | Duplicating backend validation in the UI. |

## Scripts and Data

| File | Why, what, and how | Interactions | Interview question | Common mistake |
|---|---|---|---|---|
| `scripts/init_db.py` | Gives developers a one-command schema setup. | Calls `initialize_database`. | Why make setup repeatable? | Requiring manual SQL execution. |
| `scripts/load_sample_data.py` | Loads realistic samples once and derives monthly donation history. | Reads CSVs; calls schemas, services, and repository helper. | Why make seed loading idempotent? | Duplicating samples on every run. |
| `scripts/train_model.py` | Gives developers a one-command ML training workflow. | Calls `train_and_save`. | What artifact does training produce? | Running prediction before training. |
| `data/sample_donors.csv` | Supplies varied donor records for demos. | Read by sample loader. | Why include unavailable and recently donated samples? | Testing only happy paths. |
| `data/sample_requests.csv` | Supplies emergency requests for immediate matching demos. | Read by sample loader. | Why include hospital coordinates? | Omitting location data from requests. |

## Tests

| File | Why, what, and how | Interactions | Interview question | Common mistake |
|---|---|---|---|---|
| `tests/conftest.py` | Replaces the application database with a fresh temporary SQLite file for every test. | Used automatically by pytest. | Why isolate tests? | Testing against development data. |
| `tests/test_compatibility.py` | Verifies universal and incompatible red-cell rules. | Exercises compatibility service. | Which edge cases matter most? | Testing only exact-group matches. |
| `tests/test_distance.py` | Checks zero distance and a realistic Delhi-to-Noida range. | Exercises Geopy wrapper. | Why use a range for geographic tests? | Expecting road-route distance. |
| `tests/test_matching.py` | Confirms recent, incompatible, and unavailable donors are excluded and qualified donors are scored. | Exercises schemas, repositories, and matching service together. | What is the most important integration invariant? | Ranking before filtering. |
| `tests/test_api.py` | Covers health, donor creation/list/deletion, request creation, matching, and validation errors. | Uses FastAPI TestClient and full app routes. | What belongs in an API test? | Checking only HTTP status without response behavior. |
| `tests/test_ml.py` | Verifies generated training data has expected features and a binary target. | Exercises data generation without slow model training. | Why keep unit ML tests fast? | Retraining a full model in every unit test. |

## Documentation

| File | Why, what, and how | Interactions | Interview question | Common mistake |
|---|---|---|---|---|
| `README.md` | Gives a project overview, feature list, quick start, score table, safety note, and documentation index. | Entry point for reviewers. | Can you explain the project in one minute? | Writing setup steps only in personal notes. |
| `docs/ARCHITECTURE.md` | Explains components, data flow, schema, rules, Geopy, and error handling with diagrams. | Expands README design concepts. | Why separate deterministic and learned logic? | Drawing diagrams that disagree with code. |
| `docs/SETUP.md` | Explains every run command, expected output, and setup error. | Guides local installation and testing. | How does a new developer start the project? | Omitting the model-training step. |
| `docs/USER_GUIDE.md` | Teaches coordinators how to use all six pages and states operational boundaries. | Supports dashboard users. | What safeguards should users understand? | Presenting a prototype as medical authority. |
| `docs/API_GUIDE.md` | Lists endpoints, status codes, and PowerShell examples. | Supports API consumers and Swagger exploration. | What happens when the model is absent? | Leaving error responses undocumented. |
| `docs/TROUBLESHOOTING.md` | Maps common symptoms to causes and resolutions. | Complements setup and log files. | Where do you inspect failures first? | Giving vague advice without commands. |
| `docs/INTERVIEW_GUIDE.md` | Provides a short project pitch and high-value design questions. | Helps portfolio presentation. | What production changes would you make? | Claiming SQLite is ideal for all scale levels. |
| `docs/FILE_GUIDE.md` | Delivers mandatory teaching mode for every generated file. | Links concepts back to implementation. | How would you onboard a new developer? | Documenting code without explaining tradeoffs. |

## Package Marker Files

| File | Why, what, and how | Interactions | Interview question | Common mistake |
|---|---|---|---|---|
| `app/__init__.py` | Marks the application package. | Enables `app.*` imports. | What is a Python package? | Running commands outside the project root. |
| `app/api/__init__.py` | Marks the API package. | Supports route imports. | Why group routes? | Growing one unstructured module indefinitely. |
| `app/database/__init__.py` | Marks the database package. | Supports database imports. | What belongs in a persistence layer? | Mixing UI and SQL. |
| `app/ml/__init__.py` | Marks the ML package. | Supports training and inference imports. | Why separate training from inference? | Training during each request. |
| `app/models/__init__.py` | Marks the domain-model package. | Supports constants imports. | What is a domain model? | Duplicating domain values. |
| `app/schemas/__init__.py` | Marks the schema package. | Supports validation imports. | Schema versus database model? | Assuming they must be identical. |
| `app/services/__init__.py` | Marks the service package. | Supports business-rule imports. | What belongs in services? | Putting HTTP concerns in services. |
| `app/utils/__init__.py` | Marks shared utilities. | Supports config and logging imports. | When is a utility appropriate? | Turning utilities into unrelated grab bags. |
| `frontend/__init__.py` | Marks the frontend package. | Keeps the dashboard folder package-ready. | Why separate UI from API? | Reading SQLite directly in the UI. |
| `scripts/__init__.py` | Makes setup scripts runnable with `python -m`. | Enables module-based commands. | Why use module execution? | Depending on fragile relative paths. |
