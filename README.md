# İzmir Bütçe Gerçekleşme Defteri

**[Canlı uygulama](https://izmirbutce.senihbayankulu.com)** · Yaşayan mali yıl arşivi · Bağımsız açık veri projesi

İzmir Büyükşehir Belediyesi’nin başlangıç ödeneği, yıl sonu net ödeneği ve gerçekleşen giderlerini ekonomik sınıflandırmanın birinci düzeyindeki dokuz kalem üzerinden karşılaştıran, kaynak belgeleriyle doğrulanabilir bir web uygulaması. Veri kaynağı belediyenin resmî bütçe, faaliyet raporu, kesin hesap ve açık veri kataloğu belgeleridir. Bu proje belediyenin resmî uygulaması değildir.

## Neden geliştirildi?

Kamu bütçe verilerinin erişilebilirliğini, karşılaştırılabilirliğini ve denetlenebilirliğini artırmak. Her tutar kaynak belgesinin ilgili sayfasıyla ilişkilendirilir. Mobil uyumlu etkileşimli grafik, filtreleme, CSV indirme, yıllar arası karşılaştırma ve kaynak kartları sunar.

## Veri kapsamı

Nominal TL; 2024 ve 2025; ekonomik gider sınıflandırmasının birinci düzeyi. ESHOT ve İZSU’nun ayrı bütçeleri, gelir, borç stoku, ilçe harcama kırılımı ve maliyet etkinliği kapsam dışıdır. Gerçekleşme oranı gider / net ödenektir; iptal edilen ödenek tek başına tasarruf veya israf anlamına gelmez.

| Mali yıl | Başlangıç ödeneği | Net ödenek | Gerçekleşen gider |
|---|---:|---:|---:|
| 2024 | 45.100.000.000,00 TL | 51.900.000.000,00 TL | 50.310.433.611,22 TL |
| 2025 | 91.300.000.000,00 TL | 91.300.000.000,00 TL | 77.844.704.594,27 TL |

## Kaynaklar ve veri lisansı

- [İzmir Büyükşehir Belediyesi Açık Veri Portalı – Mali yıl bütçeleri](https://acikveri.bizizmir.com/tr/dataset/izmir-buyuksehir-belediyesi-mali-yili-butceleri)
- [Kesin hesaplar](https://acikveri.bizizmir.com/tr/dataset/izmir-buyuksehir-belediyesi-mali-yili-kesin-hesaplari)
- [Portal lisans açıklaması](https://acikveri.bizizmir.com/tr/license)
- [2024 kaynak doğrulaması](data-verification-2024.md)
- [Canlı kaynaklar ve yöntem](https://izmirbutce.senihbayankulu.com/kaynaklar-ve-yontem)

Uygulamanın özgün yazılım kodu MIT lisansı kapsamındadır. Kaynak kurumun dış belgeleri ve veri setleri bu lisansla yeniden lisanslanmaz; yayımlayıcının geçerli kullanım koşulları uygulanır. Belediye verileri yalnızca analiz için standart biçime dönüştürülmüştür.

## Yerelde çalıştırma

Python 3 ve Node.js yeterlidir; çalışma zamanında harici JavaScript kütüphanesi veya backend gerekmez.

```bash
python3 scripts/build-seo.py
python3 scripts/test-seo.py
python3 -m http.server 8000 --directory dist
```

Etkileşimli ana ekran: http://localhost:8000/ (uzantısız üretim yolları Cloudflare Pages tarafından sunulur).

## Dağıtım

Cloudflare Pages: Framework None; production branch `main`; build command `python3 scripts/build-seo.py && python3 scripts/test-seo.py`; build output directory `dist`. Her değişiklikte tüm doğrulanmış yılların HTML sayfaları, CSV dosyaları, sitemap, robots ve makine okunabilir kaynak rehberi yeniden üretilir.

## Katkı ve doğrulama

Yanlış veri veya kaynak bağlantısı için GitHub Issues üzerinden ekonomik kodu, yılı ve resmî belge bağlantısını belirtin. Değişiklikler kaynak belgelerle kontrol edilmelidir. Tutarlar veride kuruş cinsinden tam sayı olarak tutulur. Analitik veya takip kodu yoktur.

Geliştirici: Senih Bayankulu · Yazılım lisansı: MIT.

## Yaşayan arşiv: yeni mali yıl nasıl yayımlanır?

v2.0'dan itibaren veri ve arayüz birbirinden ayrıdır. Mevcut dönemler `data/years/2024.json` ve `data/years/2025.json` dosyalarında tutulur. Yeni bir mali yıl için kod değişikliği gerekmez.

1. Portalın mali yıl bütçeleri ve kesin hesap kataloglarını, belediye faaliyet raporunu ve kesin hesap kararını kontrol edin. Bütçe teklifi veya başlangıç ödeneği tek başına gerçekleşme verisi değildir.
2. `data/years/YYYY.json` dosyasını mevcut şemadan oluşturun. `year`, `verified_on`, dokuz ekonomik kodun dört tutarı (tam sayı kuruş), kaynak belgelerin sayfa bağlantıları ve bağımsız resmî kontrol toplamlarını girin. `status: verified` sadece doğrulama tamamlandıktan sonra kullanılır. Tutarları gerçek belediye belgesinden doğrulamadan bir dönemi yayınlamayın.
3. `python3 scripts/ledger.py`, `python3 scripts/build-seo.py`, `python3 scripts/test-seo.py` ve `python3 scripts/test-extensibility.py` çalıştırın. Hatalı/eksik veri derlemeyi durdurur; sentetik yıl testi geçici dizinde gerçekleştirilir.
4. Kaynakları ve kontrol toplamlarını inceleyerek değişikliği GitHub'a aktarın. Cloudflare Pages otomatik derlemesinde doğrulama kapısı ve SEO testleri çalışır. Yeni yıl tüm seçiciler, yıl sayfası, CSV, kaynak kartları, kıyaslamalar, sitemap ve llms.txt dosyasına otomatik girer.
5. Canlı URL'yi, dışarıdan erişimi, seçimi ve kaynakları kontrol edin; sitemap bağlantısı değişmez.

Arşivdeki son doğrulanmış yıl ile gelecek dönem ayrıdır. Henüz kesin hesabı doğrulanmamış bir yılın harcaması sıfır veya tahmin olarak gösterilmez. Yeni dönem kaynak önerileri ve düzeltmeler GitHub Issues üzerinden alınır. Sonraki yayınlar editoryal belge doğrulaması gerektirir; otomatik PDF çıkarımına dayanarak denetimsiz veri yayımlanmaz.
