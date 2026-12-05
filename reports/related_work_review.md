# İlgili çalışmaların karşılaştırmalı incelemesi

Bu not, proje sahibinin paylaştığı beş Kaggle notebook'unun indirilen `.ipynb` hücreleri ve kaydedilmiş çıktıları üzerinden, Hugging Face veri kartı ile GitHub SQL projesinin erişilebilir kaynak kodu/README içeriği incelenerek hazırlanmıştır. Kaggle notebook hücre numaraları dosyalardaki sıfır tabanlı hücre sırasını gösterir. Bu inceleme, sonuçları aynı deney koşulundaymış gibi kıyaslamaz: veri sürümleri ve bölme tasarımları farklıdır.

## Veri sürümü ve karşılaştırılabilirlik

İncelenen beş Kaggle notebook'unun çıktılarında `bank-direct-marketing-campaigns.csv` adıyla 41.188 × 20 şema görülüyor; kaydedilmiş çıktılarda 41.188 satır ve 20 sütun, `day_of_week` alanı ve beş makroekonomik gösterge bulunuyor. Gözlenen şema bank-additional-kökenli 41.188 × 20 varyantla uyumludur; çıktılarda `duration` alanı yoktur. Bu gözlem, kopyanın UCI arşivindeki özgün CSV ile birebir aynı olduğu anlamına gelmez. Bu proje ise UCI arşivindeki `bank-full.csv` dosyasını kullanır: 45.211 satır, 16 girdi ve hedef `y`; `day` vardır, `day_of_week` ve makroekonomik değişkenler yoktur. Bu nedenle model skorlarını doğrudan üstünlük kıyası olarak sunmak metodolojik olarak doğru olmaz.

Hugging Face `cestwc/bank-marketing` veri kartı 45.211 satır/17 alanı doğrular ve `bank-full.csv` dosyasını okuduğunu belirtir. Dönüşüm kodu `pdays=-1` değerlerini `999` ile değiştirip kategorileri `ClassLabel` olarak kodlar. Sayısal sınıf kodlarının kategori etiketleriyle birlikte tutulması mümkündür; yine de ham verinin sözlük değerlerini ve özel `pdays` durumunu koruyan projedeki hattın daha izlenebilir olduğu belirtilmelidir. HF kartındaki “additional” dosya açıklaması ayrı bir veri sürümüne işaret eder.

## Kaggle notebook'ları

### 1. `notebook433689a189.ipynb` — SVC ve birkaç temel sınıflandırıcı

- Hücre 0–6: Kaggle girdisini yükler; çıktı 41.188 × 20'dir, `isnull` boş değer göstermemektedir. Özel `pdays=999` kodu ve sınıf oranı açıklanmaz.
- Hücre 7–8: `LabelEncoder` her kategorik sütuna ayrı ayrı uygulanır. Nominal kategoriler yapay sıralı sayılara dönüşür; kod eşlemeleri saklanmadığı için yorumlanabilirlik zayıflar.
- Hücre 9–12: İlk SVC denemesinde `train_size=0.25` ile kayıtların yalnızca %25'i eğitim için kullanılır; rastgele bölme zaman sırasını korumaz. SVC varsayılan RBF kernel ile ölçeklenmemiş özelliklere uydurulur. Hücre 11'de C=4 skoru ardından örnek tahmin geldiğinden skor çıktıda görünmez. Hücre 12'de gamma=10 skoru ardından doğrusal kernel skoru geldiği için yalnız son skor görünür; hiperparametre etkileri güvenilir biçimde karşılaştırılamaz. Görünen yaklaşık %89,7–89,8 doğruluk, hedefin yaklaşık %88,7'lik çoğunluk sınıfı taban çizgisine yakındır; azınlık sınıfı performansı raporlanmaz.
- Hücre 13–16: SVC, Random Forest, lojistik regresyon, KNN ve Gaussian Naive Bayes eğitilir. Tahminler `x` veri kümesinin tamamı için üretilip CSV'ye eklenir; doğrulama/test performansı bu bölümde hesaplanmadığından bu tahmin sütunları genellenebilir başarı kanıtı değildir.
- Bu projeyle farkı: Bu analizde birden çok model aynı zaman sıralı CV düzeninde karşılaştırıyor, Average Precision'ı öncelikli ölçüt alıyor, her modelin nihai test sonuçlarını ayrı tutuyoruz. Örnek notebook'taki tüm veri üzerinde tahmin üretme yaklaşımını kullanmıyoruz.

