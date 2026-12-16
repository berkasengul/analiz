# BerkAI · "Videolarımı nasıl yapıyorum" videosu: senaryo taslağı

Yorumlarda sorulanlar ("Avatarı nasıl konuşturuyorsun?", "Kendi sesini ve modelini nasıl hazırladın?", "HeyGen standart üyelikle kaç video çıkıyor?") bu videonun konusu. Kurgu `kurgu-kurallari.md`'ye göre yapılır.

- **Hedef süre:** 5:30 (1.10x sonrası), yaklaşık 800 kelime.
- **Kesim aralığı:** en geç 3 sn'de bir görüntü değişir.
- **Ses:** alçak müzik yatağı, kesimlerde whoosh, rakamlarda vuruş efekti.
- **Bu videoda HeyGen adı geçer.** Konu zaten HeyGen. Önceki videolardaki "HeyGen'i söyleme" kuralı bu videoda kalkıyor.

## Hesaptaki gerçek bilgiler (videoda bunlar anlatılır)
| | |
|---|---|
| Avatar | HeyGen **Photo Avatar**, fotoğraftan yapıldı. "BerkAİ" grubunda 6 görünüm var: beyaz ceket, dikey vb. |
| Ses | HeyGen **anlık ses klonu** ("Berk- Voice"), Türkçe |
| Plan | HeyGen **Creator**: ayda 600 kredi |
| Gerçek tüketim | TCL videosu: 9:10'luk son kurgu 49 kredi, denemelerle birlikte toplam 114 kredi |
| Okunuş düzeltmesi | Telaffuz sözlüğü (IPA) |
| Kontrol | Whisper ile geri dinleme. Sözlükten önce "Higgsfield" → "X-File", "Claude" → "klot" duyuluyordu, sonra doğru çıktı. |

---

## 1 · Kanca (0:00–0:25)
| süre | ses | ekran |
|---|---|---|
| 0:00 | Bu videoda konuşan ben değilim. | Avatar tam ekran, ağız yakın plan. Ekranda yazı: **BU BEN DEĞİLİM** |
| 0:02 | Ne kamera açtım, ne mikrofon. Bu ses de benim değil… ama benim sesim. | Gerçek fotoğrafım ↔ konuşan avatar, bölünmüş ekran |
| 0:07 | Kanaldaki bütün videolar böyle yapıldı. Tek bir fotoğraf, birkaç dakikalık ses kaydı ve Claude. | Hızlı montaj: önceki 5 videodan 1'er sn |
| 0:13 | Yorumlarda en çok bunu sordunuz. Bugün baştan sona gösteriyorum: avatar, ses, kurgu ve ayda kaç video çıktığı. | Yorum ekran görüntüsü. Kullanıcı adı bulanık. |
| 0:20 | En sonda da yaptığım en büyük hatayı göstereceğim. Videoyu neredeyse çöpe atıyordum. | Yazı: **EN BÜYÜK HATA → SONDA** (açık soru) |

## 2 · Avatar: tek fotoğraftan (0:25–1:20)
- **0:25** Önce yüz. Bunun için HeyGen'de bir fotoğraf avatarı yaptım. Video çekmedim, sadece fotoğraf yükledim.
  - *ekran:* HeyGen avatar sayfası (kullanıcının ekran kaydı lazım)
- **0:31** Önemli olan fotoğrafın kendisi. Yüz kameraya dönük, ışık önden ve yumuşak, arka plan sade. Ağız kapalı ama gergin değil.
  - *ekran:* iyi fotoğraf ✅ ve kötü fotoğraf ❌ yan yana
