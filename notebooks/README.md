# Analiz defterleri

1. `01_data_audit.ipynb`: UCI'den indirilen özgün `bank-full.csv` dosyasını inceler; veri kalitesi, hedef dağılımı, EDA grafikleri ve tarih sıralı eğitim/test sınırını üretir.
2. `02_modeling_experiments.ipynb`: eğitim bölümü içinde zaman sıralı CV ile Dummy referansı ve dört modeli karşılaştırır; Random Forest karmaşıklık eğrisi, ablasyon, öğrenme eğrisi ve son test/hata analizini üretir.

Proje kök dizininden önce `python src/data/download_data.py` çalıştırılmalıdır. Notebook'lardaki dönüşümler sklearn Pipeline içinde tanımlıdır ve rastgelelik tohumu 42'dir. Ham veri repoya eklenmez.
