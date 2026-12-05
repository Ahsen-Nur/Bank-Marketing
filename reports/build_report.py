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
P("pdays için `-1` sentinel değerini doğrudan sürekli gün sayısı gibi kullanmak yanıltıcıdır. Pipeline içindeki özellik mühendisliği, `previously_contacted` adlı bir ikili gösterge üretir ve hiç aranmadı işaretini 0 ile değiştirir. UCI sözlüğünde campaign mevcut son teması da içerdiğinden, modelleme hattı bu sayaçtan bir azaltarak tahmin anından önceki tamamlanmış temas sayısını kullanır. Böylece ‘daha önce aranmadı’ bilgisi gün sayısının büyüklüğünden ayrılır. Bu dönüşüm yalnızca ilgili eğitim katı üzerinde fit edilen pipeline içerisinde uygulanır; çapraz doğrulama/ test verisiyle önceden istatistik öğrenilmez."),
P("Tüm ön işlem adımları sklearn Pipeline ve ColumnTransformer içinde tanımlanmıştır. Böylece her CV katında encoder ve scaler yalnızca o katın eğitim alt kümesinde fit edilir. Sabit rastgelelik tohumu 42’dir. Ham veri `.gitignore` ile depodan dışarıda tutulur; `python src/data/download_data.py` ile kaynaktan yeniden indirilebilir.")]

# 5. Modeling
story += [PageBreak(), P("5. Modelleme", "H1TR"),
P("İlk referans, yalnızca sınıf önselini tahmin eden DummyClassifier modelidir. Sonra dört farklı yaklaşım karşılaştırılmıştır: lojistik regresyon, karar ağacı, Random Forest ve HistGradientBoosting. Böylece doğrusal bir model, tek ağaç, bagging tabanlı topluluk ve gradyan artırmalı ağaç yöntemi aynı zaman sıralı değerlendirme kurgusunda incelenmiştir."),
P("Adayların temel ayarları önceden sabitlenmiştir. Lojistik regresyon için C=1, max_iter=2000 ve class_weight=balanced; karar ağacı için max_depth=8, min_samples_leaf=40 ve class_weight=balanced; Random Forest için 160 ağaç, başlangıçta max_depth=12, min_samples_leaf=10, max_features=sqrt ve balanced_subsample; HistGradientBoosting için max_iter=160, learning_rate=0,08, max_leaf_nodes=15, L2 düzenlileştirme=1 ve class_weight=balanced kullanılmıştır. Değerler kapsamlı hiperparametre araması iddiası taşımaz; ders projesi kapsamında hesaplama maliyetini kontrol eden makul karşılaştırma ayarlarıdır."),
P("Eğitim verisi üzerinde 4 bölmeli TimeSeriesSplit kullanılmıştır. Bu yaklaşım her doğrulama parçasının kendisinden önceki kayıtlarla eğitilmesini sağlar; gelecekteki kayıttan geçmişe eğitim yapılmasını engeller [2]. Her CV katının hedef oranı aynı değildir; yaklaşık %4,6, %6,4, %6,1 ve %13,1 olarak değişir. Bu durum zaman içindeki hedef kaymasının yalnızca testte değil, eğitim katlarında da bulunduğunu gösterir."),
P("Birincil sıralama metriği AP’dir. Diğer metrikler aynı çapraz doğrulama tahminlerinden hesaplanmıştır. AP sınıf oranına duyarlı olduğundan fold AP’leri, fold hedef prevalansı ile birlikte yorumlanır. Eşik gerektiren metrikler modelin varsayılan 0,50 karar eşiği ile hesaplanmıştır; karar eşiği uygulamadaki yanlış pozitif ve yanlış negatif maliyetlerine göre yeniden seçilebilir."),
P("Notebook 02; modelleri, ön işleme alternatiflerini, zaman sıralı CV’yi, karmaşıklık doğrulama eğrisini, ablation deneylerini, öğrenme eğrisini, tek seferlik nihai test değerlendirmesini ve hata analizini uçtan uca içerir. Veri indirme betiği ayrı bir dosyada tutulduğu için veri dosyasını teslim paketine koyma gereği yoktur.")]

