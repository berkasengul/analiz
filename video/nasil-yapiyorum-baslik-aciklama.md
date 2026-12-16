# "Videolarımı nasıl yapıyorum" (5. sürüm, 6:02) — başlık, açıklama, kapak

Video: `nasil-yapiyorum-v5.mp4` (6:02, 1920x1080, -14 LUFS)

v5'te "Sen de yap" bölümü (01:59–05:32) izleyici rahat anlasın diye yavaşlatıldı ve genişletildi. v4'te eksik kalanlar şunlardı:
- Ekranlar çok hızlı geçiyordu. Artık her ekran kendi cümlesiyle, çoğu gerçek hızına yakın gösteriliyor.
- Buton adları söylenmiyordu. Artık her tık hem söyleniyor hem ekranın üstünde yazıyor (örn. "Avatar → Create Avatar → Myself").
- Bağlantının ne işe yaradığı anlatılmıyordu. Artık bir şemayla anlatılıyor: sen yazıyorsun, Claude HeyGen'de yapıyor.
- Claude'un nerede kullanıldığı (masaüstü uygulaması, Code, klasör seçimi) gösterilmiyordu. Artık gerçek ekranla gösteriliyor.
- Mesajın 4 maddesi tek cümleyle geçiyordu. Artık her madde ayrı anlatılıp vurgulanıyor.
- Büyük resim yoktu. Artık 4 adımlık yol haritası var: ilk 3 adım bir kere yapılıyor, sonra her video için sadece 4. adım kalıyor. Sonda kısa bir özet var.

Her ekran çekiminin üstünde "ADIM n/4" etiketi duruyor. Bölüm 0-5 ve kapanış v2/v3'ten aynen kaldı. Senaryo: `nyv5_script.py` (arac klasöründe).

Kapaklar (1920x1080, `arac/nyv5_kapak.py` ile kullanıcının "KAMERAM BİLE YOK!" kapağından üretildi; HeyGen logosu heygen.com'daki resmi SVG'den):
- `nasil-yapiyorum-kapak-v5.jpg` (ana): YouTube + HeyGen + Claude, KAMERAM BİLE YOK!
- `nasil-yapiyorum-kapak-v5-b.jpg`: HeyGen + Claude, BU BEN DEĞİLİM! + "HeyGen AI AVATAR" etiketi
- `nasil-yapiyorum-kapak-v5-c.jpg`: HeyGen + Claude, sohbet balonu ("6 dakikalık video yap") + TEK MESAJ = VİDEO
- `nasil-yapiyorum-kapak-v5-d.jpg`: ayna görüntü (yüz solda), KAMERA MİKROFON YOK!
- `nasil-yapiyorum-kapak-v5-e.jpg`: yeni poz (ayakta, eller önde), KAMERA YOK VİDEO VAR!
- `nasil-yapiyorum-kapak-v5-f.jpg`: yeni poz (belden yukarı, hafif gülümseme), BU VİDEOYU CLAUDE YAPTI
- e ve f'deki pozlar HeyGen'de kapaktaki yüzden "look remix" ile üretildi (4K, görsel başına 6 kredi, toplam 12; 373 → 361). Şaşkın ifade ve işaret etme gibi pozlar istendi ama model sakin pozlar verdi.
YouTube'un "Test et ve karşılaştır" özelliğiyle ilk üçü birlikte denenebilir.
`nasil-yapiyorum-kapak-2.jpg` kullanılmamalı, çünkü üzerinde "37 KREDİ" yazıyor.

## Başlık (önerilen)

HeyGen + Claude ile Kamerasız Video: Sen de Yap (Adım Adım)

Yedekler:
- Videolarımı Nasıl Yapıyorum? HeyGen + Claude, Adım Adım
- Kamera Yok, Mikrofon Yok: Tek Mesajla Avatar Videosu (HeyGen + Claude)

## Açıklama

Bu videoda konuşan ben değilim. Yüz tek bir fotoğraftan yapılmış bir HeyGen avatarı, ses de kendi sesimin klonu. Önce HeyGen panelinin içini gösteriyorum. Sonra aynı sistemi senin nasıl kuracağını adım adım, hangi butona basacağını söyleyerek anlatıyorum. Sadece iki hesap lazım: HeyGen ve Claude. Avatarı oluşturuyoruz, kıyafeti değiştiriyoruz, Claude'u HeyGen'e bağlıyoruz. Bu üçü bir kere yapılıyor. Sonra her video için Claude'a tek bir mesaj yazıp videoyu ona yaptırıyoruz. Kullandığım mesajın ve kurallar dosyasının şablonu aşağıda.

00:00 Kamera yok, mikrofon yok
00:20 HeyGen avatarı: tek fotoğraf
00:42 Ses, projeler ve Creator planı
01:18 Sıfırdan video: panelden adım adım
01:59 Sen de yap: iki hesap ve 4 adım
02:26 1. Avatar oluşturmak (fotoğraf, video, ses)
03:01 2. Kıyafet ve ortam (Add Looks)
03:17 3. Claude'u HeyGen'e bağlamak
03:42 4. Tek mesaj: Claude uygulaması ve klasör
03:53 Kurallar dosyası
04:05 Mesajın 4 maddesi
04:29 Claude'un yaptıkları (canlı deneme)
04:54 Çıkan test videosu ve kredi hesabı
05:10 Uzun videolar: kurgu da Claude'da
05:24 Kısaca + bu bölüm kaç krediye çıktı?
05:40 Kendin deneyeceksen 3 tavsiye

▶ Claude'u HeyGen'e bağlamak (bir kere)
Claude → Ayarlar → Eklentiler → Ekle → Özel bağdaştırıcı ekle
Sunucu URL'si: https://mcp.heygen.com/mcp/v1