- **0:39** Ben aynı yüzden birkaç görünüm yaptım: beyaz ceket, dikey video için ayrı bir görünüm. Videonun türüne göre seçiyorum.
  - *ekran:* 6 görünümün önizlemeleri, ızgara (API'den alınan gerçek görseller)
- **0:46** Shorts için dikey görünüm, uzun video için yatay. Dikey bir videoyu yatay avatarla yaparsan yüz kesiliyor.
  - *ekran:* dikey ve yatay karşılaştırma, kesilen yüz kırmızı çerçevede
- **0:53** İlk denemelerde avatar fazla parlıyordu, plastik gibi duruyordu. Işığı doğal gün ışığına çektim. Kapaklarda da aynısını yapıyorum.
  - *ekran:* önce/sonra kaydırıcı (kapak düzenlemesi, gerçek)
- **1:05** [ara kanca] Ama yüz işin kolay kısmı. Asıl zor olan ses.

## 3 · Ses: klon ve okunuş (1:20–2:40)
- **1:20** Sesi klonlamak için birkaç dakika boyunca normal konuşarak kayıt verdim. Okur gibi değil, anlatır gibi.
  - *ekran:* ses klonu sayfası (kullanıcının ekran kaydı lazım)
- **1:28** Klon hazır olunca metni yazıyorsun, kendi sesinle okuyor. Ama Türkçe metinde İngilizce bir kelime geçince işler bozuluyor.
  - *ekran:* dalga formu animasyonu
- **1:36** Dinleyin. "Higgsfield" dedirttim, bakın ne çıktı.
  - *ekran:* yanlış okunuş sesi (eski kayıttan). Ekranda Whisper'ın duyduğu: **"X-File"** ❌
- **1:41** Claude "klot" oldu, GPT Image "e-mail" oldu.
  - *ekran:* 3 hata kartı, her biri vuruş efektiyle
- **1:46** Çözümü telaffuz sözlüğü. Her kelimenin nasıl okunacağını sözlükte bir kere yazıyorum, sonra her videoda doğru okuyor.
  - *ekran:* sözlük dosyası, zoom
- **1:55** Bu da düzeltilmiş hali.
  - *ekran:* doğru okunuş. Ekranda ✅ Higgsfield, ✅ Claude, ✅ Kling
- **2:00** Bir de hız var. Sesi biraz hızlı okutuyorum, sonra bütün videoyu yüzde on daha hızlandırıyorum. Yavaş yapay zekâ sesi izleyiciyi uyutuyor.
  - *ekran:* aynı cümle 1.0x ve 1.1x, iki dalga formu
- **2:12** Peki bu metni kim yazıyor? Ben değil.

## 4 · Claude: metin ve kurgu (2:40–4:10)
- **2:40** Metni Claude yazıyor. Ona konuyu anlatıyorum, o da cümle cümle senaryo çıkarıyor. Her cümlenin altına ekranda ne görüneceğini de yazıyor.
  - *ekran:* senaryo dosyası kayarak (gerçek `tcl3_script.py` / metin dosyası)
- **2:52** Sonra sitenin ekran kayıtlarını da kendisi alıyor. Tarayıcıyı açıyor, sayfayı kaydırıyor, kaydediyor. Ben tek tıklama yapmıyorum.
  - *ekran:* otomatik tarayıcı kaydı, hızlandırılmış
- **3:03** Her cümle ayrı ayrı seslendiriliyor, avatar da o sese göre konuşuyor. Sonra Claude hepsini birleştiriyor: altyazılar, köşedeki yuvarlak avatar, tam ekran geçişler.
  - *ekran:* zaman çizelgesi görselleştirmesi, bloklar dizilerek
- **3:15** Ses seviyesini bile ölçüyor. YouTube'un istediği seviyeye çekiyor, eksi on dört.
  - *ekran:* "-14.0 LUFS" sayacı
- **3:22** En sonda da videoyu baştan sona dinletip yazıya çeviriyor. Yanlış okunan kelime varsa yakalıyor.
  - *ekran:* Whisper çıktısı, hatalı kelime kırmızı
- **3:32** Kapak için de Higgsfield'da arka plan üretiyorum. Yüzüm ise gerçek fotoğrafım, üstüne yerleştiriliyor.
  - *ekran:* Higgsfield'ın 4 arka planı → son kapak (gerçek, kapak-3)
- **3:45** [ara kanca] Gelelim herkesin sorduğu soruya: ayda kaç video?

## 5 · Kaç kredi, kaç video (4:10–4:50)
⚠️ **Bu bölüm senin onayına bağlı.** Daha önce "HeyGen kredisi verme" demiştin, ama yorumda tam olarak bu soruluyor. Bölümü çıkarırsak süre 4:50 olur.

- **4:10** Ben HeyGen'de Creator planını kullanıyorum, ayda altı yüz kredi veriyor.
  - *ekran:* plan kartı. E-posta ve isim görünmez.
- **4:16** Son dokuz dakikalık video kırk dokuz krediye çıktı. Denemelerle birlikte yüz on dört.
  - *ekran:* sayaç animasyonu 49 → 114
- **4:24** Yani denemeleri de sayınca ayda beş altı uzun video rahat çıkıyor. Sadece son kurguyu sayarsan on taneden fazla.
  - *ekran:* 600 kredi = 5–6 video çubuğu
- **4:33** Kredinin çoğu denemelere gidiyor. O yüzden metni sese vermeden önce Claude'a son bir kez kontrol ettiriyorum.

## 6 · En büyük hata + kapanış (4:50–5:30)
- **4:50** Söz verdiğim hata: bir videoyu sekiz dakika boyunca hep aynı ekranla, müziksiz yaptım. İzleyen herkes ilk bir dakikada çıktı.
  - *ekran:* eski videodan donuk bir kare, "6,6 sn'de 1 kesim" yazısı
- **5:00** Artık her üç saniyede ekranda bir şey değişiyor. Bu video da öyle yapıldı. Fark ettiniz mi?
  - *ekran:* bu videodan hızlı geri sarma
- **5:08** Kendi kanalını yüzünü göstermeden açmak istiyorsan, ilk adım tek bir iyi fotoğraf ve beş dakikalık ses kaydı. Hangi kısmı daha detaylı anlatayım, yorumlara yazın.
  - *ekran:* avatar tam ekran
- **5:20** Bir sonraki videoda bu sistemle bir firmaya site satıyorum. Ekranda.
  - *ekran:* bitiş ekranı, "Yapay Zekâ Ofisim İlk Müşterisini Buldu" önerisi

---

## Senden gereken görüntüler (2–3 kısa ekran kaydı)
HeyGen web sitesine giriş yapamıyorum, bu kayıtları senin alman lazım. İsim ve e-posta görünmesin, ben bulanıklaştırırım.
1. HeyGen'de fotoğraf avatarı oluşturma sayfası (avatar listesi + yeni avatar ekleme ekranı), ~15 sn.
2. Ses klonu sayfası, ~10 sn.
3. (Varsa) senin gerçek fotoğrafın, avatarın yapıldığı fotoğraf.

Bunlar olmazsa o sahneleri API'den aldığım gerçek önizlemelerle (avatar görünümleri, ses önizlemesi) kurarım.

## Başlık ve kapak önerileri
- **Başlık:** Yüzümü ve Sesimi Yapay Zekâya Kopyaladım (Videolarımı Böyle Yapıyorum)
- **Alternatif:** Bu Videoda Konuşan Ben Değilim: HeyGen + Claude ile Yüzsüz YouTube
- **Kapak:** sol yarıda gerçek fotoğrafım, sağ yarıda aynı yüz "dijital" ızgarayla. Ortada "BU BEN DEĞİLİM" yazısı.

## Maliyet tahmini (üretmeden önce onay)
- 5:30'luk son kurgu ≈ **30 HeyGen kredisi** (TCL'deki 49 kredi / 9:10 oranıyla). Okunuş kontrolüyle birlikte en fazla ~45. Kalan: 485.
- Kapak arka planı için Higgsfield'da 4 görsel.