# 6. Değerlendirme ve 7. Ek analizler — tablolar notebook çıktılarından okunur.
cv = pd.read_csv(TAB / "cross_validation_comparison.csv")
cv = cv.sort_values("average_precision ortalama", ascending=False).reset_index(drop=True)
ablation = pd.read_csv(TAB / "ablation_comparison.csv")
test_metrics = pd.read_csv(TAB / "test_metrics.csv", index_col=0)["Test sonucu"]
split = pd.read_csv(TAB / "train_test_split_summary.csv").set_index("Küme")
confusion = pd.read_csv(TAB / "test_confusion_matrix.csv", index_col=0)
learning = pd.read_csv(TAB / "learning_curve.csv")
validation = pd.read_csv(TAB / "validation_curve.csv")
month_errors = pd.read_csv(TAB / "test_error_by_month.csv", index_col=0)
numeric_errors = pd.read_csv(TAB / "test_error_numeric_summary.csv", index_col=0)
feature_importance = pd.read_csv(TAB / "cv_feature_importance.csv", index_col=0)
pruning_search = pd.read_csv(TAB / "pruning_search.csv")
threshold_test = pd.read_csv(TAB / "threshold_test_comparison.csv").set_index("Karar kuralı")
tuned_threshold_name = next(name for name in threshold_test.index if name.startswith("CV dengeli eşik"))
tuned_threshold_metrics = threshold_test.loc[tuned_threshold_name]
all_no_metrics = threshold_test.loc["Referans: hepsi no"]

def tr(value, digits=4):
    return f"{value:.{digits}f}".replace(".", ",")

best = cv.iloc[0]
runner_up = cv.iloc[1]
dummy = cv.loc[cv["Yöntem"].eq("Dummy (prior)")].iloc[0]
train_rate = split.loc["Eğitim", "Abonelik oranı (yes)"]
test_rate = split.loc["Test", "Abonelik oranı (yes)"]
total_fp = int(confusion.loc["Gerçek no", "Tahmin yes"])
total_fn = int(confusion.loc["Gerçek yes", "Tahmin no"])
total_tp = int(confusion.loc["Gerçek yes", "Tahmin yes"])
total_tn = int(confusion.loc["Gerçek no", "Tahmin no"])

