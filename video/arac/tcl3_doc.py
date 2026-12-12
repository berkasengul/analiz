# v3 metin dosyasını zaman çizelgesinden üretir: python3 tcl3_doc.py <tclv3>/final/timeline.json <çıktı.md>
import json, sys
T = json.load(open(sys.argv[1])); SPEED = 1.10
def ts(t): t = t / SPEED; return f"{int(t // 60)}:{int(t % 60):02d}"
total = T["total"] / SPEED
SEC = ["giriş", "marka ve şu anki site", "ilk site, mail, telefon", "yeni site", "Higgsfield · 48 kredi", "siz nasıl yaparsınız", "para ve kapanış"]
MODE = {"N": "", "A": "[KÖŞE] ", "F": "[TAM EKRAN] "}

out = [f"""# BerkAI · Turkish Coffee Lady videosu: metin (v3)

Süre: **{int(total // 60)}:{int(total % 60):02d}** (1.10x hızlandırılmış). Kaynak: `video/arac/tcl3_script.py`.

v3'te değişenler:
- "48 kredi tuttu / 48 krediye yaptık" cümleleri eklendi. Videoda sadece 48 kredi geçiyor, proje toplamı geçmiyor.
- Avatar bazı yerlerde tam ekran ([TAM EKRAN]), bazı yerlerde sol altta yuvarlak ([KÖŞE]).
- Satır arası boşluklar kısaltıldı, bütün video 1.10x hızlandırıldı.
- Yanlış kesimler düzeltildi: araya başka görüntü giren geçişler çıkarıldı.
- "Siz nasıl yaparsınız" bölümü 5 adım. Firma bulma, Claude'a örnek prompt, Netlify, örnek mail kartları var.
- Ortada ve sonda beğen / abone ol hatırlatması var.
- Girişte "haftaya teslim edeceğim" deniyor.

Kurallar:
- HeyGen videoda geçmiyor.
- İletişim bilgisi (telefon, adres, mail) ekranda yok.
- Higgsfield varlık listesi gösterilmiyor.

---

## METİN (videodaki zamanlarla)
"""]
sec = None
for it in T["items"]:
    if it["sec"] != sec:
        sec = it["sec"]; out.append(f"\n### {sec + 1} · {SEC[sec]}  ({ts(it['t'])})\n")
    ekran = "avatar tam ekran" if it["mode"] == "F" else f"`{it['seg']}`"
    out.append(f"`{ts(it['t'])}` {MODE[it['mode']]}{it['text']}  \n  ↳ *yazı:* {it['cap'].replace('*', '**')} · *ekran:* {ekran}\n")

link_t = next(it["t"] for it in T["items"] if "linki yukarıda" in it["text"])
out.append(f"""
---

## Higgsfield kredi hesabı (videoda gösterilen 4 sahne)
| Ne | Model / ayar | Kredi |
|---|---|---|
| Görsel: İstanbul penceresinde paket | Nano Banana · 2K · referans foto | **2** |
| Video: el paketi alıyor, kaşık kahveye giriyor | Kling 3.0 · Pro · 8 sn · sesli | **20** |
| Görsel: "Bold yazısı okunmuyor, sağa kaydır" | Seedream · 1K | **1** |
| Video: kahve dökülme geçişi, 4 referans görsel | Higgsfield Isekai | **25** |
| **Toplam** | | **48 kredi** |

48 kredi, 49 dolarlık Artı paketinin (ayda 1.000 kredi) %5'inden az.

---

## Başlık önerileri
1. Amerikalı Kahve Markasına 35.000 TL'lik Site Yaptım (Görüntülerin Hiçbiri Çekilmedi)
2. Sitemi Gördüler, Aradılar: "Komple Değiştir" · 35 Bin TL'lik Yapay Zekâ Sitesi
3. Claude + Higgsfield ile 35.000 TL'lik Web Sitesi: Ürün Videoları 48 Kredi

Kapak önerisi:
- Solda ilk site (karanlık), sağda yeni site (paket ve kahve), ortada bir ok.
- Üstte kısa yazı: "KOMPLE DEĞİŞTİR". Köşede "35.000 TL".

## Sabitlenmiş yorum
> Videodaki ürün görüntülerini Higgsfield'da yaptım 👉 https://higgsfield.ai?fpr=brkai
> (Affiliate link: bu linkten girerseniz bana komisyon gelir, size ek ücret yok.)
> Referans olarak kullanabileceğiniz site: https://turkishcoffeladyy.netlify.app
> Soru: Bu siteye 35.000 TL az mı, çok mu? 👇

## Açıklama
> Claude ile Amerika'daki bir Türk kahvesi markasına web sitesi yapıyorum. Haftaya teslim edeceğim, 35.000 TL fiyat vereceğim. Ürün görüntülerinin hiçbiri çekilmedi: Higgsfield'da 48 krediye yaptık.
>
> 🔗 Referans site (Claude'a bunu verin): https://turkishcoffeladyy.netlify.app
> 🔗 Higgsfield (affiliate): https://higgsfield.ai?fpr=brkai
> Affiliate link: bu linkten girerseniz bana komisyon gelir, size ek ücret yok.
> 🎬 İlk siteyi nasıl yaptığımı anlattığım video: https://youtu.be/VAe_ILYuC1U
>
> Videoda avatar ve ses yapay zekâ ile üretildi.

## Yüklerken
- YouTube'da "değiştirilmiş veya yapay içerik" kutusunu işaretle (avatar ve ses yapay zekâ).
- **{ts(link_t)}**'de "linki yukarıda" deniyor. Oraya ilk site videosu için kart koy: https://youtu.be/VAe_ILYuC1U
- Videoda müzik yok. İstersen YouTube Studio'daki ses kitaplığından alçak sesli bir müzik ekle.

## Shorts (aynı malzemeden)
1. "Bu görüntülerin hiçbiri çekilmedi, 48 kredi": 5. bölüm.
2. "Siteyi gördüler, aradılar: komple değiştir": 3. bölümün sonu.
3. "Siz de yapabilirsiniz, 5 adım": 6. bölüm.
""")
open(sys.argv[2], "w").write("".join(out)); print("yazıldı", sys.argv[2])
