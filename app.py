import os
import joblib
import numpy as np
from flask import Flask, render_template, request, redirect, url_for, jsonify
from models import db, FitnessRecord

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL', 'sqlite:///fitness.db'
)
db.init_app(app)
MODEL_PATH = os.environ.get('MODEL_PATH', os.path.join(app.root_path, 'fitness_pipeline.joblib'))
MODEL_VERSION = os.environ.get('MODEL_VERSION', 'fitness-demo-v1')
model = joblib.load(MODEL_PATH)
ACTIVITIES = ['sedentary', 'light', 'moderate', 'active']


def parse_inputs(data):
    if not isinstance(data, dict):
        raise ValueError('A JSON object is required.')
    for key in ['age', 'height', 'weight', 'gender']:
        if key not in data or data[key] == '':
            raise ValueError('Missing field: ' + key)
    try:
        if any(isinstance(data[key], bool) for key in ['age', 'height', 'weight']):
            raise ValueError()
        age, height, weight = [float(data[key]) for key in ['age', 'height', 'weight']]
    except (TypeError, ValueError):
        raise ValueError('Age, height and weight must be numeric.')
    if not 10 <= age <= 100 or not age.is_integer():
        raise ValueError('Age must be a whole number between 10 and 100 years.')
    if not 100 <= height <= 250:
        raise ValueError('Height must be between 100 and 250 cm.')
    if not 30 <= weight <= 300:
        raise ValueError('Weight must be between 30 and 300 kg.')
    gender = data['gender']
    activity = data.get('activity', 'sedentary')
    if gender not in ['male', 'female']:
        raise ValueError('Gender must be male or female.')
    if activity not in ACTIVITIES:
        raise ValueError('Activity must be sedentary, light, moderate or active.')
    return dict(age=int(age), height=height, weight=weight, gender=gender, activity=activity)


def make_prediction(values):
    features = np.array([[values['age'], values['height'], values['weight'],
                          1 if values['gender'] == 'male' else 0,
                          ACTIVITIES.index(values['activity'])]])
    diet = str(model.predict(features)[0])
    bmi = values['weight'] / (values['height'] / 100) ** 2
    if bmi < 18.5:
        category = 'Underweight'
    elif bmi < 25:
        category = 'Normal'
    elif bmi < 30:
        category = 'Overweight'
    else:
        category = 'Obese'
    # Keep the calorie calculation from our first version.
    bmr = 10 * values['weight'] + 6.25 * values['height'] - 5 * values['age']
    bmr += 5 if values['gender'] == 'male' else -161
    calories = round(bmr * [1.2, 1.375, 1.55, 1.725][ACTIVITIES.index(values['activity'])])
    workouts = {
        'Calorie surplus': 'Light resistance training and strength building exercises.',
        'Maintenance': 'Balanced cardio and moderate strength training.',
        'Calorie deficit': 'Low-impact cardio and consistent daily movement.',
    }
    return dict(bmi=round(bmi, 1), category=category, calories=calories,
                diet=diet, workout=workouts[diet])


@app.get('/')
def home():
    return render_template('index.html', values={}, error=None)


@app.get('/about')
def about():
    return render_template('about.html')


@app.post('/save')
def save_record():
    try:
        values = parse_inputs(request.form.to_dict())
    except ValueError as exc:
        return render_template('index.html', values=request.form, error=str(exc)), 400
    result = make_prediction(values)
    record = FitnessRecord(**values, **result)
    db.session.add(record)
    db.session.commit()
    return redirect(url_for('records'))


@app.get('/records')
def records():
    saved = FitnessRecord.query.order_by(FitnessRecord.id.desc()).all()
    return render_template('records.html', records=saved)


@app.post('/predict')
def predict_api():
    if not request.is_json:
        return jsonify(error='Content-Type must be application/json.'), 400
    try:
        values = parse_inputs(request.get_json(silent=True))
    except ValueError as exc:
        app.logger.warning('Invalid prediction request')
        return jsonify(error=str(exc)), 400
    result = make_prediction(values)
    app.logger.info('Prediction completed')
    return jsonify(prediction=result['diet'], **result, model_version=MODEL_VERSION)


@app.get('/health')
def health():
    return jsonify(status='ok', model_loaded=model is not None, model_version=MODEL_VERSION)


with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run()