story += [PageBreak(), P("6. Değerlendirme ve sonuçlar", "H1TR"),
P(f"Dört bölmeli TimeSeriesSplit sonuçlarında en yüksek ortalama AP {best['average_precision ortalama']:.4f} ile {best['Yöntem']} modelindedir. İkinci sıradaki {runner_up['Yöntem']} ile fark {best['average_precision ortalama']-runner_up['average_precision ortalama']:.4f}; birinci modelin kat standart sapması {best['average_precision ss']:.4f} düzeyindedir. Dummy prior AP'si {dummy['average_precision ortalama']:.4f}'tür. Küçük fark ve fold değişkenliği kesin üstünlük iddiasını desteklemez."),
table([["Yöntem", "AP ort. ± ss", "ROC-AUC", "Dengeli doğruluk", "F1", "Recall"]] + [
    [r["Yöntem"], f"{r['average_precision ortalama']:.4f} ± {r['average_precision ss']:.4f}", f"{r['roc_auc ortalama']:.4f}", f"{r['balanced_accuracy ortalama']:.4f}", f"{r['f1 ortalama']:.4f}", f"{r['recall ortalama']:.4f}"]
    for _, r in cv.iterrows()
], [3.25*cm, 3.1*cm, 2.0*cm, 2.65*cm, 1.5*cm, 1.5*cm]),
P("Tablo 3. Eğitim dilimindeki dört zaman sıralı CV katının ortalaması ve standart sapması. AP birincil seçim ölçütüdür.", "CaptionTR"),
image(FIG / "cross_validation_model_comparison.png", height=7.0*cm),
P("Şekil 4. Modellerin CV Average Precision sonuçları; hata çubukları fold standart sapmasını gösterir.", "CaptionTR"),
P(f"Doğrulama eğrisi {best['Yöntem']} modeli için tek karmaşıklık parametresini değiştirmiştir. En yüksek ortalama doğrulama AP {validation.loc[validation['valid_mean'].idxmax(), 'valid_mean']:.4f} değeridir; bu parametre düzeyi eğitim verisindeki CV ile seçilmiştir. Seçim aynı CV düzenini model ailesi karşılaştırması için de kullandığından küçük seçim farklarında iyimserlik olasılığı vardır; test kümesi bağımsız nihai değerlendirme için saklanmıştır."),
P("6.1. Nihai model ve test kümesi", "H2TR"),
P(f"Nihai model {best['Yöntem']} olup, CV doğrulama eğrisinde seçilen parametreyle tam eğitim dilimine yeniden uydurulmuştur. Test AP={test_metrics['Average Precision']:.4f}, ROC-AUC={test_metrics['ROC-AUC']:.4f}, dengeli doğruluk={test_metrics['Dengeli doğruluk']:.4f}. Eşik 0,50'de precision={test_metrics['Precision (eşik=0.50)']:.4f}, recall={test_metrics['Recall (eşik=0.50)']:.4f}, F1={test_metrics['F1 (eşik=0.50)']:.4f} ve doğruluk={test_metrics['Doğruluk']:.4f}. Test pozitif oranı %{test_rate*100:.2f}, eğitim oranı %{train_rate*100:.2f}; bu dağılım farkı skorların aktarımını sınırlar."),
P(f"Aynı eğitim içi zaman CV'sinde 12 kombinasyonlu sınırlı ağaç araması en yüksek ortalama AP'yi max_depth={int(pruning_search.iloc[0]['max_depth'])}, min_samples_leaf={int(pruning_search.iloc[0]['min_samples_leaf'])} ayarında vermiştir (AP={pruning_search.iloc[0]['AP ortalama']:.4f} ± {pruning_search.iloc[0]['AP ss']:.4f}); mevcut seçimi değiştirmemiştir. Dengeli doğruluğa göre CV'de seçilen eşik {tuned_threshold_name.split()[-1]} testte accuracy={tuned_threshold_metrics['Accuracy']:.4f}, precision={tuned_threshold_metrics['Precision']:.4f}, recall={tuned_threshold_metrics['Recall']:.4f} vermiştir. 0,50 eşiğine göre accuracy artarken recall düşmüştür; AP ve ROC-AUC gibi sıralama metrikleri eşik değişiminden etkilenmez. Herkese no deme referansı accuracy={all_no_metrics['Accuracy']:.4f} sağlasa da recall sıfırdır. Bu nedenle yalnız accuracy'yi artıran eşik kampanya hedefi için uygun kabul edilmemiştir."),
table([["Gerçek \\ Tahmin", "Tahmin no", "Tahmin yes", "Toplam"],
       ["Gerçek no", f"{total_tn:,} (TN)", f"{total_fp:,} (FP)", f"{total_tn+total_fp:,}"],
       ["Gerçek yes", f"{total_fn:,} (FN)", f"{total_tp:,} (TP)", f"{total_fn+total_tp:,}"],
       ["Toplam", f"{total_tn+total_fn:,}", f"{total_fp+total_tp:,}", f"{total_tn+total_fp+total_fn+total_tp:,}"]], [4.0*cm, 3.3*cm, 3.3*cm, 2.0*cm]),
P("Tablo 4. Nihai test karışıklık matrisi (eşik=0,50).", "CaptionTR"),
image(FIG / "test_confusion_and_pr_curve.png", height=7.4*cm),
P("Şekil 5. Test karışıklık matrisi ve precision-recall eğrisi. Kesikli çizgi test pozitif oranıdır.", "CaptionTR"),
P(f"Model, varsayılan 0,50 eşiğinde {total_tp:,} pozitif müşteriyi doğru yakalarken {total_fn:,} pozitif müşteriyi kaçırmış ve {total_fp:,} negatif müşteriyi yanlış pozitif işaretlemiştir. Test AP'si test pozitif oranı %{test_rate*100:.2f}'nin üzerindedir; buna karşılık ROC-AUC={test_metrics['ROC-AUC']:.3f} sınırlı ayrıştırma gücüne işaret eder. Eşik; çağrı kapasitesi ve hata maliyetleri tanımlanarak eğitim/doğrulama verisinde seçilmelidir. Bu nedenle CV'den seçilen dengeli doğruluk eşiği ayrıca raporlanmış, testteki accuracy artışı recall düşüşüyle birlikte değerlendirilmiştir."),
P("7. Ek analizler", "H1TR"), P("7.1. Ablasyon çalışması", "H2TR"),
P("Aynı seçilmiş model, hiperparametre, CV katları ve AP metriği korunmuştur. Her varyantta tek bir ön işleme adımı kaldırılmış veya daha basit bir alternatifle değiştirilmiştir. Test kümesi ablasyona katılmamıştır."),
table([["Deney", "AP ort. ± ss", "Tam hatta göre fark"]] + [
    [r["Deney"], f"{r['AP ortalama']:.4f} ± {r['AP ss']:.4f}", f"{r['Tam hatta göre fark']:+.4f}"]
    for _, r in ablation.iterrows()
], [6.0*cm, 4.0*cm, 4.0*cm]),
P("Tablo 5. Eğitim CV'sinde tam ön işleme hattına göre ablasyon sonuçları.", "CaptionTR"),
P(f"En büyük AP düşüşü {ablation.loc[ablation['Tam hatta göre fark'].idxmin(), 'Deney']} varyantında ({ablation['Tam hatta göre fark'].min():+.4f}) gözlenmiştir. Kırpma kaldırıldığında fark {ablation.loc[ablation['Deney'].eq('Aykırı değer kırpma yok'), 'Tam hatta göre fark'].iloc[0]:+.4f}; pdays dönüşümü kaldırıldığında {ablation.loc[ablation['Deney'].str.startswith('pdays'), 'Tam hatta göre fark'].iloc[0]:+.4f} olmuştur. Pozitif fark ilgili adımın tam hatta eklenmesinin bu CV düzeninde katkı sağlamadığını gösterir. Tüm farklar fold değişkenliğiyle birlikte yorumlanmalıdır."),
P("7.2. Öğrenme eğrisi", "H2TR"),
P(f"Öğrenme eğrisinde eğitim diliminin ilk %80'i büyüyen eğitim havuzu, son %20'si sabit ileri dönem doğrulaması olarak kullanılmıştır. Son nokta havuzun tamamıdır ({int(learning.iloc[-1]['Eğitim örneği']):,} gözlem); sabit doğrulama penceresi nihai test değildir. Doğrulama AP'si %10 noktada {learning.iloc[0]['Doğrulama AP']:.4f}, %100 noktada {learning.iloc[-1]['Doğrulama AP']:.4f} olmuştur. Tek doğrulama döneminde dalgalanma ve hedef oranı değişimi nedeniyle ek verinin gelecekteki performansı kesin artıracağı söylenemez."),
image(FIG / "learning_curve.png", height=7.0*cm),
P("Şekil 6. Sabit ileri dönem doğrulama penceresiyle ölçülen eğitim ve doğrulama AP. AP prevalansa duyarlı olduğundan sınıf oranı farkı yorumlanmalıdır.", "CaptionTR"),
P("7.3. Karmaşıklık doğrulama eğrisi", "H2TR"),
P(f"Seçilen modelin karmaşıklık parametresi için doğrulama AP'si {validation['valid_mean'].min():.4f}–{validation['valid_mean'].max():.4f} aralığında değişmiştir. Eğitim AP'si artarken doğrulama AP'sinin plato yapması veya düşmesi daha karmaşık ağacın geçmiş dönem örüntülerine uyum riskini gösterir. Değerler dönem sıralı fold değişkenliğiyle birlikte değerlendirilmelidir."),
image(FIG / "validation_curve.png", height=8.0*cm),
P("Şekil 7. Seçilen model için karmaşıklık parametresinin eğitim ve doğrulama AP'sine etkisi.", "CaptionTR"),
P("7.4. Hata analizi", "H2TR"),
image(FIG / "test_error_by_month.png", height=6.5*cm),
P("Şekil 8. Test hata oranının ay etiketine göre dağılımı. Yıl damgası bulunmadığından aynı ay adı farklı dönemleri birleştirebilir.", "CaptionTR")]

