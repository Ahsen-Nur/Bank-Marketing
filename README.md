# Bank Marketing — BYM447 Makine Öğrenmesi Projesi

Bu depo, BYM447 dersi kapsamında UCI Bank Marketing veri seti üzerinde yürütülen bireysel makine öğrenmesi projesini içerir.

## Problem

Portekiz'deki bir bankanın telefonla pazarlama kampanyasında, bir müşterinin vadeli mevduat aboneliği (`y`) yapıp yapmayacağını tahmin etmek. Operasyonel senaryo, tahmini mevcut telefon görüşmesinin sonucu bilinmeden önce üretmektir. UCI değişken açıklaması `duration` alanının görüşme sonlanmadan bilinemeyeceğini özellikle belirtiyor; bu sütun ana modelleme hattından çıkarılacaktır.

## Veri seti ve ilk denetim

- Kaynak: [UCI Machine Learning Repository — Bank Marketing](https://archive.ics.uci.edu/dataset/222/bank+marketing)
- UCI veri kümesi kimliği: `222`; resmî CSV: `https://archive.ics.uci.edu/static/public/222/data.csv`
- 2 Aralık 2026'da indirilen CSV: 45.211 satır, 16 girdi değişkeni ve `y` hedefi.
- Sayısal ve kategorik değişkenler birlikte bulunur.
- Hedef dağılımı: `no` 39.922 (%88,30), `yes` 5.289 (%11,70); sınıf dengesizliği ön işleme ve metrik seçiminde dikkate alınacaktır.
- İndirilen CSV'de 52.124 eksik hücre görüldü (toplam hücrelerin yaklaşık %6,78'i): `poutcome` 36.959, `contact` 13.020, `education` 1.857, `job` 288.
- Veri sayfasının özet alanı eksik değer olmadığını belirtirken UCI API metadatası ve indirilen CSV eksik değer bulunduğunu gösteriyor. Bu tutarsızlık raporda kaynak/veri sınırlılığı olarak not edilecek; analiz ham CSV'deki değerlere göre yürütülecek.
- `pdays=-1`, önceki kampanyada müşteriye daha önce ulaşılmadığını belirten özel bir değerdir; doğrudan eksik değer gibi ele alınmayacaktır.
- CSV'de `day_of_week` adıyla verilen sütunun değerleri 1–31 aralığındadır; bu değer aralığı UCI açıklamasındaki haftanın günü tanımıyla uyuşmuyor. Alanın anlamı doğrulanmadan yeniden kodlanmayacaktır.
- UCI'nin değişken açıklaması `duration` için açık veri sızıntısı uyarısı yapar.

Ham veri Git'e eklenmez. `src/data/download_data.py` resmî UCI CSV'sini HTTPS üzerinden indirip `data/raw/bank_marketing.csv` konumuna kaydeder.

## Değerlendirme tasarımı

UCI kaynağı veri kayıtlarını tarihe göre sıralı tanımlar. İndirilen CSV'de aylar artan takvim sırasındaki bloklar hâlinde ilerliyor ve her blokta gün değeri geriye gitmiyor. Yıl bilgisi dosyada bulunmadığından gerçek tarih yeniden oluşturulamaz; bu nedenle kaynak satır sırası zamanın yaklaşık göstergesi olarak kullanılacak ve bu sınırlılık raporda belirtilecektir.

Yaklaşık %80 sınırı bir ay bloğunun ortasına denk geldiği için ilk tam ay bloğu sınırı olan 34.177. satırda bölme yapılır: eğitim %75,6, test %24,4. Bu ilk ayrımda `yes` oranı eğitimde %6,64, testte %27,36'dır. Belirgin hedef dağılımı kayması test sonuçlarının yorumunda ele alınacaktır. Bölme kuralı `notebooks/01_data_audit.ipynb` içinde uygulanır ve yalnızca eğitim bölümü çapraz doğrulama/model geliştirme için kullanılır.

## Çalışma planı

1. Veri kaynağını sabitleme ve veri kalite denetimi
2. Ön işleme başlamadan eğitim/test ayrımı ve doğrulama düzenini belirleme
3. EDA ve veri ön işleme hattı
4. Basit referans model ve en az dört farklı model
5. Çapraz doğrulama ile model/hiperparametre karşılaştırması; test kümesini yalnızca nihai değerlendirmede kullanma
6. Ablasyon, öğrenme ve doğrulama eğrileri, test hatalarının analizi
7. Sonuçları kodla yeniden üretilebilir Türkçe PDF raporuna aktarma

## Kurulum

Python 3.11 veya üstü önerilir.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/data/download_data.py
```

Sonraki analiz adımları `notebooks/` altında ve yeniden kullanılabilir kod `src/` altında tutulacaktır. Sonuç görselleri `reports/figures/`, tablolar `reports/tables/` altında saklanacaktır.

## Tekrarlanabilirlik ve veri politikası

- Rastgelelik içeren tüm adımlarda sabit `random_state` kullanılacaktır.
- Ön işleme adımları yalnızca eğitim verisi üzerinde öğrenilecek ve doğrulama/teste pipeline aracılığıyla uygulanacaktır.
- Ham veri Git'e eklenmez; kaynak ve indirme kodu bu depoda bulunur.
- Henüz hesaplanmamış model sonuçları performans iddiası olarak sunulmaz.

## Atıf

Moro, S., Rita, P., & Cortez, P. (2014). *Bank Marketing* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5K306.
