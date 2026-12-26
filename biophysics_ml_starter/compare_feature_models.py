
from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd

from sentence_transformers import SentenceTransformer

from sklearn.svm import LinearSVC
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    classification_report,
    confusion_matrix
)

# ==================================================
# 1. PATHS AND SETTINGS
# ==================================================

PROJECT_DIR = Path(__file__).resolve().parent

ANNOTATION_PATH = (
    PROJECT_DIR.parent / "expert_annotation_pilot_100_updated.xlsx"
)

SIMILARITY_PATH = (
    PROJECT_DIR / "outputs" / "classification"
    / "semantic_similarity.csv"
)

OUTPUT_DIR = PROJECT_DIR / "outputs" / "feature_comparison"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MODEL_NAME = "sentence-transformers/allenai-specter"

RANDOM_STATE = 42
N_SPLITS = 4

LABELS = ["Biophysics", "Not"]

SIM_COLUMNS = [
    "sim_A1", "sim_A2", "sim_A3",
    "sim_A4", "sim_A5", "sim_A6",
    "sim_B1", "sim_B2", "sim_B3"
]
SIM_COLUMNS_MERGED = [f"{col}_y" for col in SIM_COLUMNS]

# ==================================================
# 2. LOAD EXPERT ANNOTATIONS
# ==================================================

print("=" * 55)
print("1. ЗАГРУЗКА ЭКСПЕРТНОЙ РАЗМЕТКИ")
print("=" * 55)

df = pd.read_excel(
    ANNOTATION_PATH,
    sheet_name="Разметка"
)

df["expert_domain_class"] = (
    df["expert_domain_class"].astype("string").str.strip()
)

train_df = df[
    df["expert_domain_class"].isin(["Core", "Related", "Not"])
].copy()

train_df["binary_class"] = train_df[
    "expert_domain_class"
].map({
    "Core": "Biophysics",
    "Related": "Biophysics",
    "Not": "Not"
})

train_df["topic_id"] = train_df["topic_id"].astype(str)

print("\nЭкспертные классы:")
print(train_df["binary_class"].value_counts())

# ==================================================
# 3. LOAD SIMILARITY SCORES
# ==================================================

print("\n" + "=" * 55)
print("2. ЗАГРУЗКА SIMILARITY SCORES")
print("=" * 55)

if not SIMILARITY_PATH.exists():
    raise FileNotFoundError(
        f"Не найден файл: {SIMILARITY_PATH}"
    )

sim_df = pd.read_csv(SIMILARITY_PATH)

required_columns = ["topic_id"] + SIM_COLUMNS

missing_columns = [
    col for col in required_columns
    if col not in sim_df.columns
]

if missing_columns:
    raise ValueError(
        f"В similarity-файле отсутствуют колонки: {missing_columns}"
    )

sim_df["topic_id"] = sim_df["topic_id"].astype(str)

if sim_df["topic_id"].duplicated().any():
    raise ValueError(
        "В similarity-файле обнаружены повторяющиеся topic_id."
    )

# Проверяем наличие всех экспертных тематик
missing_ids = set(train_df["topic_id"]) - set(sim_df["topic_id"])

if missing_ids:
    print("\nНе найдены следующие topic_id:")
    print(sorted(missing_ids))

    raise ValueError(
        f"Similarity scores отсутствуют для {len(missing_ids)} тем. "
        "Сравнение остановлено."
    )

# Соединяем таблицы
data = train_df.merge(
    sim_df[["topic_id"] + SIM_COLUMNS],
    on="topic_id",
    how="left",
    validate="one_to_one"
)

print("\nФактические столбцы DataFrame:")
print(data.columns.tolist())

print("\nПервые 5 строк:")
print(data.head())

if data[SIM_COLUMNS_MERGED].isna().any().any():
    raise ValueError(
        "В similarity scores обнаружены пропущенные значения."
    )

print("Все экспертные тематики найдены.")
print("Размер объединённой выборки:", len(data))

# ==================================================
# 4. CREATE SPECTER EMBEDDINGS
# ==================================================

print("\n" + "=" * 55)
print("3. СОЗДАНИЕ SPECTER EMBEDDINGS")
print("=" * 55)

model = SentenceTransformer(MODEL_NAME)

texts = data["topic_title"].fillna("").tolist()

X_specter = model.encode(
    texts,
    batch_size=16,
    show_progress_bar=True,
    normalize_embeddings=True,
    convert_to_numpy=True
)

X_similarity = data[
    [f"{col}_y" for col in SIM_COLUMNS]
].to_numpy(dtype=float)

y = data["binary_class"].to_numpy()

