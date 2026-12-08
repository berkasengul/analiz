# Trendyol Çocuk Pijama Otomasyonu

Bu araç Trendyol'daki çocuk pijama takımı mağazasının dört işini otomatik yapar:

```
 Excel / CSV ──► [urun-kontrol] ──► [urun-yukle] ──► Trendyol
                   özellik + zarar      Partner API
                   kontrolü

 Rakip linkleri ──► [rakip-tara] ──┐
 Buybox (API)  ────────────────────┼──► [fiyat-guncelle] ──► Trendyol fiyatları
 Maliyet + komisyon + kargo ───────┘      (hiçbir zaman taban marjın altına inmez)

 Siparişler (API) ──► [rapor] ──► hangi model ne kadar kazandırıyor
```

## 1. Kurulum

```bash
cd trendyol-otomasyon
pip install -r requirements.txt
cp .env.example .env      # sonra .env dosyasını doldurun
```

API bilgileri: **Satıcı Paneli → Hesap Bilgilerim → Entegrasyon Bilgileri**
(Satıcı ID, API Key, API Secret). Bu bilgileri kimseyle paylaşmayın, git'e eklemeyin.

Eksik ID'leri bulmak için:

```bash
python ty.py marka-ara "Marka Adınız"   # → TY_MARKA_ID
python ty.py adresler                   # → TY_SEVKIYAT_ADRES_ID, TY_IADE_ADRES_ID
```

Sonra **`ayarlar.toml`** dosyasında kendi komisyon oranınızı, kargo baremini, hizmet
bedelini ve iade oranınızı girin. Örnek rakamlar sadece örnektir; yanlış girilirse
bütün kâr hesapları yanlış çıkar.

## 2. Önce kârı anlayın

```bash
python ty.py kar --maliyet 95                  # bu maliyetle en az kaça satmalıyım?
python ty.py kar --maliyet 95 --fiyat 349.99   # bu fiyattan satarsam cebime ne kalır?
```

Döküm şunları düşer: KDV, komisyon, kargo (barem dahil), hizmet bedeli, paketleme,
e-ticaret stopajı, reklam ve **iade payı** (iade dönen siparişlerin gidiş + dönüş kargosu).
Çocuk giyimde beden kaynaklı iadeler yüksek olduğu için bu kalem genelde gözden kaçan kayıptır.

## 3. Ürün ekleme

1. `veri/urunler.csv` dosyasını Excel'de açın. **Her satır bir beden**dir. Aynı
   `model_kodu` verilen satırlar Trendyol'da tek ürün sayfasında beden seçeneği olur.
2. `oz:` ile başlayan sütunlar kategori özellikleridir (Cinsiyet, Yaş Grubu, Kumaş Tipi…).
   Değerleri Trendyol'daki gibi yazın, büyük/küçük harf ve Türkçe karakter farkı sorun değil.
   İzinli değerleri görmek için:
   ```bash
   python ty.py ozellikler              # zorunlu özellikler
   python ty.py ozellikler --ad Beden   # bir özelliğin tüm seçenekleri
   ```
3. Görseller `https://` ile başlayan, herkese açık linkler olmalı. Birden fazla görseli `|`
   ile ayırın, en fazla 8 tane. Trendyol 1200×1800 px önerir.
4. Excel'den **CSV UTF-8 (noktalı virgülle ayrılmış)** olarak kaydedin.

```bash
python ty.py urun-kontrol          # hiçbir şey göndermeden tüm hataları listeler
python ty.py urun-yukle            # hata yoksa gönderir, takip numarası verir
python ty.py batch-durum <numara>  # Trendyol'un kabul/ret sonucunu gösterir
```

`urun-kontrol` şunları yakalar: geçersiz özellik değeri (benzer seçenekleri önerir), eksik
zorunlu özellik, tekrar eden barkod, 100 karakteri aşan başlık, https olmayan görsel ve
**taban marjın altında, yani zararına girilmiş fiyat**.

Kategori varsayılan olarak `563 – Giyim > Ev Giyim > Pijama > Pijama Takımı`. Çocuk ürünleri
burada `Yaş Grubu = Çocuk` ile ayrılır. Başka kategori için: `python ty.py kategori-ara pijama`.

## 4. Fiyat araştırması ve otomatik fiyatlama

**Rakip verisi.** `veri/rakipler.csv` dosyasına her modeliniz için benzer rakip ürünlerin
Trendyol linklerini yazın. 5-10 link yeterli; aynı yaş aralığında ve kumaşta olanları seçin.

```
model_kodu;url;manuel_fiyat
PJM-UNI-01;https://www.trendyol.com/...-p-123456;
PJM-UNI-01;;329,99            ← link okunamazsa ya da elle girmek isterseniz
```

```bash
python ty.py rakip-tara
```

