"""Download and validate the official UCI Bank Marketing CSV."""

from io import BytesIO
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

UCI_DATASET_ID = 222
DATA_URL = "https://archive.ics.uci.edu/static/public/222/data.csv"
PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_PATH = PROJECT_ROOT / "data" / "raw" / "bank_marketing.csv"
REQUEST_TIMEOUT_SECONDS = 60


def main() -> None:
    # urllib uses Python's default certificate store and verifies HTTPS certificates.
    with urlopen(DATA_URL, timeout=REQUEST_TIMEOUT_SECONDS) as response:
        if response.status != 200:
            raise RuntimeError(f"UCI indirmesi başarısız oldu: HTTP {response.status}")
        raw_bytes = response.read()

    if not raw_bytes:
        raise RuntimeError("UCI kaynağından boş bir yanıt alındı.")

    data = pd.read_csv(BytesIO(raw_bytes))
    if "y" not in data.columns:
        raise RuntimeError("İndirilen dosyada beklenen `y` hedef sütunu bulunamadı.")

    feature_count = len(data.columns) - 1
    if len(data) < 5_000 or feature_count < 10:
        raise RuntimeError(
            "İndirilen veri, ödevin asgari boyut koşulunu karşılamıyor: "
            f"{len(data)} satır, {feature_count} girdi değişkeni."
        )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = OUTPUT_PATH.with_suffix(".csv.part")
    temporary_path.write_bytes(raw_bytes)
    temporary_path.replace(OUTPUT_PATH)

    print(f"UCI veri kümesi: {UCI_DATASET_ID} — Bank Marketing")
    print(f"Boyut: {data.shape[0]:,} satır × {data.shape[1]} sütun")
    print(f"Girdi değişkeni sayısı: {feature_count}")
    print(f"Hedef dağılımı: {data['y'].value_counts(dropna=False).to_dict()}")
    print(f"Eksik hücre sayısı: {int(data.isna().sum().sum()):,}")
    print(f"Dosya konumu: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
