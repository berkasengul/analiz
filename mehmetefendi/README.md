# Kurukahveci Mehmet Efendi · konsept site

Turkish Coffee Lady (Bold Istanbul) sitesiyle aynı tarzda, Kurukahveci Mehmet Efendi için hazırlanmış
konsept tanıtım sitesi. Kaynak marka sitesi: https://online.mehmetefendi.com/

Statik site, derleme gerekmez: `site/` klasörü olduğu gibi Netlify'a yüklenir.
Yerelde açmak için: `cd site && python3 -m http.server 8000` → http://localhost:8000

## Sayfalar (adres çubuğunda `#/...`)
- **Ana sayfa** (`#/`): kaydırdıkça ileri-geri oynayan açılış filmi, 6 adım:
  Ateş → Kavrum → Koku → Cezve → Fincan → 1871. Son karede gerçek 500 g altın teneke fotoğrafı
  Eminönü manzaralı masaya yerleşir ("EST. 1871 TAHMİS" mührüyle); tenekeye tıklamak 3D İncele'yi açar.
  Ardından tanıtım, üç kapı (Ürünler, Hikâye, Ritüel), Türk kahvesi rafı ve atasözü bölümü.
- **Türk Kahvesi** (`#/turk-kahvesi`): imza ürün, boyutlar ve fiyatlar, pişirme oranları.
- **Ürünler** (`#/urunler`, `#/urunler?k=filtre` …): 55 ürün, kategori filtresi. "Satın al" resmî mağazadaki ürün sayfasını açar.
- **Hikâye** (`#/hikaye`): 1871'den 2021'e zaman çizelgesi.
- **Ritüel** (`#/rituel`): cezvede Türk kahvesi, 5 adım.
- **3D İncele** (`#/incele`): three.js ile döndürülebilir altın teneke (Ön / Yan / Arka / Üst).
- **İletişim** (`#/iletisim`): adres, harita bağlantısı, SSS, form (konsept: sunucuya bağlı değil).

TR/EN dil düğmesi tüm sayfalarda çalışır (`site/js/i18n.js`).

## Açılış filmi
`site/film/acilis-1920.mp4` (telefonda `acilis-1280.mp4`), 18,25 sn, 24 fps, 6 karede bir anahtar kare
(kaydırmada akıcı sarma için). Üretim: `kaynak/film.sh`.
- 0–10 sn: Higgsfield, Kling 3.0 Pro 1080p klip (`kaynak/higgsfield/klip-a-kavrum.mp4`): bakır tavada kavrulan çekirdekler, sonda duman.
- 9–13 sn: cezve karesi, yavaş yaklaşma (Higgsfield görseli `kare-cezve.png`).
- 12–18 sn: Eminönü karesi, fincandan geri çekilme (`kare-eminonu.png`).
- Adım zamanları ve teneke konumu: `site/js/film.js` (`STEP_T`, `TIN`).

Not: ikinci bölüm (cezve → dökme → manzara) Higgsfield kredisi bittiği için kare üzerinde kamera hareketiyle yapıldı.
Kredi yüklenince aynı iki kare başlangıç/bitiş karesi olarak Kling 3.0'a verilip gerçek video ile değiştirilebilir
(10 sn, 1080p ≈ 25 kredi), sonra `kaynak/film.sh` yeniden çalıştırılır.

## Ürün verisi ve görseller
- `kaynak/katalog-ham.json`: online.mehmetefendi.com ana sayfasından alınan ad, fiyat, görsel, bağlantı (8 Aralık 2026).
- `kaynak/katalog.py` → `site/js/urunler.js` + `site/img/urun/*.webp`. Ham görseller `kaynak/ham/` (git'te yok; `kaynak/urls.txt` ile yeniden indirilir).
- `kaynak/kesim.py`: beyaz zeminli ürün fotoğrafını şeffaf keser (`site/img/sahne/teneke-500.webp`).
- `kaynak/doku.py`: 3D teneke dokusu; ön yüz gerçek fotoğrafın silindir açılımı, arka yüz tasarım paneli.
- Logo: marka sitesindeki logodan, şeffaf (`logo.png`) ve koyu zemin için krem (`logo-krem.png`).

## Yayından önce
- Hikâye sayfasındaki tarihçe kamuya açık bilgilerden özetlendi; marka arşiviyle doğrulanmalı.
- İletişim formu bir e-posta servisine bağlanmalı; telefon/e-posta bilgileri eklenmeli.
- Site `noindex` ve alt bilgide "konsept tasarım, resmî site değildir" notuyla yayınlanır.
