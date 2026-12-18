#!/usr/bin/env python3
"""
Teslim klasörünü üretir: her firma için teslim/<firma>/MESAJLAR.md ve eposta-taslak.eml, en üstte README.md.

  python3 teslim/firmalar.py

Yeni firma eklemek için FIRMALAR listesine bir sözlük ekleyip betiği yeniden çalıştırın. Zipler (site ve önizleme)
aynı klasöre elle konur. Köşeli parantezli yerler ([DEMO LİNKİ], [Adınız], [Telefonunuz]) göndermeden önce doldurulur.
"""
import os
from email.header import Header

HERE = os.path.dirname(os.path.abspath(__file__))

IMZA = '[Adınız]\n[Telefonunuz]'

FIRMALAR = [
    dict(
        key='antebella', ad='Antebella / Antepsan Kuruyemiş', yer='Gaziantep', urun='Antep fıstığı ezmesi, kremalar, sos',
        site='antebella.com.tr (boş) · satış: antepsanshop.com (Ticimax)',
        durum='antebella.com.tr içi boş eski bir sayfa (satış yok), antepsan.com.tr mağazaya yönlendiriyor, satış hazır bir '
              'Ticimax şablonu olan antepsanshop.com’da yapılıyor. Antebella markasının kendine ait, markayı öne çıkaran bir sitesi yok.',
        demo='antebella-site.zip',
        iletisim=[
            ('E-posta (genel)', 'info@antepsan.com.tr', 'antepsan.com kurumsal sitesinde yazıyor; ilk mail buraya'),
            ('E-posta (e-ticaret)', 'e-ticaret@antepsan.com.tr', 'antepsanshop.com’da yazıyor; aynı maile CC'),
            ('E-posta (eski not)', 'info@inovagida.com', 'Önceki araştırmadan; güncelliği doğrulanmadı'),
            ('Instagram', '@antebella.tr', 'https://instagram.com/antebella.tr'),
            ('Facebook', 'antepsankuruyemis', 'https://facebook.com/antepsankuruyemis'),
            ('LinkedIn', 'Antepsan şirket sayfası', 'https://linkedin.com/company/antepsanik'),
            ('WhatsApp', '+90 533 155 92 91', 'Mağaza sitesindeki WhatsApp hattı (müşteri hizmetleri)'),
            ('Telefon', '0342 238 20 20 · 444 87 27', 'Merkez ve çağrı hattı'),
            ('Adres', '5. OSB 83524 Nolu Cd. No:14, Şehitkamil / Gaziantep', ''),
        ],
        to='info@antepsan.com.tr', cc='e-ticaret@antepsan.com.tr',
        konu='Antebella için hazırladığım site tasarımı: 1 dakikalık önizleme',
        eposta='''Merhaba Antepsan ekibi,

Ben [Adınız]; gıda markaları için 3 boyutlu ürün vitrinli e-ticaret siteleri tasarlıyorum.

Antebella ürünlerini incelerken markanın kendi sitesinin (antebella.com.tr) boş kaldığını, satışın ise hazır şablonlu antepsanshop.com üzerinden yapıldığını gördüm. Antebella gibi güçlü ambalajı olan bir markanın, kendi kimliğini taşıyan bir vitrine ihtiyacı olduğunu düşündüm ve sizin için örnek bir site hazırladım:

👉 [DEMO LİNKİ]

Sitede neler var:
- Anasayfada Antebella logolu taş vitrinde, kaidelerin üzerinde dönen 3D kavanozlar
- 14 ürününüzün tamamı; her ürüne ait özel arka plan (fıstık, kaju, fındık, kakao)
- Fiyatlar, besin değerleri ve içindekiler sizin mağazanızdaki bilgilerle birebir
- Sepet, mobil uyumlu tasarım, Gaziantep ve fıstık hikâyesi sayfası

Mevcut Ticimax mağazanız ödeme ve kargo için olduğu gibi kalabilir; bu site markanın vitrini olarak çalışıp siparişi oraya yönlendirebilir ya da kendi mağazanız olarak kurulabilir.

Uygun olursanız 15 dakikalık kısa bir görüşmede detayları anlatmak isterim.

Saygılarımla,
''' + IMZA,
        dm=('@antebella.tr', 'Merhaba Antebella ekibi 👋 Kavanozlarınızı çok beğendim ve markanız için 3D ürün vitrinli örnek bir site hazırladım: [DEMO LİNKİ]\n\n'
            'Logolu taş vitrinde dönen kavanozlar, her ürüne özel arka plan ve sepet var; fiyatlar ve içerikler sizin mağazanızdaki gibi. '
            'Bakıp ne düşündüğünüzü söylerseniz sevinirim. İlgilenirseniz bu konuyla kimin ilgilendiğini öğrenebilir miyim?'),
        wa=('+90 533 155 92 91', 'Merhaba, ben [Adınız]. Gıda markaları için web sitesi tasarlıyorum. Antebella için 3D kavanoz vitrinli örnek bir site hazırladım: [DEMO LİNKİ]\n\n'
            'Bu hat müşteri hizmetleriyse, linki e-ticaret ya da pazarlama tarafındaki yetkiliye iletebilir misiniz? Teşekkür ederim 🙏'),
    ),
    dict(
        key='moms', ad="Mom's Natural Foods / Minimal Gıda", yer='Gebze, Kocaeli', urun='Granola, granola bites, cookie',
        site='momsnaturalfoods.com.tr (ikas hazır şablon, ©2023)',
        durum='momsnaturalfoods.com.tr satış yapan bir ikas mağazası ama hazır şablon (telif yılı 2023); granola poşetleri düz beyaz '
              'zeminli fotoğraflarla, sıradan bir ürün ızgarasında duruyor. Markanın sıcak “anne mutfağı” hikâyesi sitede öne çıkmıyor.',
        demo='moms-site.zip',
        iletisim=[
            ('E-posta', 'mom@momsnaturalfoods.com.tr', 'Sitenin iletişim ve künye bölümünde yazıyor'),
            ('Instagram', '@momsnaturalfoods', 'https://instagram.com/momsnaturalfoods'),
            ('YouTube', 'Mom’s Natural Foods kanalı', 'https://www.youtube.com/channel/UC4nw8j3NUAmBuUe3gt8vc7w'),
            ('Telefon', '0212 281 28 00', 'Sitedeki telefon'),
            ('WhatsApp', '—', 'Sitede WhatsApp hattı yok'),
            ('Adres', 'Güzeller OSB, Alp Tegin Sok. No:7, Gebze / Kocaeli', 'Üretici: Minimal Gıda Sanayi ve Ticaret A.Ş.'),
        ],
        to='mom@momsnaturalfoods.com.tr', cc='',
        konu="Mom's granolaları için hazırladığım site tasarımı: 1 dakikalık önizleme",
        eposta='''Merhaba Mom's ekibi,

Ben [Adınız]; gıda markaları için 3 boyutlu ürün vitrinli e-ticaret siteleri tasarlıyorum.

Granolalarınızı incelerken ürünlerin ve hikâyenizin mevcut hazır şablonda hak ettiği kadar öne çıkmadığını düşündüm ve Mom's için örnek bir site hazırladım:

👉 [DEMO LİNKİ]

Sitede neler var:
- Anasayfada çiftlik mutfağı sahnesinde, meşe kaideler üzerinde dönen 3D granola poşetleri
- Granola, Bites ve Cookie serilerinden 11 ürün; her ürüne ait renkli bir sahne
- Fiyatlar, besin değerleri ve içindekiler sizin sitenizdeki bilgilerle birebir
- Paketi sürükleyip çevirme (ön/arka yüz), sepet, mobil uyumlu tasarım ve Hikayemiz sayfası

Mevcut ikas mağazanız ödeme ve kargo için olduğu gibi kalabilir; bu tasarım mağazanıza tema olarak uygulanabilir ya da ayrı bir vitrin olarak çalışabilir.

Uygun olursanız 15 dakikalık kısa bir görüşmede detayları anlatmak isterim.

Saygılarımla,
''' + IMZA,
        dm=('@momsnaturalfoods', "Merhaba Mom's ekibi 👋 Granolalarınızı çok beğendim ve markanız için 3D ürün vitrinli örnek bir site hazırladım: [DEMO LİNKİ]\n\n"
            'Meşe kaidelerde dönen poşetler, her ürüne özel sahne ve sepet var; fiyatlar ve içerikler sizin sitenizdeki gibi. '
            'Bakıp ne düşündüğünüzü söylerseniz sevinirim. İlgilenirseniz bu konuyla kimin ilgilendiğini öğrenebilir miyim?'),
        wa=None,
    ),
    dict(
        key='mixmey', ad='Mixmey (İlbak Holding)', yer='Beşiktaş / İstanbul · fabrika Ereğli / Konya', urun='Meyve barlar, Jelimey ayıcıkları',
        site='mixmey.com (kendi yazılımı, satış var)',
        durum='mixmey.com satış yapıyor ama ürünler düz paket görselleriyle, kampanya bannerları ve uzun bir menü arasında kayboluyor; '
              'rengârenk ambalajlar ve “meyvenin bar hali” fikri sayfada bir deneyime dönüşmüyor. Marka büyük (fuarlar, ihracat, zincir '
              'marketler); mail pazarlama / e-ticaret sorumlusuna ulaşmalı.',
        demo='mixmey-site.zip',
        iletisim=[
            ('E-posta', 'info@mixmey.com', 'Sitedeki genel adres; ilk mail buraya'),
            ('E-posta (ihracat)', 'export@mixmey.com', 'Yalnızca ihracat için; CC’ye koyma'),
            ('Instagram', '@mixmeymeyvebar', 'https://www.instagram.com/mixmeymeyvebar/'),
            ('Facebook', 'mixmeymeyvebar', 'https://www.facebook.com/mixmeymeyvebar/'),
            ('LinkedIn', 'Mixmey şirket sayfası', 'https://www.linkedin.com/company/mixmey · pazarlama müdürünü buradan bulabilirsin'),
            ('YouTube', '@mixmeytr', 'https://www.youtube.com/@mixmeytr'),
            ('Telefon', '+90 212 800 52 52', 'Genel merkez'),
            ('WhatsApp', '—', 'Sitede WhatsApp hattı yok'),
            ('Adres', 'Balmumcu Mah. Barbaros Bulvarı Morbasan Sk. Koza İş Mrkz. C Blok No:14 K:12, Beşiktaş / İstanbul', 'Fabrika: OSB 1. Cadde No:12, Ereğli / Konya'),
        ],
        to='info@mixmey.com', cc='',
        konu='Mixmey için hazırladığım 3D site tasarımı: 1 dakikalık önizleme',
        eposta='''Merhaba Mixmey ekibi,

Ben [Adınız]; gıda markaları için 3 boyutlu ürün vitrinli e-ticaret siteleri tasarlıyorum.

Mixmey'in rengârenk ambalajları ve “meyvenin bar hali” fikri bence internette çok daha etkileyici anlatılabilir. Bunu göstermek için Mixmey'e özel örnek bir site hazırladım:

👉 [DEMO LİNKİ]

Sitede neler var:
- Anasayfada elma bahçesinde, pastel kaidelerin üzerinde dönen 3D meyve barlar; kaydırdıkça meyve değişiyor
- 11 meyve bar ve 3 Jelimey; her ürüne kendi renginde bir sahne, paketi sürükleyip çevirme
- Fiyatlar, içindekiler ve besin değerleri sitenizdeki bilgilerle birebir
- Sepet, mobil uyumlu tasarım, Hakkımızda ve İletişim sayfaları

Mevcut altyapınız (ödeme, kargo, kampanyalar) olduğu gibi kalabilir; tasarım mevcut sitenize uygulanabilir ya da kampanya/vitrin sitesi olarak çalışabilir.

Bu e-postayı pazarlama veya e-ticaret tarafındaki ilgili kişiye iletebilirseniz çok sevinirim. Uygun olursanız 15 dakikalık kısa bir görüşmede detayları anlatmak isterim.

Saygılarımla,
''' + IMZA,
        dm=('@mixmeymeyvebar', 'Merhaba Mixmey ekibi 👋 Ambalajlarınıza bayıldım ve Mixmey için 3D ürün vitrinli örnek bir site hazırladım: [DEMO LİNKİ]\n\n'
            'Elma bahçesinde pastel kaidelerde dönen meyve barlar, her ürüne kendi renginde sahne ve sepet var; fiyatlar ve içerikler sitenizdeki gibi. '
            'Bakıp ne düşündüğünüzü söylerseniz sevinirim. Bu konuyla pazarlama tarafında kim ilgileniyor, öğrenebilir miyim?'),
        wa=None,
    ),
    dict(
        key='antrec', ad='Antalya Reçelcisi / ANSU Gıda', yer='Kepez, Antalya', urun='Reçeller (Gurme Serisi 290 g), ezmeler, tahin, pekmez',
        site='antalyarecelcisi.com (Ideasoft hazır şablon)',
        durum='antalyarecelcisi.com satış yapıyor ama Ideasoft’un hazır şablonu: kampanya bannerları, kalabalık menü ve infografik '
              'ürün görselleri. 30’dan fazla renkli reçel kavanozu ve “60 °C’yi aşmayan ısıda pişirme” gibi güçlü bir hikâye sitede '
              'öne çıkmıyor.',
        demo='antrec-site.zip',
        iletisim=[
            ('E-posta', 'eticaret@ansugida.com', 'Sitenin İletişim sayfasında yazıyor'),
            ('Instagram', '@antalya_recelcisi', 'https://www.instagram.com/antalya_recelcisi/'),
            ('Facebook', 'AntalyaRecelleri', 'https://tr-tr.facebook.com/AntalyaRecelleri'),
            ('YouTube', 'Antalya Reçelcisi kanalı', 'https://www.youtube.com/channel/UCHYiMrQuj1ElAApryzjqsyw'),
            ('Telefon', '0242 340 10 30', 'Sabit hat'),
            ('WhatsApp', '0538 223 07 07', 'Sitedeki 2. telefon (cep). Sitede WhatsApp sohbet düğmesi var; numaranın bu olduğu doğrulanmadı'),
            ('Adres', 'Altınova Sinan Mah. Serik Cad. No:145/1, Kepez / Antalya', 'ANSU Gıda Pazarlama ve Tic. Ltd. Şti.'),
        ],
        to='eticaret@ansugida.com', cc='',
        konu='Antalya Reçelcisi için hazırladığım 3D site tasarımı: 1 dakikalık önizleme',
        eposta='''Merhaba Antalya Reçelcisi ekibi,

Ben [Adınız]; gıda markaları için 3 boyutlu ürün vitrinli e-ticaret siteleri tasarlıyorum.

Gurme Serisi reçellerinizi incelerken o rengârenk kavanozların ve “60 dereceyi aşmayan ısıda pişirme” hikâyenizin, mevcut hazır şablonda hak ettiği kadar öne çıkmadığını düşündüm. Bunu göstermek için size özel örnek bir site hazırladım:

👉 [DEMO LİNKİ]

Sitede neler var:
- Anasayfada turunç ağaçlı bir terasta, mermer kaidelerin üzerinde dönen 3D reçel kavanozları
- Gurme Serisi’nden 18 reçel; her kavanoza kendi renginde bir sahne, kavanozu sürükleyip çevirme
- Fiyatlar, içindekiler ve besin değerleri sitenizdeki bilgilerle birebir
- Sepet, mobil uyumlu tasarım, Hakkımızda ve İletişim sayfaları

Mevcut Ideasoft altyapınız (ödeme, kargo, üyelik) olduğu gibi kalabilir; tasarım mağazanıza uygulanabilir ya da markanın vitrini olarak çalışabilir.

Uygun olursanız 15 dakikalık kısa bir görüşmede detayları anlatmak isterim.

Saygılarımla,
''' + IMZA,
        dm=('@antalya_recelcisi', 'Merhaba Antalya Reçelcisi ekibi 👋 Gurme Serisi kavanozlarınızı çok beğendim ve markanız için 3D ürün vitrinli örnek bir site hazırladım: [DEMO LİNKİ]\n\n'
            'Mermer kaidelerde dönen kavanozlar, her reçele kendi renginde sahne ve sepet var; fiyatlar ve içerikler sitenizdeki gibi. '
            'Bakıp ne düşündüğünüzü söylerseniz sevinirim. İlgilenirseniz bu konuyla kimin ilgilendiğini öğrenebilir miyim?'),
        wa=('0538 223 07 07', 'Merhaba, ben [Adınız]. Gıda markaları için web sitesi tasarlıyorum. Antalya Reçelcisi için 3D kavanoz vitrinli örnek bir site hazırladım: [DEMO LİNKİ]\n\n'
            'Linki e-ticaret ya da pazarlama tarafındaki yetkiliye iletebilir misiniz? Teşekkür ederim 🙏'),
    ),
    dict(
        key='datca', ad='Datça Köy Ürünleri', yer='Datça, Muğla', urun='Bal, zeytinyağı, çeşnili zeytinyağları, Datça bademi, şekersiz reçel, pekmez',
        site='datcakoyurunleri.com (WordPress kurumsal, ©2021) + ballibadem.com (ikas varsayılan tema mağaza)',
        durum='İki ayrı site var: kurumsal site eski bir WordPress teması, satış ise ballibadem.com’da ikas’ın varsayılan temasında. '
              '1948’den gelen aile hikâyesi, taş mengeneden soğuk sıkıma uzanan üretim ve Yarımada vurgusu mağazada hiç görünmüyor; '
              'ürünler düz beyaz ızgarada.',
        demo='datca-site.zip',
        iletisim=[
            ('E-posta', 'info@datcakoyurunleri.com.tr', 'datcakoyurunleri.com İletişim sayfası'),
            ('Instagram', '@datca_koy_urunleri', 'https://www.instagram.com/datca_koy_urunleri/'),
            ('Facebook', 'datcakoyurunleri', 'https://www.facebook.com/datcakoyurunleri/'),
            ('X / Twitter', '@Datcakoyurun1', 'https://twitter.com/Datcakoyurun1'),
            ('WhatsApp', '0542 712 30 30', 'ballibadem.com’daki WhatsApp düğmesi bu numaraya gidiyor (wa.me/905427123030)'),
            ('Telefon', '0252 712 30 30 · 0252 712 83 18', 'Sabit hatlar'),
            ('Cep', '0541 712 83 18', 'Sitede yazan ikinci cep numarası'),
            ('Adres', 'Reşadiye Mah. Kazım Yılmaz Bulvarı No:240, Datça / Muğla', 'Üretim tesisi ve satış mağazası'),
            ('Mağaza', 'ballibadem.com', 'ikas altyapısı, 3000 TL üzeri ücretsiz kargo'),
        ],
        to='info@datcakoyurunleri.com.tr', cc='',
        konu='Datça Köy Ürünleri için hazırladığım 3D mağaza tasarımı: 1 dakikalık önizleme',
        eposta='''Merhaba Datça Köy Ürünleri ekibi,

Ben [Adınız]; gıda markaları için 3 boyutlu ürün vitrinli e-ticaret siteleri tasarlıyorum.

1948’de Sındı Köyü’ndeki taş mengeneyle başlayan hikâyeniz, Datça balı ve soğuk sıkım zeytinyağlarınız çok güçlü; ama ballibadem.com’daki hazır mağaza temasında bunların hiçbiri öne çıkmıyor. Bunu göstermek için size özel örnek bir site hazırladım:

👉 [DEMO LİNKİ]

Sitede neler var:
- Anasayfada denize bakan bir zeytinlikte, taş kaidelerin üzerinde dönen 3D bal kavanozları ve zeytinyağı şişeleri
- Ballar, zeytinyağları, çeşnili yağlar ve şekersiz reçellerden 18 ürün; her ürüne kendi renginde bir sahne, şişeyi sürükleyip çevirme
- “Taş mengeneden soğuk sıkıma” bölümü ve 1948’den bugüne hikâyeniz
- Fiyatlar mağazanızdakiyle aynı; sepet, mobil uyumlu tasarım, Hikayemiz ve İletişim sayfaları

Mevcut ikas altyapınız (ödeme, kargo, üyelik) olduğu gibi kalabilir; tasarım mağazanıza uygulanabilir ya da markanın vitrini olarak çalışabilir.

Uygun olursanız 15 dakikalık kısa bir görüşmede detayları anlatmak isterim.

Saygılarımla,
''' + IMZA,
        dm=('@datca_koy_urunleri', 'Merhaba Datça Köy Ürünleri ekibi 👋 Balınız ve zeytinyağlarınız için 3D ürün vitrinli örnek bir site hazırladım: [DEMO LİNKİ]\n\n'
            'Zeytinlikte taş kaidelerde dönen kavanoz ve şişeler, 1948’den bugüne hikâyeniz ve sepet var; fiyatlar ballibadem.com’daki gibi. '
            'Bakıp ne düşündüğünüzü söylerseniz sevinirim. İlgilenirseniz bu konuyla kimin ilgilendiğini öğrenebilir miyim?'),
        wa=('0542 712 30 30', 'Merhaba, ben [Adınız]. Gıda markaları için web sitesi tasarlıyorum. Datça Köy Ürünleri için 3D vitrinli örnek bir mağaza sitesi hazırladım: [DEMO LİNKİ]\n\n'
            'Linki e-ticaret ya da pazarlama tarafındaki yetkiliye iletebilir misiniz? Teşekkür ederim 🙏'),
    ),
    dict(
        key='dokuru', ad='Dokuru / Dokuru Atıştırmalık Gıda A.Ş.', yer='Milas, Muğla (ofis: Başakşehir, İstanbul)',
        urun='Freeze dry (dondurularak kurutulmuş) meyve cipsleri, kapta 15–30 g',
        site='dokuru.com.tr (WordPress bağlantı sayfası) + dokuru.tr (ikas mağaza) + kurumsal.dokuru.com.tr',
        durum='Marka üç ayrı siteye dağılmış. Ana alan adı yalnızca bağlantı listesi; ikas mağazası temiz ama sıradan bir ızgara. '
              'Renkli kaplar, “15 g kapta 150 g taze çilek” ve 50 yıllık meyvecilik hikâyesi hiçbir yerde öne çıkmıyor.',
        demo='dokuru-site.zip',
        iletisim=[
            ('E-posta', 'bilgi@dokuru.com.tr', 'İletişim sayfası; kurumsal sitede de bu adres'),
            ('E-posta (destek)', 'destek@dokuru.com.tr', 'dokuru.com.tr ana sayfası'),
            ('Instagram', '@dokuru', 'https://www.instagram.com/dokuru/'),
            ('WhatsApp', '0252 606 02 26', 'Sitedeki WhatsApp Destek Hattı düğmesi bu numaraya gidiyor (api.whatsapp.com/send?phone=902526060226)'),
            ('Telefon', '0252 606 02 26', 'Fabrika / müşteri destek'),
            ('Telefon', '0212 993 33 57', 'Kurumsal sitedeki danışma hattı (İstanbul)'),
            ('LinkedIn', 'Dokuru', 'https://tr.linkedin.com/showcase/dokuru'),
            ('TikTok / X / YouTube', '@dokuru · @dokurutr · @dokurutr', 'Sitenin alt kısmındaki bağlantılar'),
            ('Adres', 'Ağaçlıhüyük Mh. Hacı Hüseyinler Mevkii Sk. No:70/1, Milas / Muğla', 'Dokuru Atıştırmalık Gıda San. ve Tic. A.Ş.'),
        ],
        to='bilgi@dokuru.com.tr', cc='destek@dokuru.com.tr',
        konu='Dokuru için hazırladığım 3D mağaza tasarımı: 1 dakikalık önizleme',
        eposta='''Merhaba Dokuru ekibi,

Ben [Adınız]; gıda markaları için 3 boyutlu ürün vitrinli e-ticaret siteleri tasarlıyorum.

Renkli kaplarınız ve “15 gramlık kapta 150 gram taze çilek” fikri çok güçlü; ama marka şu an üç ayrı siteye dağılmış durumda ve mağazada bunlar sıradan bir ürün ızgarasında kalıyor. Bunu göstermek için size özel örnek bir site hazırladım:

👉 [DEMO LİNKİ]

Sitede neler var:
- Anasayfada nane yeşili bir stüdyoda, beyaz kaidelerin üzerinde dönen 3D Dokuru kapları
- 15 meyve cipsi; her meyveye kendi renginde bir sahne, kabı sürükleyip çevirme
- Freeze dry anlatımı ve 50 yıllık meyvecilik hikâyeniz
- Fiyatlar ve stok durumu dokuru.tr’deki gibi; sepet, mobil uyumlu tasarım, Hikayemiz ve İletişim sayfaları

Mevcut ikas altyapınız (ödeme, kargo, üyelik) olduğu gibi kalabilir; tasarım mağazanıza uygulanabilir ya da tek bir marka vitrini olarak çalışabilir.

Uygun olursanız 15 dakikalık kısa bir görüşmede detayları anlatmak isterim.

Saygılarımla,
''' + IMZA,
        dm=('@dokuru', 'Merhaba Dokuru ekibi 👋 Kaplarınıza bayıldım ve markanız için 3D ürün vitrinli örnek bir site hazırladım: [DEMO LİNKİ]\n\n'
            'Beyaz kaidelerde dönen kaplar, her meyveye kendi renginde sahne, freeze dry anlatımı ve sepet var; fiyatlar dokuru.tr’deki gibi. '
            'Bakıp ne düşündüğünüzü söylerseniz sevinirim. İlgilenirseniz bu konuyla kimin ilgilendiğini öğrenebilir miyim?'),
        wa=('0252 606 02 26', 'Merhaba, ben [Adınız]. Gıda markaları için web sitesi tasarlıyorum. Dokuru için 3D kap vitrinli örnek bir mağaza sitesi hazırladım: [DEMO LİNKİ]\n\n'
            'Linki e-ticaret ya da pazarlama tarafındaki yetkiliye iletebilir misiniz? Teşekkür ederim 🙏'),
    ),
    dict(
        key='haphug', ad='HapHug / İnerji Mühendislik Ltd. Şti.', yer='Pamukkale, Denizli',
        urun='Freeze dried (dondurularak kurutulmuş) meyveler, 20–30 g poşet; ayrıca toz karışımlar ve toptan paketler',
        site='haphug.com.tr (ikas mağaza)',
        durum='Ürün fotoğrafları çok iyi (renkli poşetler, uçuşan meyveler) ama mağaza sıradan bir ikas teması; '
              'besin tabloları ürün görsellerinin arasına gömülü, “20 g paket = 200 g taze çilek” fikri hiçbir yerde öne çıkmıyor.',
        demo='haphug-site.zip',
        iletisim=[
            ('WhatsApp', '0258 263 09 20', 'İletişim sayfasında “HapHug Whatsapp İletişim Numarası” olarak yazıyor'),
            ('E-posta', 'info@haphug.com', 'İletişim sayfası ve Mesafeli Satış Sözleşmesi (dikkat: .com.tr değil .com)'),
            ('E-posta (KVKK)', 'haphug@haphug.com.tr', 'KVKK ve Gizlilik Politikası sayfası'),
            ('Telefon (cep)', '0532 173 71 14', 'Mesafeli Satış Sözleşmesindeki satıcı telefonu'),
            ('Instagram', '@haphugcom', 'https://www.instagram.com/haphugcom/'),
            ('TikTok / YouTube', '@haphug · @haphug', 'Sitenin alt kısmındaki bağlantılar'),
            ('Facebook', 'haphugcom', 'https://www.facebook.com/haphugcom'),
            ('LinkedIn', 'HapHug', 'https://www.linkedin.com/company/82627177/'),
            ('Adres', 'Kınıklı Mah. 6079 Sk. No:1 D:2, 20160 Pamukkale / Denizli', 'İnerji Mühendislik Ltd. Şti. (satıcı unvanı)'),
        ],
        to='info@haphug.com', cc='haphug@haphug.com.tr',
        konu='HapHug için hazırladığım 3D mağaza tasarımı: 1 dakikalık önizleme',
        eposta='''Merhaba HapHug ekibi,

Ben [Adınız]; gıda markaları için 3 boyutlu ürün vitrinli e-ticaret siteleri tasarlıyorum.

Poşet fotoğraflarınız ve “20 gramlık pakette 200 gram taze çilek” fikri çok güçlü; ama mağazada bunlar sıradan bir ürün ızgarasında kalıyor, besin tabloları da görsellerin arasında kayboluyor. Bunu göstermek için size özel örnek bir site hazırladım:

👉 [DEMO LİNKİ]

Sitede neler var:
- Anasayfada kaidelerin üzerinde dönen 3D HapHug poşetleri; kaydırdıkça meyve değişiyor
- 16 tekli paket; her meyveye kendi renginde bir sahne, poşeti sürükleyip çevirme
- Besin değerleri okunur bir tabloda, “kaç gram taze meyveden” bilgisi her üründe
- Fiyatlar ve stok durumu haphug.com.tr’deki gibi; sepet, mobil uyumlu tasarım, Hikayemiz ve İletişim sayfaları

Mevcut ikas altyapınız (ödeme, kargo, üyelik) olduğu gibi kalabilir; tasarım mağazanıza uygulanabilir.

Uygun olursanız 15 dakikalık kısa bir görüşmede detayları anlatmak isterim.

Saygılarımla,
''' + IMZA,
        dm=('@haphugcom', 'Merhaba HapHug ekibi 👋 Poşetlerinize bayıldım ve markanız için 3D ürün vitrinli örnek bir site hazırladım: [DEMO LİNKİ]\n\n'
            'Kaidelerde dönen poşetler, her meyveye kendi renginde sahne, besin tabloları ve sepet var; fiyatlar haphug.com.tr’deki gibi. '
            'Bakıp ne düşündüğünüzü söylerseniz sevinirim. İlgilenirseniz bu konuyla kimin ilgilendiğini öğrenebilir miyim?'),
        wa=('0258 263 09 20', 'Merhaba, ben [Adınız]. Gıda markaları için web sitesi tasarlıyorum. HapHug için 3D poşet vitrinli örnek bir mağaza sitesi hazırladım: [DEMO LİNKİ]\n\n'
            'Linki e-ticaret ya da pazarlama tarafındaki yetkiliye iletebilir misiniz? Teşekkür ederim 🙏'),
    ),
]


