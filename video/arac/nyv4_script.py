# "Videolarımı nasıl yapıyorum" v4: v3'ün Claude bölümü yerine izleyicinin aynısını yapabileceği
# "Sen de yap" bölümü (onaylı senaryo: video/nasil-yapiyorum-v4-senaryo.md). Bölüm 0-5 ve 8 v2'den aynen.
# Satır biçimi nyv2_script.py ile aynı. Ek anahtarlar:
#   rv="rec2"|"rec3"|"rec4"   hangi ekran kaydı (rec2: avatar oluşturma + bağdaştırıcı, rec3: Look Studio, rec4: canlı demo)
#   rec=[(a, b), ...]         kayıttan bir ya da birkaç aralık (kişisel ekranlar atlanır), satır süresine sığdırılır
# src:
#   "main"    v2 seslendirmesinden aynen kalan satırlar
#   "main4"   v4 "Sen de yap" bölümü (tek TTS çağrısı)
#   "final4"  kredi satırları (gerçek toplam ölçülünce seslendirilir: nyv4_final.json)
#   x=        hazır ses: demo videonun kendi sesi, v3'ten aynen kalan tavsiye satırları
import json, os
import nyv2_script as v2

SAY = dict(v2.SAY, **{"YouTube": "ˈjutjub", "Python": "ˈpajton"})
NW = dict(src="main4")
def R(rv, *rng, **k): return dict(NW, rv=rv, rec=list(rng), **k)

