# Analiz çıktıları

- `figures/`: notebook'ların ürettiği EDA, model karşılaştırması, eğri ve hata analizi grafikleri.
- `tables/`: veri kalitesi, tahmin alanı envanteri, eğitim/test özeti, CV, ablasyon, öğrenme/doğrulama eğrisi, eşik karşılaştırması ve hata tabloları.
- `tables/experiment_outcomes.csv`: her deneyin ölçülen yönünü, büyüklüğünü ve teknik yorumunu özetler.
- `notebooks/01_data_audit.ipynb`, veri kalitesi, tahmin alanı envanteri, eğitim/test özeti, eğitim EDA tablolarını ve EDA grafiklerini üretir.
- `notebooks/02_modeling_experiments.ipynb`, CV/ablasyon/eşik tablolarını, `test_confusion_matrix.csv`, `test_error_numeric_summary.csv`, test hata analizini ve model grafikleri üretir.
- PDF rapor betiğinin kullandığı şekil ve tablo girdileri bu iki notebook'un çalıştırılmasıyla üretilir. Tarihsel, üretilmeyen `missing_values.csv`, `numeric_summary.csv`, `unknown_categories.csv` ve `test_contact_unknown_by_error.csv` dosyaları kaldırılmıştır.
- `tables/eda_interpretation.md` ve `tables/technical_interpretation.md`: notebook çıktılarından üretilen dinamik yorum özetleri.
- [`experiment_findings.md`](experiment_findings.md): deneyler arasındaki artış, düşüş ve etkisiz sonuçların gerekçeli değerlendirmesi.
- [`project_differences.md`](project_differences.md): ilgili çalışmaların genel örüntüsü karşısında projenin yöntemsel farkları ve kaynakça.
- `build_report.py`: tablolar ve grafiklerden Türkçe PDF raporu üretir. Çalıştırmadan önce `STUDENT_NAME` ve `STUDENT_NUMBER` ortam değişkenlerini tanımlayın; örneğin `STUDENT_NAME="Ad Soyad" STUDENT_NUMBER="123456789" python reports/build_report.py`. PDF, kişisel teslim çıktısı olarak `output/pdf/` altına yazılır ve `.gitignore` ile depoya alınmaz.

Notebook'lar yeniden çalıştırıldığında hücre çıktıları notebook dosyalarına, tablolar `tables/` altına ve görseller `figures/` altına kaydedilir. Böylece depoda kod ile çalıştırılmış bulgular birlikte incelenebilir.
