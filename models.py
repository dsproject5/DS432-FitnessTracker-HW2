from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class FitnessRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    age = db.Column(db.Integer, nullable=False)
    height = db.Column(db.Float, nullable=False)
    weight = db.Column(db.Float, nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    activity = db.Column(db.String(15), nullable=False)
    bmi = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(20), nullable=False)
    calories = db.Column(db.Integer, nullable=False)
    diet = db.Column(db.String(30), nullable=False)
    workout = db.Column(db.String(200), nullable=False)
