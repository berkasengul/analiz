# "Videolarımı nasıl yapıyorum" v3 (5+ dk): v2'nin HeyGen panel bölümleri aynen kalır, Claude bölümü
# "bu sistemi Claude ile sıfırdan nasıl kurarsın" adımlarına genişletilir. Her cümlenin arkasında gerçek dosya / veri / ekran var.
# Satır biçimi ve ekler: nyv2_script.py ile aynı. src:
#   "main"   v2 seslendirmesinden aynen kalan satırlar (ses + avatar yeniden üretilmez)
#   "main2"  v3 için eklenen satırlar (tek TTS çağrısı)
#   "final2" kredi + kapanış öncesi satırlar (avatar maliyeti ölçülünce seslendirilir: nyv3_final.json)
import json, os
import nyv2_script as v2

SAY = dict(v2.SAY, **{"YouTube": "ˈjutjub", "Python": "ˈpajton"})
K = dict(src="main"); NW = dict(src="main2")

SEC6 = [
    # geçiş + gerekenler
    ("A", "Kısa bir test için panel yetiyor. Ama uzun videolarda işi Claude yapıyor.", "Uzun videolar: *Claude*", "needs", 0, K),
    ("A", "Şimdi bu sistemi sıfırdan nasıl kurarsın, onu göstereyim. Dört şey lazım.", "Sıfırdan kurulum: *4 şey*", "needs", None, NW),
    ("N", "Bir HeyGen hesabı, tek bir fotoğraf, kendi sesinden kısa bir kayıt ve Claude.", "HeyGen · fotoğraf · ses · *Claude*", "needs", None, NW),
    # 1 bağlantı
    ("N", "Birinci adım bağlantı. Claude'un bağlayıcılar kısmından HeyGen'i ekliyorsun.", "1 · *HeyGen bağlantısı*", "connect", 0, NW),
    ("N", "Bundan sonra Claude, HeyGen'de senin yerine iş yapabiliyor. Ses üretiyor, avatar videosu başlatıyor, krediye bakıyor.", "Ses · avatar · *kredi*", "connect", None, NW),
    # 2 kurallar
    ("N", "İkinci adım kurallar. Bir kere yazıyorsun, her videoda Claude buna bakıyor.", "2 · *Kurallar dosyası*", "rules", 0, NW),
    ("N", "Mesela her cümlenin arkasında gerçek bir ekran olacak. Avatar sakin ayarda kalacak.", "*Gerçek ekran* · sakin avatar", "rules", None, NW),
    ("N", "Bu kuralları kanalın YouTube istatistiklerine bakarak birlikte çıkardık.", "Kaynak: *YouTube Studio*", "rulesdata", 0, NW),
    ("N", "Yeni kural eklemek de kolay. Bu videoda iki tane ekledik: cümle sonu kesilmeyecek, ekranda kişisel bilgi görünmeyecek.", "Yeni kural: *2 tane*", "rulesnew", 0, NW),
    # 3 konu ve metin
    ("A", "Ona konuyu ve kurallarımı yazıyorum. Bu videonun mesajı tam olarak buydu.", "3 · *Konu*", "chat", 0, K),
    ("N", "İlk mesajda konuyu, kaç dakika olacağını ve neyi istemediğimi yazıyorum.", "Konu · süre · *istemediklerim*", "chat", None, NW),
    ("N", "O da sahne sahne metni yazıyor. Hangi cümlede ekranda ne görüneceğine kadar.", "Her cümle → *ekranda ne var*", "scriptview", 0, K),
    ("N", "Beğenmediğim yeri söylüyorum, baştan yazıyor. Bu videonun ilk halinde, boş anlatıyoruz, ekranları göster dedim.", "Geri bildirim → *yeni sürüm*", "feedback", 0, NW),
    ("N", "Gerisi de böyle kısa mesajlarla gidiyor. Avatarı siyah tişörtlü yap diyorum, o yapıyor.", "*Kısa mesajlar*", "msgs", 0, NW),
    # 4 ses
    ("A", "Sonra seslendirmeyi ve avatar videosunu HeyGen'e kendisi gönderiyor. Paneli açmama gerek kalmıyor.", "4 · HeyGen'e *kendisi gönderiyor*", "toolcall", 0, K),
    ("N", "İngilizce isimleri yanlış okumasın diye bir okunuş sözlüğü de var.", "*Okunuş sözlüğü*", "dict2", 0, K),
    ("N", "Seslendirme tek parça geliyor, her kelimenin zamanıyla birlikte. Claude bunu cümle cümle kesiyor.", "Kelime zamanları → *cümleler*", "wave", 0, NW),
    ("A", "Burada bir hata yakaladık. Kelime zamanları sesten biraz önde gidiyordu, cümle sonları kesiliyordu.", "Hata: *cümle sonu kesik*", "wavebug", 0, dict(NW, pop="0,22 SN")),
    ("N", "Claude kesimi sesin gerçekten sustuğu yere çekti. Artık hiçbir cümle yarım kalmıyor.", "Kesim: *ses susunca*", "wavebug", None, NW),
    # 5 avatar
    ("N", "Avatarı her yerde göstermiyorum. Sadece köşede konuştuğum birkaç cümle için video üretiyorum.", "Avatar: *sadece gerektiği yerde*", "avplan", 0, NW),
    ("N", "Pahalı bir şey üretmeden önce on saniyelik deneme yapıyoruz. Göz ayarını da iki denemeyle seçtik.", "Önce *10 sn deneme*", "avplan", None, NW),
    ("N", "Beş dakikalık bu videoda avatar bir dakikadan az.", "Avatar: *< 1 dakika*", "avplan", None, NW),
    # 6 kurgu
    ("A", "En son kurguyu yapıyor. Altyazı, köşedeki avatar, ses efektleri ve müzik.", "5 · Altyazı · avatar · *müzik*", "edit2", 0, K),
    ("N", "Bunu hazır bir programla değil, kendi yazdığı kodla yapıyor.", "Kurgu: *kendi yazdığı kod*", "code", 0, NW),
    ("N", "Altyazıdaki vurguyu, büyük yazıları ve geçiş seslerini hep kurallardan alıyor.", "Vurgu · pop · *geçiş*", "code", None, NW),
    ("N", "Ekranı ben kaydediyorum. Sessiz, sadece tıklıyorum. Anlatmayı sonra ses klonu yapıyor.", "Kayıt: *sessiz, sadece tık*", "recmap", 0, NW),
    ("N", "Ekran kaydını da o kesiyor. Tekrar eden yerleri atıyor, beklemeyi hızlandırıyor.", "Tekrarlar *atıldı*", "recmap", None, NW),
    ("N", "Ekranda ismim ya da bir link görünüyorsa onu bulanıklaştırıyor.", "İsim, link: *bulanık*", "blur", 0, NW),
    # 7 kontrol
    ("A", "Video bitince bir kez de yapay zekâya dinletiyoruz. Yazıya döküp metinle karşılaştırıyoruz.", "6 · *Dinleyip kontrol*", "whisper", 0, NW),
    ("N", "Eksik kelime ya da yarım cümle varsa burada ortaya çıkıyor.", "Yarım cümle: *0*", "whisper", None, NW),
    # 8 kapak, başlık, yükleme
    ("N", "Kapağı da kendi fotoğrafımdan yapıyoruz. Üstüne üç dört kelime, o kadar.", "Kapak: *3-4 kelime*", "thumbs", 0, K),
    ("N", "Başlığı, açıklamayı ve bölüm zamanlarını da o hazırlıyor. Zamanlar kurgudan direkt çıkıyor.", "Başlık · açıklama · *bölümler*", "meta", 0, NW),
    ("N", "Yüklerken yapay içerik kutusunu da işaretliyorum. Avatar kullanıyorsan bunu atlama.", "*Yapay içerik*: Evet", "upload", 0, K),
    # özet
    ("F", "Yani benim işim üç şey.", "Benim işim: *3 şey*", None, None, NW),
    ("N", "Konuyu seçmek, ekranı kaydetmek ve sonucu kontrol etmek.", "Konu · kayıt · *kontrol*", "recap", 0, NW),
]

def lines():
    secs = [list(s) for s in v2.SECTIONS]
    secs[6] = [(m, t, c, sg, o, dict(e)) for m, t, c, sg, o, e in SEC6]
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nyv3_final.json")
    secs[7] = [(l[0], l[1], l[2], l[3], l[4], dict(l[5])) for l in json.load(open(f))] if os.path.exists(f) else []
    out = []
    for si, sec in enumerate(secs):
        for li, (m, t, c, seg, off, ex) in enumerate(sec):
            name = f"l{si}_{li:02d}"
            if seg == "r": seg = "r_" + name
            if "x" not in ex and "src" not in ex: ex = dict(ex, src="main")
            out.append(dict(name=name, sec=si, mode=m, text=t, cap=c, seg=seg, off=off, **ex))
    return out

if __name__ == "__main__":
    L = lines(); new = [l for l in L if l.get("src") == "main2"]
    w = sum(len(l["text"].split()) for l in new)
    print(len(L), "satır; yeni", len(new), "satır,", w, "kelime ≈", round(w / 2.45, 1), "sn")
    print("yeni avatar satırları:", [(l["name"], l["mode"], l["text"][:40]) for l in new if l["mode"] in "AF"])
