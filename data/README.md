# Veri dosyaları

Ham veri depoya eklenmez. Proje kök dizininden şu komut çalıştırıldığında resmi UCI ZIP arşivi indirilir ve içindeki `bank.zip` arşivinden özgün `bank-full.csv` çıkarılır:

```bash
python src/data/download_data.py
```

Dosya `data/raw/bank-full.csv` konumuna yazılır. `data/raw/` altındaki veri dosyaları `.gitignore` ile sürüm kontrolü dışında tutulur. Kaynak: [UCI Bank Marketing, veri kümesi 222](https://archive.ics.uci.edu/dataset/222/bank+marketing).
