
import pandas as pd

from src.config import (
    TOPICS_PATH,
    START_YEAR,
    END_YEAR,
    TEXT_COLUMNS,
)

REQUIRED_COLUMNS = [
    "topic_id",
    "topic_title",
    "year",
    "topic_prominence",
]

TEXT_CANDIDATES = [
    "topic_title",
    "title",
    "topic",
    "name",
    "label",
    "abstract",
    "description",
    "text",
    "keywords",
]


def load_data(path=TOPICS_PATH):
    if not path.exists():
        raise FileNotFoundError(f"Не найден файл: {path}")

    df = pd.read_csv(path)

    if df.empty:
        raise ValueError("CSV загружен, но в нём нет строк.")

    missing = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"В исходном файле отсутствуют обязательные столбцы: {missing}"
        )

    print(f"Загружено строк: {len(df):,}")
    print(f"Уникальных тематик: {df['topic_id'].nunique():,}")

    return df


def prepare_research_data(df):
    data = df.copy()

    data["year"] = pd.to_numeric(
        data["year"],
        errors="coerce",
    )

    data = data[
        data["year"].between(START_YEAR, END_YEAR)
    ].copy()

    if data.empty:
        raise ValueError(
            f"Нет данных за период {START_YEAR}–{END_YEAR}"
        )

    duplicates = data.duplicated(
        subset=["topic_id", "year"]
    ).sum()

    if duplicates:
        raise ValueError(
            f"Обнаружено дубликатов topic_id + year: {duplicates}"
        )

    title_counts = (
        data.groupby("topic_id")["topic_title"]
        .nunique()
    )

    changed_titles = title_counts[title_counts > 1]

    print(f"\nПериод исследования: {START_YEAR}–{END_YEAR}")
    print(f"Строк за выбранный период: {len(data):,}")
    print(f"Уникальных тематик: {data['topic_id'].nunique():,}")
    print(f"Дубликатов topic_id + year: {duplicates}")
    print(f"Тематик со сменой названия: {len(changed_titles)}")

    if not changed_titles.empty:
        print("\nТематики со сменой названия:")
        print(changed_titles)

    return data


def build_texts(df):
    columns = TEXT_COLUMNS or [
        col for col in TEXT_CANDIDATES
        if col in df.columns
    ]

    missing = [
        col for col in columns
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Отсутствуют текстовые столбцы: {missing}"
        )

    text = (
        df[columns]
        .fillna("")
        .astype(str)
        .agg(" ".join, axis=1)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )

    valid_mask = text.ne("")

    clean_df = (
        df.loc[valid_mask]
        .copy()
        .reset_index(drop=True)
    )

    clean_texts = text.loc[valid_mask].tolist()

    if not clean_texts:
        raise ValueError("Не осталось непустых текстов.")

    print(f"Используемые столбцы: {columns}")
    print(f"Тематик с непустыми названиями: {len(clean_texts):,}")

    return clean_df, clean_texts
