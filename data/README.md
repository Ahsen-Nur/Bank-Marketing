# Veri dosyaları

Ham veri Git'e eklenmez. Resmî UCI arşivinden özgün `bank-full.csv` dosyasını indirmek için proje kök dizininde:

```bash
python src/data/download_data.py
```

Dosya `data/raw/bank-full.csv` konumuna yazılır. İndirici, UCI arşivindeki `bank.zip` içinden `bank-full.csv` dosyasını çıkarır; daha sonra oluşan veri dosyası repo `.gitignore` tarafından dışlanır.
