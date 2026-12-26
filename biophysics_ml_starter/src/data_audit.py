
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "ToMasha" / "ToMasha" / "data"

FILES = {
    "topics": DATA_DIR / "raw_topic_data.csv",
    "citations": DATA_DIR / "citational_data.csv",
    "clustering": DATA_DIR / "clustering.csv",
}

KEYS = {
    "topics": ["topic_id", "year"],
    "citations": ["topic_id", "year"],
    "clustering": ["topic_id"],
}


def audit_dataset(name, path):
    print("\n" + "=" * 70)
    print(f"DATASET: {name}")
    print("=" * 70)

    df = pd.read_csv(path, low_memory=False)

    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns)}")
    print(f"Unique topics: {df['topic_id'].nunique():,}")

    print("\nMissing values:")
    print(df.isna().sum().to_string())

    key = KEYS[name]
    duplicates = df.duplicated(subset=key).sum()
    print(f"\nDuplicate records by {key}: {duplicates:,}")

    if "year" in df.columns:
        print("\nYears:")
        print(df["year"].value_counts(dropna=False).sort_index().to_string())

    if name == "topics":
        print("\nBiomedicine distribution:")
        print(df["biomedicine"].value_counts(dropna=False).to_string())

        print("\nProminence ranges:")
        print(df[["topic_prominence", "cluster_prominence"]].describe().to_string())

    if name == "citations":
        print("\nCitation metrics:")
        print(df[["scholarly_output", "fwci"]].describe().to_string())

    return df


def main():
    print("MAGIC BALL — FULL DATA AUDIT")
    print(f"Project root: {ROOT}")

    datasets = {}

    for name, path in FILES.items():
        if not path.exists():
            print(f"\nFILE NOT FOUND: {path}")
            return
        datasets[name] = audit_dataset(name, path)

    print("\n" + "=" * 70)
    print("ID CONSISTENCY CHECK")
    print("=" * 70)

    topic_ids = set(datasets["topics"]["topic_id"])
    
    for name in ["citations", "clustering"]:
        ids = set(datasets[name]["topic_id"])
        print(f"\n{name}:")
        print(f"IDs in dataset: {len(ids):,}")
        print(f"IDs absent from topics: {len(ids - topic_ids):,}")
        print(f"IDs absent from {name}: {len(topic_ids - ids):,}")

    print("\nAUDIT FINISHED")


if __name__ == "__main__":
    main()

print("FULL AUDIT VERSION 2")