print("SPECTER:", X_specter.shape)
print("Similarity:", X_similarity.shape)


# ==================================================
# 5–7. LEAKAGE-SAFE MODEL COMPARISON
# ==================================================

from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.compose import ColumnTransformer

from sklearn.model_selection import StratifiedKFold

cv = StratifiedKFold(
    n_splits=4,
    shuffle=True,
    random_state=RANDOM_STATE
)

class FeatureCombiner(BaseEstimator, TransformerMixin):
    """Стандартизирует similarity и объединяет с SPECTER."""

    def fit(self, X, y=None):
        self.scaler_ = StandardScaler()
        self.scaler_.fit(X[:, 768:])
        return self

    def transform(self, X):
        specter = X[:, :768]
        similarity = self.scaler_.transform(X[:, 768:])

        return np.hstack([
            specter,
            similarity / np.sqrt(9)
        ])


X_A = X_specter
X_B = X_similarity

X_C = np.hstack([
    X_specter,
    X_similarity
])


def make_classifier():
    return LinearSVC(
        C=0.1,
        class_weight="balanced",
        random_state=RANDOM_STATE,
        max_iter=10000
    )


def evaluate_model(name, X, feature_type):

    if feature_type == "specter":
        classifier = make_classifier()

    elif feature_type == "similarity":
        classifier = Pipeline([
            ("scaler", StandardScaler()),
            ("classifier", make_classifier())
        ])

    elif feature_type == "combined":
        classifier = Pipeline([
            ("combiner", FeatureCombiner()),
            ("classifier", make_classifier())
        ])

    else:
        raise ValueError("Неизвестный тип признаков")

    predictions = cross_val_predict(
        classifier,
        X,
        y,
        cv=cv
    )

    accuracy = accuracy_score(y, predictions)

    macro_f1 = f1_score(
        y,
        predictions,
        labels=LABELS,
        average="macro",
        zero_division=0
    )

    precision = precision_score(
        y,
        predictions,
        pos_label="Biophysics",
        zero_division=0
    )

    recall = recall_score(
        y,
        predictions,
        pos_label="Biophysics",
        zero_division=0
    )

    biophysics_f1 = f1_score(
        y,
        predictions,
        pos_label="Biophysics",
        zero_division=0
    )

    cm = confusion_matrix(
        y,
        predictions,
        labels=LABELS
    )

    print(f"\nМОДЕЛЬ {name}")
    print("-" * 40)
    print(f"Accuracy: {accuracy:.3f}")
    print(f"Macro F1: {macro_f1:.3f}")
    print(f"Biophysics Precision: {precision:.3f}")
    print(f"Biophysics Recall: {recall:.3f}")
    print(f"Biophysics F1: {biophysics_f1:.3f}")

    print("\nМатрица ошибок:")
    print(pd.DataFrame(
        cm,
        index=["Actual Biophysics", "Actual Not"],
        columns=["Predicted Biophysics", "Predicted Not"]
    ))

    print("\nОтчёт по классам:")
    print(classification_report(
        y,
        predictions,
        labels=LABELS,
        zero_division=0
    ))

    predictions_df = data[
        ["topic_id", "topic_title", "expert_domain_class"]
    ].copy()

    predictions_df["true_class"] = y
    predictions_df["predicted_class"] = predictions

    predictions_df.to_excel(
        OUTPUT_DIR / f"predictions_{name}.xlsx",
        index=False
    )

    return {
        "model": name,
        "accuracy": accuracy,
        "macro_f1": macro_f1,
        "biophysics_precision": precision,
        "biophysics_recall": recall,
        "biophysics_f1": biophysics_f1
    }


print("\n" + "=" * 55)
print("4. СРАВНЕНИЕ МОДЕЛЕЙ")
print("=" * 55)

result_A = evaluate_model(
    "A_SPECTER",
    X_A,
    "specter"
)

result_B = evaluate_model(
    "B_SIMILARITY",
    X_B,
    "similarity"
)

result_C = evaluate_model(
    "C_COMBINED",
    X_C,
    "combined"
)

# ==================================================
# 8. SAVE COMPARISON
# ==================================================

comparison = pd.DataFrame([
    result_A,
    result_B,
    result_C
])

comparison = comparison.sort_values(
    "macro_f1",
    ascending=False
)

comparison.to_csv(
    OUTPUT_DIR / "model_comparison.csv",
    index=False
)

print("\n" + "=" * 55)
print("ИТОГОВОЕ СРАВНЕНИЕ")
print("=" * 55)

print(comparison.to_string(index=False))

print("\nРезультаты сохранены в:")
print(OUTPUT_DIR)

print("\nЭксперимент завершён.")