Fiyat, sayfadaki standart ürün verisinden (schema.org) okunur. Trendyol sayfa yapısını
değiştirirse ya da otomatik erişimi engellerse okuma başarısız olur. O zaman `manuel_fiyat`
sütununu kullanın. Az link ve günde 1-2 tarama yeterli, siteyi yormayın.

**Fiyat önerisi:**

```bash
python ty.py fiyat-guncelle --cevrimdisi   # API'siz deneme (CSV fiyatlarıyla)
python ty.py fiyat-guncelle                # gerçek fiyatlar + buybox ile öneri
python ty.py fiyat-guncelle --uygula       # önerileri Trendyol'a gönder
```

Karar sırası:

| Durum | Ne yapılır |
|---|---|
| Aynı ürünü başka satıcı da satıyor, buybox onda | Rakibin `adim` TL altına iner (tabana kadar) |
| Rakip tabanın altında satıyor | Tabanda kalır, zararına fiyat savaşına girmez |
| Buybox bizde | Fiyat korunur |
| Tek satıcıyız (kendi markamız) | Benzer ürünlerin medyanına göre `pazar_konumu` kadar konumlanır |
| Hiç veri yok | Hedef marj fiyatı |
| Zam gerekiyor | Kademeli, tek seferde en fazla `max_artis` |
| Fiyat kargo baremi sınırının biraz üstünde | Sınırın altına iner (ör. 309,99 yerine 299,99): kargo ucuzlar, kâr korunur, müşteri için daha ucuz olur |

Her öneri `veri/fiyat_onerileri.csv` dosyasına, her değişiklik de `veri/tyoto.db`
veritabanına kaydedilir. Fiyat güncellemesi stoklara dokunmaz.

> İlk hafta `--uygula` kullanmadan önerileri izleyin. Mantığa güvendiğinizde açın.

## 5. Kâr raporu

```bash
python ty.py rapor --gun 30
```

Siparişleri API'den çeker ve model bazında adet, ciro ve tahmini net kârı (iade payı dahil)
hesaplar. Maliyeti CSV'de olmayan barkodlar ⚠ ile işaretlenir.

## 6. Her gün otomatik çalıştırma

`gunluk.sh` sırayla rakip taraması, fiyat güncellemesi ve haftalık kâr raporunu çalıştırır.

- **Linux/Mac (cron):** `crontab -e` açıp şu satırı ekleyin:
  `15 9 * * * /tam/yol/trendyol-otomasyon/gunluk.sh >> /tam/yol/trendyol-otomasyon/veri/gunluk.log 2>&1`
- **Windows:** Görev Zamanlayıcı → Temel Görev → Günlük → Program: `python`,
  Bağımsız değişkenler: `ty.py fiyat-guncelle --uygula`, Başlangıç: klasör yolu.

## 7. Kazancı artıran noktalar

- **Kargo baremi en büyük kaldıraç.** Sınırın biraz üstündeki fiyatlar sınırın altındaki
  fiyattan daha az kazandırabilir. `python ty.py kar` ile iki fiyatı karşılaştırın.
- **İade oranını düşürün.** Her ürüne cm cinsinden beden tablosu görseli ve "bir beden büyük
  alın" notu ekleyin. %12'lik iade oranını %6'ya indirmek, ürün başına iade payını kabaca
  yarıya düşürür.
- **2'li veya 3'lü set yapın.** Sepet tutarı büyür, kargo ve hizmet bedeli ürün başına bölünür,
  marj belirgin şekilde artar.
- **Sezona göre ürün seçin.** Kışın pazen, kadife ve polar (Eylül-Ocak), yazın şortlu ve
  kısa kollu pamuklu (Nisan-Ağustos). Sezon geçişinde stok eritmek için `hedef_marj` değerini
  geçici olarak düşürün.
- **Başlıklarda aranan kelimeleri kullanın.** Desen, materyal, kol boyu, cinsiyet ve "Çocuk
  Pijama Takımı" (örnekteki başlıklara bakın). Beden bilgisi varyantta zaten var, başlığa yazmayın.
- **Sahte indirim yapmayın.** Üstü çizili fiyat son 30 günün en düşük fiyatı olmalı.
  `liste_carpani = 1.00` bu yüzden varsayılan.

## 8. Test

```bash
python -m pytest -q
```

## Notlar

- Kategori, özellik ve marka uç noktaları canlı Trendyol API'sine karşı denendi. Ürün oluşturma,
  fiyat/stok, buybox ve sipariş uç noktaları Trendyol dokümanına göre yazıldı ve sahte HTTP ile
  test edildi. Gerçek hesapla **önce 1 ürünle** deneyin ve `batch-durum` sonucunu kontrol edin.
- Trendyol bir uç noktayı değiştirirse ilgili yol `tyoto/api.py` dosyasında tek satırdan güncellenir.
