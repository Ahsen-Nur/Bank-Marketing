# Bank Marketing — BYM447 Makine Öğrenmesi Projesi

Bu depo, UCI Bank Marketing verisinde vadeli mevduat aboneliğini sınıflandırmak için hazırlanan analiz akışını içerir. Veri edinme betiği, iki notebook ve analiz çıktıları proje kökünde çalıştırılmak üzere düzenlenmiştir.

## Problem ve tahmin anı

Amaç, müşterinin mevcut telefon görüşmesi tamamlandığında vadeli mevduata abone olup olmadığını (`y`) tahmin etmektir. UCI veri sözlüğünde `duration` mevcut görüşmenin süresidir ve arama bittikten sonra bilinir; bu nedenle modele alınmaz. `campaign` değişkeni son görüşmeyi de içerdiğinden, özellik hattı bu sayıdan bir çıkararak tahmin anından önce tamamlanmış görüşme sayısını temsil eder. `contact`, `day` ve `month` planlanan mevcut temasın önceden bilinen koşulları olarak kullanılır.

## Veri kaynağı

- Veri kümesi: [UCI Machine Learning Repository — Bank Marketing](https://archive.ics.uci.edu/dataset/222/bank+marketing), kayıt kimliği 222.
- Kaynak arşiv: `https://archive.ics.uci.edu/static/public/222/bank+marketing.zip`.
- Kullanılan dosya: arşivden çıkarılan özgün `bank-full.csv` (45.211 gözlem, 16 girdi değişkeni ve hedef `y`).
- Sayısal ve kategorik değişkenler birlikte yer alır. Hedef sınıfı `yes` 5.289 (%11,70), `no` 39.922 (%88,30) kayıttır.
- CSV'de boş hücre bulunmaz. `unknown` değerleri ayrı kategorilerdir; `pdays=-1` önceki kampanyada temas olmadığını belirten özel koddur.
- Ham veri depoya eklenmez. `python src/data/download_data.py` ile UCI arşivinden `data/raw/bank-full.csv` oluşturulur.

## Değerlendirme tasarımı

UCI, tam veri dosyasındaki kayıtların tarih sırasına göre düzenlendiğini bildirir. Dosyada tam tarih ve yıl bulunmadığından gerçek zaman damgası yeniden oluşturulamaz. Analiz, kaynak sırasını koruyup yaklaşık %80 noktasına en yakın ay bloğu başlangıcından eğitim/test ayrımı yapar. Test dönemindeki hedef oranı eğitimden farklı olabileceği için bu fark performans yorumunda ayrıca raporlanır. Model seçimi ve ablasyon yalnızca eğitim dilimindeki dört bölmeli `TimeSeriesSplit` ile yapılır; test dilimi nihai değerlendirmeye ayrılır.

Birincil sıralama ölçütü Average Precision'dır. Sınıf dengesizliği nedeniyle doğruluk tek başına yeterli değildir; ROC-AUC, dengeli doğruluk, precision, recall ve F1 tamamlayıcı ölçütler olarak raporlanır. Sonuçlar yeni banka kampanyalarına doğrudan genellenebilir kabul edilmez.

## Çalıştırma sırası

Python 3.11 veya üstü önerilir.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/data/download_data.py
jupyter lab
```

Notebook'ları sırayla çalıştırın:

1. `notebooks/01_data_audit.ipynb`: veri denetimi, eğitim/test sınırı ve yalnız eğitim bölümünde EDA.
2. `notebooks/02_modeling_experiments.ipynb`: ön işleme hattı, referans ve dört model, CV, doğrulama/öğrenme eğrileri, ablasyon ve nihai test hata analizi.

Notebook çalıştırmaları tablo ve şekilleri `reports/tables/` ile `reports/figures/` altına yazar. Ham veri `.gitignore` tarafından dışlanır.

## Tekrarlanabilirlik

Rastgelelik tohumu 42'dir. Dönüşüm parametreleri pipeline içinde her eğitim katında öğrenilir. `requirements.txt` asgari kütüphane sürümlerini belirtir; farklı ortamlar arasında birebir aynı sonuç gerektiğinde Python ve paket sürümleri de kilitlenmelidir. Notebook çıktıları, kodun son çalıştırmasına ait olmalıdır.

## İlgili hazır çözümlerden farkı

Paylaşılan beş Kaggle notebook'u 41.188 satırlı, `day_of_week` ve makroekonomik alanlar içeren `bank-additional` türevini kullanıyor; bu proje 45.211 satırlı özgün `bank-full.csv` sürümünü inceliyor. Bu nedenle kaynak çalışmaların metrikleriyle sayısal model üstünlüğü kıyası yapılmıyor. Kaggle örneklerinden biri de kronolojik dış test kullandığından, bu tasarım tek başına özgün katkı olarak sunulmuyor.

Projenin farkı, mevcut temas başlamadan önceki tahmin senaryosunu açıkça tanımlaması (`duration` çıkarılır, `campaign-1` kullanılır), model seçimini eğitim verisinde zaman sıralı CV ile yapması, AP'yi birincil metrik olarak raporlaması ve ablasyon ile dönemsel test hatası analizlerini aynı akışta birleştirmesidir. Bu, yeni algoritma veya nedensel etki iddiası değildir. Hücre bazlı karşılaştırma ve kaynak sınırlamaları için [`reports/related_work_review.md`](reports/related_work_review.md) dosyasına bakın.

Model iyileştirme denemesinde 12 derinlik/yaprak büyüklüğü birleşimi aynı zaman sıralı CV ile tarandı; en iyi birleşim mevcut `max_depth=8`, `min_samples_leaf=40` ayarını değiştirmedi. Karar eşiği, eğitim içi CV'de ortalama dengeli doğruluğa göre 0,62 seçildi. Bu eşik test accuracy değerini 0,517'den 0,661'e yükseltti; recall 0,591'den 0,338'e düştü. Tüm müşterilere `no` demek testte 0,726 accuracy verse de recall sıfırdır. Bu nedenle yalnız accuracy artışı model başarısı olarak sunulmaz. Eşik ve budama çıktıları notebook içinde kayıtlıdır; ayrıca `reports/tables/threshold_test_comparison.csv` ve `reports/tables/pruning_search.csv` dosyalarına yazılır.

## Atıf

Moro, S., Rita, P., & Cortez, P. (2014). *Bank Marketing* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5K306.

Moro, S., Laureano, R., & Cortez, P. (2011). *Using Data Mining for Bank Direct Marketing: An Application of the CRISP-DM Methodology*. European Simulation and Modelling Conference.
