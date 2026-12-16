# "Videolarımı nasıl yapıyorum" v5 (5-6 dk): v4'ün "Sen de yap" bölümü izleyici rahat anlasın diye genişletildi.
# v4'te eksik kalanlar: ekranlar çok hızlı geçiyordu, buton adları söylenmiyordu, Claude'un nerede kullanıldığı
# (masaüstü uygulaması, Code, klasör) ve bağlantının ne işe yaradığı anlatılmıyordu, mesajın maddeleri tek cümleyle geçiyordu,
# "ilk 3 adım bir kere, sonra her video sadece 4. adım" büyük resmi yoktu.
# Satır biçimi nyv2/nyv4 ile aynı. Ek: step="1/4 · Avatar" (ekranın üstündeki adım etiketi), hint="Create Avatar → Myself" (tıklanan yer).
# src: "main" v2 sesi · "main4" v4 sesi (aynen kalan satırlar, köşe avatarı dahil) · "main5" v5 yeni satırlar · "final5" kredi satırları.
import json, os
import nyv2_script as v2
import nyv4_script as v4

SAY = dict(v4.SAY, **{"Code": "kod", "Myself": "majself", "Generate": "ˈdʒeneɾejt", "Looks": "luks"})
M4 = dict(src="main4"); NW = dict(src="main5")
def R(rv, *rng, **k): return dict(NW, rv=rv, rec=list(rng), **k)
S1, S2, S3, S4 = "ADIM 1/4 · AVATAR", "ADIM 2/4 · KIYAFET", "ADIM 3/4 · BAĞLANTI", "ADIM 4/4 · TEK MESAJ"