### 2. `bank-marketing-learn.ipynb` — CatBoost ve dönem ayırımı

- Hücre 3–7: `default`, `housing`, `loan`, `poutcome` için üç değerli el kodlaması; ay/gün için ordinal haritalama ve bazı kategoriler için one-hot kodlama yapılır. `pdays=999`, minimumdan bir az değerle `-1` yapılır. Ham `day_of_week` için eşlemeye veri setinde olmayan hafta sonu günleri de eklenmiştir; gözlenen günler ise sayısal sıraya çevrilir.
- Hücre 3 ve 5: Makro değişkenlerin `diff` ve hareketli ortalamaları, veri sırasındaki benzersiz değerler üstünde üretilip satırlara eşlenir. Bunlar takvim frekansına bağlı gerçek zaman pencereleri değildir; hesaplama katlama sınırlarının dışında ve tüm veri yüklenmişken yapılır. Bu nedenle CV'de yalnız eğitim katında öğrenilen bir özellik hattı olarak değerlendirilmemelidir.
- Hücre 9: `id<30000` eğitim, `id>=30000` test olarak ayrılır. Bu tarih sırasına yakın dış test, projedeki zaman farkı incelemesine benzer ve önceki çalışmalarda da benzer bir fikir bulunduğunu gösterir. Eğitim pozitif oranı 0,0572, test oranı 0,2614'tür; belirgin prevalans/dönem farkı vardır. CatBoost için iç doğrulama `StratifiedKFold(shuffle=True)` olduğundan zaman sıralı değildir. `campaign`, mevcut kampanyadaki toplam arama sayısıdır ve son teması içerir; arama öncesi tahmin senaryosunda doğrudan kullanılması zaman bilgisi sızıntısı riski taşır.
- Hücre 9: `sample_weight` sütunundaki ağırlıkların tamamı 1'dir; sınıf dengesini düzeltmez. “Best features” listesi için seçme süreci açıklanmamıştır.
- Hücre 9 ve 11–12: Her fold modeli eğitim bloğunun tamamında tahmin üretir; `preds` ortalaması bu nedenle çoğunlukla modelin gördüğü satırlardan oluşur ve eğitim ROC-AUC'si bağımsız OOF ölçümü değildir. Dış test ROC-AUC 0,7565 olarak raporlanır; Average Precision ve eşik temelli hata ölçütleri yoktur.
- Hücre 15–17: Eşik çizimleri test kümesinde gösterilir; maliyet/kapasite kuralı, güven aralığı veya test dışı eşik seçimi tanımlanmaz. Grafikte “Confidence Interval” etiketi kullanılsa da ilgili çizgi genel ortalamayı gösterir, güven aralığı değildir.
- Bu projeyle farkı: Bu notebook da kronolojik dış test kullanır; dolayısıyla zaman sıralı dış test bu projeye özgü değildir. Buradaki analizde iç model karşılaştırması da `TimeSeriesSplit` ile yapar, özellik dönüşümlerini CV pipeline'ında uygular, arama öncesi senaryo için `duration`'ı dışarıda bırakıp `campaign-1` kullanır, ablation yapar ve test hatalarını ay/dönem bazında inceler.

### 3. `bank-marketing-dataset.ipynb` — betimleyici grafikler

- Hücre 0–4: Veri yükleme, şema ve özet istatistikler; çıktı 41.188 × 20'dir.
- Hücre 5–36: Yaş ve medeni durum dağılımları; medeni duruma göre konut kredisi sayıları; eğitim/default, meslek/personal-loan, yaş/personal-loan ve kampanya alanları; son bölümlerde kredi durumu, `pdays`, istihdam/ekonomik gösterge ve iletişim türü grafikleri incelenir.
- Görsellerin çoğu ham sayım dağılımıdır. Grupların büyüklükleri farklıyken sayımları kıyaslamak “hangi grupta abone olma oranı daha yüksek?” sorusunu yanıtlamaz. Bazı grafik başlıkları ilişki ima etse de grafik iki değişkenli sayım dağılımı gösterir; hedef oranı, belirsizlik veya nedensel tasarım yoktur. Notebook model kurmaz ve metrik raporlamaz.
- Bu projeyle farkı: Bu analiz hedef sınıfına göre oranları ve dengesizliği de gösterir; EDA'ya ek olarak model seçimi, zaman sıralı test ve hata analizi içerir.