SEC6 = [
    ("A", "Şimdi aynı sistemi senin nasıl kuracağını göstereyim. Sadece iki hesap lazım: HeyGen ve Claude.", "Sen de yap: *HeyGen + Claude*", "need4", 0, NW),
    ("N", "HeyGen'de Creator planındayım, ayda yirmi dokuz dolar. Claude'da Pro plan, aylık ödemede yirmi dolar.", "HeyGen *29$* · Claude Pro *20$*", "plans4", 0, NW),
    # 1 avatar
    ("N", "Birinci adım avatar. HeyGen'de avatarlar kısmından yeni avatar oluşturuyorsun.", "1 · *Avatar oluştur*", "r", 0, R("rec2", (14.6, 21.8))),
    ("N", "Önce iyi ışıkta çekilmiş net bir fotoğraf yüklüyorsun. Avatarın kalitesi bu fotoğrafa bağlı.", "*Net fotoğraf*, iyi ışık", "r", 0, R("rec2", (22.3, 26.9), (36.0, 43.6))),
    ("N", "Sonra kırk beş saniyelik bir video istiyor. Kameraya bakıp konuşuyorsun, avatar senin gibi hareket etmeyi buradan öğreniyor.", "*45 sn* video: hareket", "r", 0, R("rec2", (43.8, 53.8))),
    ("N", "Bunu atlarsan uyarı veriyor. Atlama, avatarın doğallığı buna bağlı.", "*Atlama*", "r", 0, R("rec2", (54.0, 57.0))),
    ("N", "Son olarak otuz saniye sesini kaydediyorsun. Ses klonu bundan çıkıyor.", "*30 sn* ses → klon", "r", 0, R("rec2", (57.6, 61.5), (62.6, 66.0))),
    # 2 görünüm
    ("N", "İkinci adım kıyafet ve ortam. Yeni görünüm deyip ne istediğini Türkçe yazıyorsun.", "2 · *Kıyafet ve ortam*", "r", 0, R("rec3", (2.4, 34.0))),
    ("N", "Gece ışıklı bir oda, siyah gömlek yazdım. On saniyede iki seçenek geldi, dört kredi tuttu.", "2 seçenek · *4 kredi*", "r", 0, R("rec3", (33.0, 50.5), pop="4 KREDİ")),
    # 3 bağlantı
    ("N", "Üçüncü adım Claude'u HeyGen'e bağlamak. Ayarlar, eklentiler, özel bağdaştırıcı ekle.", "3 · *Claude ↔ HeyGen*", "r", 0, R("rec2", (5.2, 7.0))),
    ("N", "Sunucu adresine bunu yazıp devam diyorsun, bağlantı kuruluyor.", "mcp.heygen.com/mcp/v1", "r", 0, R("rec2", (7.0, 11.6))),
    ("N", "Artık listede HeyGen var. Bu kısmı bir kere yapıyorsun.", "*Bir kere* yapılıyor", "conn4", 0, NW),
    # 4 tek mesaj (canlı demo)
    ("A", "Dördüncü adım asıl kısım. Claude'da kanal klasörümü açıp tek bir mesaj yazıyorum.", "4 · *Tek mesaj*", "r", 0, R("rec4", (0.5, 13.5))),
    ("N", "Konuyu, süreyi, hangi avatarı ve sesi kullanacağını yazıyorum. Bir de göndermeden önce krediyi sormasını istiyorum.", "Konu · süre · avatar · *kredi sor*", "prompt4", 0, NW),
    ("N", "Claude önce metni yazıyor, sonra HeyGen'de avatarımı ve ses klonumu buluyor.", "Metin → *avatar + ses*", "r", 0, R("rec4", (38.0, 80.0))),
    ("N", "Göndermeden önce soruyor: yaklaşık on iki kredi, üreteyim mi? Evet diyorum.", "≈ 12 kredi? *Evet*", "r", 0, R("rec4", (80.0, 98.0))),
    ("N", "Videoyu HeyGen'e kendisi gönderiyor ve bitmesini bekliyor. Yaklaşık iki dakika sürdü.", "Bekleme: *≈ 2 dakika*", "r", 0, R("rec4", (98.0, 182.0))),
    ("N", "Sonuç yaklaşık on yedi saniyelik bir video, on bir kredi. İşte o video.", "17 sn · *11 kredi*", "r", 0, R("rec4", (182.0, 196.0), pop="11 KREDİ")),
    ("N", "Şu an karşınızda konuşuyorum ama kameranın önüne hiç geçmedim. Sadece bir fotoğrafımı ve kısa bir ses kaydımı verdim.", "▶ Claude'un ürettiği *test videosu*", "demo", 0, dict(x="demo_a.wav")),
    ("N", "Claude'un ilk yaptığı şey kurallarımı okumak oldu. Ses hızı, okunuş sözlüğü, sakin avatar ayarı, hepsi bir dosyada.", "Önce *kurallarımı okudu*", "rules4", 0, NW),
    ("N", "Bu dosyayı bir kere yazıyorsun, her video aynı ayarlarla çıkıyor. Şablonunu açıklamaya koydum.", "Şablon: *açıklamada*", "rules4", None, NW),
    # 5 uzun videolar
    ("A", "Uzun videolarda bir adım daha var. Ekranı ben kaydediyorum, kurguyu Claude yapıyor.", "Uzun video: *kurgu da Claude*", "edit2", 0, NW),
    ("N", "Altyazı, ekran kaydı, köşedeki avatar, hepsini kendi yazdığı programla birleştiriyor. Bu video da böyle yapıldı.", "*Kendi yazdığı* kurgu programı", "code", 0, NW),
    ("N", "En sonda videoyu yazıya döküp yarım kalan cümle var mı diye kontrol ediyor.", "Son kontrol: *yarım cümle*", "whisper", 0, NW),
]
# v3'ten aynen (ses: v3 satır kesimleri, tts/tip_*.wav)
TIPS = [
    ("N", "Kendin deneyeceksen üç tavsiyem var.", "*3 tavsiye*", "tips", 0, dict(x="tip_0.wav")),
    ("N", "Önce panelden tek bir kısa video yap. Sistemi anlamanın en hızlı yolu bu.", "1 · Önce *panelden dene*", "tips", None, dict(x="tip_1.wav")),
    ("N", "Sonra aynısını Claude'a yaptır ve kurallarını yazmaya başla.", "2 · Sonra *Claude'a yaptır*", "tips", None, dict(x="tip_2.wav")),
    ("N", "Bir de ilk günden okunuş sözlüğü hazırla. Yabancı isimler en çok seslendirmede bozuluyor.", "3 · *Okunuş sözlüğü*", "tips", None, dict(x="tip_3.wav")),
]

def lines():
    secs = [list(s) for s in v2.SECTIONS]
    secs[6] = [(m, t, c, sg, o, dict(e)) for m, t, c, sg, o, e in SEC6]
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nyv4_final.json")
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
    L = lines(); new = [l for l in L if l.get("src") == "main4"]
    w = sum(len(l["text"].split()) for l in new)
    print(len(L), "satır; yeni", len(new), "satır,", w, "kelime ≈", round(w / 2.45, 1), "sn")
    print("yeni avatar satırları:", [(l["name"], l["mode"], l["text"][:40]) for l in new if l["mode"] in "AF"])
    print(" ".join(l["text"] for l in new))