month_names_tr = {"jan": "Ocak", "feb": "Şubat", "mar": "Mart", "apr": "Nisan", "may": "Mayıs", "jun": "Haziran", "jul": "Temmuz", "aug": "Ağustos", "sep": "Eylül", "oct": "Ekim", "nov": "Kasım", "dec": "Aralık"}
worst_month = month_names_tr.get(str(month_errors["hata_oranı"].idxmax()), str(month_errors["hata_oranı"].idxmax()))
best_month = month_names_tr.get(str(month_errors["hata_oranı"].idxmin()), str(month_errors["hata_oranı"].idxmin()))
fp_balance = numeric_errors.loc["balance", "False Positive"]
correct_balance = numeric_errors.loc["balance", "Correct"]
fn_pdays = numeric_errors.loc["pdays", "False Negative"]
correct_pdays = numeric_errors.loc["pdays", "Correct"]
story += [
P(f"Somut bulgu 1 — dönem farkı: en yüksek aylık hata oranı {worst_month} ayında %{month_errors.loc[worst_month, 'hata_oranı']*100:.1f} ({int(month_errors.loc[worst_month, 'kayıt']):,} kayıt); en düşük oran {best_month} ayında %{month_errors.loc[best_month, 'hata_oranı']*100:.1f} ({int(month_errors.loc[best_month, 'kayıt']):,} kayıt). Bu ay gruplarının hedef oranları farklıdır; fark nedensel ay etkisi değildir."),
P(f"Somut bulgu 2 — hata türü: yanlış pozitif sayısı {total_fp:,}, yanlış negatif sayısı {total_fn:,} olup, model birçok negatif müşteriye yes etiketi vermektedir. Eşik maliyeti/kapasitesi bilinmediğinden bu trade-off'un operasyonel olarak uygunluğu belirlenemez."),
P(f"Somut bulgu 3 — müşteri profili: yanlış pozitiflerde balance medyanı {fp_balance:.1f}, doğru tahminlerde {correct_balance:.1f}; yanlış negatiflerde pdays medyanı {fn_pdays:.1f}, doğru tahminlerde {correct_pdays:.1f}'dir. Bu betimsel farklar dönem ve müşteri bileşimiyle karışabilir; nedensellik göstermez."),
P("İyileştirme önerileri: karar eşiğini yalnız eğitim dönemindeki doğrulama tahminlerinde maliyet/kapasite hedefiyle seçmek; tam tarih damgası ve daha güncel kampanya verisi toplamak; dönem bazında AP, recall ve hata oranını izlemek; yakın dönem rolling değerlendirmeyi denemek. Bu öneriler mevcut veriyle ölçülmemiştir.")]

