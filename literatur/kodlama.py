"""Standart kodlama formu ve nitelik puanı. python -I kodlama.py <cikti_klasoru>
Nitelik (0-4): q1 bilimsel dergi makalesi, q2 resmî istatistik ya da 1.000 üzeri işletmeli veri,
q3 çok ülkeli kapsam, q4 sağlamlık ya da geçerleme sınamasının öz ya da tam metinde aktarılması.
Yön: modelle (düzey ve yoğunluk ayrı boyutlar) örtüşen, karşıt (düzeye göre sıralı tek boyut) ya da tarafsız."""
import sys,csv,pathlib,statistics as st
A=['kimlik','yazar_yil','doi','tema','kapsam','birim','veri','yontem','islev_kirilim','esitsizlik_olcusu','kumeleme','ana_sonuc','yon','q1','q2','q3','q4','Q']
R=[
('L01','Czarnitzki vd. 2023','10.1016/j.jebo.2023.05.008','T1;T6','Almanya','işletme','işletme anketi','kesit ve panel, araçsal değişken','hayır','yok','yok','benimseme ve yoğunluk üretkenlikle bağlı','örtüşen',1,1,0,1),
('L02','Dahlke vd. 2024','10.1016/j.respol.2023.104917','T1','DE, AT, CH','işletme','1,1 milyon web sitesi, 380 bin işletme ağı','dil modeli, salgın modeli','hayır','yok','yok','benimseme ağda kümelenmiş kapalı topluluk','tarafsız',1,1,1,0),
('L03','Ardito vd. 2025','10.1108/intr-02-2024-0195','T1','AB','KOBİ','Flash Eurobarometer 486, 11.429 KOBİ','regresyon','hayır','yok','yok','benimseme gelir artışıyla bağlı','tarafsız',1,1,1,0),
('L04','Brey ve van der Marel 2024','10.1016/j.econlet.2024.111949','T1;T2','AB','ülke-sektör','Eurostat 2021','regresyon, sabit etkiler','evet','yok','yok','insan sermayesi üretim, yönetim ve lojistik işlevlerinde benimsemeyle bağlı','örtüşen',1,1,1,1),
('L05','Zolas vd. 2020','10.3386/w28290','T1;T6','ABD','işletme','ABS 2018, 850 bin işletme','betimsel','hayır','yok','yok','ileri teknoloji geniş ölçekli ve yaşlı işletmelerde yoğun','tarafsız',0,1,0,0),
('L06','Seres Huszárik ve Busánszki 2026','10.31341/jios.50.2.3','T1;T3;T4','AB-27','ülke','Eurostat 2024','EKK regresyonu, k-ortalamalar','hayır','yok','k-ortalamalar','dijital yoğunluk benimsemeyle en güçlü bağ, üç ülke grubu','karşıt',1,1,1,1),
('L07','Babina vd. 2024','10.1016/j.jfineco.2023.103745','T1;T2','ABD','işletme','özgeçmiş verisi','araçsal değişken','kısmi (ürün yeniliği)','yok','yok','yapay zekâ kaynaklı büyüme geniş ölçekli işletmelerde yoğun','tarafsız',1,1,0,1),
('L08','Enholm vd. 2022','10.1007/s10796-021-10186-w','T2;T6','-','yazın','sistematik derleme','sistematik derleme','evet','yok','yok','kullanım türleri ve değer mekanizmaları','tarafsız',1,0,0,0),
('L09','Brodny ve Tutak 2021','10.1371/journal.pone.0254993','T3;T4','AB-27','ülke','Eurostat, 16 gösterge','TOPSIS, Kohonen ağları','hayır','sıralama','Kohonen','dört düzey sınıfı','karşıt',1,1,1,0),
('L10','Atik ve Ünlü 2020','10.17233/sosyoekonomi.2020.03.13','T3','AB-28','ülke','11 Eurostat Endüstri 4.0 göstergesi','faktör, çok boyutlu ölçekleme','hayır','ölçekleme konumu','yok','AB içinde Endüstri 4.0 açığı','tarafsız',1,1,1,0),
('L11','Ionașcu 2025','10.3390/economies13050145','T2;T4','AB-27','ülke','Eurostat 2021-2024','ana bileşenler, k-ortalamalar','evet','yok','k-ortalamalar (teknoloji türü, amaç, kaynak alt kümeleri)','iki kalıcı küme, öncü ve geride kalan, amaç kümeleri düzeye göre yorumlanmış','karşıt',1,1,1,0),
('L12','Małkowska vd. 2021','10.24136/eq.2021.012','T4','AB','ülke','Eurostat','hiyerarşik ve k-ortalamalar, TOPSIS','hayır','yok','Ward, k-ortalamalar','yüksek, orta, düşük düzey grupları','karşıt',1,1,1,1),
('L13','Bocean ve Vărzaru 2023','10.1057/s41599-023-02415-1','T4','AB','ülke','Eurostat','yapay sinir ağı, YEM, kümeleme','hayır','yok','evet','dijitalleşme ekonomik başarımla bağlı','tarafsız',1,1,1,1),
('L14','Jajić 2026','10.2478/crdj-2026-0008','T4','AB','ülke','DESI 2022','kümeleme','hayır','yok','evet','göstergeler beklenenden zayıf bağlı, üç grup','örtüşen',1,1,1,0),
('L15','Begun 2026','10.35774/econa2026.03.375','T4','AB','ülke','Eurostat 2025, 9 gösterge','Ward','hayır','yok','Ward','yüksek, orta, düşük düzey grupları','karşıt',1,1,1,0),
('L16','Zherlitsyn ve Rekova 2026','10.35774/jee2026.03.579','T3;T4','AB-27','ülke','DESI ve Dijital On Yıl','iki kümeleme yöntemi, yeniden örnekleme','hayır','standart sapma','evet','27 ülkenin 8 tanesi rejim geçişinde grup değiştirmiş','örtüşen',1,1,1,1),
('L17','Ünlü ve Atik 2019','10.32450/aacd.512006','T4;T5','AB-28 ve Türkiye','ülke','10 Endüstri 4.0 göstergesi','faktör, Ward','hayır','yok','Ward','Türkiye Macaristan, Letonya, Polonya ile aynı kümede','tarafsız',1,1,1,0),
('L18','Demirkan 2025','10.34248/bsengineering.1620747','T2;T5','-','yazın','sistematik derleme, 30 makale','sistematik derleme','evet','yok','yok','iş işlevlerinde geniş kullanım yelpazesi','tarafsız',1,0,0,0),
('L19','Khayer vd. 2023','10.3390/su15032412','T6','Çin','işletme','anket','YEM','hayır','yok','yok','özümseme derinliği ve genişliği ayrı boyutlar','örtüşen',1,0,0,0),
('L20','Fichman ve Kemerer 1999','10.1287/isre.10.3.255','T6','ABD','işletme','yazılım yeniliği verisi','özümseme açığı ölçüsü','hayır','yok','yok','edinme ve yaygın kullanım eğrileri ayrışır','örtüşen',1,0,0,1),
('L21','Zhu ve Kraemer 2005','10.1287/isre.1050.0045','T1;T6','10 ülke','işletme','624 perakende işletmesi','YEM, alt örneklem','hayır','yok','yok','benimseme sonrası kullanım TÖÇ koşullarına bağlı','örtüşen',1,0,1,1),
('L22','Zhu vd. 2006','10.1287/mnsc.1050.0487','T1;T6','10 ülke','işletme','1.857 işletme','YEM, alt örneklem','hayır','yok','yok','aşamalar farklı koşullara bağlı','örtüşen',1,1,1,1),
('L23','Comin ve Mestieri 2018','10.1257/mac.20150175','T3;T6','çok ülke','ülke','tarihsel teknoloji verisi','yapısal model','hayır','gecikme ve yoğunluk farkı','yok','gecikme yakınsamış, yoğunluk ıraksamış','örtüşen',1,1,1,0),
('L24','Comin ve Hobijn 2010','10.1257/aer.100.5.2031','T3','166 ülke','ülke','15 teknoloji','yapısal model','hayır','benimseme gecikmesi','yok','ortalama gecikme 45 yıl','tarafsız',1,1,1,0),
('L25','Cruz-Jesus vd. 2012','10.1016/j.im.2012.09.003','T3;T4','AB-27','ülke','Eurostat 2008-2010','faktör, Ward ve k-ortalamalar','hayır','iki gizil boyut','Ward, k-ortalamalar','beş ülke grubu','tarafsız',1,1,1,1),
('L26','Sağbaş ve Kılınç 2024','10.30561/sinopusd.1561011','T2','-','yazın','bibliyometri','VOSviewer','evet','yok','yok','işletme yönetiminde alt konular','tarafsız',1,0,0,0),
('L27','Huang ve Rust 2021','10.1007/s11747-020-00749-9','T2','-','kavramsal','-','kavramsal model','evet','yok','yok','pazarlamada üç tür yapay zekâ','tarafsız',1,0,0,0),
('L28','Veysikarani 2023','10.21076/vizyoner.1259158','T5','AB-27 ve Türkiye','ülke','SKH endeksi 2019, 2022','çok boyutlu ölçekleme','hayır','yok','yok','Türkiye ve AB ülkelerinin göreli konumu','tarafsız',1,1,1,0),
]
o=pathlib.Path(sys.argv[1]); o.mkdir(parents=True,exist_ok=True)
with open(o/'kodlama_formu.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(A)
    for r in R: w.writerow(list(r[:3])+[r[3].replace(';','+')]+list(r[4:])+[sum(r[13:17])])
T={}
for r in R:
    for t in r[3].split(';'): T.setdefault(t,[]).append((sum(r[13:17]),r[12]))
for t in sorted(T):
    q=[a for a,_ in T[t]]; y=[b for _,b in T[t]]
    print(t,len(q),round(st.mean(q),2),{k:y.count(k) for k in set(y)})
print('n',len(R),'Q>=3',sum(sum(r[13:17])>=3 for r in R),'coklu',sum(';' in r[3] for r in R))
