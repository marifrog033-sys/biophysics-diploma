
from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd

from sentence_transformers import SentenceTransformer
from sklearn.svm import LinearSVC
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score
)

# --------------------------------------------------
# PATHS AND SETTINGS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent

ANNOTATION_PATH = (
    PROJECT_DIR.parent / "expert_annotation_pilot_100_updated.xlsx"
)

OUTPUT_DIR = PROJECT_DIR / "outputs" / "binary_classifier"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MODEL_NAME = "sentence-transformers/allenai-specter"
RANDOM_STATE = 42
N_SPLITS = 4

# --------------------------------------------------
# 1. LOAD EXPERT ANNOTATIONS
# --------------------------------------------------

print("Загружаем экспертную разметку...")

df = pd.read_excel(ANNOTATION_PATH, sheet_name="Разметка")

df["expert_domain_class"] = (
    df["expert_domain_class"].astype("string").str.strip()
)

# Uncertain исключаем из обучения
train_df = df[
    df["expert_domain_class"].isin(["Core", "Related", "Not"])
].copy()

# Core + Related объединяем в один класс
train_df["binary_class"] = train_df[
    "expert_domain_class"
].replace({
    "Core": "Biophysics",
    "Related": "Biophysics",
    "Not": "Not"
})

print("\nРаспределение классов:")
print(train_df["binary_class"].value_counts())

# --------------------------------------------------
# 2. CREATE SPECTER EMBEDDINGS
# --------------------------------------------------

print("\nЗагружаем SPECTER...")

model = SentenceTransformer(MODEL_NAME)

texts = train_df["topic_title"].fillna("").tolist()

print("\nСоздаём эмбеддинги...")

X = model.encode(
    texts,
    batch_size=16,
    show_progress_bar=True,
    normalize_embeddings=True,
    convert_to_numpy=True
)

y = train_df["binary_class"].to_numpy()

print("Размер матрицы:", X.shape)

# --------------------------------------------------
# 3. CROSS-VALIDATION
# --------------------------------------------------

print("\nЗапускаем кросс-валидацию...")

cv = StratifiedKFold(
    n_splits=N_SPLITS,
    shuffle=True,
    random_state=RANDOM_STATE
)

classifier = LinearSVC(
    C=0.1,
    class_weight="balanced",
    random_state=RANDOM_STATE,
    max_iter=10000
)

predictions = cross_val_predict(
    classifier,
    X,
    y,
    cv=cv
)

# --------------------------------------------------
# 4. EVALUATION
# --------------------------------------------------

print("\n" + "=" * 50)
print("РЕЗУЛЬТАТЫ БИНАРНОЙ КЛАССИФИКАЦИИ")
print("=" * 50)

accuracy = accuracy_score(y, predictions)

macro_f1 = f1_score(
    y,
    predictions,
    average="macro"
)

print(f"\nAccuracy: {accuracy:.3f}")
print(f"Macro F1: {macro_f1:.3f}")

print("\nОтчёт по классам:")

report = classification_report(
    y,
    predictions,
    labels=["Biophysics", "Not"],
    zero_division=0,
    output_dict=True
)

print(classification_report(
    y,
    predictions,
    labels=["Biophysics", "Not"],
    zero_division=0
))

cm = confusion_matrix(
    y,
    predictions,
    labels=["Biophysics", "Not"]
)

print("\nМатрица ошибок:")
print(pd.DataFrame(
    cm,
    index=["Actual Biophysics", "Actual Not"],
    columns=["Predicted Biophysics", "Predicted Not"]
))

# Сохраняем результаты CV
cv_results = train_df[
    ["topic_id", "topic_title", "expert_domain_class", "binary_class"]
].copy()

cv_results["predicted_class"] = predictions

# Анализ ошибок
errors = cv_results[
    cv_results["binary_class"] != cv_results["predicted_class"]
].copy()

print("\nОШИБКИ КРОСС-ВАЛИДАЦИИ:")
print(
    errors[
        [
            "topic_id",
            "topic_title",
            "expert_domain_class",
            "binary_class",
            "predicted_class"
        ]
    ].to_string(index=False)
)

errors.to_excel(
    OUTPUT_DIR / "misclassified_topics.xlsx",
    index=False
)
cv_results.to_excel(
    OUTPUT_DIR / "cross_validation_predictions.xlsx",
    index=False
)

pd.DataFrame(
    cm,
    index=["Actual Biophysics", "Actual Not"],
    columns=["Predicted Biophysics", "Predicted Not"]
).to_csv(OUTPUT_DIR / "confusion_matrix.csv")

with open(
    OUTPUT_DIR / "classification_report.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(report, f, ensure_ascii=False, indent=4)

# --------------------------------------------------
# 5. TRAIN FINAL MODEL
# --------------------------------------------------

print("\nОбучаем финальную модель...")

final_model = LinearSVC(
    C=0.1,
    class_weight="balanced",
    random_state=RANDOM_STATE,
    max_iter=10000
)

final_model.fit(X, y)

joblib.dump(
    final_model,
    OUTPUT_DIR / "binary_svm_model.joblib"
)

print("Модель сохранена.")

# --------------------------------------------------
# 6. PREDICT UNLABELED TOPICS
# --------------------------------------------------

unlabeled_df = df[
    df["expert_domain_class"].isna()
].copy()

if not unlabeled_df.empty:

    print("\nПредсказываем неразмеченные тематики...")

    unlabeled_texts = (
        unlabeled_df["topic_title"].fillna("").tolist()
    )

    X_unlabeled = model.encode(
        unlabeled_texts,
        batch_size=16,
        show_progress_bar=True,
        normalize_embeddings=True,
        convert_to_numpy=True
    )

    predicted = final_model.predict(X_unlabeled)
    scores = final_model.decision_function(X_unlabeled)

    results = unlabeled_df[
        ["topic_id", "topic_title"]
    ].copy()

    results["predicted_class"] = predicted
    results["decision_score"] = scores

    results.to_excel(
        OUTPUT_DIR / "unlabeled_predictions.xlsx",
        index=False
    )

    print("\nПредсказания:")
    print(results[
        ["topic_title", "predicted_class", "decision_score"]
    ].to_string(index=False))

print("\nЭксперимент завершён.")
print("Результаты:", OUTPUT_DIR)