# Yöntem tercihleri ve deney sonuçlarının teknik değerlendirmesi
story += [PageBreak(), P("8. Yöntemsel tercihlerin gerekçesi", "H1TR"),
P("Tahmin anı: hedef, mevcut son temasın ardından oluşur. UCI veri sözlüğünde duration görüşme süresi olarak son temasla ilişkili bir alandır; kampanya tamamlandıktan sonra bilinir. campaign toplamı da son teması içerir. Bu nedenle duration çıkarılmış, campaign sayısından bir azaltılarak yalnızca mevcut temastan önceki tamamlanmış temas sayısı modele verilmiştir. contact, day ve month planlanan temas için arama öncesinde bilinebilir girdiler olarak tutulmuştur."),
P("Değerlendirme: UCI dosyası kayıtları kronolojik sırada sunar; yıl ve tam zaman damgası olmadığı için kaynak sırası yaklaşık zaman göstergesi kabul edilmiştir. Ay blokları arasında yapılan eğitim/test ayrımı ve TimeSeriesSplit, geleceği geçmişten tahmin etme sorusunu rastgele bölmeden daha doğrudan sınar. Eğitim pozitif oranı %6,64, test oranı %27,36 olduğundan bu tasarım aynı zamanda ciddi dönem dağılımı farkını ortaya çıkarır."),
P("Metrik ve modeller: azınlık sınıfını sıralama amacı nedeniyle Average Precision birincil ölçüttür. Doğruluk çoğunluk sınıfı nedeniyle tek başına yeterli değildir. Lojistik regresyon doğrusal kıyas, karar ağacı tek ağaç, Random Forest ve HistGradientBoosting doğrusal olmayan topluluk adaylarıdır. Model ailesi CV ortalamasına göre seçilmiş; bu seçimin kesin üstünlük olmadığı fold standart sapmaları ve yakın AP değerleriyle belirtilmiştir."),
P("Ön işleme: unknown kategorileri sözlük anlamı korunarak kategori düzeyi bırakılmış, boş hücre olmadığı için imputation yapılmamıştır. pdays=-1 göstergesi ayrı modellenmiştir. Nominal değişkenler OneHotEncoder ile kodlanmıştır. Ölçekleme ve kırpma ağaç modelinde beklenen biçimde performansı artırmayabilir; bu nedenle katkılarını ölçmeden evrensel yarar varsayılmamıştır."),
P("İncelenen beş Kaggle notebook'unda 41.188 × 20 boyutlu, day_of_week ve makroekonomik göstergeler içeren bank-additional-kökenli varyant görülür; bu proje 45.211 satırlı özgün bank-full.csv sürümünü kullanır. Değişken kümesi ve veri sürümü farklı olduğundan bu notebook'lardaki metriklerle doğrudan performans kıyası yapılmamıştır [8-12]. Paylaşılan CatBoost çalışması da kronolojik dış test uygular; bu nedenle zaman sıralı test tek başına özgün katkı sayılmaz [12]."),
P("İncelenen notebook'ların bir kısmı rastgele bölme, çoğunluk sınıfına yakın doğruluk, eğitim verisi üzerinde tahmin veya ham grup sayımlarına dayanır. Genel karşılaştırma ve kaynakça reports/project_differences.md dosyasında verilmiştir [8-12]. Bu projenin yöntemsel farkı, arama öncesi tahmin anını açıkça sabitlemesi (duration dışarıda, mevcut aramayı da içeren campaign yerine campaign-1), iç model karşılaştırmasını eğitim bölümündeki TimeSeriesSplit ile yapması, AP'yi öncelikli ölçüt seçmesi, ablation uygulaması ve dönemsel test hatalarını incelemesidir. Bu, yeni algoritma ya da nedensel etki iddiası değildir."),
P("Hugging Face veri kartı da 45.211 satırlı bank-full.csv alanlarını kullanır; ancak pdays=-1 değerini 999'a dönüştürüp kategorileri ClassLabel kodlarıyla sunar [13]. GitHub SQL projesi betimleyici oranlar verir; README'deki bazı aksiyon önerileri nedensel etki veya doğrulanmış tahmin gücü olarak yorumlanmamalıdır [14]. Bu raporda da gözlemsel ilişkiler nedensel iş önerisi gibi sunulmamıştır."),
PageBreak(), P("9. Deney sonuçlarının teknik değerlendirmesi", "H1TR"),
P(f"Temel CV karşılaştırmasında {best['Yöntem']} AP={best['average_precision ortalama']:.4f} ile ilk sıradadır; Random Forest AP={cv.loc[cv['Yöntem'].eq('Rastgele Orman'), 'average_precision ortalama'].iloc[0]:.4f}. Fark {best['average_precision ortalama']-cv.loc[cv['Yöntem'].eq('Rastgele Orman'), 'average_precision ortalama'].iloc[0]:.4f} olduğundan Random Forest'ın belirgin biçimde başarısız olduğu söylenemez; bu CV düzeninde en yüksek ortalama AP'yi vermemiştir."),
P(f"Karmaşıklık eğrisinde seçilen parametre düzeyi {validation.loc[validation['valid_mean'].idxmax(), 'parametre']}; daha karmaşık seçenekler daha yüksek eğitim AP'si sunsa da en iyi doğrulama AP'sini aşamamıştır. Bu, model kapasitesini artırmanın ileri dönem sıralama başarısını otomatik olarak artırmadığını gösterir."),
P(f"OneHotEncoder yerine OrdinalEncoder kullanımı tam hatta göre {ablation.loc[ablation['Deney'].eq('OneHot yerine Ordinal kodlama'), 'Tam hatta göre fark'].iloc[0]:+.4f} AP değişimi vermiştir. Sayısal kırpma kaldırıldığında değişim {ablation.loc[ablation['Deney'].eq('Aykırı değer kırpma yok'), 'Tam hatta göre fark'].iloc[0]:+.4f}; ölçekleme kaldırıldığında {ablation.loc[ablation['Deney'].eq('Sayısal ölçekleme yok'), 'Tam hatta göre fark'].iloc[0]:+.4f}; pdays dönüşümü kaldırıldığında {ablation.loc[ablation['Deney'].str.startswith('pdays'), 'Tam hatta göre fark'].iloc[0]:+.4f} olmuştur. Bu sonuçlar kırpma/ölçekleme/pdays dönüşümünün bu karar ağacı ve dönem bölmelerinde ölçülebilir AP yararı sağlamadığını gösterir; farklar fold değişkenliğiyle kıyaslanmalıdır."),
P(f"Sınıf ağırlığını kaldırma {ablation.loc[ablation['Deney'].eq('Sınıf ağırlığı yok'), 'Tam hatta göre fark'].iloc[0]:+.4f} AP değişimi oluşturmuştur. Ablasyon sonucu sınıf ağırlığının göreli katkı sağladığıyla uyumludur; 0,50 eşikli testte precision={test_metrics['Precision (eşik=0.50)']:.3f} ve recall={test_metrics['Recall (eşik=0.50)']:.3f} değerindedir. CV'den seçilen karar eşiği testte accuracy'yi artırmış, recall'ı düşürmüştür; operasyonel karar için kapasite ve hata maliyetleri belirlenmelidir."),
P("Öğrenme eğrisi tek bir ileri dönem penceresiyle sınırlıdır ve AP sınıf oranına duyarlıdır. Bu nedenle sonuç vermeyen yaklaşım iddiaları yalnızca gerçekten karşılaştırılan CV/ablasyon/parametre değerleriyle sınırlı tutulmuştur; denenmemiş log dönüşümü, kalibrasyon veya farklı zaman pencereleri yapılmış deney gibi sunulmamıştır.")]

