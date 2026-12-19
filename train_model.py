
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, confusion_matrix

print("Loading JobShield dataset...")

# Load dataset
df = pd.read_csv("fake_job_postings.csv")

# Check required column
if "fraudulent" not in df.columns:
    raise ValueError("The dataset does not contain a 'fraudulent' column.")

# Combine available job information
text_columns = [
    "title",
    "company_profile",
    "description",
    "requirements",
    "benefits",
    "employment_type",
    "required_experience",
    "required_education",
    "industry",
    "function"
]

available_columns = [
    col for col in text_columns if col in df.columns
]

df[available_columns] = df[available_columns].fillna("")

df["job_text"] = df[available_columns].astype(str).agg(" ".join, axis=1)

# Remove empty descriptions
df = df[df["job_text"].str.strip() != ""]

X = df["job_text"]
y = df["fraudulent"]

print("\nDataset loaded successfully!")
print("Total job postings:", len(df))
print("\nClass distribution:")
print(y.value_counts())

# Split dataset into training and testing data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining machine learning model...")

# Build ML pipeline
model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            max_features=10000,
            stop_words="english",
            ngram_range=(1, 2)
        )
    ),
    (
        "classifier",
        LogisticRegression(
            max_iter=1000,
            class_weight="balanced"
        )
    )
])

# Train model
model.fit(X_train, y_train)

print("\nModel training completed!")

# Evaluate model
predictions = model.predict(X_test)

print("\nMODEL EVALUATION")
print("-------------------------")

print(classification_report(
    y_test,
    predictions,
    zero_division=0
))

print("Confusion Matrix:")
print(confusion_matrix(y_test, predictions))

# Save trained model
joblib.dump(model, "job_fraud_model.joblib")

print("\nModel saved as job_fraud_model.joblib")
print("JobShield ML training completed!")