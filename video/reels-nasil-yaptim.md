# Instagram Reels: Nasıl yaptım? (kamerasız video, adım adım)

- Video: `reels-nasil-yaptim.mp4` (1080x1920, 36 sn, -14.0 LUFS)
- Kapak: `reels-nasil-yaptim-kapak.jpg` ("KAMERA YOK / NASIL YAPTIM?", HeyGen + Claude logoları; yazılar ızgaranın ortadaki 3:4 alanında)
- YouTube'a yönlendirme yok: video kendi başına nasıl yapıldığını anlatıyor.

## Akış

| Saniye | Ekranda | Söylenen |
|---|---|---|
| 0–5 | Avatar + "KAMERA YOK / NASIL YAPTIM?" | Bu videodaki ben değilim… |
| 5–12 | 1 · HeyGen avatar ekranları (fotoğraf, kısa video, 30 sn ses) | Önce HeyGen'de avatar oluşturdum… |
| 12–16.6 | 2 · Claude ayarları → bağdaştırıcı ekle (mcp.heygen.com) | Sonra Claude'u HeyGen'e bağladım… |
| 16.6–21.2 | 3 · Gönderilen gerçek mesaj, söylendikçe konu / süre / avatar / ses sarıyla işaretleniyor | Artık Claude'a tek mesaj yazıyorum… |
| 21.2–26 | 4 · Claude metni yazıyor → kredi sorusu (yakınlaşma) → video HeyGen'de hazır | Claude metni yazıyor, krediyi soruyor… |
| 26–31.2 | 5 · Ekran kaydı, kurgu zaman çizelgesi, Whisper kontrolü | Uzun videolarda ekranı ben kaydediyorum… |
| 31.2–36.2 | Avatar + "30 KREDİ" / "KAYDET" | Altı dakikalık bir video otuz krediye çıktı… |

## Açıklama (kopyala-yapıştır)

Bu videodaki ben değilim. Kamera yok, mikrofon yok 🎥❌

Nasıl yaptım, adım adım:
1️⃣ HeyGen'de avatar oluşturdum: 1 fotoğraf + kısa bir video + 30 saniyelik ses kaydı. Ses klonu bu kayıttan çıkıyor.
2️⃣ Claude'u HeyGen'e bağladım: Ayarlar → Bağdaştırıcılar → Özel bağdaştırıcı ekle → HeyGen'in MCP adresi.
3️⃣ Claude'a tek mesaj: konu, süre, hangi avatar, hangi ses.
4️⃣ Claude metni yazıyor, kaç kredi tutacağını soruyor, onay verince videoyu HeyGen'de kendisi üretiyor.
5️⃣ Uzun videolarda ekranı ben kaydediyorum; kurgu, altyazı ve son kontrol Claude'da.

6 dakikalık bir video 30 krediye çıktı.
Kaydet, denerken lazım olur 📌

#yapayzeka #claude #heygen #aivideo #aiavatar #kamerasızvideo #içeriküretimi #reels

## Paylaşırken

- Instagram'da **"Yapay zekâ ile oluşturuldu"** etiketini aç (Gelişmiş ayarlar → AI etiketi).
- Kapak olarak `reels-nasil-yaptim-kapak.jpg` dosyasını yükle ("Kapağı düzenle" → "Film rulosundan ekle").

## Nasıl üretildi

- Metin: kullanıcı onaylı (≈38 sn hedef). Seslendirme HeyGen ses klonu, hız 1.08, tek parça (35,8 sn).
- Avatar: HeyGen "BerkAİ Dikey Geniş", Avatar 6 Pro, sakin ayar. Sadece ekranda konuştuğu 9,6 sn üretildi (0–5 sn ve 31,2–36,2 sn); aradaki 26 sn nasil-yapiyorum-v5'in gerçek ekran kayıtları (gizlilik bulanıkları içinde).
- Mesaj kartı: v5'te Claude'a gönderilen gerçek mesajın metninden alıntı (kısaltılmış, kelimeler değiştirilmedi), dikey ekranda okunsun diye büyük yazıyla.
- Maliyet: 7 HeyGen kredisi (348 → 341, hesaptan doğrulandı).
- Kurgu: `arac/reels_kurgu.py` + `arac/reels_plan_2.json`; kapak: `arac/reels_kapak.py` (`REELS_KAPAK_YAZI="KAMERA YOK|NASIL YAPTIM?" REELS_KAPAK_LOGO="orb,cl"`, kare 4,8 sn).
- Kontrol: Whisper ile geri dinlendi, bütün cümleler tam ("HeyGen" → "heyecen", "Claude" → "cloud" yazıyor; ses doğru).