# 10. Sonuç
story += [PageBreak(), P("10. Sonuç", "H1TR"),
P(f"UCI Bank Marketing verisinde arama öncesi özelliklerle abonelik tahmini için veri kaynağı denetlenmiş, zaman sıralı eğitim/test tasarımı kurulmuş, dönüşümler pipeline içinde uygulanmış ve beş yöntem CV'de karşılaştırılmıştır. Nihai CV seçimi {best['Yöntem']} modelidir; ortalama AP {best['average_precision ortalama']:.4f} ± {best['average_precision ss']:.4f}, Dummy referansı {dummy['average_precision ortalama']:.4f} AP'dir. Yakın sonuçlar ve kat değişkenliği model seçiminin belirsizliğini gösterir."),
P(f"Test döneminde AP={test_metrics['Average Precision']:.4f}, ROC-AUC={test_metrics['ROC-AUC']:.4f} elde edilmiştir. 0,50 eşiğinde precision={test_metrics['Precision (eşik=0.50)']:.4f}, recall={test_metrics['Recall (eşik=0.50)']:.4f}; CV'de seçilen dengeli doğruluk eşiğinde accuracy={tuned_threshold_metrics['Accuracy']:.4f}, precision={tuned_threshold_metrics['Precision']:.4f}, recall={tuned_threshold_metrics['Recall']:.4f} olmuştur. Test pozitif oranının %{test_rate*100:.2f} olması eğitimdeki %{train_rate*100:.2f} oranından belirgin biçimde farklıdır. Model testte {total_fp:,} yanlış pozitif ve {total_fn:,} yanlış negatif üretmiştir; eşik/kapasite tercihi iş maliyetleri bilinmeden optimize edilemez."),
P("Ablasyonda Ordinal kodlama ve sınıf ağırlığını kaldırma AP'yi düşürmüş; kırpma, ölçekleme ve pdays dönüşümünün kaldırılması bu çalışmanın fold ortalamalarında AP'yi az miktarda artırmıştır. Farklar kat belirsizliğiyle aynı büyüklük mertebesindedir; sonuçlar yalnızca mevcut veri ve bölme düzeni için geçerlidir. Hata oranları ay grupları arasında değişmiş, bazı müşteri özellikleri hata türleriyle birlikte farklılaşmıştır; bu ilişkiler nedensel değildir."),
P("Sonraki çalışma için güncel kampanya verisi ve tam tarih damgası, rolling ileri dönem doğrulaması, kalibrasyon ve maliyet/kapasiteye göre eşik seçimi önerilir. Bu analiz tarihsel veri üzerinde akademik bir sınıflandırma çalışmasıdır; üretim performansını garanti etmez."),
P("Rapor sonuçları, notebook çıktılarıyla eşleştirilmelidir. Öğrenci numarası ve gerçek AI kullanım beyanı teslimden önce tamamlanmalıdır.")]

