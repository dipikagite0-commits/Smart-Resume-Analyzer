import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
import joblib
# Load the dataset
data = pd.read_csv("ML/resume_dataset.csv")

print(data.head())
# Select features and target
X = data[["Skills_Count", "Education_Level", "Experience_Years",
          "Projects_Count", "Certifications_Count"]]

y = data["Resume_Score"]
# Split data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
# Create and train the model
model = LinearRegression()
model.fit(X_train, y_train)
# Check model performance
score = model.score(X_test, y_test)

print("Model Accuracy:", score)
joblib.dump(model, "ML/resume_model.pkl")
print("Model saved successfully!")