
### EDA sonuçlarının teknik özeti

1. **Fiziksel veri kalitesi.** Kaynakta 45,211 kayıt ve 17 sütun vardır; toplam boş hücre 0, tam yinelenen satır 0 olarak ölçülmüştür. Dolayısıyla imputasyon gerektiren NaN yoktur. Bu bulgu, kaynakta bulunmayan tarih ve makroekonomik alanlar gibi kapsam eksiklerini ortadan kaldırmaz.
2. **Özel kodlar.** `contact=unknown` 13,020 kayıt, `poutcome=unknown` 36,959 kayıt içerir. Bunlar boş hücre değildir ve ayrı kategori olarak korunmuştur. `pdays=-1` de önceki temas yok bilgisini kodlar.
3. **Hedef dengesizliği ve dönem kayması.** Eğitim dilimindeki abonelik oranı %6.64, ileri dönem test oranı %27.36'tir; fark 20.72 yüzde puandır. Bu değişim, geçmiş dönemlerden öğrenilen karar sınırının sonraki döneme aktarılmasını zorlaştırır. Kaynakta yıl ve tam tarih olmadığı için kaymanın nedeni belirlenemez.
4. **Kategorik oranların yorumu.** Eğitim verisinde `poutcome=success` grubunun abonelik oranı %34.0 (153 kayıt) olarak gözlenmiştir. Bu oran önceki kampanya başarısıyla ilişkilidir; tek başına nedensel etki veya tüm müşterilere genellenebilir başarı değildir.
5. **Dönem bloklarının güvenilirliği.** En küçük ay bloğunda yalnız 13 kayıt vardır. Bu tür küçük bloklardaki oranlar daha oynaktır; yalnız yüzdeye bakarak kampanya kararı önerilmemelidir.
6. **Kapsam sınırı.** Bu dosyada yıl/tam tarih, haftanın günü ve beş makroekonomik gösterge yoktur. Görüşme süresi mevcut olsa da arama öncesi tahminde kullanılamaz. Bu nedenle model başarısı, yalnız eldeki izin verilebilir değişkenler için değerlendirilmiştir.
