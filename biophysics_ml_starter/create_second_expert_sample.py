
import pandas as pd
import numpy as np

from src.config import (
    EXPERT_ANNOTATION_PATH,
    OUTPUT_DIR,
)

# ==================================================
# 1. SETTINGS
# ==================================================

SIMILARITY_PATH = (
    OUTPUT_DIR / "classification" / "semantic_similarity.csv"
)

OUTPUT_PATH = OUTPUT_DIR / "expert_annotation_pilot_100_second.xlsx"

RANDOM_STATE = 42
UNSTABLE_TOPIC_IDS = {"47480"}

SIM_COLUMNS = [
    "sim_A1", "sim_A2", "sim_A3",
    "sim_A4", "sim_A5", "sim_A6",
    "sim_B1", "sim_B2", "sim_B3"
]

EXPERT_COLUMNS = [
    "expert_domain_class",
    "expert_main_direction",
    "expert_secondary_directions",
    "physical_component",
    "biological_object",
    "research_role",
    "review_status",
    "expert_comment"
]


def normalize_id(value):
    """Приводит topic_id к единому строковому формату."""
    if pd.isna(value):
        return None

    value = str(value).strip()

    if value.endswith(".0"):
        value = value[:-2]

    return value


# ==================================================
# 2. LOAD DATA
# ==================================================

print("=" * 55)
print("1. ЗАГРУЗКА ДАННЫХ")
print("=" * 55)

if not SIMILARITY_PATH.exists():
    raise FileNotFoundError(
        f"Не найден файл: {SIMILARITY_PATH}"
    )

if not EXPERT_ANNOTATION_PATH.exists():
    raise FileNotFoundError(
        f"Не найден файл экспертной разметки: "
        f"{EXPERT_ANNOTATION_PATH}"
    )

similarity = pd.read_csv(
    SIMILARITY_PATH,
    dtype={"topic_id": str}
)

expert = pd.read_excel(
    EXPERT_ANNOTATION_PATH,
    sheet_name="Разметка"
)

instructions = pd.read_excel(
    EXPERT_ANNOTATION_PATH,
    sheet_name="Инструкция"
)

similarity["topic_id"] = similarity["topic_id"].apply(
    normalize_id
)

expert["topic_id"] = expert["topic_id"].apply(
    normalize_id
)

required_columns = [
    "topic_id",
    "topic_title",
    "max_similarity",
    "similarity_margin",
    "best_direction"
] + SIM_COLUMNS

missing = [
    col for col in required_columns
    if col not in similarity.columns
]

if missing:
    raise ValueError(
        f"В similarity-файле отсутствуют колонки: {missing}"
    )

if similarity["topic_id"].duplicated().any():
    raise ValueError("Обнаружены повторяющиеся topic_id.")

if similarity[required_columns].isna().any().any():
    raise ValueError(
        "В обязательных полях similarity обнаружены пропуски."
    )

print("Тематик в similarity:", len(similarity))
print("Ранее размеченных тематик:", expert["topic_id"].nunique())


# ==================================================
# 3. EXCLUDE PREVIOUSLY ANNOTATED TOPICS
# ==================================================

print("\n" + "=" * 55)
print("2. ИСКЛЮЧЕНИЕ УЖЕ РАЗМЕЧЕННЫХ ТЕМ")
print("=" * 55)

excluded_ids = (
    set(expert["topic_id"].dropna())
    | UNSTABLE_TOPIC_IDS
)

eligible = similarity[
    ~similarity["topic_id"].isin(excluded_ids)
].copy()

eligible["max_similarity"] = pd.to_numeric(
    eligible["max_similarity"]
)

eligible["similarity_margin"] = pd.to_numeric(
    eligible["similarity_margin"]
)

print("Исключено ID:", len(excluded_ids))
print("Доступно для отбора:", len(eligible))


# ==================================================
# 4. STRATIFIED SELECTION
# ==================================================

print("\n" + "=" * 55)
print("3. ФОРМИРОВАНИЕ ВЫБОРКИ")
print("=" * 55)

selected = []

