import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score
import joblib
import os

# Get current folder path

current_dir = os.path.dirname(__file__)

# Dataset path

csv_path = os.path.join(current_dir,"intern_dataset.csv")

# Load dataset

df = pd.read_csv(csv_path)

# Features (Input)

X = df[
[
'Attendance',
'Project_Score',
'Task_Completion'
]
]

# Target (Output)

y = df['Performance_Score']

# Split dataset

X_train, X_test, y_train, y_test = train_test_split(
X,
y,
test_size=0.2,
random_state=42
)

# Create model

model = RandomForestRegressor(
n_estimators=50,
max_depth=10,
random_state=42
)

# Train model

model.fit(X_train, y_train)

# Test model

y_pred = model.predict(X_test)

# Accuracy score

score = r2_score(y_test, y_pred)

print("R² Score:", round(score, 4))

# Save model

model_path = os.path.join(
current_dir,
"intern_performance_model.pkl"
)

joblib.dump(
model,
model_path
)

print("Model Saved Successfully")
print("Model Location:", model_path)
