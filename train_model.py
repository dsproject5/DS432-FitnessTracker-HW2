import numpy as np
import joblib
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

# Make repeatable demo data, not real health records.
rng = np.random.default_rng(42)
X = np.column_stack([
    rng.integers(10, 101, 500),
    rng.uniform(140, 210, 500),
    rng.uniform(30, 150, 500),
    rng.integers(0, 2, 500),
    rng.integers(0, 4, 500),
])
bmi = X[:, 2] / (X[:, 1] / 100) ** 2
y = np.where(bmi < 18.5, 'Calorie surplus',
             np.where(bmi < 25, 'Maintenance', 'Calorie deficit'))
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
pipeline = Pipeline([
    ('scale', StandardScaler()),
    ('model', LogisticRegression(max_iter=1000)),
])
pipeline.fit(X_train, y_train)
print('Demo test accuracy:', round(pipeline.score(X_test, y_test), 3))
joblib.dump(pipeline, 'fitness_pipeline.joblib')
print('Saved fitness_pipeline.joblib')
