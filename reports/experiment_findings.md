# Deney bulguları ve teknik değerlendirme

## Amaç ve yorum sınırı

Bu değerlendirme, aynı `bank-full.csv` dosyası ve aynı zaman sıralı eğitim katları kullanılarak yapılan denemeleri bir arada açıklar. Birincil seçim ölçütü Average Precision (AP) olarak belirlenmiştir. Ham accuracy, sınıf dengesizliğinde çoğunluk sınıfını tahmin ederek yüksek görünebildiğinden tek başına model başarısı olarak yorumlanmamıştır. CV farkları dört ileri-zaman katından hesaplanır; dönemler arasındaki dağılım ve AP standart sapması göz önüne alınmadan küçük farklar kararlı kazanım sayılmaz.

## Veri kapsamı: boş hücre ile eksik alan ayrımı

Kaynak `bank-full.csv` dosyasında 45.211 kayıt ve 17 sütun bulunur; fiziksel boş hücre sayısı sıfırdır. Bu nedenle NaN imputasyonu uygulanmamıştır. `unknown` düzeyleri ve `pdays=-1` özel kodu boş değer değildir; kendi anlamlarıyla işlenmiştir.

Bununla birlikte, model için önemli olabilecek bazı açıklayıcı bilgiler kaynak sürümünde hiç yer almaz: yıl ve tam tarih damgası, haftanın günü (`day_of_week`) ve bank-additional ailesindeki beş makroekonomik gösterge (`emp.var.rate`, `cons.price.idx`, `cons.conf.idx`, `euribor3m`, `nr.employed`). `day` ayın gününü gösterir; haftanın günü yerine kullanılamaz. `duration` dosyada vardır ancak görüşme bittikten sonra bilindiği için arama öncesi tahmin senaryosundan çıkarılmıştır. Dolayısıyla “boş hücre yok” bulgusu, tahmin için tüm olası sinyalin mevcut olduğu anlamına gelmez.

## Deneylerin sonuçları

Karar eşiği, model seçimi için kullanılan eğitim içi dört `TimeSeriesSplit` doğrulama katının dışına çıkmadan belirlenmiştir. `0,05` ile `0,99` arasındaki eşikler `0,01` aralıkla denenmiş, ayrıca `0`, `0,50` ve `1` sınırları eklenmiştir. Her aday için her doğrulama katında dengeli doğruluk hesaplanmış ve dört katın ortalaması alınmıştır. Dengeli doğruluk, pozitif sınıf recall'ı ile negatif sınıf özgüllüğünün aritmetik ortalamasıdır; bu nedenle çoğunluk sınıfının yüksek oranı seçimi tek başına yönlendirmez. En yüksek ortalama `0,62` eşiğinde elde edilmiştir (`0,5389`). Nihai test bu seçimde kullanılmamış, seçilen eşik yalnızca test aşamasında değerlendirilmiştir.

| Deneme | Ölçülen sonuç | Teknik yorum |
|---|---:|---|
| Beş yöntemin aynı CV düzeninde karşılaştırılması | Karar ağacı AP `0,0935 ± 0,0564`; Dummy AP `0,0753`; fark `+0,0182` | Ortalama AP artışı vardır. Ancak karar ağacının katlar arası standart sapması ortalama farktan büyüktür; sonuç güçlü/kararlı üstünlük kanıtı değildir. İkinci sıradaki modelle fark da yalnız `0,0049` düzeyindedir. |
| Ağaç derinliğini 8'den 12'ye çıkarma | Eğitim AP `0,1090` → `0,1432`; CV doğrulama AP `0,0935` → `0,0893` (`−0,0042`) | Daha karmaşık ağaç eğitim örüntülerini daha iyi uydurmuş, ileri dönem doğrulama sıralamasını iyileştirmemiştir. Eğitim-doğrulama ayrışması aşırı uyum riskiyle tutarlıdır. |
| Sınırsız derinlik | Eğitim AP `0,1608`; doğrulama AP `0,0889` | Eğitim başarısı yükselirken ileri dönem doğrulama sonucu düşmüştür. Model karmaşıklığı artışı genellemeye taşınmamıştır. |
| 12 birleşimli derinlik/yaprak araması | En iyi: `max_depth=8`, `min_samples_leaf=40`, AP `0,0935 ± 0,0564`; ayar değişmedi | Mevcut ayar tekrar en iyi çıkmıştır. Arama yeni, güvenilir bir artış göstermemiştir; en yakın adayla fark `0,0042` ve fold belirsizliği yüksektir. |
| OneHot yerine ordinal kategori kodlama | Tam hatta göre AP değişimi `−0,0120` | Nominal kategorilere sayısal sıra atanması ağaçta yapay eşik ilişkileri kurabilir. Bu veri ve CV düzeninde OneHot kodlama daha iyi sıralama sağlamıştır. Bu, her model ailesi için evrensel sonuç değildir. |
| Sınıf ağırlığını kaldırma | AP değişimi `−0,0080` | Ağırlıklandırma, azınlık sınıfı hatalarını eğitim kaybında daha fazla önemseyerek AP'ye katkı sağlamıştır. Bu CV sonucu, belirli bir karar eşiğindeki test accuracy artışıyla aynı kavram değildir. |
| Döngüsel ay kodlamasını kategorik kodlamayla değiştirme | AP değişimi `−0,0066` | Döngüsel temsil yıl sonu ile yıl başı yakınlığını kodlar; bu CV bölmelerinde daha yüksek AP vermiştir. Etki yalnız değerlendirilen dönemlere aittir. |
| Kırpmayı kaldırma, ölçeklemeyi kaldırma veya `pdays` dönüşümünü kaldırma | Her birinde AP artışı en fazla yaklaşık `+0,0011` | Küçük farklar fold AP standart sapmasının çok altındadır; kararlı iyileşme kanıtı yoktur. Özellikle `pdays` dönüşümü yalnız skorla değil, `−1` kodunun anlamını koruma gereğiyle değerlendirilmelidir. Ağaç modelinde ölçeklemenin skora az etki etmesi beklenebilir. |
| CV'de seçilmiş karar eşiği (`0,62`) | Test accuracy `0,517` → `0,661`; precision `0,304` → `0,369`; recall `0,591` → `0,338` | Daha yüksek eşik daha az müşteriyi `yes` sınıfına atamış; yanlış pozitifleri azaltırken daha çok gerçek aboneyi kaçırmıştır. Bu, olasılık sıralamasının iyileşmesi değildir: AP ve ROC-AUC eşik değişiminden etkilenmez. |
| CV'de yalnız accuracy'yi ençoklayan eşik (`0,91`) | CV accuracy `0,9247`; recall `0` | Eşik bütün örnekleri `no` sınıfına atamıştır. Dengesiz hedefte yüksek accuracy, abone bulma hedefini karşılamayabilir; bu eşik kullanılabilir model iyileştirmesi sayılmamıştır. |
| Testte tüm örneklere `no` deme referansı | Accuracy `0,726`; recall `0` | Testte modelin `0,50` eşiği accuracy'si çoğunluk sınıfı referansının altındadır. Eşik `0,62`'ye çıktığında accuracy yaklaşır ancak yine referansı geçmez; pozitif sınıf ve iş kapasitesi gereksinimleri birlikte değerlendirilmelidir. |

