
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "ToMasha" / "ToMasha" / "data"

topics = pd.read_csv(DATA_DIR / "raw_topic_data.csv")
citations = pd.read_csv(DATA_DIR / "citational_data.csv")
clustering = pd.read_csv(DATA_DIR / "clustering.csv")

print("MAGIC BALL — DATA VALIDATION")

# 1. Пропуски по годам
print("\n1. MISSING VALUES BY YEAR")

cols = [
    "cluster_id",
    "cluster_title",
    "cluster_prominence",
    "biomedicine",
]

for col in cols:
    print(f"\n{col}:")
    print(topics.groupby("year")[col].apply(
        lambda x: x.isna().sum()
    ).to_string())

# 2. Совпадение названий внутри основного набора
print("\n2. TOPIC TITLE CONSISTENCY")

title_counts = topics.groupby("topic_id")["topic_title"].nunique()
print("Topics with multiple titles:", (title_counts > 1).sum())

# 3. Сопоставление названий между таблицами
print("\n3. TITLE MATCHING")

base_titles = topics.groupby("topic_id")["topic_title"].first()

for name, df in [
    ("citations", citations),
    ("clustering", clustering),
]:
    merged = df[["topic_id", "topic_title"]].merge(
        base_titles.rename("base_title"),
        on="topic_id",
        how="left",
    )

    mismatches = (
        merged["topic_title"] != merged["base_title"]
    ).sum()

    print(f"{name}: title mismatches = {mismatches}")

# 4. Совпадение пропусков в четырёх столбцах
print("\n4. MISSING PATTERN")

missing = topics[cols].isna()
print("All four missing simultaneously:",
      missing.all(axis=1).sum())
print("Partial missing:",
      (missing.any(axis=1) & ~missing.all(axis=1)).sum())

print("\n5. TOPICS WITH MULTIPLE TITLES")

problem_ids = title_counts[title_counts > 1].index

for topic_id in problem_ids:
    print(f"\nTopic ID: {topic_id}")
    print(
        topics.loc[
            topics["topic_id"] == topic_id,
            ["topic_id", "topic_title", "year"]
        ].sort_values("year").to_string(index=False)
    )
    
print("\n6. TOPIC ID TITLE CHANGES BY YEAR")

title_changes = (
    topics.sort_values(["topic_id", "year"])
    .groupby("topic_id")
    .agg(
        title_count=("topic_title", "nunique"),
        first_title=("topic_title", "first"),
        last_title=("topic_title", "last"),
        first_year=("year", "min"),
        last_year=("year", "max"),
    )
    .query("title_count > 1")
)

print(f"Topics with title changes: {len(title_changes)}")
print(title_changes.to_string())

print("\nVALIDATION FINISHED")
