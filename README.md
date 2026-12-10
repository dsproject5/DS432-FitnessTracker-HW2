# FitnessTracker

DS432: Web Development for Data Science — Homework 2, Group 01, Taibah University.

FitnessTracker keeps the Home and About pages, form and styling from Homework 1. Flask validates submissions, predicts a diet direction with a trained machine learning model, saves assessments in SQLite, and displays the saved records at `/records`.

## Group members and contributions

| Student | ID | Contribution to Homework 2 |
|---|---|---|
| Yomna Ahmed Sidi | 4451143 | Connected the **Home** and **About** pages to Flask routes, integrated the project parts, and prepared `README.md`. |
| Deema Waleed Alrajeh | 4451608 | Connected the input form to a `POST` request, defined the assessments table with SQLAlchemy, and built the records page. |
| Rama Abdul Aziz Arabi | 4455085 | Generated the synthetic training data, trained and evaluated the model, and saved it as `fitness_pipeline.joblib`. |
| Sara Abdulrahim ALErwi | 4452362 | Updated the page templates, navigation links, and the content of the **About** page. |
| Danh Osama Alnoman | 4452901 | Implemented server-side input validation, connected the model to the application, and built and tested the `/predict` and `/health` endpoints. |
| Joud Khalid AlHarbi | 4450766 | Tested the input form and records page, documented that data persists after restarting Flask, and helped verify the deployed service. |

## Dataset and model

`train_model.py` generates 500 synthetic demonstration records using NumPy with seed 42. These are **not** real health records.

**Input features (in order):**

| Feature | Encoding / allowed range |
|---|---|
| age | 10–100 years |
| height | 100–250 cm (training data spans 140–210 cm) |
| weight | 30–300 kg (training data spans 30–150 kg) |
| gender | female = 0, male = 1 |
| activity | sedentary = 0, light = 1, moderate = 2, active = 3 |

**Prediction target:** diet direction — `Calorie surplus`, `Maintenance`, or `Calorie deficit`. The demonstration labels are generated from BMI thresholds of 18.5 and 25.

**Model:** a scikit-learn pipeline combining `StandardScaler` and `LogisticRegression`. A stratified 80/20 split with `random_state=42` gives 400 training and 100 test records.

**Evaluation result:** held-out test accuracy of **0.970 (97%)**. This measures agreement with the synthetic labels, not real health accuracy.

The saved `fitness_pipeline.joblib` is loaded once when Flask starts. Both the form and `/predict` use `model.predict()`. BMI, BMI category and daily calories keep the Homework 1 calculations, and the workout text follows the predicted diet direction. Model predictions can differ from the calculated BMI category. This is a classroom demonstration, not medical advice.

## Run locally

Use Python 3.12. Open a terminal in the project folder:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`. The trained model is included. To reproduce the training, run `python train_model.py` before starting Flask.

**Database check:** submit the Home form with sample values (age 25, height 178, weight 74, gender male, activity moderate). Saved Records shows the prediction and the database row. Stop Flask with Ctrl+C, run `python app.py` again and open `/records`: the record is still there, stored in `instance/fitness.db`. Submitting age 120 returns a clear error and does not save a record.

**API check:** in a second terminal, run:

```powershell
python test_api.py
```

- `GET /health` reports the service status and whether the model is loaded.
- `POST /predict` accepts a JSON object with `age`, `height`, `weight`, `gender` and an optional `activity` (default: sedentary). A valid input returns HTTP 200 with the predicted diet and estimates. Missing, non-numeric or out-of-range inputs return HTTP 400. API predictions do not save database records.

Example request:

```json
{"age": 25, "height": 178, "weight": 74, "gender": "male", "activity": "moderate"}
```

## Public deployment

**Render:** <https://ds432-fitnesstracker-hw2-whpg.onrender.com>

Render builds the app with `pip install -r requirements.txt` and starts it with `gunicorn app:app`. The health check path is `/health`. Free services may sleep, so the first request can take a short while to respond.

To check the public endpoints, with the project dependencies installed, run:

```powershell
python test_api.py https://ds432-fitnesstracker-hw2-whpg.onrender.com
```

Verified on 10 December 2026: `GET /health` returned HTTP 200 with `model_loaded: true`. A valid `POST /predict` returned HTTP 200 and `Maintenance`; the same request with age 120 returned HTTP 400.

## Project files

| File | Purpose |
|---|---|
| `app.py` | Flask routes, validation, prediction and database saving |
| `models.py` | SQLAlchemy model for saved assessments |
| `train_model.py` | Generates demo data, trains and saves the model |
| `fitness_pipeline.joblib` | Trained model artifact |
| `test_api.py` | Tests `/health` and `/predict` (valid and invalid requests) |
| `templates/`, `static/` | Pages, styling, image |
| `requirements.txt`, `Procfile`, `.python-version` | Dependencies and deployment settings |
| `evidence.pdf` | Screenshots: local form, validation and restart checks (pages 1–2), public API checks (page 3) |

All data used in the screenshots and tests is dummy/sample data.
