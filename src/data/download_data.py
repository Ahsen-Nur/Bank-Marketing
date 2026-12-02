"""Download the original full Bank Marketing CSV from the official UCI archive."""

from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import BadZipFile, ZipFile

import pandas as pd

UCI_DATASET_ID = 222
ARCHIVE_URL = "https://archive.ics.uci.edu/static/public/222/bank+marketing.zip"
PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_PATH = PROJECT_ROOT / "data" / "raw" / "bank-full.csv"
REQUEST_TIMEOUT_SECONDS = 60


def main() -> None:
    # urllib uses Python's default certificate store and verifies HTTPS certificates.
    with urlopen(ARCHIVE_URL, timeout=REQUEST_TIMEOUT_SECONDS) as response:
        if response.status != 200:
            raise RuntimeError(f"UCI indirmesi başarısız oldu: HTTP {response.status}")
        archive_bytes = response.read()

    try:
        with ZipFile(BytesIO(archive_bytes)) as outer_archive:
            bank_archive_bytes = outer_archive.read("bank.zip")
        with ZipFile(BytesIO(bank_archive_bytes)) as bank_archive:
            csv_bytes = bank_archive.read("bank-full.csv")
    except (BadZipFile, KeyError) as exc:
        raise RuntimeError("UCI arşivinde beklenen bank.zip/bank-full.csv bulunamadı.") from exc

    data = pd.read_csv(BytesIO(csv_bytes), sep=";")
    if "y" not in data.columns:
        raise RuntimeError("İndirilen dosyada beklenen `y` hedef sütunu bulunamadı.")
    if len(data) < 5_000 or len(data.columns) - 1 < 10:
        raise RuntimeError(
            "İndirilen veri, ödevin asgari boyut koşulunu karşılamıyor: "
            f"{len(data)} satır, {len(data.columns) - 1} girdi değişkeni."
        )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = OUTPUT_PATH.with_suffix(".csv.part")
    temporary_path.write_bytes(csv_bytes)
    temporary_path.replace(OUTPUT_PATH)

    print(f"UCI veri kümesi: {UCI_DATASET_ID} — Bank Marketing, özgün bank-full.csv")
    print(f"Boyut: {data.shape[0]:,} satır × {data.shape[1]} sütun")
    print(f"Girdi değişkeni sayısı: {len(data.columns) - 1}")
    print(f"Hedef dağılımı: {data['y'].value_counts(dropna=False).to_dict()}")
    print(f"Eksik hücre sayısı: {int(data.isna().sum().sum()):,}")
    print(f"Dosya konumu: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