SEC6 = [
    ("A", "Şimdi aynı sistemi senin nasıl kuracağını göstereyim. Sadece iki hesap lazım: HeyGen ve Claude.", "Sen de yap: *HeyGen + Claude*", "need4", 0, M4),
    ("N", "HeyGen yüzü ve sesi üretiyor. Claude ise metni yazıyor, ayarları yapıyor ve işi senin yerine HeyGen'e gönderiyor.", "HeyGen: *yüz + ses* · Claude: *metin + iş*", "roles5", 0, NW),
    ("N", "Ben HeyGen'de Creator planındayım, ayda yirmi dokuz dolar, altı yüz kredi. Claude'da Pro plan, aylık ödemede yirmi dolar.", "HeyGen *29$* · Claude Pro *20$*", "plans4", 0, NW),
    ("N", "Toplam dört adım var: avatar, kıyafet, bağlantı ve tek mesajla video.", "*4 adım*", "road5", 0, NW),
    ("N", "İlk üçünü bir kere yapıyorsun. Sonra her yeni video için sadece dördüncü adım kalıyor.", "1-2-3 *bir kere* · sonra *sadece 4*", "road5", None, NW),
    # 1 avatar
    ("N", "Birinci adım avatar. HeyGen'de soldaki Avatar menüsüne giriyorsun, sağ üstteki Create Avatar'a basıp Myself'i seçiyorsun.", "1 · *Create Avatar → Myself*", "r", 0, R("rec2", (14.6, 21.8), step=S1, hint="Avatar → Create Avatar → Myself")),
    ("N", "İlk istediği şey bir fotoğraf. Yüzün net görünsün, ışık iyi olsun. Avatarın kalitesi tamamen bu fotoğrafa bağlı.", "*Net fotoğraf*, iyi ışık", "r", 0, R("rec2", (22.3, 26.9), (36.0, 39.5), step=S1, hint="Upload your favorite photo")),
    ("N", "Fotoğrafı yükleyip avatara bir isim veriyorsun ve devam diyorsun.", "İsim ver → *Continue*", "r", 0, R("rec2", (39.5, 43.6), step=S1, hint="Name your avatar → Continue")),
    ("N", "Sonra yaklaşık kırk beş saniyelik bir video istiyor. Kameraya bakıp normal konuşuyorsun. Avatar senin mimiklerini ve hareketlerini buradan öğreniyor.", "*45 sn* video → hareketlerin", "r", 0, R("rec2", (43.8, 53.8), step=S1, hint="Record your motion")),
    ("N", "Bu adımı atlarsan uyarı veriyor: avatarın sana benzemeyecek ve senin gibi hareket etmeyecek diyor. O yüzden atlama.", "Uyarı: *atlama*", "r", 0, R("rec2", (54.0, 57.0), step=S1, hint="Skip anyway'e basma")),
    ("N", "Son olarak sesini kaydediyorsun. Otuz saniye kadar konuşman yetiyor. Şu an duyduğun ses de böyle bir kayıttan çıkan ses klonu.", "*30 sn* ses → ses klonu", "r", 0, R("rec2", (57.6, 61.5), (62.6, 66.0), step=S1, hint="Record audio")),
    # 2 kıyafet
    ("N", "İkinci adım kıyafet ve ortam. Ana sayfada avatarının yanındaki Add Looks'a basıp yeni görünüm oluşturuyorsun.", "2 · *Add Looks*", "r", 0, R("rec3", (2.4, 12.0), step=S2, hint="Add Looks → Create a new look")),
    ("N", "Açılan kutuya ne istediğini düz Türkçe yazıyorsun. Ben gece ışıklı bir oda ve siyah gömlek yazdım.", "Ne istediğini *Türkçe yaz*", "r", 0, R("rec3", (12.0, 34.0), step=S2, hint="Describe")),
    ("N", "Generate'e bastıktan on saniye sonra iki seçenek geldi. Bu deneme dört kredi tuttu. Beğendiğini kaydediyorsun.", "2 seçenek · *4 kredi*", "r", 0, R("rec3", (34.0, 50.5), step=S2, hint="Generate → Save look", pop="4 KREDİ")),
    # 3 bağlantı
    ("N", "Üçüncü adım Claude'u HeyGen'e bağlamak. Bu bağlantı sayesinde Claude, senin HeyGen hesabında iş yapabiliyor.", "3 · Claude → *HeyGen hesabın*", "bridge5", 0, NW),
    ("N", "Yani paneli açıp tek tek tıklamıyorsun. Claude'a yazıyorsun, o HeyGen'de senin yerine yapıyor.", "Sen yazıyorsun, *Claude yapıyor*", "bridge5", None, NW),
    ("N", "Claude'da Ayarlar'a, oradan Eklentiler'e giriyorsun. Ekle'ye basıp özel bağdaştırıcı ekle diyorsun.", "Ayarlar › Eklentiler › *Ekle*", "r", 0, R("rec2", (4.4, 7.0), step=S3, hint="Ayarlar → Eklentiler → Ekle → Özel bağdaştırıcı")),
    ("N", "Sunucu adresine bu adresi yazıyorsun. Adres açıklamada var. Devam deyince bağlantı kuruluyor.", "mcp.heygen.com/mcp/v1", "r", 0, R("rec2", (7.0, 11.6), step=S3, hint="Sunucu URL'si → Devam et")),
    ("N", "Artık eklentiler listesinde HeyGen görünüyor. Bu kısmı da bir kere yapıyorsun.", "*Bir kere* yapılıyor", "conn4", 0, NW),
    # 4 tek mesaj
    ("A", "Dördüncü adım asıl kısım. Claude'da kanal klasörümü açıp tek bir mesaj yazıyorum.", "4 · *Tek mesaj*", "r", 0, dict(M4, rv="rec4", rec=[(0.5, 4.6)], step=S4)),
    ("N", "Ben Claude'un masaüstü uygulamasında Code kısmını kullanıyorum. Aşağıdan bir klasör seçiyorum. Claude bu klasördeki dosyaları okuyabiliyor.", "Masaüstü uygulaması · *Code* · klasör", "app5", 0, NW),
    ("N", "Benim klasörümde bir de kurallar dosyası var. Ses hızı, okunuş sözlüğü ve avatar ayarları burada yazıyor. Claude işe başlamadan önce bunu okuyor.", "Klasörde: *kurallar dosyası*", "rules4", 0, NW),
    ("N", "Bu dosyayı bir kere yazıyorsun, her video aynı ayarlarla çıkıyor. Şablonunu açıklamaya koydum.", "Şablon: *açıklamada*", "rules4", None, M4),
    ("N", "Sonra mesajı yazıyorum. Mesaj dört maddeden oluşuyor.", "Mesaj: *4 madde*", "prompt5", 0, NW),
    ("N", "Birinci madde konu ve süre. Videonun ne anlatacağını ve kaç saniye olacağını yazıyorum.", "1 · *Konu + süre*", "prompt5", None, NW),
    ("N", "İkinci madde avatar ve ses. Avatarımın adını ve hangi kıyafetle çıkacağını söylüyorum. Kodlarla uğraşmıyorum, Claude ismini görüp kendisi buluyor.", "2 · *Avatar + ses*: sadece adı", "prompt5", None, NW),
    ("N", "Üçüncü madde en önemlisi. Göndermeden önce kaç kredi tutacağını söyle ve onayımı bekle. Böylece habersiz kredi harcanmıyor.", "3 · *Önce krediyi sor*", "prompt5", None, NW),
    ("N", "Dördüncüsü de video bitince linki vermesi.", "4 · *Linki ver*", "prompt5", None, NW),
    ("N", "Mesajı gönderince Claude önce kuralları okuyor, metni yazıyor, sonra HeyGen'de avatarımı ve ses klonumu buluyor.", "Kurallar → metin → *avatar + ses*", "r", 0, R("rec4", (26.0, 80.0), step=S4, hint="Claude'un yaptıkları")),
    ("N", "Göndermeden önce durup soruyor: yaklaşık on iki kredi tutacak, üreteyim mi? Ben de evet diyorum.", "≈ 12 kredi? *Evet*", "r", 0, R("rec4", (80.0, 98.0), step=S4, hint="Evet, üret")),
    ("N", "Videoyu HeyGen'e kendisi gönderiyor ve bitmesini bekliyor. Bu sırada benim bir şey yapmama gerek yok. Yaklaşık iki dakika sürdü.", "Bekleme: *≈ 2 dakika*", "r", 0, R("rec4", (98.0, 182.0), step=S4, hint="Claude bekliyor, sen değil")),
    ("N", "Sonunda linki veriyor. Video on yedi saniye sürdü ve on bir kredi tuttu.", "17 sn · *11 kredi*", "r", 0, R("rec4", (182.0, 189.5), step=S4, hint="Link · süre · kredi", pop="11 KREDİ")),
    ("N", "Linke tıklayınca video HeyGen'de açılıyor, oradan indirebiliyorsun. İşte o video.", "Link → *HeyGen'de açılıyor*", "r", 0, R("rec4", (198.0, 206.0), step=S4, hint="Linke tıkla")),
    ("N", "Şu an karşınızda konuşuyorum ama kameranın önüne hiç geçmedim. Sadece bir fotoğrafımı ve kısa bir ses kaydımı verdim. Gerisini yapay zeka yaptı, dudaklar, bakış, hatta bu ses.", "▶ Claude'un ürettiği *test videosu*", "demo", 0, dict(x="demo_b.wav")),
    ("N", "Kredi videonun süresine göre gidiyor. Panelde gördüğümüz gibi on saniye Pro avatarda altı, Turbo'da üç kredi.", "10 sn: Pro *6* · Turbo *3 kredi*", "cost5", 0, NW),
    # uzun videolar
    ("A", "Uzun videolarda bir adım daha var. Ekranı ben kaydediyorum, kurguyu Claude yapıyor.", "Uzun video: *kurgu da Claude*", "edit2", 0, M4),
    ("N", "Altyazı, ekran kaydı, köşedeki avatar, hepsini kendi yazdığı programla birleştiriyor. Bu video da böyle yapıldı.", "*Kendi yazdığı* kurgu programı", "code", 0, M4),
    ("N", "En sonda videoyu yazıya döküp yarım kalan cümle var mı diye kontrol ediyor.", "Son kontrol: *yarım cümle*", "whisper", 0, M4),
    # özet
    ("N", "Kısaca: avatarı, kıyafeti ve bağlantıyı bir kere kuruyorsun. Sonra her video için Claude'a tek bir mesaj yazıyorsun.", "Bir kere kur → *her video tek mesaj*", "recap5", 0, NW),
]
TIPS = v4.TIPS