### 4. `bank-marketing-analysis.ipynb` — kapsamlı EDA ve yanlış dönüşüm

- Hücre 0–20: 41.188 × 20 veri yüklenir, tipler/kategoriler ve özet istatistikler incelenir. Notebook başlığında kullanılan veri sürümü açıkça belirtilmemiştir.
- Hücre 22–42: `nr.employed` çarpıklığı için üstel, dördüncü kuvvet, Box–Cox ve Yeo–Johnson denenir. Üstel/Box–Cox/Yeo–Johnson çıktılarında `inf`/`NaN` üretilmesine rağmen nedenleri analiz edilmez. Dördüncü kuvvet çarpıklığı biraz değiştirmiş diye asıl `nr.employed` sütununun üzerine yazılır (hücre 40); değerin ölçeği yaklaşık `5.2e3` düzeyinden `7.3e14` düzeyine çıkar. Sonraki ekonomik yorumlar artık özgün değişken ölçeğine dayanmaz. Ayrıca çarpıklık düzeltme gerekliliği, tahmin hedefi/ölçütüyle gerekçelendirilmemiştir.
- Hücre 44–50: 1.784 yinelenen satır bulunur; kimlik alanı olmadığı için korunması makul olabilir, ancak birebir aynı gözlemlerin tekrar kaydı mı yoksa ayrı müşteri mi olduğu veriden doğrulanamaz. Bu belirsizlik yazıda kesin hükme bağlanmamalıdır. “Skewness handled” sonucu hatalıdır: dönüşüm gerekçesi ve değerlendirme yoktur.
- Hücre 52–80: IQR aykırı değer denetimi vardır. Hücre 67, `cons.conf.idx` için yeni IQR sınırları hesaplanmadan önce eski `ll`/`ul` değişkenlerini kullanır; 41.188 değerin tamamını aykırı sayan çıktı bu nedenle geçersizdir. Yaş, `campaign` ve diğer alanlardaki IQR uç değerleri otomatik veri hatası değildir; mevcut iş kuralları ve zaman yapısı incelenmeden silinmemelidir.
- Hücre 84–142: Demografi, krediler, kanal, ay, hafta günü, `campaign`, önceki kampanya ve yaş sayımları çıkarılır. Birçok yorum sayım tepesini oran/etkililik gibi sunar. Örneğin Mayıs en çok kayda sahiptir diye en yüksek dönüşüm ayı sonucu çıkarılamaz; `campaign` için hücre 128'de 7–10 arama “optimal” önerisi, seyrek yüksek çağrı sayıları ve hedefe göre çağrıların durması (seçim/ters nedensellik) dikkate alınmadan yapılır. `previous` yüksek olan gruplarda payda çok küçüktür; 5–7 geçmiş temas satırlarından genelleme yapılamaz. Önceki `poutcome` başarısı sonucun korelasyonudur, mevcut kampanyanın nedensel başarısı değildir.
- Hücre 145–154: Ekonomik değişkenler korelasyon ve sınıf bazında ortalama ile yorumlanır; veri sırası/dönem etkisi ve değişkenlerin yüksek korelasyonu kontrol edilmez. `nr.employed` artık dördüncü kuvvettir; hücre 154'te bu ölçek “kişi sayısı/istihdam” gibi yorumlanır, fiziksel birimi kaybolmuştur. “Ekonomi kötü olduğunda abonelik artar” gibi nedensel çıkarımlar bu betimsel karşılaştırmayla desteklenmez.
- Hücre 156–157: Özet ve öneriler, sayım ve gözlemsel ilişkilere dayanarak müşteri hedefleme/kanal/ay/çağrı sayısı politikası önerir. Bu öneriler deney ya da maliyet analiziyle doğrulanmamıştır.
- Bu projeyle farkı: Bu analiz de nedensel etki iddiası kurmuyoruz; etiketlenmiş müşteri oranlarını eğitim bölümünde tanımlayıcı olarak ele alıyor ve önerileri ileri çalışma olarak sınırlıyoruz. Ham alanların değerini bozmuyor, CV içinde öğrenilen dönüşümleri kullanıyor ve gerçek dış dönem testini raporluyoruz.

