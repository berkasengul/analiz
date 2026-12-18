# Genç Anadolu Gıda · Madame Lyras Dondurularak Kurutulmuş Muz · Instagram Reels

**Fikir:** Öğrenci sabah çantasına muz koyuyor, teneffüste muz ezilmiş ve kararmış. Çantasındaki paketten çıtır muz dilimleriyle ihtiyacını kolayca karşılıyor.
**Slogan:** Bozulmasını bekleme, taze taze ye!
**Format:** 9:16, yaklaşık 24 sn, seslendirme yok (müzik, gerçekçi sesler, ekranda kısa yazılar).

| # | Saniye | Sahne | Ses | Yazı | Kaynak |
|---|---|---|---|---|---|
| 1 | 0–1,5 | Sabah mutfak, sarı muz çantaya | Fermuar | 08:00 | Higgsfield |
| 2 | 1,5–3,5 | Teneffüs, çantada ezilmiş muz | Yapışkan ses, müzik susar | 10:30 | Higgsfield |
| 3 | 3,5–5 | Öğrencinin sessiz hayal kırıklığı | İç çekme | — | Higgsfield |
| 4 | 5–6 | Paket çantanın ön cebinden çıkıyor | Vuruş | — | Higgsfield + gerçek etiket |
| 5 | 6–8,5 | Paket kolayca açılıyor | "crrt" | — | Higgsfield + gerçek etiket (veya gerçek çekim) |
| 6 | 8,5–11 | Dilimler avuca dökülüyor | Tıkırtı | %100 doğal · katkısız | Higgsfield (veya gerçek çekim) |
| 7 | 11–14 | Çıtır ısırık, küçük gülümseme | Net çıtırtı | — | Higgsfield |
| 8 | 14–15 | Müzik kesilir, tek çıtırtı | Sessizlik + çıtırtı | — | 7'nin devamı |
| 9 | 15–19 | Ağır çekimde düşen dilimler | Müzik döner | Bozulmasını bekleme, taze taze ye! | Higgsfield |
| 10 | 19–24 | Gerçek paket, marka, kapanış | Kapanış | Marka + satış bilgisi | Gerçek paket görseli (kurgu) |

## Kaynaklar
- Paket ön yüzü: sitedeki `tex/muz.webp` (1024x1463). Afiş: `img/afis/muz.webp`. Logo: `logo.svg`.
- Paketli karelerde yazı yapay zekâya üretilmedi: Higgsfield'de boş sarı poşet üretildi, gerçek etiket `etiket.py` ile perspektifle giydirildi (kırışık ve parlama orijinal kareden).
- Storyboard: 11 Higgsfield görseli, 11 kredi (görsel başına 1).

## Dikkat
- Freeze-dried muz dilimleri gerçekte soluk krem rengi, gözenekli ve kuru. Görseller buna göre üretildi; ürün olduğundan farklı gösterilmiyor.
- "taze taze ye" ürün için tazelik iddiası gibi okunabilir. Yayından önce firma onayı alınmalı.
- Klip maliyeti (tahmin): 5 sn dikey klip başına 35 kredi (Seedance 2.5). 8 yapay zekâ sahnesi ≈ 280 kredi; 5–6. sahneler gerçek çekilirse ≈ 210 kredi.

## Üretilen video (v1)
- `muz-reels.mp4`: 1080x1920, 30 fps, 22,3 sn, -14 LUFS. Kapak: `muz-reels-kapak.jpg`.
- Klipler: Kling 3.0, görselden video, 8 klip × 10 kredi = 80 Higgsfield kredisi (ilk tahmindeki Seedance 2.5 klip başına 35 krediydi; 102 kredilik bütçeye göre Kling seçildi). Her klipten sadece temiz ilk 1,4–3,6 sn kullanıldı.
- Paket sahneleri (4, 5): Kling boş sarı poşetle üretti, gerçek etiket kare kare takip edilerek giydirildi (`etiket_video.py`; 4. sahne kenar takibi, 5. sahne ECC öteleme takibi).
- Müzik: HeyGen Lyria 3 Pro ile üretilmiş özgün enstrümantal (2 HeyGen kredisi). Ses efektleri: Epidemic Sound (Higgsfield üzerinden lisanslı indirme): fermuar, ezilme, paket yırtma, dökülme, çıtırtı.
- Kurgu: `kurgu.py`. Ürün girene kadar müzik susuyor, 5. sn'de paketle birlikte giriyor; ısırıktan sonra 0,7 sn sessizlik + tek çıtırtı, ardından slogan.

## Instagram açıklaması (öneri)
Sabah çantaya koyduğun muz, teneffüste bu hâlde mi? 🍌😕
Madame Lyras Dondurularak Kurutulmuş Muz çantanda dursun, istediğin an aç, çıtır çıtır ye.
%100 doğal · katkısız · 16 g

Bozulmasını bekleme, taze taze ye!

#madamelyras #kurutulmuşmuz #freezedried #sağlıklıatıştırmalık #okulatıştırmalığı #doğal #katkısız
