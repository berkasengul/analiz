# "Videolarımı nasıl yapıyorum" videosu: son metin (hedef 5–6 dk, kurgu-kurallari.md'ye göre).
# Satır: (kip, metin, alt yazı (*vurgu*), görsel parça, parça içi başlangıç sn | None = devam, ek{} )
# Kip: "N" sadece ekran, "A" ekran + köşe avatarı (PiP), "F" tam ekran avatar (sadece geçişlerde, ≤4 sn).
# ek: src="add"/"final" (sonradan eklenen satırlar, ayrı TTS), pop="BÜYÜK YAZI" (ses efektiyle ekrana gelir), zoom=1.3 (punch-in), x="dosya.wav" (hazır ses, TTS yok)
SAY = {  # okunuş: HeyGen telaffuz sözlüğü (IPA) — sadece seslendirmeye gider
    "Higgsfield": "ˈhiɡsfiːld", "Claude": "kloːd", "Kling": "kliŋɡ", "GPT Image": "dʒi pi ti ˈimidʒ",
    "HeyGen": "ˈhejdʒen", "Creator": "kɾiˈejtɾ", "Shorts": "ʃoɾts", "YouTube": "ˈjuːtjuːb", "Whisper": "ˈwispɾ",
}
SECTIONS = [
  # 0 · soğuk açılış
  [
    ("N", "Bu videoda konuşan ben değilim.", "Konuşan *ben değilim*", "prev_mix", 0, dict(pop="BU BEN DEĞİLİM")),
    ("F", "Kamera yok. Mikrofon yok.", "Kamera yok, *mikrofon yok*", None, None, {}),
    ("N", "Bu yüz tek bir fotoğraftan yapıldı. Bu ses de benim sesimin kopyası.", "Tek *fotoğraf*, kopya *ses*", "split", 0, {}),
    ("N", "Kanaldaki bütün videolar böyle çıktı. Yorumlarda en çok da bunu sordunuz.", "En çok *bunu sordunuz*", "comments", 0, {}),
    ("N", "Bu sistemle on bir video çıkardım. En çok izleneni üç bin dört yüz izlendi.", "11 video, en iyisi *3.400 izlenme*", "prev_mix", 3, {}),
    ("A", "Yüzü, sesi, kurguyu ve ayda kaç video çıktığını göstereceğim. Bir de son videomun neden izlenmediğini.", "Son videom *neden izlenmedi?*", "prev_mix", 6, {}),
    ("N", "En sonda da kendi kanalını açacaksan hangi sırayla gideceğini söyleyeceğim.", "Sonda: *nereden başlamalı*", "prev_mix", None, {}),
  ],
  # 1 · yüz
  [
    ("A", "Yüz kısmı HeyGen'de. Video çekmedim, sadece fotoğraf yükledim.", "Video yok, *sadece fotoğraf*", "looks", 0, {}),
    ("N", "HeyGen'de iki yol var. Biri kendini videoya çekiyorsun. Diğeri tek fotoğraf.", "Video mu, *fotoğraf mı?*", "two_ways", 0, {}),
    ("N", "Ben fotoğrafı seçtim. Çünkü kamera kurmak, ışık ayarlamak istemedim.", "Kamera *kurmak istemedim*", "two_ways", None, {}),
    ("N", "Bütün iş o fotoğrafta. Yüz kameraya dönük, ışık önden, arka plan sade.", "Işık *önden*, arka plan *sade*", "photo_tips", 0, {}),
    ("N", "Ağız kapalı, yüz rahat. Gerisini HeyGen hallediyor.", "Ağız kapalı, *yüz rahat*", "photo_tips", None, dict(zoom=1.25)),
    ("A", "Aynı yüzden birkaç görünüm yaptım. Uzun video için yatay, Shorts için dikey.", "Yatay ve *dikey*", "looks", 5, {}),
    ("N", "Bu önemli. Dikey videoyu yatay avatarla yaparsan yüz kesiliyor.", "Yanlış oran = *kesik yüz*", "crop_fail", 0, dict(pop="KESİK")),
    ("N", "İlk denemede bir sorun vardı. Avatar fazla parlıyordu.", "Fazla *parlıyordu*", "glow_fix", 0, dict(pop="PLASTİK")),
    ("N", "Işığı doğal gün ışığına çektim. Fark bu.", "Doğal *gün ışığı*", "glow_fix", None, {}),
    ("A", "Bu videoda siyah tişörtlüyüm. Aynı avatarın birkaç kıyafeti var, videoya göre seçiyorum.", "Aynı avatar, *farklı kıyafet*", "outfits", 0, dict(src="add")),
    ("A", "Köşedeki bu yuvarlak avatarı da HeyGen yapmıyor. Avatarın videosunu Claude daire şeklinde kesip köşeye koyuyor.", "Yuvarlak avatar = *Claude kesiyor*", "pip_make", 0, {}),
    ("F", "Yüz kolaydı. Asıl rezalet seste çıktı.", "Asıl rezalet *seste*", None, None, {}),
  ],
  # 2 · ses: kriz ve çözüm
  [
    ("A", "Sesimi klonlamak için birkaç dakika kayıt verdim. Okur gibi değil, anlatır gibi.", "Okur gibi değil, *anlatır gibi*", "voice", 0, {}),
    ("N", "HeyGen'de hızlı klon seçeneği var. Kaydı yüklüyorsun, birkaç dakikada hazır.", "Hızlı klon: *birkaç dakika*", "voice", None, {}),
    ("N", "Sessiz bir oda yeter. Telefon mikrofonu bile iş görüyor. Önemli olan normal tonda konuşmak.", "Sessiz oda, *normal ton*", "voice", None, {}),
    ("N", "Bir ayar daha var, duygu. Biraz açınca ses canlanıyor. Fazla açınca abartıyor.", "Duygu: *biraz aç*", "voice", None, dict(zoom=1.2)),
    ("N", "Klon güzel çıktı. Ta ki Türkçe cümleye İngilizce bir kelime girene kadar.", "Ta ki *İngilizce* kelime girene kadar", "voice", None, {}),
    ("N", "Dinleyin.", "*Dinleyin*", "wave_bad", 0, {}),
    ("N", "(eski kayıt: Higgsfield şöyle bir yer)", "Whisper duydu: *\"X-File\"*", "wave_bad", None, dict(x="old_hf.wav", pop="X-FILE?")),
    ("N", "Higgsfield, X-File oldu. Claude, klot oldu. GPT Image, e-mail oldu.", "Claude → *\"klot\"*", "errors", 0, {}),
    ("A", "Ve bu hâliyle yayına çıktı. Fark etmemiştim.", "Bu hâliyle *yayına çıktı*", "errors", None, dict(pop="HATA!")),
    ("N", "Çözüm küçük bir sözlük. Her kelimenin okunuşunu bir kere yazıyorum.", "Bir kere yaz, *hep doğru oku*", "dict", 0, dict(zoom=1.3)),
    ("N", "Şu an sözlükte dokuz kelime var. Yeni bir araç adı geçtikçe ekliyorum.", "Sözlükte *9 kelime*", "dict", None, {}),
    ("N", "Rakamları da metne yazıyla yazıyorum. Okurken takılmasın diye.", "Rakamlar *yazıyla*", "dict", None, dict(src="add", zoom=1.2)),
    ("N", "Şimdi aynı kelimeler. Higgsfield'da ürettim, Claude ile yazdım, Kling ile hareket verdim.", "Higgsfield ✓ Claude ✓ *Kling ✓*", "wave_good", 0, {}),
    ("N", "Bir de hız var. Yapay zekâ sesi yavaş okursa izleyici uyuyor. Ben yüzde on hızlandırıyorum.", "Yüzde on *hızlı*", "speed", 0, {}),
    ("A", "Bir de şunu yapıyorum. Videoyu tek seferde seslendirmiyorum, bölüm bölüm yapıyorum.", "Tek seferde değil, *bölüm bölüm*", "sections", 0, {}),
    ("N", "Bir kelime yanlış çıkarsa sadece o bölümü yeniden üretiyorum. Bütün video çöpe gitmiyor.", "Sadece *o bölüm* yeniden", "sections", None, {}),
    ("N", "Ses hazır olunca HeyGen'e veriyorum. Avatar o sese göre dudak oynatıyor. Birkaç dakikada video geliyor.", "Ses → avatar → *dudak senkronu*", "lipsync", 0, {}),
    ("N", "Burada tek dikkat ettiğim şey, cümle aralarındaki boşluklar. Kurguda hepsini kesiyorum, konuşma akıcı kalıyor.", "Boşluklar *kesiliyor*", "gaps", 0, dict(zoom=1.2)),
    ("F", "Peki bu metni kim yazıyor? Ben değil.", "Metni kim yazıyor? *Ben değil.*", None, None, {}),
  ],
  # 3 · Claude: metin + kurgu
  [
    ("A", "Metni Claude yazıyor. Konuyu anlatıyorum, o cümle cümle senaryo çıkarıyor.", "Senaryoyu *Claude* yazıyor", "script", 0, {}),
    ("N", "Bunun için Claude Code kullanıyorum. Terminalde çalışıyor, dosyaları kendisi yazıyor, kendisi çalıştırıyor.", "*Claude Code*: kendisi yazıyor, kendisi çalıştırıyor", "terminal", 0, {}),
    ("N", "Her cümlenin yanında ekranda ne görüneceği de yazıyor.", "Her cümleye *bir görüntü*", "script", None, dict(zoom=1.3)),
    ("N", "Kullandığım prompt bu. Durdurup alabilirsiniz.", "Prompt *ekranda*", "prompt", 0, dict(pop="PROMPT")),
    ("N", "İlk cümlede sonucu söyle. Her bölümü bir merak cümlesiyle bitir. Liste okuma, kısa konuş.", "Sonuç *ilk cümlede*", "prompt", None, dict(zoom=1.2)),
    ("N", "Bir de her cümlenin yanına ekranda ne görüneceğini yaz diyorum. Kurgu oradan çıkıyor.", "Kurgu *senaryodan çıkıyor*", "prompt", None, {}),
    ("N", "Ekran kayıtlarını da kendisi alıyor. Tarayıcıyı açıyor, siteyi kaydırıyor, kaydediyor.", "Kaydı *kendisi alıyor*", "rec", 0, {}),
    ("A", "Sonra hepsini birleştiriyor. Bu köşedeki avatar, alttaki yazılar, geçişler.", "Kurgu da *Claude'da*", "timeline", 0, {}),
    ("N", "Avatar için iki motor var. Turbo hızlı, Pro daha kaliteli ama daha çok kredi yiyor. Köşedeki küçük dairede fark görünmüyor, ben Turbo kullanıyorum.", "Köşede *Turbo yeterli*", "engines", 0, dict(src="add")),
    ("N", "Asıl kredi tasarrufu burada. Avatar sadece ekranda göründüğü cümlelerde üretiliyor.", "Avatar sadece *göründüğü yerde*", "timeline", None, dict(zoom=1.25)),
    ("N", "Geri kalan yerlerde sadece ses var. Böylece kredinin büyük kısmı cebimde kalıyor.", "Kredi *cebimde kalıyor*", "timeline", None, {}),
    ("N", "Ses seviyesini bile ölçüyor. YouTube'un sevdiği seviye, eksi on dört.", "*-14 LUFS*", "lufs", 0, {}),
    ("N", "En sonda videoyu kendisi dinliyor. Yanlış okunan kelime varsa yakalıyor.", "Yanlışı *kendisi yakalıyor*", "whisper", 0, {}),
    ("A", "Kapak için Higgsfield'da arka plan üretiyorum. Yüz ise gerçek fotoğrafım.", "Arka plan Higgsfield, *yüz gerçek*", "hf_grid", 0, {}),
    ("N", "Dört arka plan ürettim, birini seçtim. Laptop ekranına gerçek siteyi Claude yerleştirdi.", "Ekrandaki site *gerçek*", "hf_grid", None, dict(zoom=1.25)),
    ("N", "İlk denemede kolum kesik çıktı. Onu da düzeltti.", "İlk denemede *kol kesik*", "arm_fix", 0, dict(pop="KESİK KOL")),
    ("F", "Gelelim herkesin sorduğu soruya. Ayda kaç video?", "Ayda *kaç video?*", None, None, {}),
  ],
  # 4 · kredi
  [
    ("A", "HeyGen'de Creator planındayım. Ayda altı yüz kredi veriyor.", "Ayda *600 kredi*", "credits", 0, {}),
    ("N", "Son dokuz dakikalık video kırk dokuz krediye çıktı.", "9 dakika = *49 kredi*", "credits", None, dict(pop="49 KREDİ")),
    ("N", "Denemelerle birlikte yüz on dört.", "Denemelerle *114*", "credits", None, {}),
    ("A", "Yani denemeleri de sayınca ayda beş altı uzun video rahat çıkıyor.", "Ayda *5–6 uzun video*", "credits", None, {}),
    ("N", "Bu videonun kaç krediye çıktığını da en sonda söyleyeceğim.", "Bu video kaç kredi? *Sonda*", "credits", None, dict(src="add")),
    ("N", "Kredi her ay yenileniyor. Ayın sonunda kalan krediyi saklamanın anlamı yok.", "Kredi *her ay yenileniyor*", "credits", None, {}),
    ("N", "Kredinin çoğu denemeye gidiyor. O yüzden metni sese vermeden önce Claude'a son kez okutuyorum.", "Önce *metni kontrol et*", "credits", None, {}),
    ("N", "Ama asıl ders kredi değil. Asıl ders son videomda.", "Asıl ders *son videomda*", "retention", 0, {}),
  ],
  # 5 · son videonun hatası (kriz) + ders
  [
    ("A", "Son videom dokuz dakikaydı. Neredeyse kimse izlemedi.", "Neredeyse *kimse izlemedi*", "retention", None, {}),
    ("N", "Rakamlara baktım. İlk yarım dakikada izleyicinin yarısından fazlası kalmıştı. Yani açılış sorun değildi.", "İlk 30 sn: *yarıdan fazlası kaldı*", "retention", None, {}),
    ("N", "Başlangıç iyiydi. Sorun üçüncü dakikada başladı.", "Sorun *3. dakikada*", "retention", None, dict(zoom=1.3)),
    ("N", "Ortalama izleyici videonun üçte birini izlemiş. Dokuz dakikanın üç dakikası.", "Ortalama: *üçte bir*", "retention", None, {}),
    ("N", "Sitenin sayfalarını tek tek saymışım. Fiyatlar, hediye kartı, KVKK.", "Sayfa sayfa *katalog turu*", "catalog", 0, dict(pop="-%36")),
    ("N", "Ekran bazen yirmi saniye hiç değişmiyordu. Müzik bile yoktu. İzleyici orada gitti.", "İzleyici *orada gitti*", "catalog", None, {}),
    ("A", "Peki nerede kaldılar? Hata anlattığım yerde.", "Nerede kaldılar? *Hata anında*", "retention_up", 0, {}),
    ("N", "Müşterinin beğenmedim dediği an. İzleyici tam orada videoya geri döndü.", "Geri döndükleri an: *\"beğenmedim\"*", "retention_up", None, {}),
    ("N", "Yani izleyici kusursuz demo istemiyor. Gerçek süreci, hatayı ve dönüşü izlemek istiyor.", "Kusursuz demo değil, *gerçek süreç*", "retention_up", None, {}),
    ("N", "İlk videomda da aynısı vardı. İzleyicinin kaldığı yerler, bir şeyi itiraf ettiğim an ve siteyi on beş bin liraya sattım dediğim an.", "İzleyici *itirafta ve sonuçta* kalıyor", "first_ret", 0, dict(src="add")),
    ("N", "Bir de süre. En çok izlenen videom beş buçuk dakikaydı. Bu video da altı dakikayı geçmiyor.", "En iyi video: *5,5 dakika*", "retention_up", None, {}),
    ("A", "Buradan üç kural çıkardım. Ekran en geç sekiz saniyede değişecek. Tam ekran avatar dört saniyeyi geçmeyecek. Abone isteği sadece sonda.", "*3 kural*", "rules", 0, dict(pop="3 KURAL")),
    ("N", "O yüzden bu videoyu baştan kurdum. Ekran birkaç saniyede bir değişiyor. Fark ettiniz mi?", "Fark *ettiniz mi?*", "this_fast", 0, {}),
  ],
  # 6 · kapanış
  [
    ("N", "Kendi kanalını açacaksan sıra şu. Bir: önden ışık alan, sade bir fotoğraf.", "1 · *Sade fotoğraf*", "three", 0, {}),
    ("N", "İki: sessiz odada birkaç dakika, anlatır gibi ses kaydı.", "2 · *Anlatır gibi ses*", "three", None, {}),
    ("N", "Üç: senaryoyu Claude'a yazdır, ama sonucu ilk cümleye koy.", "3 · *Sonuç ilk cümlede*", "three", None, {}),
    ("N", "Söz verdiğim rakam. Bu video toplam otuz yedi krediye çıktı.", "Bu video: *37 kredi*", "credits_final", 0, dict(src="final")),
    ("F", "Sizce izleyici avatarı fark ediyor mu? Yorumlara yazın.", "Avatarı *fark ediyor musunuz?*", None, None, {}),
    ("N", "Kullandığım araçların linkleri açıklamada.", "Linkler *açıklamada*", "end", None, {}),
    ("A", "Bir sonraki videoda bu sistemle bir firmaya site satıyorum. Abone olun, kaçırmayın. Görüşürüz.", "Sıradaki: *site satışı*", "end", None, {}),
  ],
]

def lines():
    out = []
    for si, sec in enumerate(SECTIONS):
        for li, ln in enumerate(sec):
            m, t, c, seg, off, ex = ln
            out.append(dict(name=f"l{si}_{li:02d}", sec=si, mode=m, text=t, cap=c, seg=seg, off=off, **ex))
    return out

if __name__ == "__main__":
    L = lines(); w = sum(len(l["text"].split()) for l in L if "x" not in l)
    print(len(L), "satır,", w, "kelime, tahmini", round((w / 2.72 + len(L) * 0.15) / 1.10 / 60, 2), "dk")
    from collections import Counter; print(Counter(l["mode"] for l in L))
