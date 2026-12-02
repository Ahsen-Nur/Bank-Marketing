# Bank Marketing — BYM447 Makine Öğrenmesi Projesi

Bu depo, BYM447 dersi kapsamında UCI Bank Marketing veri seti üzerinde yürütülen bireysel makine öğrenmesi projesini içerir.

## Problem

Portekiz'deki bir bankanın telefonla pazarlama kampanyasında, bir müşterinin vadeli mevduat aboneliği (`y`) yapıp yapmayacağını tahmin etmek. Operasyonel senaryo, tahmini mevcut telefon görüşmesinin sonucu bilinmeden önce üretmektir. Görüşme süresi (`duration`) arama sürerken oluştuğu ve tamamlandığında hedef sonucu öğrenilmiş olacağı için ana modelleme hattına alınmayacaktır.

## Veri seti ve ilk denetim

- Kaynak: [UCI Machine Learning Repository — Bank Marketing](https://archive.ics.uci.edu/dataset/222/bank+marketing)
- Veri dosyası: UCI arşivindeki özgün `bank.zip` içinden `bank-full.csv`; resmî arşiv: `https://archive.ics.uci.edu/static/public/222/bank+marketing.zip`
- Boyut: 45.211 satır, 16 girdi değişkeni ve `y` hedefi. Veri sayısal ve kategorik değişkenleri birlikte içerir.
- Hedef dağılımı: `no` 39.922 (%88,30), `yes` 5.289 (%11,70); sınıf dengesizliği ön işleme ve metrik seçiminde ele alınacaktır.
- UCI arşivindeki `bank-names.txt`, özgün dosyada eksik değer bulunmadığını bildirir. Bilgi edinilemeyen bazı kategoriler `unknown` olarak kodlanır: `job` 288, `education` 1.857, `contact` 13.020, `poutcome` 36.959. Bunlar boş/eksik hücre değil, ayrı bir kategoridir.
- `pdays=-1`, müşteriye önceki kampanyada ulaşılmadığını gösteren özel bir değerdir; eksik değer olarak ele alınmayacaktır.
- UCI, tam veri dosyasının Mayıs 2008–Kasım 2010 arasında tarihe göre sıralı olduğunu belirtir. CSV'de yıl sütunu bulunmaz.

İndirici UCI'nin kolaylaştırılmış API CSV'si yerine, değişken adlarını ve `unknown` kategorilerini koruyan özgün arşiv dosyasını kullanır. Ham CSV Git'e eklenmez; `src/data/download_data.py` ile `data/raw/bank-full.csv` konumuna indirilir.

## Değerlendirme tasarımı

Yaklaşık %80 sınırı bir ay bloğunun ortasına denk geldiği için ilk tam ay bloğu sınırı olan 34.177. satırda bölme yapılır: eğitim %75,6, test %24,4. Bu ilk ayrımda `yes` oranı eğitimde %6,64, testte %27,36'dır. Belirgin hedef dağılımı kayması test sonuçlarının yorumunda ele alınacaktır. Bölme kuralı `notebooks/01_data_audit.ipynb` içinde uygulanır ve yalnızca eğitim bölümü model geliştirme/çapraz doğrulama için kullanılır.

## Çalışma içeriği

1. `notebooks/01_data_audit.ipynb`: veri kalitesi denetimi, keşifsel analiz, kronolojik eğitim/test ayrımı
2. `notebooks/02_modeling_experiments.ipynb`: ön işleme pipeline'ı, Dummy referansı ve dört sınıflandırıcı, zaman sıralı CV, hiperparametre eğrisi, ablation, öğrenme eğrisi, nihai test ve hata analizi
3. `reports/figures/` ve `reports/tables/`: notebook'lardan üretilen sonuç görselleri ve tablolar
4. `reports/pdf/`: Türkçe proje raporu

## Kurulum

Python 3.11 veya üstü önerilir.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/data/download_data.py
```

Analizler `notebooks/` altında, veri edinme kodu `src/` altında tutulur. Sonuç görselleri `reports/figures/`, tablolar `reports/tables/` altında saklanır.

## Tekrarlanabilirlik ve veri politikası

- Rastgelelik içeren adımlarda `random_state=42` kullanılır.
- Ön işleme adımları yalnızca ilgili eğitim katında öğrenilir ve doğrulama/teste pipeline aracılığıyla uygulanır.
- Ham veri Git'e eklenmez; kaynak ve indirme kodu bu depoda bulunur.
- Test kümesi model/hiperparametre seçiminde kullanılmaz; yalnızca seçilen modelin nihai değerlendirmesi içindir.
- Veri setinin dönemsel hedef oranı değişimi ve test diliminin eğitimden farklı olması, raporda temel bir sınırlılık olarak ele alınır.

## Yapay zekâ aracı kullanım beyanı

Proje sürecinde ChatGPT içindeki Codex; veri kaynağını inceleme, kod/notebook hazırlama ve gözden geçirme, analiz çıktılarının yorumlanması ve rapor taslağının hazırlanmasında kullanılmıştır. Raporun ilgili bölümünde kapsamı açıklanır. Teslimden önce tüm kod ve bulgular öğrenci tarafından kontrol edilmelidir.

## Atıf

Moro, S., Rita, P., & Cortez, P. (2014). *Bank Marketing* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5K306.

Moro, S., Laureano, R., & Cortez, P. (2011). *Using Data Mining for Bank Direct Marketing: An Application of the CRISP-DM Methodology*. European Simulation and Modelling Conference.
