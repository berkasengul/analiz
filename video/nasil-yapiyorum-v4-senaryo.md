# "Videolarımı nasıl yapıyorum" v4 — "Sen de yap" bölümü (taslak)

0:00–1:59 aynen kalır (giriş + HeyGen paneli + panelde sıfırdan video). v3'ün Claude bölümü (01:59–04:30) bunun yerine gelir.
A = köşede avatar, N = sadece ekran, F = tam ekran avatar. Ekran kaynakları: rec2 (avatar/bağlantı/fiyat), rec3 (Look Studio), rec4 (canlı demo), eklentiler ekran görüntüsü.

## 6 · Sen de yap

| # | Mod | Ekranda | Metin |
|---|---|---|---|
| 1 | A | iki logo: HeyGen + Claude | Şimdi aynı sistemi senin nasıl kuracağını göstereyim. Sadece iki hesap lazım: HeyGen ve Claude. |
| 2 | N | HeyGen plan kartı + claude.com/pricing (Pro) | HeyGen'de Creator planındayım, ayda yirmi dokuz dolar. Claude'da Pro plan, aylık ödemede yirmi dolar. |
| 3 | N | rec2 "Let's create your avatar" | Birinci adım avatar. HeyGen'de avatarlar kısmından yeni avatar oluşturuyorsun. |
| 4 | N | rec2 fotoğraf adımı (ad kutusu bulanık) | Önce iyi ışıkta çekilmiş net bir fotoğraf yüklüyorsun. Avatarın kalitesi bu fotoğrafa bağlı. |
| 5 | N | rec2 "Next, we'll need a recording of you · 45 seconds" | Sonra kırk beş saniyelik bir video istiyor. Kameraya bakıp konuşuyorsun, avatar senin gibi hareket etmeyi buradan öğreniyor. |
| 6 | N | rec2 atlama uyarısı | Bunu atlarsan uyarı veriyor. Atlama, avatarın doğallığı buna bağlı. |
| 7 | N | rec2 "Record your voice · 30 seconds" | Son olarak otuz saniye sesini kaydediyorsun. Ses klonu bundan çıkıyor. |
| 8 | N | rec3 "Create a new look" → Look Studio, yazılan komut | İkinci adım kıyafet ve ortam. Yeni görünüm deyip ne istediğini Türkçe yazıyorsun. |
| 9 | N | rec3 iki sonuç + "4 KREDİ" | Gece ışıklı bir oda, siyah gömlek yazdım. On saniyede iki seçenek geldi, dört kredi tuttu. |
| 10 | N | rec2 "Özel bağdaştırıcı ekle" | Üçüncü adım Claude'u HeyGen'e bağlamak. Ayarlar, eklentiler, özel bağdaştırıcı ekle. |
| 11 | N | adres yakın plan: mcp.heygen.com/mcp/v1 | Sunucu adresine bunu yazıp devam diyorsun, bağlantı kuruluyor. (Seslendirmede böyle: izin ekranı kayıtta yoktu, gösterilmeyen adım söylenmedi.) |
| 12 | N | eklentiler listesi, HEYGEN satırı (kenar çubuğu kırpılmış) | Artık listede HeyGen var. Bu kısmı bir kere yapıyorsun. |
| 13 | A | rec4 yeni oturum, klasör seçimi | Dördüncü adım asıl kısım. Claude'da kanal klasörümü açıp tek bir mesaj yazıyorum. |
| 14 | N | rec4 mesajın tamamı | Konuyu, süreyi, hangi avatarı ve sesi kullanacağını yazıyorum. Bir de göndermeden önce krediyi sormasını istiyorum. |
| 15 | N | rec4 görev listesi + "Show Avatar Looks · HEYGEN" | Claude önce metni yazıyor, sonra HeyGen'de avatarımı ve ses klonumu buluyor. |
| 16 | N | rec4 "yaklaşık 12–13 kredi, üreteyim mi?" + "Evet, üret" | Göndermeden önce soruyor: yaklaşık on iki kredi, üreteyim mi? Evet diyorum. |
| 17 | N | rec4 "CreateVideoFromAvatar" + bekleme (hızlandırılmış) | Videoyu HeyGen'e kendisi gönderiyor ve bitmesini bekliyor. Yaklaşık iki dakika sürdü. |
| 18 | N | rec4 sonuç: 16,7 sn · 11 kredi | Sonuç yaklaşık on yedi saniyelik bir video, on bir kredi. İşte o video. |
| 19 | — | **demo videonun kendisi, kendi sesiyle** (0:00–6:1) | ("Şu an karşınızda konuşuyorum ama kameranın önüne hiç geçmedim. Sadece bir fotoğrafımı ve kısa bir ses kaydımı verdim.") |
| 20 | N | rec4 görev listesi: "Kanal ses/avatar kurallarını oku" | Claude'un ilk yaptığı şey kurallarımı okumak oldu. Ses hızı, okunuş sözlüğü, sakin avatar ayarı, hepsi bir dosyada. |
| 21 | N | kurallar dosyası | Bu dosyayı bir kere yazıyorsun, her video aynı ayarlarla çıkıyor. Şablonunu açıklamaya koydum. |
| 22 | A | kurgu zaman çizelgesi | Uzun videolarda bir adım daha var. Ekranı ben kaydediyorum, kurguyu Claude yapıyor. |
| 23 | N | kurgu programı (gerçek dosyalar) | Altyazı, ekran kaydı, köşedeki avatar, hepsini kendi yazdığı programla birleştiriyor. Bu video da böyle yapıldı. |
| 24 | N | Whisper tablosu | En sonda videoyu yazıya döküp yarım kalan cümle var mı diye kontrol ediyor. |

## 7 · Kredi + tavsiyeler

- Kredi cümleleri (yeni, en son seslendirilir): bu videonun gerçek toplamı, üretim bitince ölçülüp yazılır.
- Tavsiyeler (v3'teki ses aynen): "Kendin deneyeceksen üç tavsiyem var…" (3 madde).

## 8 · Kapanış (aynen)

## Maliyet tahmini

- Seslendirme: 1–2 çağrı ≈ 2 kredi.
- Yeni avatar cümleleri (1, 13, 22; ~11 sn, Pro): ≈ 8 kredi.
- Bu bölüm için harcananlar: Look Studio 4 kredi + canlı demo 11 kredi (zaten harcandı).

## Açıklama / sabit yorum şablonları

- Claude'a ilk mesaj şablonu (canlı demoda kullanılan mesaj).
- Kurallar dosyası şablonu (ses hızı, okunuş sözlüğü, avatar ayarı, video formatı).
- Bağlayıcı adresi: https://mcp.heygen.com/mcp/v1
