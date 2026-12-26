
from pathlib import Path
import json

import numpy as np
import pandas as pd
import joblib

from sentence_transformers import SentenceTransformer
from sklearn.svm import LinearSVC
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score,
    f1_score,
)

# ==========================================
# 1. Пути и настройки
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parent

ANNOTATION_PATH = (
    PROJECT_DIR.parent / "expert_annotation_pilot_100_updated.xlsx"
)

OUTPUT_DIR = PROJECT_DIR / "outputs" / "expert_model"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MODEL_NAME = "sentence-transformers/allenai-specter"

RANDOM_STATE = 42
C_VALUE = 0.1

CLASSES = ["Core", "Related", "Not", "Uncertain"]


# ==========================================
# 2. Загрузка экспертной разметки
# ==========================================

def load_annotations():

    if not ANNOTATION_PATH.exists():
        raise FileNotFoundError(
            f"Не найден файл экспертной разметки: {ANNOTATION_PATH}"
        )

    df = pd.read_excel(
        ANNOTATION_PATH,
        sheet_name="Разметка"
    )

    df = df[
        df["expert_domain_class"].notna()
    ].copy()

    df["expert_domain_class"] = (
        df["expert_domain_class"].astype(str).str.strip()
    )

    df = df[
        df["expert_domain_class"].isin(CLASSES)
    ].copy()

    df["topic_title"] = (
        df["topic_title"].fillna("").astype(str).str.strip()
    )

    df = df[df["topic_title"] != ""].copy()

    print("\nРаспределение экспертных классов:")
    print(df["expert_domain_class"].value_counts())

    return df.reset_index(drop=True)


# ==========================================
# 3. Получение SPECTER-эмбеддингов
# ==========================================

def create_embeddings(texts):

    print("\nЗагружаем SPECTER...")

    model = SentenceTransformer(MODEL_NAME)

    print("Создаём эмбеддинги...")

    embeddings = model.encode(
        texts,
        batch_size=16,
        show_progress_bar=True,
        normalize_embeddings=True,
        convert_to_numpy=True
    )

    return embeddings


# ==========================================
# 4. Обучение и кросс-валидация
# ==========================================

def evaluate_model(X, y):

    class_counts = pd.Series(y).value_counts()

    min_class_size = class_counts.min()

    if min_class_size < 2:
        raise ValueError(
            "Для кросс-валидации каждый класс должен "
            "содержать минимум 2 примера."
        )

    n_splits = min(4, int(min_class_size))

    print(f"\nКросс-валидация: {n_splits} фолда")

    cv = StratifiedKFold(
        n_splits=n_splits,
        shuffle=True,
        random_state=RANDOM_STATE
    )

    model = LinearSVC(
        C=C_VALUE,
        class_weight="balanced",
        random_state=RANDOM_STATE,
        max_iter=10000
    )

    # Каждый объект предсказывается моделью,
    # которая не обучалась на этом объекте.
    predictions = cross_val_predict(
        model,
        X,
        y,
        cv=cv,
        method="predict"
    )

    print("\nОБЩИЕ МЕТРИКИ")

    print(
        "Accuracy:",
        round(accuracy_score(y, predictions), 3)
    )

    print(
        "Macro F1:",
        round(
            f1_score(
                y,
                predictions,
                average="macro",
                zero_division=0
            ),
            3
        )
    )

    print("\nОТЧЁТ ПО КЛАССАМ")

    report = classification_report(
        y,
        predictions,
        labels=CLASSES,
        zero_division=0,
        output_dict=True
    )

    print(
        classification_report(
            y,
            predictions,
            labels=CLASSES,
            zero_division=0
        )
    )

    matrix = confusion_matrix(
        y,
        predictions,
        labels=CLASSES
    )

    matrix_df = pd.DataFrame(
        matrix,
        index=CLASSES,
        columns=CLASSES
    )

    print("\nМАТРИЦА ОШИБОК")
    print(matrix_df)

    # Сохраняем результаты проверки
    cv_results = pd.DataFrame({
        "topic_title": df["topic_title"],
        "expert_class": y,
        "predicted_class": predictions,
        "correct": predictions == y
    })

    cv_results.to_excel(
        OUTPUT_DIR / "cross_validation_predictions.xlsx",
        index=False
    )

    matrix_df.to_csv(
        OUTPUT_DIR / "confusion_matrix.csv",
        encoding="utf-8-sig"
    )

    with open(
        OUTPUT_DIR / "classification_report.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            report,
            file,
            ensure_ascii=False,
            indent=4
        )

    return model, report


# ==========================================
# 5. Обучение финальной модели на 74 темах
# ==========================================

def train_final_model(X, y):

    model = LinearSVC(
        C=C_VALUE,
        class_weight="balanced",
        random_state=RANDOM_STATE,
        max_iter=10000
    )

    model.fit(X, y)

    model_path = OUTPUT_DIR / "expert_svm_model.joblib"

    joblib.dump(model, model_path)

    print("\nФинальная модель обучена на всей экспертной выборке.")
    print(f"Модель сохранена: {model_path}")

    return model


# ==========================================
# 6. Предсказание для 26 неразмеченных тем
# ==========================================

def predict_unlabeled(df, model):

    unlabeled = pd.read_excel(
        ANNOTATION_PATH,
        sheet_name="Разметка"
    )

    unlabeled = unlabeled[
        unlabeled["expert_domain_class"].isna()
    ].copy()

    if unlabeled.empty:
        print("\nНеразмеченных тематик нет.")
        return

    texts = (
        unlabeled["topic_title"]
        .fillna("")
        .astype(str)
        .tolist()
    )

    embedding_model = SentenceTransformer(MODEL_NAME)

    X_unlabeled = embedding_model.encode(
        texts,
        batch_size=16,
        show_progress_bar=True,
        normalize_embeddings=True,
        convert_to_numpy=True
    )

    predictions = model.predict(X_unlabeled)

    decision_scores = model.decision_function(X_unlabeled)

    if decision_scores.ndim == 1:
        margins = np.abs(decision_scores)
    else:
        sorted_scores = np.sort(decision_scores, axis=1)
        margins = sorted_scores[:, -1] - sorted_scores[:, -2]

    result = unlabeled[
        ["topic_id", "topic_title"]
    ].copy()

    result["predicted_class"] = predictions
    result["decision_margin"] = margins

    result["interpretation"] = np.where(
        margins < 0.2,
        "Низкая уверенность: нужна проверка",
        "Предварительное предсказание"
    )

    result.to_excel(
        OUTPUT_DIR / "unlabeled_predictions.xlsx",
        index=False
    )

    print("\nПредсказания для неразмеченных тематик:")
    print(result[
        ["topic_title", "predicted_class", "decision_margin"]
    ].to_string(index=False))


# ==========================================
# 7. Основной запуск
# ==========================================

if __name__ == "__main__":

    df = load_annotations()

    y = df["expert_domain_class"].to_numpy()

    X = create_embeddings(
        df["topic_title"].tolist()
    )

    print("\nРазмер матрицы эмбеддингов:", X.shape)

    model, report = evaluate_model(X, y)

    final_model = train_final_model(X, y)

    predict_unlabeled(df, final_model)

    print("\nЭксперимент завершён.")
    print("Результаты находятся в outputs/expert_model/")
