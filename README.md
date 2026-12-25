# AB işletmelerinde yapay zekâ benimsemesinin düzeyi, işlevsel yoğunluğu ve Türkiye’nin konumu

Bu depo, aynı başlıklı araştırma makalesinin veri, analiz ve literatür tarama dosyalarını içermektedir. Makale metni kör hakemlik süreci nedeniyle depoya eklenmemiştir.

## Veri seti kartı

| Alan | Açıklama |
|---|---|
| Kaynak 1 | Eurostat, *Enterprises using AI technologies, by purpose and size class* (isoc_e_aips), https://doi.org/10.2908/isoc_e_aips |
| Kaynak 2 | Eurostat, *Enterprises using AI technologies, by type of AI technology and size class* (isoc_e_aits), https://doi.org/10.2908/isoc_e_aits |
| Kaynak 3 | Eurostat, *Enterprises using AI technologies, by purpose and NACE Rev. 2.1 activity* (isoc_e_aipn), https://doi.org/10.2908/isoc_e_aipn |
| Kaynak 4 | Eurostat, *Enterprises using AI technologies, by type of AI technology and NACE Rev. 2.1 activity* (isoc_e_aitn), https://doi.org/10.2908/isoc_e_aitn |
| Kaynak 5 | TÜİK, Yapay Zeka İstatistikleri, 2026 (büyüklük grubu ve kullanım amacı tabloları, `veri/tuik/`) |
| Veri sürümü | Eurostat güncelleme zamanı 15.12.2026, indirme tarihi 23.12.2026 |
| Birim | 10 ve daha fazla çalışanı olan işletmeler (GE10), finans dışı iş ekonomisi |
| Kapsam | 27 AB üyesi ve Türkiye, 2025 ve 2026. İşlev analizinde yedi amacın tamamı yayımlanan 18 ülke |
| Sektör denetimi | NACE Rev. 2.1 kısımlarından C (imalat), G (toptan ve perakende ticaret) ve N (mesleki, bilimsel ve teknik faaliyetler). 18 ülkenin verisi bu üç kısımda eksiksiz ve yayın işaretsizdir |
| Değişkenler | K1: herhangi bir yapay zekâ teknolojisi kullanan işletme oranı (payda: tüm işletmeler). K2-K8: pazarlama ve satış, üretim, yönetim ve idari işler, lojistik, BİT güvenliği, muhasebe ve finans, Ar-Ge ve yenilik işlevlerinde kullanım oranı (payda: yapay zekâ kullanan işletmeler) |
| Türetilen değişken | Koşulsuz pay U = K1 × K / 100 |
| Eksik veri | Yayımlanmayan hücreler doldurulmamıştır. 2026 işlev oranları dokuz ülke için hiç yayımlanmadığından (dosyada değer ve durum işareti yok) bu ülkeler analiz dışında bırakılmıştır. Sektör denetiminde gizlilik ya da düşük güvenilirlik işareti taşıyan kısımlar kullanılmamıştır |
| Sentetik veri | Yok. Tüm değerler resmî kaynaklardan okunmaktadır |
| Lisans | Eurostat verileri Eurostat yeniden kullanım politikasına (CC BY 4.0), TÜİK verileri TÜİK kullanım koşullarına tabidir |

## Klasörler

```
analiz/      analiz.py (ana analiz), jsonstat.py (JSON-stat okuyucu), parse_eurostat.py,
             dogrulama.py (40 karşılaştırmalı doğrulama), bagimsiz_yeniden_hesaplama.py
             (ana betikten ayrı kod yoluyla tablo değerleri), sekiller.py (şekiller),
             sektor.py (sektör çözümlemesi), bagimsiz_sektor.py (sektör değerlerinin ikinci hesabı),
             karsilastir.py (elektronik tablo ile ham kayıt karşılaştırması)
veri/        eurostat/ ham JSON-stat dosyaları, tuik/ TÜİK tabloları, SHA256SUMS,
             eurostat_excel/ Eurostat elektronik tabloları (hücre karşılaştırması için)
cikti/       sonuclar.json, sektor_sonuclar.json, analiz_matrisi_2026.csv, bagimsiz_yeniden_hesaplama_cikti.txt,
             sekiller/ (300 dpi, siyah beyaz)
literatur/   tarama.py, tarama_kaydi.json, aday_havuz.json, eleme.py, eleme.csv,
             eleme_ozet.json, kodlama.py, kodlama_formu.csv, cr.py, oa.py, crossref/ (üst veri)
```

## Yeniden üretim