# HIGH: максимальная семантическая близость
high = eligible.nlargest(
    30, "max_similarity"
).copy()

high["sampling_group"] = "High similarity"
selected.append(high)

remaining = eligible[
    ~eligible["topic_id"].isin(high["topic_id"])
].copy()

# LOW: минимальная семантическая близость
low = remaining.nsmallest(
    20, "max_similarity"
).copy()

low["sampling_group"] = "Low similarity"
selected.append(low)

remaining = remaining[
    ~remaining["topic_id"].isin(low["topic_id"])
].copy()

# BORDERLINE: минимальная разница между двумя
# наиболее близкими направлениями
borderline = remaining.nsmallest(
    30, "similarity_margin"
).copy()

borderline["sampling_group"] = "Borderline"
selected.append(borderline)

remaining = remaining[
    ~remaining["topic_id"].isin(borderline["topic_id"])
].copy()

# RANDOM: случайная выборка из оставшихся
random_sample = remaining.sample(
    n=20,
    random_state=RANDOM_STATE
).copy()

random_sample["sampling_group"] = "Random"
selected.append(random_sample)

result = pd.concat(
    selected,
    ignore_index=True
)

if len(result) != 100:
    raise ValueError(
        f"Получено {len(result)} тематик вместо 100."
    )

if result["topic_id"].nunique() != 100:
    raise ValueError("В выборке обнаружены повторные topic_id.")

if result["topic_id"].isin(excluded_ids).any():
    raise ValueError("В выборку попали исключённые тематики.")

# Перемешиваем строки, чтобы группы не шли блоками
result = result.sample(
    frac=1,
    random_state=RANDOM_STATE
).reset_index(drop=True)

print("\nРаспределение групп:")
print(result["sampling_group"].value_counts())


# ==================================================
# 5. PREPARE EXPERT ANNOTATION SHEET
# ==================================================

print("\n" + "=" * 55)
print("4. ПОДГОТОВКА ЭКСПЕРТНОЙ РАЗМЕТКИ")
print("=" * 55)

annotation_columns = [
    "topic_id",
    "topic_title",
    "sampling_group",
    *SIM_COLUMNS,
    "max_similarity",
    "best_direction",
    "similarity_margin",
    *EXPERT_COLUMNS
]

for col in EXPERT_COLUMNS:
    result[col] = np.nan

result["review_status"] = "не размечено"

result = result[annotation_columns]


# ==================================================
# 6. CREATE SUMMARY
# ==================================================

summary_rows = []

for group, group_df in result.groupby("sampling_group"):

    summary_rows.append({
        "Группа": group,
        "Количество": len(group_df),
        "Минимальное сходство": group_df[
            "max_similarity"
        ].min(),
        "Медианное сходство": group_df[
            "max_similarity"
        ].median(),
        "Максимальное сходство": group_df[
            "max_similarity"
        ].max(),
        "Минимальный margin": group_df[
            "similarity_margin"
        ].min(),
        "Медианный margin": group_df[
            "similarity_margin"
        ].median(),
        "Максимальный margin": group_df[
            "similarity_margin"
        ].max()
    })

summary = pd.DataFrame(summary_rows)


# ==================================================
# 7. SAVE EXCEL
# ==================================================

print("\n" + "=" * 55)
print("5. СОХРАНЕНИЕ РЕЗУЛЬТАТОВ")
print("=" * 55)

OUTPUT_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

with pd.ExcelWriter(
    OUTPUT_PATH,
    engine="openpyxl"
) as writer:

    result.to_excel(
        writer,
        sheet_name="Разметка",
        index=False
    )

    instructions.to_excel(
        writer,
        sheet_name="Инструкция",
        index=False
    )

    summary.to_excel(
        writer,
        sheet_name="Сводка",
        index=False
    )

print("\nИТОГОВАЯ ВЫБОРКА:")
print(summary.to_string(index=False))

print("\nВсего тематик:", len(result))
print("Уникальных topic_id:", result["topic_id"].nunique())
print("Файл сохранён:")
print(OUTPUT_PATH)

print("\nОтбор завершён успешно.")
