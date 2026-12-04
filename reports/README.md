# Analiz çıktıları

- `figures/`: notebook'ların ürettiği EDA, model karşılaştırması, eğri ve hata analizi grafikleri.
- `tables/`: veri kalitesi, eğitim/test özeti, CV, ablasyon, öğrenme/doğrulama eğrisi ve hata tabloları.
- Eşik deneyi çıktıları `tables/pruning_search.csv`, `tables/threshold_tuning_cv.csv` ve `tables/threshold_test_comparison.csv` dosyalarındadır; `figures/threshold_tuning_cv.png` eğitim dönemindeki eşik-metrik değiş tokuşunu gösterir.
- `build_report.py`: güncel CSV sonuçlarını ve şekilleri okuyarak PDF rapor taslağı oluşturan betik. PDF teslim dosyası bu çalışmanın kapsamı dışındadır; bu nedenle burada üretilmemiştir.

Notebook'ları çalıştırdıktan sonra tablolar, şekiller ve rapor betiği aynı analiz çalıştırmasının sonuçlarını kullanır. Rapor taslağındaki kapak bilgileri ve AI beyanı teslim öncesi kullanıcı tarafından doğrulanmalıdır.
