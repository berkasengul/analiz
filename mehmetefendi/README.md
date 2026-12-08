# Kurukahveci Mehmet Efendi · konsept site

Turkish Coffee Lady (Bold Istanbul) sitesiyle aynı tarzda, Kurukahveci Mehmet Efendi için hazırlanmış
konsept tanıtım sitesi. Kaynak marka sitesi: https://online.mehmetefendi.com/

Statik site, derleme gerekmez: `site/` klasörü olduğu gibi Netlify'a yüklenir.
Yerelde açmak için: `cd site && python3 -m http.server 8000` → http://localhost:8000

## Sayfalar (adres çubuğunda `#/...`)
- **Ana sayfa** (`#/`): kaydırdıkça ileri-geri oynayan açılış filmi, 5 adım:
  Ateş → Kavrum → Koku → Fincan → 1871. Kavrumdan sonra sıcak bir buhar perdesi yükselir, altından
  Eminönü manzaralı son sahne (pirinç tepsi, gerçek 500 g altın teneke, fincan, cezve) belirip netleşir.
  Son karede tenekeye dokunmak 3D İncele'yi açar.
  Ardından tanıtım, üç kapı (Ürünler, Hikâye, Ritüel), Türk kahvesi rafı ve atasözü bölümü.
- **Türk Kahvesi** (`#/turk-kahvesi`): imza ürün, boyutlar ve fiyatlar, pişirme oranları.
- **Ürünler** (`#/urunler`, `#/urunler?k=filtre` …): üstte 3D vitrin (kaideler üzerinde dönen ürünler; sürükle, kaydır,
  oklar), altında 55 ürünlük ızgara ve kategori filtresi (filtre vitrini de değiştirir). Kartlar fareyle eğilir,
  her kartta "3D" düğmesi var. "Satın al" resmî mağazadaki ürün sayfasını açar.
- **Hikâye** (`#/hikaye`): 1871'den 2021'e zaman çizelgesi.
- **Ritüel** (`#/rituel`): cezvede Türk kahvesi, 5 adım.
- **3D İncele** (`#/incele?u=<ürün-id>`): 55 ürünün tamamı three.js ile döndürülebilir, tam karşıdan açılır.
  Alttaki şeritten ya da ← → tuşlarıyla ürün değişir.
- **İletişim** (`#/iletisim`): adres, harita bağlantısı, SSS, form (konsept: sunucuya bağlı değil).

TR/EN dil düğmesi tüm sayfalarda çalışır (`site/js/i18n.js`).

## Açılış filmi
`site/film/acilis-1920.mp4` (telefonda `acilis-1280.mp4`), 15,4 sn, 24 fps, 6 karede bir anahtar kare
(kaydırmada akıcı sarma için). Üretim: `python3 kaynak/film.py` (ffmpeg, numpy, scipy, Pillow).
- 0–9,6 sn: Higgsfield, Kling 3.0 Pro 1080p klip (`kaynak/higgsfield/klip-a-kavrum.mp4`): bakır tavada kavrulan çekirdekler.
- 8,2–12,2 sn: kodla üretilen buhar geçişi (hareketli gürültü katmanları + bulanıklaştırma); son sahne buharın altında belirir.
- 9,4–15,4 sn: son sahne, 1,34× yakından genele yavaş geri çekilme.
- Son sahne: `kaynak/sahne_son.py`. Higgsfield GPT Image görseli (`kare-son-b.png`, tenekenin yeri boş) üzerine
  500 g teneke tam karşıdan, ışık eşlemesiyle yerleştirilir → `kare-final-teneke.png` (2688×1504).
  Teneke görüntüsü sitenin 3D modelinden çizilir: `node kaynak/teneke_render.js` → `kaynak/higgsfield/teneke-3d.png`.
- Adım zamanları ve teneke tıklama alanı: `site/js/film.js` (`STEP_T`, `TIN`).

Not: geçiş, video kredisi (Higgsfield, vidIQ, HeyGen) bulunmadığı için gerçek klip + kodla buhar olarak yapıldı.
Kredi yüklenirse son kavrum karesi ve `kare-final-teneke.png` başlangıç/bitiş karesi olarak Kling'e verilip
gerçek bir geçiş videosu üretilebilir.

## 3D modeller
Kaynak: online.mehmetefendi.com ürün sayfalarındaki tüm görseller (1200 px).
1. `python3 kaynak/galeri.py` → `kaynak/ham2/<id>/NN.jpg` + `kaynak/galeri.json` (ham görseller git'te yok).
2. `python3 kaynak/kesim2.py` → yapay zekâ ile zeminden ayırma (rembg, isnet-general-use; `pip install rembg onnxruntime`).
3. `python3 kaynak/doku.py` → teneke dokuları (500 g, 250 g): fotoğrafın elips eğrisi boyunca silindir açılımı.
4. `python3 kaynak/model3d.py` → `site/img/3d/` + `site/js/model3d.js`.

Model türleri (`site/js/urun3d.js`):
- **Teneke**: gerçek ölçülü silindir, ön ve arkada etiket.
- **Paket / kutu / cezve**: kesilmiş fotoğrafa siluetten hacim; arka yüz paketin baskın renginde,
  üzerinde sitedeki besin değerleri tablosu ve logo (cezvede aynalanmış ön yüz).
- **Kitap**: eğik fotoğraftan perspektif düzeltmesiyle tam karşıdan kapak, sayfa bloklu cilt.
- **Metal levha / magnet**: perspektif düzeltilmiş baskı, yuvarlak köşeli plaka (levhada köşe delikleri).
- **Tepsi**: kutu görselinin penceresinden tam karşıdan baskı, kalkık kenarlı altın tepsi.

`site/js/vitrin.js` ürünler sayfasındaki vitrin, `site/js/incele.js` 3D İncele sayfası.

## Ürün verisi ve görseller
- `kaynak/katalog-ham.json`: online.mehmetefendi.com ana sayfasından alınan ad, fiyat, görsel, bağlantı (8 Aralık 2026).
- `kaynak/katalog.py` → `site/js/urunler.js` + `site/img/urun/*.webp`. Ham görseller `kaynak/ham/` (git'te yok; `kaynak/urls.txt` ile yeniden indirilir).
- `kaynak/kesim.py`: beyaz zeminli ürün fotoğrafını şeffaf keser (`site/img/sahne/teneke-500.webp`, Türk Kahvesi sayfası).
- Logo: marka sitesindeki logodan, şeffaf (`logo.png`) ve koyu zemin için krem (`logo-krem.png`).

## Yayından önce
- Hikâye sayfasındaki tarihçe kamuya açık bilgilerden özetlendi; marka arşiviyle doğrulanmalı.
- İletişim formu bir e-posta servisine bağlanmalı; telefon/e-posta bilgileri eklenmeli.
- Site `noindex` ve alt bilgide "konsept tasarım, resmî site değildir" notuyla yayınlanır.
