from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "pdf" / "AhsenNur_BYM447_taslak.pdf"
FIG = ROOT / "reports" / "figures"
TAB = ROOT / "reports" / "tables"

# Prefer Times New Roman on macOS. Liberation Serif is used as a metrically
# compatible, Turkish-glyph-capable fallback in Linux-based environments.
FONT_SETS = [
    (Path("/System/Library/Fonts/Supplemental"), "Times New Roman.ttf", "Times New Roman Bold.ttf", "Times New Roman Italic.ttf"),
    (Path("/usr/share/fonts/truetype/liberation"), "LiberationSerif-Regular.ttf", "LiberationSerif-Bold.ttf", "LiberationSerif-Italic.ttf"),
]
font_files = next((tuple(root / name for name in names) for root, *names in FONT_SETS if all((root / name).exists() for name in names)), None)
if font_files is None:
    raise FileNotFoundError("Times New Roman veya Liberation Serif fontları bulunamadı.")
pdfmetrics.registerFont(TTFont("ReportSerif", str(font_files[0])))
pdfmetrics.registerFont(TTFont("ReportSerif-Bold", str(font_files[1])))
pdfmetrics.registerFont(TTFont("ReportSerif-Italic", str(font_files[2])))
pdfmetrics.registerFontFamily("ReportSerif", normal="ReportSerif", bold="ReportSerif-Bold", italic="ReportSerif-Italic", boldItalic="ReportSerif-Bold")

BLUE = colors.HexColor("#17365D")
PALE = colors.HexColor("#EAF0F7")
MID = colors.HexColor("#526477")
GRID = colors.HexColor("#C8D1DA")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="BodyTR", fontName="ReportSerif", fontSize=11, leading=12.65, alignment=TA_JUSTIFY, spaceAfter=7, allowWidows=0, allowOrphans=0))
styles.add(ParagraphStyle(name="BodyCompact", parent=styles["BodyTR"], fontSize=9.5, leading=11.2, spaceAfter=4))
styles.add(ParagraphStyle(name="H1TR", fontName="ReportSerif-Bold", fontSize=16, leading=19, textColor=BLUE, spaceBefore=5, spaceAfter=12, keepWithNext=True))
styles.add(ParagraphStyle(name="H2TR", fontName="ReportSerif-Bold", fontSize=12, leading=14.5, textColor=BLUE, spaceBefore=9, spaceAfter=5, keepWithNext=True))
styles.add(ParagraphStyle(name="CaptionTR", fontName="ReportSerif-Italic", fontSize=9.5, leading=11, alignment=TA_CENTER, textColor=MID, spaceBefore=3, spaceAfter=9))
styles.add(ParagraphStyle(name="TableTR", fontName="ReportSerif", fontSize=8.6, leading=10.2, alignment=TA_LEFT))
styles.add(ParagraphStyle(name="TableHeadTR", fontName="ReportSerif-Bold", fontSize=8.6, leading=10.2, textColor=colors.white, alignment=TA_LEFT))
styles.add(ParagraphStyle(name="SmallCenter", fontName="ReportSerif", fontSize=9.5, leading=12, alignment=TA_CENTER))
styles.add(ParagraphStyle(name="CoverTitle", fontName="ReportSerif-Bold", fontSize=23, leading=28, textColor=BLUE, alignment=TA_CENTER, spaceAfter=14))
styles.add(ParagraphStyle(name="CoverSub", fontName="ReportSerif", fontSize=14, leading=18, textColor=MID, alignment=TA_CENTER))
styles.add(ParagraphStyle(name="ReferenceTR", fontName="ReportSerif", fontSize=9.2, leading=11, leftIndent=14, firstLineIndent=-14, spaceAfter=7))

def P(text, style="BodyTR"):
    return Paragraph(text, styles[style])