# 11 AI declaration
story += [PageBreak(), P("11. Yapay zekâ araçları kullanım beyanı", "H1TR"),
P("Bu çalışmanın hazırlanmasında OpenAI ChatGPT içindeki Codex kullanılmıştır. Araç; UCI veri kaynağının ve özgün CSV sürümünün incelenmesi, proje deposu/klasör yapısının düzenlenmesi, Python notebook ve indirme betiği taslağının oluşturulması, analiz kodunun gözden geçirilmesi, hata ayıklama, sonuç tablolarının ve grafiklerin üretilmesi, rapor metninin yapılandırılması ve Türkçe anlatımın düzenlenmesi adımlarında kullanılmıştır."),
P("Bu son revizyonda Codex, tahmin anı ve özellik sızıntısı denetimi, campaign değişkeninin zamana uygun dönüşümü, notebook ve README açıklamalarının düzenlenmesi, analiz hücrelerinin çalıştırılması, tabloların/grafiklerin yeniden üretilmesi ve sonuçlara dayalı teknik yorumların yazılması için kullanılmıştır. Önceki çalışma aşamalarında yapılan kullanım, bu beyanın son hâlinde öğrenci tarafından ayrıca doğrulanmalıdır."),
P("Veri, kod ve sonuçlar teslim edilecek notebook ile yeniden üretilebilir şekilde tutulmuştur. Bu beyan, yapay zekâ desteğini gizlemez. Öğrenci, teslim öncesi her kod hücresini ve yorumu çalıştırıp doğrulamak, rapordaki bulguların kod çıktılarıyla eşleşmesini kontrol etmek, ders kurallarına uygunluğu değerlendirmek ve nihai içeriğin sorumluluğunu üstlenmekle yükümlüdür. Yapay zekâ aracı bağımsız bir yazar veya akademik kaynak olarak gösterilmemiştir; araç kullanımı kaynakçada değil bu bölümde açıklanmıştır."),
P("Bu metin, mevcut proje sürecinde yapılan kullanımın doğru bir özeti olarak taslaklanmıştır. Öğrenci farklı bir kullanım yaptıysa veya belirli önerileri uygulamadıysa beyanı teslimden önce gerçeğe uygun hâle getirmelidir.")]

