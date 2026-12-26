import pandas as pd

from src.config import (
    TOPICS_PATH,
    EXPERT_ANNOTATION_PATH,
    OUTPUT_DIR
)

SIMILARITY_PATH = (
    OUTPUT_DIR / "classification" / "semantic_similarity.csv"
)

print("=" * 55)
print("1. RAW TOPIC DATA")
print("=" * 55)

topics = pd.read_csv(TOPICS_PATH)

print("Размер:", topics.shape)
print("Столбцы:", topics.columns.tolist())
print("Годы:", sorted(topics["year"].unique()))

print("\n" + "=" * 55)
print("2. SIMILARITY DATA")
print("=" * 55)

similarity = pd.read_csv(SIMILARITY_PATH)

print("Размер:", similarity.shape)
print("Столбцы:", similarity.columns.tolist())

print("\n" + "=" * 55)
print("3. EXPERT ANNOTATION")
print("=" * 55)

expert = pd.read_excel(
    EXPERT_ANNOTATION_PATH,
    sheet_name="Разметка"
)

print("Размер:", expert.shape)
print("Количество topic_id:", expert["topic_id"].nunique())

print("\n" + "=" * 55)
print("4. COVERAGE")
print("=" * 55)

print(
    "Тематик в raw data:",
    topics["topic_id"].nunique()
)

print(
    "Тематик в similarity:",
    similarity["topic_id"].nunique()
)

print(
    "Пересечение similarity и expert:",
    len(
        set(similarity["topic_id"])
        & set(expert["topic_id"])
    )
)

print(
    "Путь к экспертной разметке существует:",
    EXPERT_ANNOTATION_PATH.exists()
)