▶ Claude'a yazdığım mesaj (kendine göre değiştir)
Claude masaüstü uygulaması → Code → giriş kutusunun altından klasörünü seç → bu mesajı yaz
HeyGen bağlantısını kullanarak benim için kısa bir test videosu yapacağız.
1. Önce metni yaz. Konu: "[KONU]". Türkçe, samimi bir dille, 20 saniyeyi geçmesin (yaklaşık 45 kelime). İlk cümle merak uyandırsın. Metni bana göster.
2. HeyGen'deki "[AVATAR ADI]" avatarımı "[GÖRÜNÜM]" görünümüyle ve kendi ses klonumla kullan. Avatar sakin dursun, gözleri kamerada olsun, el hareketi yapmasın. Video yatay (16:9) ve 1080p olsun.
3. Göndermeden önce bunun kaç kredi tutacağını söyle ve onayımı bekle.
4. Video bitince bana linkini ver.

▶ Kurallar dosyası şablonu (klasörüne ses-ve-avatar.md olarak kaydet)
Ses: kendi ses klonum, hız 1.08, sakin anlatım
Okunuş sözlüğü: Claude → "klod", HeyGen → "heycın" (yabancı isimleri buraya ekle)
Avatar: Avatar 6 Pro, hareket sakin, gözler kamerada, el hareketi yok
Format: yatay 16:9, 1080p
Kredi: üretmeden önce tahmin söyle, onay bekle

Kullandığım araçlar:
HeyGen (avatar + ses): https://www.heygen.com
Claude (metin, HeyGen bağlantısı, kurgu): https://claude.ai
Higgsfield (görseller, kapaklar): https://higgsfield.ai?fpr=brkai

Not: Higgsfield bağlantısı bir ortaklık (affiliate) bağlantısıdır. Bu bağlantıdan üye olursan sana ek ücret çıkmaz, kanala küçük bir pay gelir.

Bu videodaki görüntü ve ses yapay zekâyla üretilmiştir (HeyGen avatarı ve ses klonu). Avatar ve ses bana aittir.

#yapayzeka #heygen #aiavatar #claude #youtube

## Yükleme notları

- YouTube Studio'da "Değiştirilmiş veya yapay içerik" kutusunu **Evet** olarak işaretle (gerçekçi avatar + klon ses).
- Abone olma çağrısı yalnızca videonun sonunda var. Açıklamaya ayrıca eklenmedi.
- Şablonlar uzun gelirse "Claude'a yazdığım mesaj" ve "Kurallar dosyası" kısımlarını sabit yoruma taşı.
- Ses: -14,1 LUFS, tepe -2,8 dBTP.
- Gizlilik:
  - Avatar adı alanında gerçek ad yazıyordu. Kare kare bulanıklaştırıldı.
  - Dosya gezgini aralığı (avatar kaydı 0:27–0:34) hiç kullanılmadı.
  - Claude uygulamasında kenar çubuğu (başka işlerin proje adları) ve sağ panel kadraj dışında kaldı.
  - "Sırada ne var, <ad>" selamlaması ve "Beklemede <başka bir iş>" satırı bulanık. v5'te selamlamadaki bulanıklık adın ilk harfini de kapatacak kadar genişletildi.
  - v5'te yeni: linkin açıldığı tarayıcı panelinde video sahibinin adı ve rozeti bulanık.
  - Eklentiler ekran görüntüsü yalnızca ayarlar penceresine kırpıldı (başlık çubuğunda başka bir proje adı vardı).
  - "Welcome, <ad>" önceki sürümlerdeki gibi bulanık.
- v4 + v5 çalışmasının toplam HeyGen maliyeti 30 kredi (403 → 373, hesaptan doğrulandı):
  - 11 kredi: canlı test videosu (16,7 sn Pro)
  - 4 kredi: Look Studio'da 2 görsel
  - 10 kredi: avatar (15 sn Pro, v4'te üretildi, v5'te aynen kullanıldı)
  - 5 kredi: seslendirme (v4'te 2, v5'te 3 parça)
  - Kurgu, altyazı ve kapak için kredi harcanmadı.
  - Videoda "on beşi ses ve avatar" deniyor: 10 + 5.
- Kontrol: final videonun sesi Whisper (small, tr) ile yazıya döküldü, 81 satır.
  - Yeni bölümde son kelimesi duyulmayan satır yok.
  - Tüm videoda Whisper iki satırın ilk kelimesini atladı ("Birinci adım", "Yani paneli"). O iki satır tek başına dökülünce kelimeler duyuluyor, yani ses kesik değil.
  - Whisper'ın "eksik" saydığı diğer yerler sayılardan geliyor ("on iki" → "12", "otuz" → "30"). Marka adları da yanlış yazılıyor (HeyGen → "Heyecan", Claude → "Klo'd", Add Looks → "ediluk").
  - İki eski satırda (l5_06, l5_07) durum v3/v4'teki gibi: "kalite bin seksen" → "1080" ve "oluştur diyorum" → "oluşturuyorum".
  - Videodaki Whisper grafiği bu videonun kendi transkriptinden alınan gerçek satırları gösteriyor.
- Avatar ekranda toplam 23 sn (6:02'lik videonun içinde).
- Ölçülen değerler: Creator 29$/ay ve 600 kredi (HeyGen plan ekranı), Claude Pro aylık 20$ / yıllık 17$ (claude.com/pricing, 16.12.2026). Max/Ultra fiyatları sayfada TL olarak tuhaf göründüğü için hiç söylenmedi.
- Panelde gösterilen maliyet: 10 sn Pro avatar 6 kredi, Turbo 3 kredi.
