# İncelenen çalışmalar karşısında projenin farklı yönleri

Aşağıdaki karşılaştırma, paylaşılan çalışmaların genel yaklaşımını ve bu projede izlenen yöntemin ayrıştığı noktaları özetler. Veri sürümleri ve değerlendirme koşulları farklı olduğu için modellerin skorları doğrudan karşılaştırılmaz.

- **Veri sürümü ve kapsamı:** İncelenen Kaggle örneklerinde çoğunlukla 41.188 kayıtlı, `day_of_week` ve makroekonomik değişkenler içeren `bank-additional` kökenli varyantlar görülür. Hugging Face kaynağı ise `bank-full` alanlarını dönüştürülmüş biçimde sunar; SQL deposu Bank Marketing ailesindeki yaklaşık 45 bin kayıt üzerinde betimleyici sorgular içerir. Bu projede UCI arşivindeki 45.211 kayıtlı özgün `bank-full.csv` kullanılmıştır. Dolayısıyla veri sürümleri ve özellik kapsamları eşdeğer kabul edilmemiştir. [1–8]
- **Tahmin senaryosunun sınırlandırılması:** Modelleme hedefi mevcut telefon teması başlamadan önce abonelik olasılığını sıralamaktır. Görüşme sonrasında bilinen `duration` dışarıda bırakılmış; mevcut görüşmeyi de içeren `campaign` sayısı bir azaltılarak önceki tamamlanmış temas sayısı kullanılmıştır. Özellik seçimi bu tahmin anına göre yapılmıştır.
- **Zamanın değerlendirmeye katılması:** Kaynak verinin satır sırası korunarak ileri dönem test kümesi ayrılmış, model ve ön işleme karşılaştırmaları eğitim dönemindeki dört bölmeli `TimeSeriesSplit` ile yürütülmüştür. İncelenen örnekler içinde kronolojik dış test kullanan çalışma da bulunduğundan, zaman sıralı test tek başına özgünlük iddiası olarak sunulmamıştır. [5]
- **Sınıf dengesizliğine uygun ölçüt:** Model seçiminin birincil ölçütü Average Precision olarak belirlenmiş; ROC-AUC ve eşik temelli ölçütler tamamlayıcı biçimde raporlanmıştır. Böylece yalnızca çoğunluk sınıfından kaynaklanan yüksek doğruluk, abone bulma başarısıyla karıştırılmamıştır.
- **Modelleme kararlarının kontrollü karşılaştırılması:** Aynı zaman katları ve aynı temel model korunarak kategori kodlaması, sınıf ağırlığı, ay temsili, ölçekleme, kırpma ve `pdays` dönüşümü ablation deneyleriyle incelenmiştir. Ayrıca ağaç karmaşıklığı sınırlı bir aramayla değerlendirilmiş; daha karmaşık ayarların eğitim ve ileri dönem doğrulama sonuçları arasındaki fark gözlenmiştir.
- **Karar eşiği ile sıralama başarısının ayrılması:** Eşik, eğitim içi ileri-zaman CV tahminlerinde dengeli doğruluğun ortalamasını ençoklayan değer olarak seçilmiştir. Test sonuçlarında accuracy, precision ve recall birlikte verilmiş; eşik değişiminin AP/ROC-AUC sıralama ölçütlerini iyileştirmediği açıklanmıştır.
- **Hata ve çıkarım sınırları:** Test hataları dönem ve hata türüne göre incelenmiş; betimsel grup farkları nedensel etki olarak yorumlanmamıştır. Veri sürümünde bulunmayan tarih ve makroekonomik alanlar ile eğitim-test hedef oranı farkı, genelleme sınırları olarak raporlanmıştır.
- **Katkının kapsamı:** Projenin ayrışması yeni bir algoritma önermekten değil; veri sürümünü, tahmin anını, zaman sıralı değerlendirmeyi, kontrollü deneyleri ve hata yorumunu tek bir izlenebilir analiz akışında bir araya getirmekten kaynaklanır. Sonuçlar, incelenen veri ve bölme düzeni dışındaki koşullarda üstünlük iddiası taşımaz.

## Kaynakça

1. Bhadhuri, B. [Bank Marketing Analysis](https://www.kaggle.com/code/bidishabhaduri1/bank-marketing-analysis). Kaggle.
2. Taylorpayton. [Bank Customer Marketing Data Analysis](https://www.kaggle.com/code/taylorpayton/bank-customer-marketing-data-analysis). Kaggle.
3. Emremsr. [Bank Marketing Dataset](https://www.kaggle.com/code/emremsr/bank-marketing-dataset). Kaggle.
4. Habibaabdelrhman. [notebook433689a189](https://www.kaggle.com/code/habibaabdelrhman/notebook433689a189). Kaggle.
5. O93333. [Bank Marketing Learn](https://www.kaggle.com/code/o93333/bank-marketing-learn). Kaggle.
6. cestwc. [Bank Marketing dataset](https://huggingface.co/datasets/cestwc/bank-marketing). Hugging Face Datasets.
7. Dbkcomr. [Bank-marketing-sql-analysis](https://github.com/Dbkcomr/Bank-marketing-sql-analysis). GitHub.
8. Moro, S., Rita, P. & Cortez, P. [Bank Marketing](https://archive.ics.uci.edu/dataset/222/bank+marketing). UCI Machine Learning Repository. DOI: 10.24432/C5K306.
