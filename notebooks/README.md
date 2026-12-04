# Analiz notebook'ları

Notebook'ları proje kök dizininden belirtilen sırayla çalıştırın. İlk çalıştırmadan önce `python src/data/download_data.py` komutuyla UCI'den veri dosyasını indirin.

1. `01_data_audit.ipynb`: veri yapısı ve kalitesi, hedef dağılımı, eğitim/test sınırı ve eğitim verisine dayalı EDA tabloları ile şekilleri üretir.
2. `02_modeling_experiments.ipynb`: zaman sıralı CV ile Dummy referansını ve dört sınıflandırıcıyı karşılaştırır; hiperparametre doğrulama eğrisi, ablasyon, öğrenme eğrisi, nihai test ölçümleri ve hata incelemesini üretir.

Her iki notebook da çıktıları kendi hücrelerinde gösterir ve `reports/tables/` ile `reports/figures/` altına kaydeder. Rastgelelik tohumu 42 olarak sabitlenmiştir. Ham veri Git'e eklenmez.