### 5. `bank-customer-marketing-data-analysis.ipynb` — EDA ve iki model

- Hücre 1–8: 41.188 × 20 veri, eksiklik, tip, istatistik ve kategorik sayımlar incelenir; `unknown` değerleri eksiklikle karıştırılmaması gerektiği belirtilmez.
- Hücre 9–15: Yaş dağılımı, eğitim/kredi ve gün/sonuç grafikleri verilir. Hücre 11 yaş aralığını “istatistiksel olarak anlamlı” diye niteler, ancak istatistiksel test yapılmaz. Hücre 13'te eğitim ile kredi durumundan ürün hedefleme çıkarımı yapılır; grafikte `y` hedefi yoktur. Hücre 15'te Perşembe en iyi gün denir; grafikte sayımlar kullanılır ve gün bazındaki dönüşüm paydaları kontrol edilmez.
- Hücre 16–21: Lojistik regresyon ve karar ağacı için rastgele 80/20 bölme yapılır. Lojistik regresyon 0,90 doğruluk yanında precision 0,63, recall 0,21 ve F1 0,31 verir; bu, pozitif vakaların çoğunun kaçırıldığını gösterir. Ağaçta doğruluk 0,84, recall 0,34 ve F1 0,32'dir. Sınıf oranı yaklaşık %11 olduğundan doğruluk tek başına yararlı kıyas değildir. Average Precision/ROC-AUC, CV, zaman sırası, `duration`/tahmin anı tartışması ve eşik seçimi yoktur. Göstergeler ve kategoriler için pipeline içinde fit edilen dönüşüm de kurulmamıştır.
- Hücre 22'de Logistic Regression confusion matrix açıklaması çıktıyla uyumludur; ancak yüksek doğruluğu kampanya başarısı olarak sunmak yanıltıcı olur. Analiz metnindeki öneriler müşteri yaşam boyu değeri (LTV) gibi veri kümesinde bulunmayan ölçütlere uzanır.
- Bu projeyle farkı: Bu projede kaynak sırasına dayalı dış test ve ileri CV uygulanır; azınlık sınıfı sıralaması için AP raporlanır ve model seçimi testten ayrı tutulur.

## Hugging Face veri kartı

`cestwc/bank-marketing` kartı 45.211 satır ve bank-full alan listesini verir. Kartın üretim kodu `pdays=-1` değerlerini `999` olarak değiştirir ve kategorileri `ClassLabel` kodları olarak saklar. Kodda `bank-additional` kategorileriyle sınıf eşlemelerini birleştirme işlemi de bulunur; bu eşleme tek başına 41.188 satırlı ek veriyle birleştirme yapıldığı anlamına gelmez. Projenin indirme betiği kaynak CSV'yi değiştirmeden alır; `pdays=-1` anlamını veri sözlüğünden korur ve kategorileri kodlayıcıya eğitim katı içinde verir.

## GitHub SQL projesi

`Dbkcomr/Bank-marketing-sql-analysis` deposundaki README ve `queries/analysis.sql`, UCI/Kaggle kaynaklı yaklaşık 45 bin satırlı veri üzerinde betimleyici PostgreSQL sorguları çalıştırır. Alan soruları (meslek, yaş/bakiye grupları, önceki temas, `campaign`) projemizle kesişir; bir tahmin modeli, zaman ayrımı veya tahmin metriği yoktur.

