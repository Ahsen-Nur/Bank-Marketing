"""Download the official UCI Bank Marketing dataset to the local raw-data folder."""

from pathlib import Path

import pandas as pd
from ucimlrepo import fetch_ucirepo

UCI_DATASET_ID = 222
PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_PATH = PROJECT_ROOT / "data" / "raw" / "bank_marketing.csv"


def main() -> None:
    dataset = fetch_ucirepo(id=UCI_DATASET_ID)
    features = dataset.data.features
    target = dataset.data.targets

    if features is None or target is None:
        raise RuntimeError("UCI yanıtında özellikler veya hedef değişken bulunamadı.")
    if features.shape[0] < 5_000 or features.shape[1] < 10:
        raise RuntimeError(
            "İndirilen veri, ödevin asgari boyut koşulunu karşılamıyor: "
            f"{features.shape[0]} satır, {features.shape[1]} girdi değişkeni."
        )
    if target.shape[1] != 1:
        raise RuntimeError(
            f"Tek hedef değişken bekleniyordu; bulunan hedef sayısı: {target.shape[1]}"
        )

    data = pd.concat([features.reset_index(drop=True), target.reset_index(drop=True)], axis=1)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(OUTPUT_PATH, index=False)

    print(f"İndirilen veri boyutu: {data.shape[0]:,} satır × {data.shape[1]} sütun")
    print(f"Hedef değişken: {target.columns[0]}")
    print(f"Dosya konumu: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
