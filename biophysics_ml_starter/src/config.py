
from pathlib import Path

# Корневая папка проекта
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Папка с исходными данными
DATA_DIR = PROJECT_ROOT.parent / "ToMasha" / "ToMasha" / "data"

TOPICS_PATH = DATA_DIR / "raw_topic_data.csv"
CITATIONS_PATH = DATA_DIR / "citational_data.csv"
CLUSTERING_PATH = DATA_DIR / "clustering.csv"

# Основной временной интервал исследования
START_YEAR = 2020
END_YEAR = 2025

# Результаты
OUTPUT_DIR = PROJECT_ROOT / "outputs"
FIGURES_DIR = OUTPUT_DIR / "figures"

CLASSIFICATION_DIR = OUTPUT_DIR / "classification"
TEMPORAL_DIR = OUTPUT_DIR / "temporal_analysis"
STATISTICS_DIR = OUTPUT_DIR / "statistics"

# Текстовые данные
TEXT_COLUMNS = ["topic_title"]

# Модель эмбеддингов
MODEL_NAME = "sentence-transformers/allenai-specter"
BATCH_SIZE = 16

RANDOM_STATE = 42

EXPERT_ANNOTATION_PATH = PROJECT_ROOT.parent / "expert_annotation_pilot_100.xlsx"

