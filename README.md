# FitnessTracker

DS432: Web Development for Data Science — Homework 2, Group 01, Taibah University.

FitnessTracker keeps the Home and About pages, form and styling from Homework 1. Flask validates submissions, predicts a diet direction, saves assessments in SQLite, and displays queried records at `/records`.

## Group members and contributions


| اسم الطالبة | الرقم الجامعي | المساهمة في Homework 2 |
|---|---|---|
| Yomna Ahmed Sidi | 4451143 | ربطت صفحتي **Home** و**About** بمسارات Flask، ودمجت أجزاء المشروع، وأعدّت ملف `README.md`. |
| Deema Waleed Alrajeh | 4451608 | ربطت نموذج الإدخال بطلب `POST`، وعرّفت جدول التقييمات باستخدام SQLAlchemy، وأعدّت صفحة عرض السجلات. |
| Rama Abdul Aziz Arabi | 4455085 | ولّدت بيانات التدريب الاصطناعية، ودرّبت النموذج وقيّمت أداءه، وحفظته في `fitness_pipeline.joblib`. |
| Sara Abdulrahim ALErwi | 4452362 | حدّثت تنسيق قوالب الصفحات وروابط التنقّل ومحتوى صفحة **About**. |
| Danh Osama Alnoman | 4452901 | نفّذت التحقق من المدخلات على السيرفر، وربطت النموذج بالتطبيق، وأعدّت مساري `/predict` و`/health` واختبرتهما. |
| Joud Khalid AlHarbi | 4450766 | اختبرت نموذج الإدخال وعرض السجلات، ووثّقت بقاء البيانات بعد إعادة تشغيل Flask، وشاركت في التحقق من الخدمة المنشورة. |

## Dataset and model

`train_model.py` generates 500 synthetic demonstration records using NumPy with seed 42. These are not real health records. Training heights span 140-210 cm and weights span 30-150 kg; the form retains the wider HW1 validation limits. Inputs, in order, are age (10–100), height in cm (100–250), weight in kg (30–300), gender (female=0, male=1), and activity (sedentary=0, light=1, moderate=2, active=3).

The target is diet direction: Calorie surplus, Maintenance or Calorie deficit. Demonstration labels are generated using BMI thresholds of 18.5 and 25. A pipeline combines StandardScaler and LogisticRegression. A stratified 80/20 split with random_state=42 gives 400 training and 100 test records. Held-out test accuracy: **0.970 (97%)**. This measures agreement with synthetic labels, not real health accuracy.

The saved `fitness_pipeline.joblib` loads once when Flask starts. Both the form and `/predict` use `model.predict()`. BMI/category and daily calories retain the HW1 calculations; workout text follows the predicted diet direction. Model predictions can differ from the calculated BMI category. This is a classroom demonstration, not medical advice.

## Run locally

Use Python 3.12. Open a terminal in this project folder:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`. The trained model is included. To reproduce training, run `python train_model.py` before starting Flask.

Submit the Home form with sample values: age 25, height 178, weight 74, gender male, activity moderate. Saved Records shows the prediction and database row. Stop Flask with Ctrl+C, run `python app.py` again, and open `/records`: the record remains in `instance/fitness.db`. Submitting age 120 returns a clear error and does not save a record.

In a second terminal, test the service:

```powershell
python test_api.py
```

`GET /health` reports status and model availability. `POST /predict` accepts a JSON object with `age`, `height`, `weight`, `gender` and optional `activity` (default sedentary). Valid input returns HTTP 200 with the predicted diet and estimates. Missing, nonnumeric or out-of-range inputs return HTTP 400. API predictions do not save database records.

## Public deployment

**Render:** <http://ds432-fitnesstracker-hw2-whpg.onrender.com/>

Render builds the app with `pip install -r requirements.txt` and starts it with `gunicorn app:app`. The health check path is `/health`.

With the project dependencies installed, run these public endpoint checks:

```powershell
python test_api.py https://ds432-fitnesstracker-hw2-whpg.onrender.com/
```

Verified on 10 December 2026: `GET /health` returned HTTP 200 with `model_loaded: true`. A valid `POST /predict` returned HTTP 200 and `Maintenance`; the same request with age 120 returned HTTP 400.

`evidence.pdf` shows the local form, validation and SQLite restart checks on pages 1–2 and the public API checks on page 3.
