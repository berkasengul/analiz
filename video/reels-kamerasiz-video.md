# Instagram Reels: Kamerasız video

- Video: `reels-kamerasiz-video.mp4` (1080x1920, 28 sn, -14.0 LUFS)
- Kapak: `reels-kamerasiz-video-kapak.jpg` (profil ızgarasında ortadaki 3:4 alan görünür, yazılar o alanda)
- Anlattığı video: "Kamerasız YouTube Videosu: Claude'a Tek Mesaj Yazıyorum (HeyGen)" (nasil-yapiyorum-v5)

## Açıklama (kopyala-yapıştır)

Bu videodaki ben değilim. Ne kamera var ne mikrofon 🎥❌

6 dakikalık bir YouTube videosunu Claude'a tek mesaj yazarak çıkardım:
1️⃣ Mesajda konuyu ve ekran kayıtlarını veriyorum
2️⃣ Senaryoyu Claude yazıyor
3️⃣ HeyGen'e bağlanıp avatarım ve ses klonumla konuşturuyor
4️⃣ Kurgu, altyazı, ses ayarı ve son kontrol de onda

Hepsi 30 kredi tuttu. Hangi mesajı yazdığımı adım adım YouTube'da gösterdim, link profilde 👆

#yapayzeka #claude #heygen #aivideo #youtube #içeriküretimi #kamerasızvideo #aiavatar

## Paylaşırken

- Instagram'da **"Yapay zekâ ile oluşturuldu"** etiketini aç (Gelişmiş ayarlar → AI etiketi).
- Kapak olarak `reels-kamerasiz-video-kapak.jpg` dosyasını yükle ("Kapağı düzenle" → "Film rulosundan ekle").
- Profildeki linkin YouTube videosuna gittiğinden emin ol.

## Nasıl üretildi

- Metin: 13 cümle, kullanıcı onaylı. Seslendirme HeyGen ses klonu, hız 1.08, tek parça (27,4 sn).
- Avatar: HeyGen "BerkAİ Dikey Geniş" (dikey fotoğraf avatarı), Avatar 6 Pro, sakin ayar. Sadece ekranda konuştuğu 14,6 sn üretildi (0–6,85 sn ve 19,7–27,4 sn), aradaki 13 sn v5'in gerçek ekran kayıtları.
- Maliyet: 11 HeyGen kredisi (359 → 348, hesaptan doğrulandı).
- Kurgu: `arac/reels_kurgu.py`, kapak: `arac/reels_kapak.py`.
- Kontrol: Whisper ile geri dinlendi, 11 cümlenin hepsi tam; "HeyGen" doğru okunuyor (Whisper "heyecen" yazıyor, v5'teki gibi).