Tam varyant sonuçları [`tables/experiment_outcomes.csv`](tables/experiment_outcomes.csv), CV ve test eşik tabloları `tables/cross_validation_comparison.csv` ile `tables/threshold_test_comparison.csv` dosyalarında yer alır. Hücrelerdeki çalıştırılmış çıktılar aynı sonuçları gösterir.

## Sonuçların nedenleri ve çıkarım

1. **Sıralama başarısı ile ikili karar başarısı farklıdır.** Model olasılıklarıyla müşterileri sıralar; AP/ROC-AUC bu sıralamayı, eşik ise hangi puandan sonra `yes` deneceğini değerlendirir. Eşik değişikliği doğruluğu yükseltirken recall'ı düşürebilir ve modelin sıralama gücünü değiştirmez.
2. **Accuracy veri dağılımına duyarlıdır.** Eğitim dönemindeki `yes` oranı `%6,64`, test dönemindeki oran `%27,36`'dır. Kaynakta yıl/tam tarih bulunmadığından bu farkın sebebi belirlenemez. Dönem prevalansı değiştikçe aynı eşik ve accuracy'nin yorumu da değişir.
3. **Daha fazla model kapasitesi otomatik fayda sağlamaz.** Derin ağaç eğitim örneklerine daha iyi uyarken ileri dönem AP'si gerilemiştir. Derinliği 8'de tutma kararı, bu değerlendirme düzeninde genellemeyi koruyan sınırlı model karmaşıklığına dayanır.
4. **Ön işleme adımlarının etkisi aynı değildir.** Kategorik değişkenlerde yapay sıralamayı önleyen OneHot kodlama ve azınlık sınıfına verilen ağırlık AP'yi artırmıştır. Kırpma, ölçekleme ve `pdays` dönüşümünün ölçülen AP farkı çok küçük kalmıştır. Küçük ortalama yükselişleri kat değişkenliği göz önüne alınmadan kazanç saymak doğru değildir.
5. **Veri kapsamı performans için bir sınırdır.** Ham dosyada NaN bulunmamasına rağmen ekonomik koşullar ve kesin tarih bilgisi yoktur. Bu alanlar dışarıdan eklenmediğinden, model dönemsel değişimi açıklayan tüm sinyale sahip değildir. Alanların eksikliği mevcut verideki hata değil, seçilen kaynak sürümünün kapsamıdır.

Bu sonuçlar, modelin hedeflenen ileri dönem senaryosunda güçlü ve kararlı bir abone ayırımı sağladığını göstermemektedir. Gözlenen bazı artışlar belirli dönüşümlerin CV sıralamasına katkısından, bir artış ise karar eşiğinin hata dengesini değiştirmesinden kaynaklanır. Parametre araması ve bazı ön işleme kaldırmaları ise anlamlı, kararlı bir kazanım üretmemiştir. Eşik seçimini tamamlamak için çağrı kapasitesi ve yanlış pozitif/yanlış negatif maliyetleri tanımlanmalı; yeni değerlendirmede tam tarih damgası ve daha güncel kampanya verisiyle rolling ileri dönem doğrulaması yapılmalıdır. Bu öneriler gelecek çalışma adımlarıdır, mevcut deneylerde ölçülmüş kazanımlar değildir.
