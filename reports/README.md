# Analiz çıktıları

- `figures/`: notebook'ların ürettiği EDA, model karşılaştırması, eğri ve hata analizi grafikleri.
- `tables/`: veri kalitesi, tahmin alanı envanteri, eğitim/test özeti, CV, ablasyon, öğrenme/doğrulama eğrisi, eşik karşılaştırması ve hata tabloları.
- `tables/experiment_outcomes.csv`: her deneyin ölçülen yönünü, büyüklüğünü ve teknik yorumunu özetler.
- `tables/eda_interpretation.md` ve `tables/technical_interpretation.md`: notebook çıktılarından üretilen dinamik yorum özetleri.
- [`experiment_findings.md`](experiment_findings.md): deneyler arasındaki artış, düşüş ve etkisiz sonuçların gerekçeli değerlendirmesi.
- [`related_work_review.md`](related_work_review.md): paylaşılan Kaggle, Hugging Face ve GitHub çalışmalarının veri/yöntem karşılaştırması.
- `build_report.py`: tablolar ve grafiklerden PDF rapor taslağı oluşturan betik. PDF teslim dosyası kapsam dışında tutulduğundan bu revizyonda çalıştırılmamıştır.

Notebook'lar yeniden çalıştırıldığında hücre çıktıları notebook dosyalarına, tablolar `tables/` altına ve görseller `figures/` altına kaydedilir. Böylece depoda kod ile çalıştırılmış bulgular birlikte incelenebilir.