```bash
python -m pip install -r requirements.txt
cd analiz
python analiz.py ../veri/eurostat ../cikti_yeniden        # yaklaşık 1-2 dakika, tohum 20261223
python dogrulama.py ../veri/eurostat ../cikti_yeniden/sonuclar.json
python bagimsiz_yeniden_hesaplama.py ../veri/eurostat ../cikti_yeniden/sonuclar.json
python sekiller.py ../cikti_yeniden                       # üç şekil ../cikti_yeniden/sekiller altına yazılır
python sektor.py ../veri/eurostat ../cikti_yeniden
python bagimsiz_sektor.py ../veri/eurostat ../cikti_yeniden/sektor_sonuclar.json
python karsilastir.py ../veri/eurostat_excel ../veri/eurostat   # 57.525 hücre, fark 0 olmalıdır
cd ../literatur
python eleme.py . ../cikti_yeniden/literatur              # eleme.csv ve eleme_ozet.json
python kodlama.py ../cikti_yeniden/literatur              # kodlama_formu.csv
python cr.py 10.1162/rest.2003.85.1.226                   # crossref/ önbelleğinden künye özeti
```

`cikti_yeniden/sonuclar.json` dosyası `cikti/sonuclar.json` ile bayt düzeyinde özdeş olmalıdır. BCa güven aralıkları (B = 999.999), permütasyon (999) ve Jaccard istikrarı (1.000) için tohum 20261223 sabitlenmiştir. K-ortalamalar 1.000 başlangıç noktasıyla hesaplanmaktadır. Çok boyutlu ölçekleme adımındaki `MDS(..., metric_mds=True, init='classical_mds')` çağrısı `requirements.txt` içindeki scikit-learn 1.10.0 sürümüne bağlıdır. `bagimsiz_yeniden_hesaplama.py` önyükleme, permütasyon ve Jaccard adımlarında farklı tohum kullandığından güven aralığı uçlarında 0,002, permütasyon ve Jaccard değerlerinde 0,01 düzeyinde fark verebilir.

Kümeler arası Mann-Whitney sınamalarında p değerleri tam permütasyon dağılımından (8.568 atama) hesaplanmaktadır. `sonuclar.json` içindeki `ek` bloğu ek denetimleri vermektedir: AB-27 özdeşlik sapması, Hırvatistan ve Finlandiya dışarıda bırakılarak yapılan hesaplar, ölçekli AB-27 değeri, Kendall katsayısı, ülke çıkarmalı ilinti aralığı, paralel analiz, Finlandiya, Avusturya ve İsveç için 2025 ve 2026 üretim oranları (`uretim_artis`) ve 2026 işlev verisi yayımlanmayan ülkelerin 2025 yoğunluk karşılaştırması (`dislanan_2025`). `sektor_sonuclar.json` her kesim için Türkiye'nin amaç bildirenlere ölçekli yoğunluğunu ve sırasını da içermektedir (`TR_yogunluk_olcekli`, `yogunluk_sira_olcekli`).

`analiz.py` içindeki `R['tuik']` sözlüğü sekiz TÜİK değerini sabit olarak taşımaktadır. Bu değerler `veri/tuik/` klasöründeki tablolarla altı ondalık basamağa kadar aynıdır.

Ham veri dosyalarının bütünlüğü `veri/SHA256SUMS` ile denetlenebilmektedir (`cd veri && sha256sum -c SHA256SUMS`).

`sekiller.py` Carlito yazı tipini kullanmaktadır. Bu yazı tipi kurulu olmadığında sırasıyla Calibri ve DejaVu Sans seçilmektedir.

Windows ortamında komutlardan önce `set PYTHONUTF8=1` (PowerShell için `$env:PYTHONUTF8=1`) yazılması Türkçe karakterlerin doğru yazdırılmasını sağlamaktadır.

Literatür taraması OpenAlex arayüzüyle 23.12.2026 tarihinde yürütülmüştür. Sorgular ve tarih `tarama_kaydi.json` içinde, eleme kodları ve gerekçeleri `eleme.csv` içinde, tema ve nitelik puanları `kodlama_formu.csv` içinde yer almaktadır. Kaynak özleri telif nedeniyle depoya eklenmemiştir, `oa.py` ile yeniden indirilebilmektedir. `aday_havuz.json` içindeki `isaret` alanı, özlerden türetilen üç eleme ölçütünün (öz var, birim ve konu uygun, birim dışı) sonucunu taşımaktadır. `tarama.py ../cikti_yeniden/tarama` komutu taramayı yeniden yürütmektedir. OpenAlex dizini güncellendiği için yeni tarama farklı kayıtlar getirebilir.

## Atıf

Makale yayımlandığında künye bu bölüme eklenecektir.
