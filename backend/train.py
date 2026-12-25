from pathlib import Path
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import cross_val_predict
from sklearn.pipeline import make_pipeline

folder = Path(__file__).parent
data = pd.read_csv(folder / "messages.csv", encoding="utf-8-sig")
data = data.dropna().drop_duplicates(subset="text")
data["label"] = data["label"].str.strip().str.lower()
print(data["label"].value_counts())
print(data[~data["label"].isin(["scam", "safe"])])
data = data[data["label"].isin(["scam", "safe"])]

model = make_pipeline(
    TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4)),
    LogisticRegression(class_weight="balanced"),
)

# Test on messages the model did not train on
folds = min(5, data["label"].value_counts().min())
predicted = cross_val_predict(model, data["text"], data["label"], cv=folds)
print(classification_report(data["label"], predicted))

model.fit(data["text"], data["label"])
joblib.dump(model, folder / "model.joblib")
print("Trained on", len(data), "messages")