def lines():
    secs = [list(s) for s in v2.SECTIONS]
    secs[6] = [(m, t, c, sg, o, dict(e)) for m, t, c, sg, o, e in SEC6]
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nyv5_final.json")
    cr = [(l[0], l[1], l[2], l[3], l[4], dict(l[5])) for l in json.load(open(f))] if os.path.exists(f) else []
    secs[7] = cr + [(m, t, c, sg, o, dict(e)) for m, t, c, sg, o, e in TIPS]
    out = []
    for si, sec in enumerate(secs):
        for li, (m, t, c, seg, off, ex) in enumerate(sec):
            name = f"l{si}_{li:02d}"
            if seg == "r": seg = "r_" + name
            if "x" not in ex and "src" not in ex: ex = dict(ex, src="main")
            out.append(dict(name=name, sec=si, mode=m, text=t, cap=c, seg=seg, off=off, **ex))
    return out

if __name__ == "__main__":
    L = lines(); new = [l for l in L if l.get("src") == "main5"]
    w = sum(len(l["text"].split()) for l in new); w6 = sum(len(l["text"].split()) for l in L if l["sec"] == 6)
    print(len(L), "satır; yeni", len(new), "satır,", w, "kelime ≈", round(w / 2.45, 1), "sn; bölüm 6 toplam", w6, "kelime ≈", round(w6 / 2.45 + .5 * 38), "sn")
    print([(l["name"], l["mode"]) for l in L if l["sec"] == 6 and l["mode"] in "AF"])
    print(" ".join(l["text"] for l in new))