- README'de meslek ve bakiye için dönüşüm oranları hesaplanır; ancak “bakiye düşük, bu grubu kampanya dışı bırak” önerisi yalnız korelasyonla ve ekonomik/etik etki değerlendirmesi olmadan verilmiştir.
- `campaign` artınca dönüşümün azalması, aynı kişinin temas sayısının nedensel etkisini göstermez: kampanya sonunda erken yanıt verenler tekrar aranmamış olabilir; yüksek temas grupları ayrıca küçük ve seçilmiş gruplardır.
- “Bekârlar ile öğrencilik birbirinden bağımsız” ifadesi, SQL'deki oran kıyasından çıkarılamaz; bağımsızlık testi veya model yoktur. “Poutcome success güçlü tahmin edici” denirken betimsel oran, doğrulanmış tahmin gücü gibi sunulmuştur.
- SQL dosyası bu grupları sorgular; sorguların kaydedilmiş çıktı tablosu/çalıştırma ortamı depoda sunulmadığından README rakamlarının yeniden üretilebilirliği repo içinden doğrulanamıyor.
- Bu projeyle farkı: SQL projesi grup oranlarıyla açıklayıcı profil çıkarmayı hedefler; bu projenin kapsamı tahmin anına göre özellik sınırı, zaman sıralı modelleme/değerlendirme ve test hata analizi eklemektir. İş önerilerinde bu çalışmada da nedensellik iddiası kurmamamız gerekir.

## Çalışmanın ayrışan yönü ve sınırı

Bu projenin savunulabilir ayırt edici yönü “Bank Marketing üzerinde ilk model” veya “zaman serisi kullanan tek çalışma” değildir. Paylaşılan CatBoost notebook'u da kronolojik bir dış dönem ayırımı yapmaktadır. Bu çalışma tasarımı şu unsurları bir araya getirir:

1. Özgün `bank-full.csv` sürümünü kullanır; 41.188 satırlı, makroekonomik göstergeler içeren ek veri sürümüyle sonuçların karışmasını önler.
2. Tahmin senaryosunu mevcut telefon teması başlamadan önce olarak tanımlar; UCI'de görüşme sonrası bilinen `duration`'ı ve mevcut aramayı içeren `campaign` toplamını girdi olarak kullanmaz. `campaign-1` önceki tamamlanmış temas sayısını ifade eder.
3. Dış test sınırını ay bloğunda belirler, model karşılaştırma ve ablasyonu eğitim içindeki `TimeSeriesSplit` ile yapar; test dönemini nihai ölçüm için saklar.
4. Sınıf dengesizliğinde AP'yi birincil sıralama metriği yapar; doğrulukla yetinmez. Test prevalansının eğitimden belirgin farklı olmasını, test metrikleri ve dönemsel hata grafikleriyle birlikte yorumlar.
5. Ön işleme tercihlerini ablasyonla, tahmin hatalarını test döneminde ay ve hata türüne göre inceler; korelasyonu nedensel iş önerisi olarak sunmaz.

Bu katkılar uygulamalı çalışma kapsamındadır; yeni bir algoritma veya nedensel etki tahmini iddiası değildir. Veri sürümleri ve değerlendirme koşulları farklı olduğundan literatürdeki skorlarla sayısal üstünlük iddiası yapılmamalıdır. Geçmiş çalışmaların hücre yorumlarındaki dil/typo kusurları bu karşılaştırmaya dahil edilmemiştir; teknik bulgular ve metodolojik sınırlar esas alınmıştır.

## İncelenen kaynaklar

- [Kaggle: Bank Marketing Analysis](https://www.kaggle.com/code/bidishabhaduri1/bank-marketing-analysis)
- [Kaggle: Bank Customer Marketing Data Analysis](https://www.kaggle.com/code/taylorpayton/bank-customer-marketing-data-analysis)
- [Kaggle: Bank Marketing Dataset](https://www.kaggle.com/code/emremsr/bank-marketing-dataset)
- [Kaggle: notebook433689a189](https://www.kaggle.com/code/habibaabdelrhman/notebook433689a189)
- [Kaggle: Bank Marketing Learn](https://www.kaggle.com/code/o93333/bank-marketing-learn)
- [Hugging Face: cestwc/bank-marketing](https://huggingface.co/datasets/cestwc/bank-marketing)
- [GitHub: Bank-marketing-sql-analysis](https://github.com/Dbkcomr/Bank-marketing-sql-analysis)