# 12 references
story += [PageBreak(), P("12. Kaynakça", "H1TR"),
P("[1] Moro, S., Rita, P. & Cortez, P. (2014). Bank Marketing [Dataset]. UCI Machine Learning Repository. DOI: 10.24432/C5K306. https://doi.org/10.24432/C5K306. Veri seti sayfası: https://archive.ics.uci.edu/dataset/222/bank+marketing (Erişim: 5 Aralık 2026).", "ReferenceTR"),
P("[2] Scikit-learn Developers. TimeSeriesSplit - scikit-learn documentation. https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html (Erişim: 5 Aralık 2026).", "ReferenceTR"),
P("[3] Scikit-learn Developers. Model evaluation: quantifying the quality of predictions. https://scikit-learn.org/stable/modules/model_evaluation.html (Erişim: 5 Aralık 2026).", "ReferenceTR"),
P("[4] Scikit-learn Developers. Validation curves and learning curves. https://scikit-learn.org/stable/modules/learning_curve.html (Erişim: 5 Aralık 2026).", "ReferenceTR"),
P("[5] Moro, S., Cortez, P. & Rita, P. (2014). A data-driven approach to predict the success of bank telemarketing. Decision Support Systems, 62, 22-31. https://doi.org/10.1016/j.dss.2014.03.001.", "ReferenceTR"),
P("[6] Ahsen Nur. Bank-Marketing proje deposu. Kaynak kod, notebook’lar ve yeniden üretilebilir analiz çıktıları. https://github.com/Ahsen-Nur/Bank-Marketing (Erişim: 5 Aralık 2026).", "ReferenceTR"),
P("[7] Borysenko, V. Bank marketing: the call duration trap. Kaggle. https://www.kaggle.com/code/volodymyrborysenko/bank-marketing-the-call-duration-trap", "ReferenceTR"),
P("[8] Bhadhuri, B. Bank Marketing Analysis. Kaggle notebook. https://www.kaggle.com/code/bidishabhaduri1/bank-marketing-analysis", "ReferenceTR"),
P("[9] Taylorpayton. Bank Customer Marketing Data Analysis. Kaggle notebook. https://www.kaggle.com/code/taylorpayton/bank-customer-marketing-data-analysis", "ReferenceTR"),
P("[10] Emremsr. Bank Marketing Dataset. Kaggle notebook. https://www.kaggle.com/code/emremsr/bank-marketing-dataset", "ReferenceTR"),
P("[11] Habibaabdelrhman. notebook433689a189. Kaggle notebook. https://www.kaggle.com/code/habibaabdelrhman/notebook433689a189", "ReferenceTR"),
P("[12] O93333. Bank Marketing Learn. Kaggle notebook. https://www.kaggle.com/code/o93333/bank-marketing-learn", "ReferenceTR"),
P("[13] cestwc. Bank Marketing [Dataset]. Hugging Face Datasets. https://huggingface.co/datasets/cestwc/bank-marketing", "ReferenceTR"),
P("[14] Dbkcomr. Bank-marketing-sql-analysis. GitHub repository. https://github.com/Dbkcomr/Bank-marketing-sql-analysis", "ReferenceTR"),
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