def table(data, widths, header=True, font=8.6, repeatRows=1):
    converted = []
    for ri, row in enumerate(data):
        converted.append([Paragraph(str(v), styles["TableHeadTR"] if header and ri == 0 else styles["TableTR"]) for v in row])
    t = Table(converted, colWidths=widths, repeatRows=repeatRows if header else 0, hAlign="LEFT")
    commands = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.35, GRID),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if header:
        commands += [("BACKGROUND", (0, 0), (-1, 0), BLUE), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE])]
    else:
        commands += [("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, PALE])]
    t.setStyle(TableStyle(commands))
    return t

def image(path, width=15.3*cm, height=8.0*cm):
    im = Image(str(path))
    ratio = min(width / im.imageWidth, height / im.imageHeight)
    im.drawWidth, im.drawHeight = im.imageWidth * ratio, im.imageHeight * ratio
    im.hAlign = "CENTER"
    return im

def draw_page(canvas, doc):
    canvas.saveState()
    if doc.page > 1:
        canvas.setStrokeColor(GRID)
        canvas.setLineWidth(0.4)
        canvas.line(2.4*cm, A4[1]-1.65*cm, A4[0]-2.4*cm, A4[1]-1.65*cm)
        canvas.setFont("ReportSerif", 8.5)
        canvas.setFillColor(MID)
        canvas.drawString(2.4*cm, A4[1]-1.35*cm, "BYM447 | Bank Marketing sınıflandırma projesi")
        canvas.drawRightString(A4[0]-2.4*cm, 1.35*cm, str(doc.page-1))
    canvas.restoreState()

story = []

# Cover page (excluded from the required body page count)
story += [Spacer(1, 2.0*cm), P("BİLGİSAYAR MÜHENDİSLİĞİ BÖLÜMÜ", "SmallCenter"), Spacer(1, 0.25*cm), P("Dr. Öğr. Üyesi Cem Bulut", "SmallCenter"), Spacer(1, 2.1*cm), P("Bank Marketing Verisi ile Vadeli Mevduat Aboneliği Tahmini", "CoverTitle"), P("Zaman sıralı değerlendirme, model karşılaştırması ve hata analizi", "CoverSub"), Spacer(1, 2.0*cm)]
cover_rows = [
    ["Ders", "BYM447 - Makine Öğrenmesi"],
    ["Öğrenci", "Ahsen Nur"],
    ["Öğrenci numarası", "[ÖĞRENCİ NUMARASI EKLENECEK]"],
    ["Veri seti", "UCI Bank Marketing - bank-full.csv"],
    ["GitHub", "https://github.com/Ahsen-Nur/Bank-Marketing"],
    ["Teslim tarihi", "6 Aralık 2026"],
]
story.append(table(cover_rows, [4.2*cm, 10.6*cm], header=False))
story += [Spacer(1, 2.1*cm), P("Proje raporu - çalışma taslağı", "SmallCenter"), PageBreak()]

# 1. Giriş
story += [P("1. Giriş ve problem tanımı", "H1TR"),
P("Bu çalışmada, bir Portekiz bankasının telefonla yürüttüğü doğrudan pazarlama kampanyalarında müşterinin vadeli mevduata abone olup olmayacağı tahmin edilmektedir. Hedef değişken y, ‘yes’ ve ‘no’ değerlerinden oluşan ikili bir sınıflandırma problemidir. Çalışmanın kullanım senaryosu, mevcut arama başlamadan önce kampanya ekibinin müşterileri önceliklendirmesidir. Bu nedenle arama başladıktan sonra oluşan bir bilgi olan görüşme süresi (duration) girdi olarak kullanılmamıştır. Sürenin modele eklenmesi, tahmini arama öncesi senaryo için gerçekçi olmayan bir bilgi sızıntısı yaratır."),
P("Başarı ölçütü olarak birincil metrik Average Precision (AP) seçilmiştir. Pozitif sınıfın tüm veri içindeki oranı yalnızca %11,70 olduğu için doğruluk tek başına yanıltıcı olabilir: her zaman ‘no’ diyen bir model yaklaşık %88 doğruluk elde edebilir, ancak abone olacak müşterileri bulamaz. AP, pozitif sınıfın precision-recall dengesi boyunca sıralama kalitesini özetler. Eşik bağımlı precision, recall, F1 ve dengeli doğruluk da karar davranışını açıklamak için ikincil metrikler olarak raporlanmıştır."),
P("Başarı kriteri iki aşamalıdır: eğitim verisi içinde zaman sıralı çapraz doğrulamada AP bakımından güçlü ve tutarlı bir aday seçmek; daha sonra, daha ileri tarihli ve model seçiminde kullanılmamış test diliminde bu adayın performansını bir kez ölçmek. Bu tasarım, gelecekteki kampanyalara genelleme sorusuna rastgele bölmeden daha yakın bir değerlendirme sağlar. Bununla birlikte veri içindeki dönemsel hedef oranı değişimi, test sonucunun eğitim CV ortalamasıyla doğrudan kıyaslanmasını sınırlar."),
P("Raporun temel araştırma sorusu şudur: ‘Arama öncesinde bilinen müşteri ve kampanya özellikleriyle, gelecekteki kampanya dönemlerinde abonelik eğilimi ne ölçüde sıralanabilir ve hata türleri hangi koşullarda yoğunlaşır?’ Bu bir nedensel etki analizi değildir; model ilişkileri tahmin eder, hangi müşteri grubuna çağrı yapılmasının aboneliğe neden olacağını kanıtlamaz."),
P("Bu proje bireysel yürütülmüştür. Kod, sabit rastgelelik tohumu, veri indirme betiği, iki analiz notebook’u, sonuç tabloları ve şekiller GitHub reposunda sunulacak biçimde düzenlenmiştir.")]

# 2. Dataset and variable definitions
story += [PageBreak(), P("2. Veri seti", "H1TR"),
P("Veri, UCI Machine Learning Repository’deki Bank Marketing veri setinin 222 numaralı kaydından alınmıştır [1]. UCI arşivindeki özgün bank-full.csv dosyası 45.211 kayıt, 16 girdi değişkeni ve bir hedef değişken içerir. Gözlemler kaynak tanımına göre tarih sırasındadır ve dönem Mayıs 2008-Kasım 2010 aralığını kapsar. Bu çalışma, daha küçük ve rastgele seçilmiş bank.csv örneği yerine tüm kayıtları içeren bank-full.csv dosyasını kullanır. Dosya, teslim edilen indirme betiğiyle UCI’nin ZIP arşivinden alınır; ham dosya Git deposuna eklenmez."),
P("Veri seti ödevin boyut ve tür şartlarını karşılar: 45.211 satır, 16 girdi, sayısal ve kategorik değişkenler, ikili hedef ve belirgin sınıf dengesizliği vardır. Ham dosyada boş hücre yoktur; dolayısıyla ön işleme gereksinimi eksik değere dayandırılmamıştır. Dengesiz hedefte ‘yes’ sınıfı 5.289 kayıtla %11,70, ‘no’ sınıfı 39.922 kayıtla %88,30’dur."),
table([
["Değişkenler", "Tür", "Kısa açıklama"],
["age, balance", "Sayısal", "Müşterinin yaşı ve ortalama yıllık bakiyesi"],
["job, marital, education", "Kategorik", "Meslek, medeni durum ve eğitim"],
["default, housing, loan", "Kategorik", "Kredi temerrüdü, konut kredisi ve kişisel kredi durumu"],
["contact, day, month", "Karma", "Son aramanın iletişim türü, ayın günü ve ayı"],
["campaign, pdays, previous", "Sayısal", "Bu kampanyadaki temas sayısı; önceki aramadan geçen gün; önceki temas sayısı"],
["poutcome", "Kategorik", "Önceki pazarlama kampanyasının sonucu"],
["duration", "Sayısal", "Mevcut aramanın süresi; bu senaryoda model girdisinden çıkarıldı"],
["y", "Hedef", "Vadeli mevduat aboneliği: yes / no"],
], [4.0*cm, 2.2*cm, 8.6*cm]),
P("Tablo 1. Veri kümesindeki değişkenlerin işlevsel grupları. Kategorik değişkenlerdeki ‘unknown’ düzeyleri, kaynağın veri sözlüğünde ayrı bir kategori olarak tutulur; eksik değer yerine otomatik olarak NaN kabul edilmemiştir." ,"CaptionTR"),
P("Kaynak dosyada 10 metin türünde ve 7 tamsayı türünde sütun bulunur (hedef y dâhil). Modelleme girdileri y ve duration çıkarıldıktan sonra 15 sütundur. Bu girdi kümesinde 9 kategorik ve 6 sayısal alan yer alır. Veri sözlüğüne göre pdays=-1, müşterinin daha önce aranmadığını gösteren özel bir koddur; sayısal eksik değer değildir [1]. Bu ayrım hem veri kalitesi yorumunda hem özellik dönüşümünde korunmuştur.")]

# 3. EDA
story += [PageBreak(), P("3. Keşifsel veri analizi", "H1TR"),
P("EDA; veri boyutu ve türleri, hedef oranı, boş hücreler, yinelenen satırlar, kategorik ‘unknown’ oranları, sayısal dağılımlar ve kaynak sırasındaki ay blokları üzerinde yürütülmüştür. Analiz eğitim-test ayrımından sonra veri kalitesini tanımlayıcı biçimde incelemiştir; test istatistikleri ön işleme parametrelerini öğrenmek veya modeli seçmek için kullanılmamıştır."),
image(FIG / "target_and_missing_values.png", height=7.0*cm),
P("Şekil 1. Hedef sınıf sayıları ve sütun bazında eksik değer görünümü. Hedef dengesizdir; ham tabloda eksik hücre bulunmamaktadır.", "CaptionTR"),
P("Veri kalite denetiminde 45.211 satırda eksik hücre ve tamamen yinelenen satır saptanmamıştır. `unknown` etiketleri en çok poutcome sütununda (36.959; %81,75), contact sütununda (13.020; %28,80), education sütununda (1.857; %4,11) görülür; job sütununda 288 kayıt (%0,64) vardır. Bu düzeylerin çokluğu, tüm değişkenlerde eksik yanıt anlamına gelmez: contact için kaynağın sözlüğü `unknown` iletişim türünü, poutcome için ise önceki kampanya bilgisinin bilinmediği/uygulanmadığı durumu kodlar. Bunları otomatik silmek veri kaybına ve iş anlamının bozulmasına yol açabilir."),
image(FIG / "numeric_feature_distributions.png", height=7.0*cm),
P("Şekil 2. Sayısal özelliklerin dağılımları. Bazı sayısal alanlarda sağa çarpıklık ve geniş aralıklar görülür; modelleme öncesinde yalnızca görsel olarak uç görünen değerleri silmek yerine sağlam ölçekleme ve ağaç tabanlı yöntemler karşılaştırılmıştır.", "CaptionTR"),
P("UCI’nin özgün veri sözlüğüne göre `day`, ayın günü (1-31) anlamındadır; bir haftanın günü değildir. Veri indirme ve okuma hattı, sayfa üzerinde görülebilen API alan etiketine değil, özgün `bank-full.csv` ve ona eşlik eden veri sözlüğüne göre doğrulanmıştır. Bu, alanı yanlış yorumlayıp haftalık sezon etkisi çıkarmayı engeller."),
image(FIG / "target_rate_by_date_block.png", height=6.8*cm),
P("Şekil 3. Kaynak sırasındaki ay bloklarında yes oranı. Dönem boyunca hedef oranı güçlü biçimde değişmektedir; modelleme ve değerlendirmede zaman sırasını korumamızın ana nedeni bu değişimdir.", "CaptionTR"),
P("Ay bloklarındaki pozitif oranlar yalnızca müşteri profiliyle açıklanamaz; kampanya dönemi, uygulama koşulları ve örnek bileşimi de değişebilir. Bu nedenle bu gözlemsel grafikten belirli bir kampanya kararının nedensel etkisi çıkarılmamıştır.")]

# 4. Preprocessing
story += [PageBreak(), P("4. Veri ön işleme", "H1TR"),
P("Ön işlemeden önce veri, kaynak satır sırası korunarak eğitim ve test kümelerine ayrılmıştır. Yaklaşık %80 eğitim oranını sağlayan ilk uygun ay bloğu başlangıcı 34.177. kayıt olduğu için, eğitim 34.177 (%75,59), test 11.034 (%24,41) satırdan oluşur. Ay blokları bölünmediği için oran tam %80 değildir. UCI, bank-full örneklerinin tarih sırasını koruduğunu bildirir; CSV’de yıl/tam zaman damgası yoktur. Bu yüzden ayrım, gerçek tarih yerine UCI tarafından sağlanan kronolojik satır sırasına göre tanımlanır."),
table([
["Küme", "Kayıt", "Veri payı", "yes oranı", "Sınır ay blokları"],
["Eğitim", "34.177", "%75,59", "%6,64", "Mayıs - Nisan"],
["Test", "11.034", "%24,41", "%27,36", "Mayıs - Kasım"],
], [2.6*cm, 2.2*cm, 2.6*cm, 2.4*cm, 5.0*cm]),
P("Tablo 2. Kronolojik satır sırasına göre eğitim-test ayrımı ve hedef oranı. Test diliminde yes oranı eğitimden 20,72 yüzde puan daha yüksektir; bu dönemsel kayma model performansının yorumunu etkiler.", "CaptionTR"),
P("Bölme sonrasında y hedefi 0/1 koduna çevrilir. Girdilerden y ve duration çıkarılır. Eksik değer gözlenmediğinden imputer eklenmemiştir. Kategorik değişkenlere eğitim katı içinde öğrenilen OneHotEncoder uygulanır; bilinmeyen düzeyler hata vermeden ele alınır. Sayısal değişkenlere RobustScaler uygulanır; ortanca ve çeyrekler arası aralık kullanımı, dağılımlardaki aşırı ölçek farklarına karşı standart ölçeklemeye göre daha dayanıklı bir seçenek sunar."),
P("pdays için `-1` sentinel değerini doğrudan sürekli gün sayısı gibi kullanmak yanıltıcıdır. Pipeline içindeki özellik mühendisliği, `previously_contacted` adlı bir ikili gösterge üretir ve hiç aranmadı işaretini 0 ile değiştirir. Böylece ‘daha önce aranmadı’ bilgisi gün sayısının büyüklüğünden ayrılır. Bu dönüşüm yalnızca ilgili eğitim katı üzerinde fit edilen pipeline içerisinde uygulanır; çapraz doğrulama/ test verisiyle önceden istatistik öğrenilmez."),
P("Tüm ön işlem adımları sklearn Pipeline ve ColumnTransformer içinde tanımlanmıştır. Böylece her CV katında encoder ve scaler yalnızca o katın eğitim alt kümesinde fit edilir. Sabit rastgelelik tohumu 42’dir. Ham veri `.gitignore` ile depodan dışarıda tutulur; `python src/data/download_data.py` ile kaynaktan yeniden indirilebilir.")]

# 5. Modeling
story += [PageBreak(), P("5. Modelleme", "H1TR"),
P("İlk referans, yalnızca sınıf önselini tahmin eden DummyClassifier modelidir. Sonra dört farklı yaklaşım karşılaştırılmıştır: lojistik regresyon, karar ağacı, Random Forest ve HistGradientBoosting. Böylece doğrusal bir model, tek ağaç, bagging tabanlı topluluk ve gradyan artırmalı ağaç yöntemi aynı zaman sıralı değerlendirme kurgusunda incelenmiştir."),
P("Adayların temel ayarları önceden sabitlenmiştir. Lojistik regresyon için C=1, max_iter=2000 ve class_weight=balanced; karar ağacı için max_depth=8, min_samples_leaf=40 ve class_weight=balanced; Random Forest için 160 ağaç, başlangıçta max_depth=12, min_samples_leaf=10, max_features=sqrt ve balanced_subsample; HistGradientBoosting için max_iter=160, learning_rate=0,08, max_leaf_nodes=15, L2 düzenlileştirme=1 ve class_weight=balanced kullanılmıştır. Değerler kapsamlı hiperparametre araması iddiası taşımaz; ders projesi kapsamında hesaplama maliyetini kontrol eden makul karşılaştırma ayarlarıdır."),
P("Eğitim verisi üzerinde 4 bölmeli TimeSeriesSplit kullanılmıştır. Bu yaklaşım her doğrulama parçasının kendisinden önceki kayıtlarla eğitilmesini sağlar; gelecekteki kayıttan geçmişe eğitim yapılmasını engeller [2]. Her CV katının hedef oranı aynı değildir; yaklaşık %4,6, %6,4, %6,1 ve %13,1 olarak değişir. Bu durum zaman içindeki hedef kaymasının yalnızca testte değil, eğitim katlarında da bulunduğunu gösterir."),
P("Birincil sıralama metriği AP’dir. Diğer metrikler aynı çapraz doğrulama tahminlerinden hesaplanmıştır. AP sınıf oranına duyarlı olduğundan fold AP’leri, fold hedef prevalansı ile birlikte yorumlanır. Eşik gerektiren metrikler modelin varsayılan 0,50 karar eşiği ile hesaplanmıştır; karar eşiği uygulamadaki yanlış pozitif ve yanlış negatif maliyetlerine göre yeniden seçilebilir."),
P("Notebook 02; modelleri, ön işleme alternatiflerini, zaman sıralı CV’yi, karmaşıklık doğrulama eğrisini, ablation deneylerini, öğrenme eğrisini, tek seferlik nihai test değerlendirmesini ve hata analizini uçtan uca içerir. Veri indirme betiği ayrı bir dosyada tutulduğu için veri dosyasını teslim paketine koyma gereği yoktur.")]

# 6. Evaluation
story += [PageBreak(), P("6. Değerlendirme ve sonuçlar", "H1TR"),
P("Tablo 3, temel ayarlardaki yöntemlerin zaman sıralı CV sonuçlarını göstermektedir. Random Forest’ın ortalama AP değeri 0,0942 ile en yüksektir; HistGradientBoosting 0,0911, lojistik regresyon 0,0902 ve karar ağacı 0,0840 değerindedir. Dummy prior 0,0753’tür. En iyi ve ikinci aday arasındaki fark yalnızca yaklaşık 0,0032 iken Random Forest AP standart sapması 0,0595’tir. Bu nedenle küçük sıralama farkı güçlü ve istatistiksel olarak kesin üstünlük kanıtı gibi sunulamaz."),
table([
["Yöntem", "AP ort. ± ss", "ROC-AUC", "Dengeli doğruluk", "F1", "Recall"],
["Random Forest", "0,0942 ± 0,0595", "0,5461", "0,5215", "0,1196", "0,1841"],
["HistGradientBoosting", "0,0911 ± 0,0525", "0,5506", "0,5280", "0,1394", "0,4928"],
["Lojistik Regresyon", "0,0902 ± 0,0520", "0,5471", "0,5279", "0,1482", "0,7279"],
["Karar Ağacı", "0,0840 ± 0,0373", "0,5354", "0,5320", "0,1459", "0,5735"],
["Dummy (prior)", "0,0753 ± 0,0378", "0,5000", "0,5000", "0,0000", "0,0000"],
], [3.25*cm, 3.1*cm, 2.0*cm, 2.65*cm, 1.5*cm, 1.5*cm]),
P("Tablo 3. Eğitim verisindeki 4 zaman sıralı CV katının ortalama performansı. AP birincil seçim ölçütüdür; AP ± ss, katlar arasındaki değişkenliği görünür kılar.", "CaptionTR"),
image(FIG / "cross_validation_model_comparison.png", height=7.0*cm),
P("Şekil 4. Çapraz doğrulama Average Precision karşılaştırması. Hata çubukları katlar arası standart sapmayı gösterir; dağılımlar örtüştüğü için model seçimi tek başına ortalama AP farkına dayanarak kesin üstünlük iddia etmez.", "CaptionTR"),
P("Random Forest için max_depth doğrulama eğrisi eğitim verisinde hesaplanmıştır. Derinlik 1’den 20’ye çıktıkça eğitim AP 0,075’ten 0,615’e yükselirken doğrulama AP 0,1037’den yaklaşık 0,0925’e düşmüştür. En yüksek doğrulama ortalaması max_depth=1 değerinde görülmüş, derinlik 2 sonucu 0,1019 ile buna yakındır. Standart sapmalar yüksek olduğundan depth=1 ve depth=2 farkını kesin üstünlük olarak yorumlamıyoruz; daha sığ ağaç daha basit ve genelleme farkı daha küçük olduğu için seçilmiştir.")]

# 6 continued: final test
story += [PageBreak(), P("6.1. Nihai model ve test kümesi", "H2TR"),
P("Seçilen model, max_depth=1 olarak sınırlandırılan Random Forest’tır; diğer temel ayarlar korunmuştur. Model tüm eğitim kümesinde tekrar fit edilmiş ve test kümesi yalnızca nihai değerlendirmede kullanılmıştır. Eşik 0,50 olarak sabit tutulmuştur. Test AP 0,4795 ve ROC-AUC 0,7585’tir. Eşik 0,50’de recall %80,92, precision %46,20, F1 0,5882, dengeli doğruluk 0,7271 ve doğruluk 0,6900 bulunmuştur."),
table([
["Gerçek \\ Tahmin", "no tahmini", "yes tahmini", "Toplam"],
["no", "5.170 (TN)", "2.845 (FP)", "8.015"],
["yes", "576 (FN)", "2.443 (TP)", "3.019"],
["Toplam", "5.746", "5.288", "11.034"],
], [4.0*cm, 3.3*cm, 3.3*cm, 2.0*cm]),
P("Tablo 4. Test kümesi karışıklık matrisi (eşik=0,50). Model ‘yes’ sınıfını yakalamaya eğilimlidir; bunun karşılığı çok sayıda no müşteriyi yes diye işaretlemesidir.", "CaptionTR"),
image(FIG / "test_confusion_and_pr_curve.png", height=7.4*cm),
P("Şekil 5. Test karışıklık matrisi ve precision-recall eğrisi. Kesikli çizgi testteki pozitif sınıf oranını gösterir. Test AP’nin 0,50’ye yakın olması, AP’nin her zaman 0-1 eşiğiyle karar vermediğini; sıralama performansını özetlediğini belirtir.", "CaptionTR"),
P("Testte 2.443 pozitif müşterinin 576’sı kaçırılmış, 2.845 negatif müşteri yanlış pozitif sınıflandırılmıştır. Kampanya ekibi daha fazla yanlış alarmı kabul edebiliyorsa yüksek recall yararlı olabilir; ancak bir telefon aramasının maliyeti yüksekse bu eşik operasyonel açıdan pahalıdır. Eşik seçimi için müşteri başına çağrı maliyeti, yanlış kaçırılan abonelik değeri ve kapasite gibi bilgiler gerekir; bunlar veri setinde bulunmadığından ekonomik optimum iddia edilmemiştir."),
P("CV’de en iyi AP 0,0942 iken test AP 0,4795 ve test prevalansı %27,36’dır. Bu iki performans doğrudan aynı dağılımda ölçülmemiştir. Eğitim CV katlarının pozitif oranı en fazla yaklaşık %13,1, testin ise %27,4’tür. Testteki daha yüksek AP, daha kolay bir dönem, farklı örnek bileşimi ve prevalence değişiminin birleşik sonucu olabilir. Dolayısıyla yalnızca test AP’ye bakıp gelecekte aynı başarının sürdürüleceği sonucuna varılamaz.")]

# 7 extension - ablation and curves
story += [PageBreak(), P("7. Ek analizler", "H1TR"), P("7.1. Ablasyon çalışması", "H2TR"),
P("Ablasyon analizinde seçilen aynı Random Forest (max_depth=1), aynı 4 katlı TimeSeriesSplit ve aynı AP metriği korunmuştur. Her varyantta tam hattaki tek bir adım çıkarılmış ya da daha basit alternatifi kullanılmıştır. Test kümesi ablation tablosuna dâhil edilmemiştir. Sonuçlar Tablo 5’te verilmiştir."),
table([
["Deney", "AP ort. ± ss", "Tam hattan fark"],
["Tam ön işleme hattı", "0,1037 ± 0,0754", "-"],
["Sayısal ölçekleme yok", "0,1037 ± 0,0754", "0,0000"],
["OneHot yerine Ordinal kodlama", "0,0988 ± 0,0666", "-0,0049"],
["pdays dönüşümü yok", "0,0970 ± 0,0607", "-0,0067"],
["Sınıf ağırlığı yok", "0,0924 ± 0,0546", "-0,0113"],
], [6.0*cm, 4.0*cm, 4.0*cm]),
P("Tablo 5. Eğitim CV’sindeki ablasyon sonuçları. Değişimler aynı model ve bölme düzeniyle ölçülmüştür; küçük farkların fold değişkenliği ışığında ihtiyatla yorumlanması gerekir.", "CaptionTR"),
P("En büyük düşüş sınıf ağırlığı kaldırıldığında görülmüştür (AP −0,0113). Bu bulgu, dengesiz hedefte azınlık sınıfını eğitim kaybında daha fazla önemsemenin yarar sağlayabildiğini destekler. `pdays` dönüşümünün çıkarılması 0,0067 AP düşüşüyle ilişkilidir; önceki kampanyayla temas olup olmadığının ayrı özellik olarak sunulması yararlıdır. OneHot yerine Ordinal kodlama AP’yi 0,0049 azaltmıştır; nominal kategorilerde yapay bir sıralama oluşturmanın etkisi bu sonuçla tutarlıdır. Sayısal ölçeklemenin etkisi Random Forest özelinde ölçülebilir biçimde nötrdür; ağaç bölünmeleri birim ölçeğine duyarlı olmadığından bu beklenen bir sonuçtur."),
P("Ablasyon farkları kat standart sapmalarından küçüktür. Dolayısıyla ‘sınıf ağırlığı kesin en iyi adımdır’ gibi istatistiksel bir hüküm çıkarılmaz; bu deney düzeninde en belirgin göreli katkı sınıf ağırlığına aittir. Alternatif veri dönemlerinde bu sıralamanın değişmesi mümkündür."),
PageBreak(), P("7.2. Öğrenme eğrisi", "H2TR"),
P("Öğrenme eğrisi, eğitim verisinin yaklaşık %20, %40, %60, %80 ve %100 düzeylerini kullanarak aynı 4 katlı zaman sıralı CV’de oluşturulmuştur. En büyük noktada 6.837 eğitim örneği kullanılmıştır; bunun nedeni TimeSeriesSplit’in ilk katında daha küçük bir eğitim penceresi bulunması ve öğrenme eğrisindeki örnek büyüklüğünün ortak CV düzenine göre belirlenmesidir."),
image(FIG / "learning_curve.png", height=7.0*cm),
P("Şekil 6. Random Forest için eğitim ve doğrulama AP öğrenme eğrileri. Gölgelendirme katlar arasındaki standart sapmayı gösterir.", "CaptionTR"),
P("Eğitim AP değerleri 0,048-0,077, doğrulama AP değerleri 0,081-0,098 aralığında dalgalanmıştır. Eğriler monoton biçimde yakınsamamış; doğrulama belirsizliği de büyüktür. Bu yüzden yalnız bu şekle bakıp daha fazla verinin performansı mutlaka artıracağını söylemek mümkün değildir. En güçlü sınırlama, yalnız örnek sayısı değil, ardışık dönemlerde değişen hedef oranı ve sınıf bileşimidir. Daha uzun bir tarih aralığından ek veri ancak zaman dağılımı ve kampanya koşulları temsil edilirse yarar sağlayabilir.")]

# 7 continued validation curve and error analysis
story += [PageBreak(), P("7.3. Karmaşıklık doğrulama eğrisi", "H2TR"),
P("Model karmaşıklığı için Random Forest’ın max_depth parametresi 1, 2, 3, 4, 6, 8, 12, 20 ve sınırsız değerlerinde incelenmiştir. Şekil 7, eğitim AP’sinin derinlikle arttığını, doğrulama AP’sinin ise derinlik 1’den sonra genel olarak azaldığını göstermektedir. Derin ağaçlar eğitim penceresini daha iyi ezberlerken geçmiş dönemden sonraki döneme taşınabilir sıralama başarısını iyileştirmemiştir. Bu, daha yüksek karmaşıklıkta aşırı uyum riskine işaret eder. Yüksek fold standart sapmaları nedeniyle en iyi sığ derinliğin belirsizliği de raporda korunmuştur."),
image(FIG / "validation_curve.png", height=8.0*cm),
P("Şekil 7. max_depth parametresi için eğitim ve doğrulama AP doğrulama eğrisi. Her nokta 4 zaman sıralı eğitim/doğrulama katının ortalamasıdır.", "CaptionTR"),
P("7.4. Hata analizi", "H2TR"),
P("Hata analizi, test kümesindeki son model tahminleriyle yapılmıştır. Karışıklık matrisi 2.845 yanlış pozitif ve 576 yanlış negatif gösterir. Yanlış pozitif sayısı yanlış negatiflerin yaklaşık 4,9 katıdır. Bu nedenle model, yes sınıfında recall’ı yükseltirken no müşterilere gereğinden fazla yes etiketi vermektedir."),
image(FIG / "test_error_by_month.png", height=6.5*cm),
P("Şekil 8. Test hatalarının ay gruplarına göre oranı. Aylara ait dönemler veri setinde birden fazla yıl içerebilir; CSV’de yıl damgası olmadığı için grafik yalnız ay etiketine göre gruplar.", "CaptionTR"),
P("Somut bulgu 1 - dönem etkisi: Test diliminde Mayıs kayıtlarının yes oranı %11,48 ve hata oranı %13,15’tir. Buna karşılık Ağustos’ta yes oranı %38,76, hata oranı %57,36; Ekim’de yes oranı %41,64, hata oranı %54,71’dir. Ay bazındaki tahmin hatası, modelin aynı biçimde her döneme taşınmadığını gösterir. Bu fark, tek başına ayın nedensel etkisi olarak yorumlanmamalıdır."),
P("Somut bulgu 2 - hata tipi ve temas özelliği: Yanlış pozitif müşterilerde `pdays` medyanı 17 ve önceki kampanya temas sayısı medyanı 1’dir; doğru tahmin grubunda bu değerler sırasıyla −1 ve 0’dır. Önceki temas bilgisi modelin abonelik eğilimini yükseltmesine katkı verse de, önceki temaslı bazı müşteriler gerçek aboneliğe dönüşmemiştir. Yanlış pozitifler kampanya temas sayısı medyanı 1 iken doğru tahminlerde 2’dir; bu fark sınıf/ay bileşimiyle karışmış olabilir."),
P("Somut bulgu 3 - iletişim bilgisinin bilinmemesi: `contact=unknown` oranı yanlış negatiflerde %5,03, doğru tahminlerde %2,96’dır. Yanlış pozitiflerde yalnızca %0,04’tür. Bu, iletişim kanalı bilinmeyen az sayıdaki pozitif müşterilerin önemli bir kısmının kaçırılabileceğini düşündürür. Oranlar betimseldir ve alt grupların toplam kayıt sayısı dikkate alınmalıdır."),
P("Somut bulgu 4 - yanlış pozitif profilinin sayısal özelliği: Balance medyanı yanlış pozitiflerde 980, doğru tahminlerde 458’dir. Ancak medyan farkı, tek başına müşteri bakiyesinin tahmini artırdığına dair nedensel yorum sağlamaz. Ayrıca test diliminde pozitif oranı eğitimden çok daha yüksek olduğundan, grup medyanları dönem farklılığından etkilenebilir."),
P("Bu bulgular ışığında öneriler: karar eşiği, yanlış arama maliyeti ve hedeflenen kapasiteye göre yalnız eğitim verisinde seçilmeli; düzenli olarak dönem bazında kalibrasyon ve performans takibi yapılmalı; daha güncel kampanya özellikleri ve tam zaman damgası toplanmalı; `unknown` düzeyi ve önceki temas bilgisi için alt grup recall’ı izlenmeli; dönemler arası kaymayı ele almak için yakın dönem verisiyle yeniden eğitim/rolling validation denenmelidir. Bu geliştirmeler yeni veri gerektirir ve bu çalışma kapsamında sonuçları ölçülmemiştir.")]

# 8 choices rationale
story += [PageBreak(), P("8. Neden bu seçimleri yaptım?", "H1TR"),
P("Hazır çözümlerle karşılaştırma. Kaggle’daki <i>Bank marketing: the call duration trap</i> çalışması görüşme süresinin arama öncesi tahminde kullanılabilirliğini inceler [7]. Bu çalışmada süreyi dışarıda bırakmak ortak bir tasarım kararıdır. Bu projenin değerlendirme düzeni özgün UCI dosyasındaki kaynak sırasını korur, ileri dönemi bağımsız test olarak ayırır ve eğitimde dört zaman sıralı katla AP üzerinden model seçer. Ön işleme seçeneklerinin katkısı aynı doğrulama düzeninde ölçülür, test hataları da dönem ve müşteri özelliklerine göre incelenir."),
P("Kırpma ve takvim değişkenleri. Bakiye ve temas sayısı için yüzde 1 ve 99 sınırları yalnızca ilgili eğitim katından öğrenilir. Kırpma negatif bakiyeleri destekler ve dağılımın merkezine dokunmaz. Log dönüşümü denenmemiştir. Ayın sinüs ve kosinüs kodlaması yıl sonu ile yıl başının yakınlığını temsil eder. Ay uzunlukları değiştiğinden ayın günü için sabit 31 günlük döngü varsayılmamıştır."),
P("Veri seçimi: Bank Marketing, sayısal ve kategorik özellikleri, hedef değişkeni ve yeterli örnek sayısını bir arada sunar. UCI’deki özgün tam kayıtlı sürüm, dersin asgari veri boyutunu rahatlıkla karşılar. Ayrıca ‘unknown’ kategorileri, özel `pdays=-1` işareti ve dengesiz hedef gibi gerçek ön işleme kararları gerektiren konular içerir. Bununla birlikte veri, eski kampanya dönemlerine aittir; sonuçların bugünkü bankacılık ortamına doğrudan taşınması beklenmemelidir."),
P("Problem tanımı ve duration kararı: Proje, arama öncesi müşteri önceliklendirme olarak tanımlandı. `duration`, UCI veri sözlüğünde mevcut telefon görüşmesinin süresi olarak tanımlanır. Bu alan çağrı bittikten sonra oluştuğu için arama öncesi senaryoda kullanılabilir değildir. Duration’ı çıkarmak, bazı hazır çözümlerde görülebilecek yüksek tahmin başarısı karşılığında yanlış tahmin anı tanımı yapmayı önler. Eğer amaç görüşmenin sonunda abonelik kararını sınıflandırmak olsaydı, problem tanımı farklı kurulmalıydı."),
P("Kronolojik bölme ve CV: UCI, tam sürümün satırlarının tarihe göre sıralandığını belirtir [1]. Rastgele bölme, eğitim ve testte benzer dönemleri karıştırarak gelecekteki dönem performansını olduğundan iyi gösterebilir. Bu nedenle zaman sırası korundu ve eğitim içinde TimeSeriesSplit kullanıldı [2]. Dezavantajı, bu tasarımda test hedef oranının eğitimden belirgin farklı olması ve CV katlarının değişkenliğinin artmasıdır. Ancak bu fark, modelin gerçek zamanlı kullanımda karşılaşabileceği dağılım kaymasını görünür kılar."),
P("Metrik: Sınıf oranı %11,70 olduğu ve amaç abone olma eğilimli müşterileri sıralamak olduğu için AP seçildi. ROC-AUC sınıflar arası sıralama bilgisini verir ancak azınlık sınıfındaki precision-recall maliyetini AP kadar doğrudan görünür kılmaz. Doğruluk, negatif çoğunluk nedeniyle ana metrik yapılmadı. Eşik metrikleri ise operasyonel trade-off’u açıklamak için kullanıldı."),
P("Ön işleme: Eksik veri imputation’ı yapılmadı çünkü kaynak CSV’de null yoktur. `unknown` etiketleri kategorik düzey olarak bırakıldı; imputation gibi yeniden yorumlanmadı. OneHotEncoder nominal değerler arasında yapay sıralama kurmaz; ablation, Ordinal alternatifin AP’yi düşürdüğünü göstermiştir. RobustScaler sayısal değerleri karşılaştırılabilir aralığa getirir; fakat Random Forest için ablation etkisinin nötr olması, ölçeklemenin her algoritmada yararlı varsayılmaması gerektiğini gösterir. `pdays` gösterge dönüşümü alanın sözlük anlamını korur."),
P("Model seçimi: Lojistik regresyon açıklanabilir ve basit bir doğrusal kıyas noktası, karar ağacı görsel olarak yorumlanabilir tek ağaç, Random Forest ve HistGradientBoosting doğrusal olmayan örüntüler için topluluk modelleridir. Random Forest AP’de ilk sıradadır fakat farklar CV standart sapmalarından küçüktür. Bu yüzden model seçiminin belirsizliği açıkça raporlanır; tek ve kesin ‘kazanan’ iddiası yoktur."),
P("Sınıf ağırlığı: `balanced` ve `balanced_subsample` ağırlıkları azınlık sınıfının eğitim kaybındaki etkisini artırır. Ablation’da bu adım kaldırılınca AP 0,0113 azalmıştır. Test eşik sonuçlarında recall artışı ile precision düşüşü birlikte görülür; sınıf ağırlığı, uygulama maliyeti bilinmeden tek başına en doğru karar eşiğini belirlemez."),
P("Tekrar üretilebilirlik: Random state 42 sabitlenmiş, bağımlılıklar requirements.txt içine yazılmış, veri edinme betiği UCI URL’sini açıkça kullanmış ve ham veri Git’e eklenmemiştir. Tablolar ile şekiller notebook hücrelerinde yeniden oluşturulur. UCI kaynağı ve veri indirme biçimi raporda belirtilmiştir.")]

# 9 failed approaches
story += [PageBreak(), P("9. Denedim, işe yaramadı", "H1TR"),
P("Bu bölüm, ölçülmemiş denemeleri yapılmış gibi göstermemek için yalnızca notebook’ta gerçekten karşılaştırılan alternatifleri ve seçim dışı kalan yöntemleri açıklar."),
P("1. Daha derin Random Forest genelleme başarısını artırmadı. max_depth 1’den 20’ye yükselirken eğitim AP’si 0,075’ten 0,615’e çıktı; doğrulama AP’si 0,1037’den 0,0925’e geriledi. Bu kurulumda derinlik artışı eğitim penceresine uyumu güçlendirdi ama sonraki zaman dilimlerini sıralama başarısını artırmadı. Daha karmaşık modelin daha iyi olacağı varsayımı desteklenmedi."),
P("2. Ordinal kodlama OneHot kodlamanın gerisinde kaldı. Meslek, medeni durum ve iletişim türü gibi sıralı olmayan kategorilere 0, 1, 2 numaraları atamak, modelin bunlar arasında büyüklük/sıra ilişkisi varmış gibi öğrenmesine yol açabilir. CV AP’si 0,1037’den 0,0988’e geriledi. Kategorik kodlama kararının model davranışını etkilediğini gördük."),
P("3. `pdays` gösterge dönüşümünü kaldırmak performansı azalttı. AP 0,0067 düştü. `-1` değerini sıradan gün sayısı olarak bırakmak, ‘önceden aranmadı’ durumunu açık olarak temsil etmedi. Bu sonuç, veri sözlüğündeki özel kodların teknik olarak işlenmesi gerektiğini gösterdi."),
P("4. Sınıf ağırlığını kaldırmak en büyük olumsuz farkı oluşturdu. AP 0,0113 azaldı. Bu modelde azınlık sınıfını tamamen normal sıklıkta ele almak, abone olacak müşterilerin sıralanmasını zayıflattı. Öte yandan ağırlık kullanımı çok sayıda yanlış pozitife yol açabildiğinden iş hedefi ile birlikte değerlendirilmelidir."),
P("5. Lojistik regresyon AP’de en iyi model olmadı, ancak başarısız sayılmaz. CV’de recall ortalaması 0,7279 ile yüksek, AP 0,0902 ve precision ortalaması 0,0839 ile düşüktür. Daha düşük karar eşiği ve yüksek duyarlılık gerektiren tarama senaryosunda tercih edilebilir; fakat burada ana sıralama metriği AP olduğu için son model seçilmedi. HistGradientBoosting de AP bakımından Random Forest’a yakın, ancak en iyi ortalamayı vermedi."),
P("Ders: tek bir toplam skor, uygulama tercihlerini tamamen belirlemez. Daha geniş arama, kalibrasyon, eşiğe dayalı maliyet optimizasyonu veya farklı dönem stratejileri ek veri ve hesaplama gerektirir. Bu analizler çalışma sınırlarının dışındadır; sonuç vermedi diye değil, mevcut tasarımın yanıtladığı sorunun dışında kaldığı için kapsam dışı bırakılmıştır."),
P("Not: İlk veri kaynağı incelemesinde UCI arayüzündeki genel API sunumuyla özgün CSV dosyasının farklı kategorik temsilini fark ettik. Proje nihai hâlinde özgün ZIP arşivindeki bank-full.csv kullanır; `unknown` değerleri null’a dönüştürülmez ve `day` alanı ayın günü olarak yorumlanır. Bu bir model deneyi değil, kaynak/doğruluk denetimi düzeltmesidir.")]

# 10 conclusion
story += [PageBreak(), P("10. Sonuç", "H1TR"),
P("Bu proje, UCI Bank Marketing verisinde arama öncesi özelliklerle vadeli mevduata abone olma tahmini için baştan sona bir sınıflandırma süreci kurmuştur. Veri kaynağı ve sözlüğü doğrulanmış, hedef dengesizliği ve dönemsel oran değişimi EDA’da incelenmiş, veri kronolojik biçimde ayrılmış ve dönüşümler Pipeline içinde eğitim verisine fit edilmiştir. Beş yöntem, dört katlı zaman sıralı CV’de karşılaştırılmıştır."),
P("CV’de Random Forest temel ayarlarla AP 0,0942 ile ilk sıradadır, fakat fold standart sapması 0,0595 ve en yakın adayla farkı küçüktür. Derinlik doğrulama eğrisi sığ ağaçların bu zaman sıralı tasarımda daha iyi ortalama AP verdiğini gösterir. max_depth=1 ile nihai model test AP 0,4795, ROC-AUC 0,7585 ve recall 0,8092 elde etmiştir. Ancak test pozitif oranı %27,36 iken eğitim pozitif oranı %6,64’tür. Bu dağılım kayması, test skorunu eğitim CV sonucundan çok daha yüksek göstermiş olabilir; performansın yeni bir tarihte aynı kalacağı garanti değildir."),
P("Modelin güçlü yanı, test dönemindeki evet müşterilerinin %80,9’unu yakalamasıdır. Zayıf yanı, 2.845 yanlış pozitif ile önemli sayıda hayır müşterisini de evet diye işaretlemesi; dönemlere göre hata oranının ciddi biçimde değişmesi ve verinin tam tarih damgası taşımamasıdır. Ablation’da sınıf ağırlığı, pdays dönüşümü ve OneHot kodlama olumlu göreli katkı göstermiş; sayısal ölçekleme Random Forest için nötr kalmıştır."),
P("Sonraki adım olarak daha güncel verilerle rolling/forward validation, tam tarih bilgisiyle ay-yıl bazlı performans izlemesi, olasılık kalibrasyonu ve iş maliyetine göre eşik seçimi önerilir. Uygulama öncesi güncel kampanya verisinde bağımsız değerlendirme gerekir. Bu rapor, mevcut tarihsel veri üzerinde akademik modelleme çalışmasıdır; bir banka için üretim kararı önerisi değildir."),
P("Bu çalışmanın tekrar üretilebilir kodu GitHub deposunda yer alır. Rapor tesliminden önce öğrenci numarası kapak sayfasına eklenmeli, tüm şekil ve tablo numaraları metinde kontrol edilmeli ve AI kullanım beyanı öğrencinin gerçek çalışma süreciyle uyumlu olacak biçimde gözden geçirilmelidir.")]

# 11 AI declaration
story += [PageBreak(), P("11. Yapay zekâ araçları kullanım beyanı", "H1TR"),
P("Bu çalışmanın hazırlanmasında OpenAI ChatGPT içindeki Codex kullanılmıştır. Araç; UCI veri kaynağının ve özgün CSV sürümünün incelenmesi, proje deposu/klasör yapısının düzenlenmesi, Python notebook ve indirme betiği taslağının oluşturulması, analiz kodunun gözden geçirilmesi, hata ayıklama, sonuç tablolarının ve grafiklerin üretilmesi, rapor metninin yapılandırılması ve Türkçe anlatımın düzenlenmesi adımlarında kullanılmıştır."),
P("Veri, kod ve sonuçlar teslim edilecek notebook ile yeniden üretilebilir şekilde tutulmuştur. Bu beyan, yapay zekâ desteğini gizlemez. Öğrenci, teslim öncesi her kod hücresini ve yorumu çalıştırıp doğrulamak, rapordaki bulguların kod çıktılarıyla eşleşmesini kontrol etmek, ders kurallarına uygunluğu değerlendirmek ve nihai içeriğin sorumluluğunu üstlenmekle yükümlüdür. Yapay zekâ aracı bağımsız bir yazar veya akademik kaynak olarak gösterilmemiştir; araç kullanımı kaynakçada değil bu bölümde açıklanmıştır."),
P("Bu metin, mevcut proje sürecinde yapılan kullanımın doğru bir özeti olarak taslaklanmıştır. Öğrenci farklı bir kullanım yaptıysa veya belirli önerileri uygulamadıysa beyanı teslimden önce gerçeğe uygun hâle getirmelidir.")]

# 12 references
story += [PageBreak(), P("12. Kaynakça", "H1TR"),
P("[1] Moro, S., Rita, P. & Cortez, P. (2014). Bank Marketing [Dataset]. UCI Machine Learning Repository. DOI: 10.24432/C5K306. https://doi.org/10.24432/C5K306. Veri seti sayfası: https://archive.ics.uci.edu/dataset/222/bank+marketing (Erişim: 2 Aralık 2026).", "ReferenceTR"),
P("[2] Scikit-learn Developers. TimeSeriesSplit - scikit-learn documentation. https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html (Erişim: 2 Aralık 2026).", "ReferenceTR"),
P("[3] Scikit-learn Developers. Model evaluation: quantifying the quality of predictions. https://scikit-learn.org/stable/modules/model_evaluation.html (Erişim: 2 Aralık 2026).", "ReferenceTR"),
P("[4] Scikit-learn Developers. Validation curves and learning curves. https://scikit-learn.org/stable/modules/learning_curve.html (Erişim: 2 Aralık 2026).", "ReferenceTR"),
P("[5] Moro, S., Cortez, P. & Rita, P. (2014). A data-driven approach to predict the success of bank telemarketing. Decision Support Systems, 62, 22-31. https://doi.org/10.1016/j.dss.2014.03.001.", "ReferenceTR"),
P("[6] Ahsen Nur. Bank-Marketing proje deposu. Kaynak kod, notebook’lar ve yeniden üretilebilir analiz çıktıları. https://github.com/Ahsen-Nur/Bank-Marketing (Erişim: 2 Aralık 2026).", "ReferenceTR"),
P("[7] Borysenko, V. Bank marketing: the call duration trap. Kaggle. https://www.kaggle.com/code/volodymyrborysenko/bank-marketing-the-call-duration-trap", "ReferenceTR"),
Spacer(1, 0.5*cm), P("Ekler", "H1TR"),
P("Ek A - Dosya yapısı: `src/data/download_data.py` UCI ZIP arşivini indirip özgün `bank-full.csv` dosyasını `data/raw/` altına çıkarır. `notebooks/01_data_audit.ipynb` veri denetimi, EDA ve split özeti üretir. `notebooks/02_modeling_experiments.ipynb` CV karşılaştırması, hiperparametre doğrulama eğrisi, ablation, öğrenme eğrisi, test değerlendirmesi ve hata analizini üretir. `reports/figures/` şekilleri, `reports/tables/` tabloları içerir. Ham veri dosyası `.gitignore` ile dışarıda bırakılır."),
P("Ek B - Çalıştırma: Python ortamını oluşturup `pip install -r requirements.txt` komutunu çalıştırın. Proje kökünde `python src/data/download_data.py` ile veriyi indirin. Ardından notebook’ları sırasıyla çalıştırın. Modelleme defteri, test kümesini yalnızca model seçimi ve CV tamamlandıktan sonra kullanır. Tohum 42’dir.")]

OUT.parent.mkdir(parents=True, exist_ok=True)
doc = SimpleDocTemplate(
    str(OUT), pagesize=A4, rightMargin=2.4*cm, leftMargin=2.4*cm,
    topMargin=2.05*cm, bottomMargin=2.0*cm,
    title="Bank Marketing - BYM447 Proje Raporu Taslağı",
    author="Ahsen Nur",
    subject="UCI Bank Marketing veri seti üzerinde zaman sıralı sınıflandırma çalışması",
)
doc.build(story, onFirstPage=draw_page, onLaterPages=draw_page)
print(OUT)
