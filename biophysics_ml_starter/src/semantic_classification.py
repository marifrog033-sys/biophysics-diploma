
import numpy as np
import pandas as pd

from src.config import CLASSIFICATION_DIR, RANDOM_STATE
from src.data_loader import load_data, prepare_research_data
from src.embeddings import create_embeddings
from src.biophysics_taxonomy import TAXONOMY, ANCHORS


def get_stable_topics(data):
    """Исключает тематики, у которых менялось название."""
    title_counts = data.groupby("topic_id")["topic_title"].nunique()
    conflict_ids = title_counts[title_counts > 1]

    conflicts = data[
        data["topic_id"].isin(conflict_ids.index)
    ][["topic_id", "topic_title", "year"]].drop_duplicates()

    stable_topics = (
        data[~data["topic_id"].isin(conflict_ids.index)]
        .sort_values("year")
        .drop_duplicates("topic_id")
        [["topic_id", "topic_title"]]
        .reset_index(drop=True)
    )

    return stable_topics, conflicts


def calculate_similarity(sample_size=300, random_state=RANDOM_STATE):
    """
    Рассчитывает сходство тематик с несколькими эталонами
    каждого направления биофизики.
    """
    data = prepare_research_data(load_data())
    topics, conflicts = get_stable_topics(data)

    print(f"\nСтабильных тематик: {len(topics):,}")
    print(
        "Исключено тематик со сменой названия:",
        conflicts["topic_id"].nunique()
    )

    if sample_size is not None:
        topics = topics.sample(
            n=min(sample_size, len(topics)),
            random_state=random_state,
        ).reset_index(drop=True)

    print(f"Тематик для анализа: {len(topics):,}")

    direction_ids = list(TAXONOMY.keys())

    # Формируем общий список эталонов и сохраняем их принадлежность
    anchor_texts = []
    anchor_directions = []

    for direction in direction_ids:
        for anchor in ANCHORS[direction]:
            anchor_texts.append(anchor)
            anchor_directions.append(direction)

    print(f"\nКоличество семантических эталонов: {len(anchor_texts)}")

    # Получаем эмбеддинги
    print("\nПолучение эмбеддингов тематик...")
    topic_embeddings = create_embeddings(
        topics["topic_title"].tolist()
    )

    print("\nПолучение эмбеддингов эталонов...")
    anchor_embeddings = create_embeddings(anchor_texts)

    # Матрица: тематики × эталоны
    similarity_matrix = topic_embeddings @ anchor_embeddings.T

    # Сохраняем максимальное сходство внутри каждого направления
    results = topics.copy()

    for direction in direction_ids:
        indices = [
            i for i, d in enumerate(anchor_directions)
            if d == direction
        ]

        direction_scores = similarity_matrix[:, indices]

        results[f"sim_{direction}"] = direction_scores.max(axis=1)

    similarity_columns = [
        f"sim_{direction}" for direction in direction_ids
    ]

    results["max_similarity"] = results[similarity_columns].max(axis=1)

    results["best_direction"] = (
        results[similarity_columns]
        .idxmax(axis=1)
        .str.replace("sim_", "", regex=False)
    )

    # Разница между первым и вторым направлением
    sorted_scores = np.sort(
        results[similarity_columns].to_numpy(),
        axis=1
    )

    results["similarity_margin"] = (
        sorted_scores[:, -1] - sorted_scores[:, -2]
    )

    # Сохраняем результаты
    CLASSIFICATION_DIR.mkdir(parents=True, exist_ok=True)

    output_path = CLASSIFICATION_DIR / "semantic_similarity.csv"
    conflicts_path = CLASSIFICATION_DIR / "title_conflicts.csv"

    results.to_csv(output_path, index=False)
    conflicts.to_csv(conflicts_path, index=False)

    print("\nАнализ завершён.")
    print("Размер матрицы сходства:", similarity_matrix.shape)
    print(f"Результаты: {output_path}")
    print(f"Конфликтующие названия: {conflicts_path}")

    print("\nРаспределение наиболее близких направлений:")
    print(results["best_direction"].value_counts())

    print("\nСтатистика сходства:")
    print(results["max_similarity"].describe())

    print("\nРазница между первым и вторым направлением:")
    print(results["similarity_margin"].describe())

    return results


if __name__ == "__main__":
    calculate_similarity(sample_size=None)