def hatirlatma(f):
    return (f'Merhaba, geçen hafta gönderdiğim {f["ad"].split(" /")[0].split(" (")[0]} site önizlemesini görme fırsatınız oldu mu? '
            'Link hâlâ açık: [DEMO LİNKİ]\nİsterseniz telefonda 10 dakikada kısaca gösterebilirim. İyi çalışmalar,\n[Adınız]')


def md(f):
    L = [f'# {f["ad"]} ({f["yer"]})', '',
         f'**Ürünler:** {f["urun"]}  ', f'**Mevcut site:** {f["site"]}  ',
         f'**Demo dosyası:** `{f["demo"]}` (Netlify’a sürükle-bırak) · önizleme görselleri: `{f["key"]}-onizleme.zip`', '',
         '**Durum tespiti:** ' + f['durum'], '', '## İletişim bilgileri', '', '| Kanal | Adres | Not |', '|---|---|---|']
    L += [f'| {a} | {b} | {c} |' for a, b, c in f['iletisim']]
    L += ['', '## 1) E-posta', '', f'**Kime:** {f["to"]}' + (f'  \n**CC:** {f["cc"]}' if f['cc'] else ''),
          f'**Konu:** {f["konu"]}', '', '`eposta-taslak.eml` dosyasını açınca bu mail taslak olarak gelir (Outlook / Apple Mail / Thunderbird).', '',
          '```text', f['eposta'], '```', '',
          f'## 2) Instagram DM ({f["dm"][0]})', '', '```text', f['dm'][1], '```', '']
    n = 3
    if f['wa']:
        L += [f'## 3) WhatsApp ({f["wa"][0]})', '', '```text', f['wa'][1], '```', '']
        n = 4
    L += [f'## {n}) Hatırlatma (3–4 gün sonra cevap gelmezse, e-posta)', '', f'**Konu:** Ynt: {f["konu"]}', '',
          '```text', hatirlatma(f), '```', '']
    return '\n'.join(L)


