# BerkAI video kurgu kuralları (izleyici tutma)

Her yeni videoda montajdan önce bu listeye bakılır. Montaj aracı: `video/arac/bv_kurgu.py`.

## Verilerden çıkanlar (YouTube Studio, Aralık 2026)

**"Yapay Zekâ Ofisim İlk Müşterisini Buldu" (5:36), kanalın en iyisi**
- Ortalama tutma **%39,7**. İlk 30 sn'de %53,6 kalıyor.
- **Düşüş:** 0:00–0:30 arası ofis ve ekip tek tek tanıtılıyor. 1:41–2:45 arası aynı ürün özellikleri tekrar sayılıyor (%44,5 → %33,3).
- **Yükseliş:** 2:51–3:45'te "itiraf edeyim, müşteri beğenmedi" (benzer videolara göre +%34), ardından solda/sağda önce-sonra karşılaştırması. 4:25'te "15.000 liraya sattım" cümlesi.

**"Claude ile 35.000 TL'lik Web Sitesi" (9:11)**
- Ortalama tutma **%34,3**. İlk 28 sn'de %58,8 kalıyor, yani açılış güçlü.
- **Düşüş:**
  - 0:39'da "önce baştan anlatayım": -5,9 puan.
  - 3:40–4:30 arası 50 sn'lik katalog turu (ürün fiyatları, hediye kartı, KVKK): benzer videolara göre -%35,9, en büyük kayıp.
  - 4:55'te videonun ortasında abone isteği.
  - Başlıktaki vaat (fiyat) 8:43'e kadar ertelendi. Araya 2 dakikalık kredi hesabı girdi.
- **Yükseliş:**
  - 1:39–2:01: "kutuyu 3B yaptı" ve "teklif yazmadım, siteyi mailin içine koydum" (+%70, kanalın zirvesi).
  - 2:40'ta kahvenin döküldüğü hareketli sahne (+5,9).
  - 7:59'da birebir mail şablonu (+3,9).

**v3 kurgu ölçümü:** görüntü ortalama 6,6 sn'de bir değişiyor, bazı yerlerde aynı ekran 16–20 sn kalıyor. Müzik, efekt sesi ve zoom yok.

## Kurallar

### Yapı (5–6 dk şablonu)
1. **0:00–0:20 · Soğuk açılış.**
   - Selam yok. "Arkadaşlar", "bugün sizlere", "bu videoda şunları göstereceğim" yok.
   - İlk 3 sn'de bitmiş sonuç tam ekran oynar, ses alttan akar.
   - Tek cümlelik net bir vaat verilir. Başlıktaki vaat ilk 20 sn'de karşılanır.
2. **Kısa bağlam + ilk sorun.** Geçmiş en fazla 15 sn. "Önce baştan anlatayım" diye geriye sarılmaz.
3. **Kriz ve dönüşüm.** Hata, ret, "ilk denemede patladı" anı saklanmaz, öne çıkarılır. Sorun gösterilir, çözüm ~10 sn sonra gelir.
4. **Kopyalanabilir tek sır.** Bir prompt, bir mail şablonu ya da bir ayar. Ekranda 5 sn net durur.
5. **Ödül anı.** Önce/sonra yan yana, ardından rakam.
6. **Kapanış.** Tek bir tartışma sorusu sorulur, abone ve link çağrısı sadece son 10 sn'de yapılır.

### Bölümler arası
- **Açık döngü:** her bölüm bir köprü cümlesiyle biter, örneğin "Tasarım bitti ama mobilde dağıldı…" ya da "Site hazır, peki müşteri ne dedi?" Kronolojik "önce şunu açtım, sonra bunu yazdım" anlatımı yapılmaz.
- **Katalog turu yok:** sitenin sayfaları tek tek gezilmez. En şaşırtıcı 2 sahne gösterilir, en fazla 20 sn.
- **Uzun hesap yok:** maliyet tek cümlede söylenir. Konu maliyetse en fazla 40 sn.

### Ekran
- **%70 ekran kaydı, %30 avatar.** Avatar varsayılan olarak köşede, yuvarlak pencerede (PiP).
- **Tam ekran avatar** sadece bölüm geçişlerinde, 3–4 sn ve tek vurucu cümle için kullanılır. Hiçbir zaman 10 sn'yi geçmez.
- **Görüntü 4–8 sn'de bir değişir.** Aynı kare 8 sn'den uzun kalmaz. Yeni görüntü yoksa yavaş zoom ya da punch-in (%120–140) yapılır.
- **Her ~20 sn'de bir tetikleyici:**
  - büyük tek kelime ya da rakam ("Hata!", "35.000 TL", "49 kredi") + pop/whoosh sesi
  - önce/sonra
  - tam ekran geçiş

