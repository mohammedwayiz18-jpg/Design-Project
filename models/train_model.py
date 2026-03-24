import os
import pandas as pd
import pickle

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

# -------------------------------------------------
# Resolve base directories safely
# -------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
MODELS_DIR = os.path.join(BASE_DIR, "models")

# -------------------------------------------------
# Load datasets
# -------------------------------------------------
dep_path = os.path.join(DATA_DIR, "clean_d_tweets.csv")
non_dep_path = os.path.join(DATA_DIR, "clean_non_d_tweets.csv")

df_dep = pd.read_csv(dep_path)
df_non = pd.read_csv(non_dep_path)

# -------------------------------------------------
# Rename column if needed
# -------------------------------------------------
if "tweet" in df_dep.columns:
    df_dep = df_dep.rename(columns={"tweet": "text"})
    df_non = df_non.rename(columns={"tweet": "text"})

# -------------------------------------------------
# Keep only text column & drop NaN
# -------------------------------------------------
df_dep = df_dep[["text"]].dropna()
df_non = df_non[["text"]].dropna()

# -------------------------------------------------
# Add labels
# -------------------------------------------------
df_dep["label"] = 1   # depressed
df_non["label"] = 0   # non-depressed

# -------------------------------------------------
# Combine and shuffle
# -------------------------------------------------
df = pd.concat([df_dep, df_non], ignore_index=True)
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

X = df["text"].astype(str)   # ensure all are strings
y = df["label"]

# -------------------------------------------------
# Text vectorization (TF-IDF)
# -------------------------------------------------
vectorizer = TfidfVectorizer(
    stop_words="english",
    max_features=5000
)

X_vec = vectorizer.fit_transform(X)

# -------------------------------------------------
# Train-test split
# -------------------------------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X_vec, y, test_size=0.2, random_state=42
)

# -------------------------------------------------
# Train Logistic Regression model
# -------------------------------------------------
model = LogisticRegression(max_iter=1000)
model.fit(X_train, y_train)

# -------------------------------------------------
# Evaluate model
# -------------------------------------------------
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)

print("Model Accuracy:", accuracy)

# -------------------------------------------------
# Save model and vectorizer
# -------------------------------------------------
with open(os.path.join(MODELS_DIR, "depression_model.pkl"), "wb") as f:
    pickle.dump(model, f)

with open(os.path.join(MODELS_DIR, "vectorizer.pkl"), "wb") as f:
    pickle.dump(vectorizer, f)

print("Model and vectorizer saved successfully.")
