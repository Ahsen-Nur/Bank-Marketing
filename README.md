# Bank Marketing — BYM447 Makine Öğrenmesi Projesi

Bu depo, BYM447 dersi kapsamında UCI Bank Marketing veri seti üzerinde yürütülen bireysel makine öğrenmesi projesini içerir.

## Problem

Portekiz'deki bir bankanın telefonla pazarlama kampanyasında, bir müşterinin vadeli mevduat aboneliği (`y`) yapıp yapmayacağını tahmin etmek. Projedeki operasyonel senaryo, tahmini mevcut telefon görüşmesinin sonucu bilinmeden önce üretmektir. Bu nedenle görüşme süresini (`duration`) kullanan sonuçlar, gerçekçi olmayan bilgi sızıntısı riski taşır; ana modelleme hattında bu sütun dışarıda bırakılacaktır.

## Veri seti

- Kaynak: [UCI Machine Learning Repository — Bank Marketing](https://archive.ics.uci.edu/dataset/222/bank+marketing)
- UCI veri kümesi kimliği: `222`
- UCI'nin bildirdiği boyut: 45.211 kayıt ve 16 girdi özelliği; hedef `y`.
- Değişken türleri: kategorik ve sayısal.
- Ön işleme gerekçesi: hedef sınıfları dengesizdir. Sınıf dağılımı ilk EDA aşamasında yeniden hesaplanıp raporlanacaktır.
- UCI kaynağına göre eksik değer yoktur.

Veri dosyası depoya eklenmez. `src/data/download_data.py` dosyası veriyi UCI'nin `ucimlrepo` arayüzü üzerinden indirerek `data/raw/bank_marketing.csv` konumuna kaydeder.

## Çalışma planı

1. Veri kaynağını sabitleme ve veri kalite denetimi
2. Eğitim/test ayrımını ön işleme başlamadan yapma; uygun doğrulama düzenini belirleme
3. EDA ve veri ön işleme hattı
4. Basit referans model ve en az dört farklı model
5. Çapraz doğrulama ile model/hiperparametre karşılaştırması; test kümesini yalnızca nihai değerlendirmede kullanma
6. Ablasyon, öğrenme ve doğrulama eğrileri, test hatalarının analizi
7. Sonuçları kodla yeniden üretilebilir Türkçe PDF raporuna aktarma

Verinin kaynak sırası ve zaman bilgisi ilk denetimde doğrulanacaktır. Zaman temelli ayrım, yalnızca kayıt sırasının gerçekten kronolojik olduğu doğrulanırsa kullanılacaktır; aksi halde bu sınırlılık açıkça raporlanacaktır.

## Kurulum

Python 3.11 veya üstü önerilir.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python src/data/download_data.py
```

Sonraki analiz adımları `notebooks/` altında ve yeniden kullanılabilir kod `src/` altında tutulacaktır. Sonuç görselleri `reports/figures/`, tablolar `reports/tables/` altında saklanacaktır.

## Tekrarlanabilirlik ve veri politikası

- Rastgelelik içeren tüm adımlarda sabit `random_state` kullanılacaktır.
- Ön işleme adımları yalnızca eğitim verisi üzerinde öğrenilecek ve doğrulama/teste pipeline aracılığıyla uygulanacaktır.
- Ham veri Git'e eklenmez; kaynak ve indirme kodu bu depoda bulunur.
- Henüz hesaplanmamış model sonuçları README'de performans iddiası olarak sunulmaz.

## Atıf

Moro, S., Rita, P., & Cortez, P. (2014). *Bank Marketing* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5K306.