### Ses
- **Cümle arası boşluk:** 0,12–0,18 sn. HeyGen'in 0,3–0,5 sn'lik duraksamaları kesilir.
- **Hız:** seslendirme 1.08, bütün video 1.10x.
- **Müzik yatağı:** konuşmanın ~-24 dB altında, konuşurken kısılır (ducking).
- **Efektler:** kesimlerde hafif whoosh, büyük yazılarda pop, rakam ve sonuçlarda vuruş.
- **Seviye:** -14 LUFS.
- **Cümle sonu kesilmez.** HeyGen'in kelime zamanları bazı seslendirmelerde sesten ~0,22 sn önde gidiyor (Aralık 2026'da 9 dosyanın 7'sinde). Satırlar bu zamanlara göre kesilince son hece kayboluyordu. `nyv_split.py` artık kaymayı kendisi ölçüp düzeltiyor ve kesimi sesin gerçekten sustuğu yere koyuyor. Satır sesleri sonradan değişirse avatarı yeniden üretmeden `av_hizala.py` ile dudak senkronu yeniden hizalanır.
- **Ekran kaydının kendi sesi** (ses önizlemesi, test videosu) sadece tam cümle olarak kullanılır. Kesim, konuşmanın başladığı yerden en az 0,1 sn önce başlar.

### Dil (yapay hissettirmemesi için)
- Kısa cümleler, konuşma dili. Kahve içerken arkadaşına anlatır gibi.
- Virgüllerle uzayan ürün ve özellik listeleri okunmaz. En fazla 2 öğe söylenir, gerisi ekranda kalır.
- "Bir de şu var", "arkadaşlar", "değerli izleyiciler" gibi kalıplar kullanılmaz.
- İngilizce adlar telaffuz sözlüğünden geçer, Whisper ile geri dinlenir.

### Başlık ve kapak
- Başlık bir hikâye ve sonuç anlatır, vaat ilk 20 sn'de karşılanır.
- Kapakta en fazla 3–4 kelime olur, yüz gerçek fotoğraftan gelir.

### Göster, anlatma (izleyiciye bir şey ver)
- Her cümlenin arkasında **gerçek bir ekran** olur: panel kaydı, gerçek sohbet, gerçek dosya, gerçek sonuç. Sadece ikon ve kartla geçen "boş anlatım" yapılmaz.
- "Nasıl yapıyorum" videoları **adım adım** gider: tıklanan yer, yazılan metin, çıkan sonuç. Her adımda izleyici "bunu ben de yapabilirim" diyebilmeli.
- Kanalın kendi geçmişi ve başarısızlıkları (izlenmeyen video vb.) konu dışıysa anlatılmaz.
- Panel ekranları için kullanıcıdan ekran kaydı istenir; panel ekranı taklit edilmez, uydurulmaz.
- Ekran kaydında gizli kalacaklar: hesap menüsü ve e-posta (o kısım hiç kullanılmaz), ana sayfadaki "Welcome, <ad>", tarayıcının sol alttaki link balonu, başka işlerin/müşterilerin proje adları, indirilenler listesi, görev çubuğu. `nyv2_seg.py` içindeki `privacy()` bunları kare kare bulup bulanıklaştırıyor; yeni kayıtta şablonlar yeniden alınır.

### Avatar ayarı (göz kayması, yapay ağız)
- HeyGen avatar videosu: **Avatar 6 Pro** (`heygen-avatar-6`), `motion_expressiveness: less`.
- motion prompt: "Eyes stay steady and locked on the camera lens, natural relaxed blinks, no eye darting or sideways glances. Calm face, subtle natural mouth movement, very small head nods, no hand gestures."
- Maliyet (Aralık 2026 testi, 10 sn): Turbo 3 kredi, Pro 6 kredi. Varsayılan ayarda kaş kalkıyor, gözler yukarı kayıyor, ağız abartılı açılıyor.
- Fotoğraf avatarının sınırı bu; en doğal sonuç için 2 dk'lık gerçek videodan **dijital ikiz** yapılır.