def eml(f):
    h = [f'To: {f["to"]}'] + ([f'Cc: {f["cc"]}'] if f['cc'] else []) + [
        f'Subject: {Header(f["konu"], "utf-8").encode()}', 'X-Unsent: 1', 'MIME-Version: 1.0',
        'Content-Type: text/plain; charset="utf-8"', 'Content-Transfer-Encoding: 8bit']
    return '\n'.join(h) + '\n\n' + f['eposta'] + '\n'


def main():
    rows = []
    for f in FIRMALAR:
        d = os.path.join(HERE, f['key'])
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'MESAJLAR.md'), 'w').write(md(f))
        open(os.path.join(d, 'eposta-taslak.eml'), 'w').write(eml(f))
        get = lambda k: next((b for a, b, c in f['iletisim'] if a.startswith(k)), '—')
        rows.append(f'| [{f["ad"]}]({f["key"]}/MESAJLAR.md) | {f["urun"]} | {f["to"]} | {get("Instagram")} | {get("WhatsApp")} | {get("Telefon")} | ☐ | ☐ | ☐ |')
    head = ['# Gönderilmeye hazır firmalar', '',
            'Her firmanın klasöründe: `<firma>-site.zip` (Netlify’a yüklenecek site), `<firma>-onizleme.zip` (ekran görüntüleri),',
            '`MESAJLAR.md` (iletişim bilgileri + e-posta, Instagram DM, varsa WhatsApp ve hatırlatma mesajı) ve `eposta-taslak.eml`',
            '(açınca alıcısı ve konusu dolu bir taslak mail olarak açılır).', '',
            '**Gönderim sırası:**', '',
            '1. `<firma>-site.zip`’i Netlify’a yükle (app.netlify.com → Add new site → Deploy manually → zip’i sürükle).',
            '2. Çıkan linki mesajlardaki **[DEMO LİNKİ]** yerine yapıştır; **[Adınız]** ve **[Telefonunuz]** alanlarını doldur.',
            '3. Önce e-postayı, aynı gün Instagram DM’i (ve varsa WhatsApp’ı) gönder. 3–4 gün cevap yoksa hatırlatmayı at.', '',
            'Demolar gizli: arama motorlarına kapalı, linki yalnızca mesaj attığın kişi görür.', '',
            '| Firma | Ürünler | E-posta | Instagram | WhatsApp | Telefon | Mail | DM | Hatırlatma |',
            '|---|---|---|---|---|---|---|---|---|']
    open(os.path.join(HERE, 'README.md'), 'w').write('\n'.join(head + rows) + '\n')
    print('\n'.join(f['key'] for f in FIRMALAR))


if __name__ == '__main__':
    main()
