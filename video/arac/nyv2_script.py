# "Videolarımı nasıl yapıyorum" v2: HeyGen panel kaydı (kullanıcının ekran kaydı) üzerinden adım adım anlatım.
# Satır: (kip, metin, alt yazı (*vurgu*), görsel parça, parça içi başlangıç | None = devam, ek{})
# Kip: N sadece ekran, A ekran + köşe avatarı, F tam ekran avatar (≤4 sn).
# ek:
#   x="dosya.wav"    hazır ses (TTS yok): giriş satırları önceki videodan, kayıttaki özgün sesler
#   rec=(a, b, kip)  ekran kaydından [a, b] sn; kip "fit" = satır süresine sığdır (hızlandır/yavaşlat), "1x" = gerçek hız
#   box=(cx, cy, z)  yakınlaştırma: 640x342 ölçekli kayıt karesinde merkez + yakınlık (1 = tam genişlik); box2 = bitişte
#   src="final"      sonradan (avatar kredisi belli olunca) seslendirilen satırlar
# Kayıtta gösterilmeyen yerler: 0:42-1:06 (test videosu sayfası, hesap menüsünde e-posta), 1:21-1:33 (fiyat ekranı tekrarı),
#   2:18-2:21, 3:44 sonrası (indirilenler listesi). Tekrarlar kırpıldı, bekleme ekranı hızlandırıldı.
SAY = {
    "Claude": "kloːd", "HeyGen": "ˈhejdʒen", "Creator": "kɾiˈejtɾ", "Shorts": "ʃoɾts", "Voice": "vojs",
    "Turbo": "ˈtuɾbo", "Pro": "pɾo",
}
SECTIONS = [
  # 0 · giriş (önceki videodan, kullanıcı beğendi)
  [
    ("N", "Bu videoda konuşan ben değilim.", "Konuşan *ben değilim*", "prev_mix", 0, dict(x="i_l0_00.wav", pop="BU BEN DEĞİLİM")),
    ("F", "Kamera yok. Mikrofon yok.", "Kamera yok, *mikrofon yok*", None, None, dict(x="i_l0_01.wav")),
    ("N", "Bu yüz tek bir fotoğraftan yapıldı. Bu ses de benim sesimin kopyası.", "Tek *fotoğraf*, kopya *ses*", "split", 0, dict(x="i_l0_02.wav")),
    ("N", "Kanaldaki bütün videolar böyle çıktı. Yorumlarda en çok da bunu sordunuz.", "En çok *bunu sordunuz*", "comments", 0, dict(x="i_l0_03.wav")),
    ("N", "Bu sistemle on bir video çıkardım. En çok izleneni üç bin dört yüz izlendi.", "11 video, en iyisi *3.400 izlenme*", "prev_mix", 3, dict(x="i_l0_04.wav")),
    ("F", "Şimdi hepsini adım adım göstereceğim. HeyGen'in içinden, Claude'a kadar.", "*Adım adım*: HeyGen → Claude", None, None, {}),
  ],
  # 1 · avatar
  [
    ("N", "Burası HeyGen. Her şey bu panelde başlıyor.", "Burası *HeyGen*", "r", 0, dict(rec=(0.0, 4.8, "fit"), box=(320, 171, 1.0), box2=(320, 160, 1.12))),
    ("N", "Soldan avatar kısmına giriyorum. Bu benim avatarım.", "Bu benim *avatarım*", "r", 0, dict(rec=(4.8, 8.4, "fit"), box=(250, 160, 1.3), box2=(190, 120, 1.9))),
    ("N", "Tek bir fotoğraftan yapıldı. Video çekmedim.", "Tek fotoğraf, *video yok*", "r", 0, dict(rec=(8.4, 9.6, "fit"), box=(190, 110, 2.2))),
    ("N", "Bunlar kıyafetleri. Aynı yüz, farklı kıyafet, farklı ortam.", "Aynı yüz, *farklı kıyafet*", "r", 0, dict(rec=(9.0, 11.8, "fit"), box=(420, 190, 1.45))),
    ("N", "Birine tıklayınca tam halini görüyorum. Siyah tişörtlü, gözlüklü, bir de dikey olanı.", "Siyah tişört · gözlük · *dikey*", "r", 0, dict(rec=(11.8, 18.0, "fit"), box=(320, 175, 1.3))),
    ("N", "Dikey olan Shorts için. Yatay avatarı dikey videoya koyunca yüz kesiliyor.", "Dikey = *Shorts*", "r", 0, dict(rec=(18.0, 20.6, "fit"), box=(320, 175, 1.3), box2=(320, 165, 1.7))),
  ],
  # 2 · ses
  [
    ("N", "Hemen yanında Voice sekmesi var. Avatarın konuşacağı ses buraya bağlanıyor.", "*Voice* sekmesi", "r", 0, dict(rec=(20.8, 23.8, "fit"), box=(420, 150, 1.6), box2=(440, 160, 2.0))),
    ("N", "Benim sesimin klonu ayrıca duruyor. Videoyu yaparken onu seçeceğim.", "Ses klonu: *videoda seçiliyor*", "r", 0, dict(rec=(23.8, 26.8, "fit"), box=(440, 160, 2.0), box2=(440, 160, 2.4))),
  ],
  # 3 · projeler
  [
    ("N", "Projeler kısmında ürettiğim her şey duruyor.", "*Projeler*", "r", 0, dict(rec=(27.0, 32.5, "fit"), box=(330, 180, 1.15))),
    ("N", "Kanaldaki videoların hepsi buradan çıktı. Her biri birkaç parça avatar videosundan oluşuyor.", "Her video = *birkaç parça*", "r", 0, dict(rec=(32.5, 38.5, "fit"), box=(330, 185, 1.3))),
    ("N", "Altında kaç kredi tuttuğu yazıyor. Aynı on saniye Turbo'da üç, Pro'da altı kredi.", "10 sn: Turbo *3*, Pro *6 kredi*", "r", 0, dict(rec=(38.6, 42.0, "fit"), box=(300, 190, 1.4), box2=(284, 200, 1.75), pop="6 KREDİ")),
    ("N", "İlk videolarda bir sorun vardı. Gözler kayıyor, kaşlar sürekli kalkıyordu.", "Gözler *kayıyordu*", "eyes", 0, dict(pop="YAPAY")),
    ("N", "Hareket ayarını sakine çektim, gözleri kameraya sabitledim. Fark bu.", "Sakin ayar: *gözler kamerada*", "eyes", None, {}),
  ],
  # 4 · plan
  [
    ("N", "Ben Creator planındayım. Ayda yirmi dokuz dolar, altı yüz kredi.", "Creator: *29$ · 600 kredi*", "r", 0, dict(rec=(72.0, 78.0, "fit"), box=(320, 200, 1.7), box2=(320, 190, 2.2))),
    ("N", "Bu krediyle ayda kaç video çıktığını en sonda hesaplayacağım.", "Ayda kaç video? *En sonda*", "r", 0, dict(rec=(78.0, 81.0, "fit"), box=(320, 190, 1.25))),
  ],
  # 5 · sıfırdan video
  [
    ("N", "Şimdi sıfırdan bir video yapalım. Avatarı seçip videoda kullan diyorum.", "Avatar → *Use in a video*", "r", 0, dict(rec=(96.0, 101.8, "fit"), box=(330, 180, 1.25), box2=(330, 230, 1.6))),
    ("N", "Birinci adım görünüm. Hangi kıyafetle çıkacağımı seçiyorum.", "1 · *Görünüm*", "r", 0, dict(rec=(101.8, 107.6, "fit"), box=(420, 175, 1.25), box2=(520, 160, 1.7))),
    ("N", "İkinci adım metin. Avatar ne söyleyecekse buraya yazıyorum.", "2 · *Metin*", "r", 0, dict(rec=(107.8, 124.0, "fit"), box=(260, 140, 1.7), pop="METİN")),
    ("N", "Üçüncü adım ses. Sesi seçip önce bir dinliyorum.", "3 · *Ses*", "r", 0, dict(rec=(124.5, 133.3, "fit"), box=(400, 170, 1.4), box2=(470, 150, 1.8))),
    ("N", "Selam arkadaşlar bu videoyu test videosu olarak oluşturdum kanala bir abone olun bari.", "▶ *ses önizleme*", "r", 0, dict(x="rec_onizleme.wav", rec=(133.35, 138.4, "1x"), box=(470, 150, 1.8))),
    ("N", "Metni biraz değiştirdim, sesi de kendi klonuma çektim. Şu an duyduğunuz ses de bu.", "Ses: *kendi klonum*", "r", 0, dict(rec=(141.0, 157.5, "fit"), box=(320, 165, 1.2), box2=(470, 150, 1.6))),
    ("N", "Son ayar avatar modeli. En yeni modeli seçiyorum, kalite bin seksen.", "Avatar 6 · *1080p*", "r", 0, dict(rec=(158.0, 165.0, "fit"), box=(470, 150, 1.6), box2=(520, 130, 2.1))),
    ("N", "Ve videoyu oluştur diyorum.", "*Generate video*", "r", 0, dict(rec=(165.0, 168.0, "fit"), box=(470, 230, 1.6))),
    ("N", "Yaklaşık bir dakika bekliyorsun.", "Bekleme: *≈ 1 dakika*", "r", 0, dict(rec=(168.0, 203.6, "fit"), box=(320, 170, 1.15))),
    ("N", "Video hazır. Bakalım nasıl olmuş.", "Video *hazır*", "r", 0, dict(rec=(204.0, 208.7, "fit"), box=(320, 170, 1.15), box2=(240, 175, 1.5))),
    ("N", "Arkadaşlar bu bir test videosudur. Nasıl görüneceğini size göstermek için çekiyorum.", "▶ HeyGen'den çıkan *test videosu*", "r", 0, dict(x="rec_test.wav", rec=(208.55, 213.3, "1x"), box=(225, 170, 1.6))),
    ("N", "İndir'e basıp bin seksen olarak indiriyorum. HeyGen tarafı bu kadar.", "*1080p* indir", "r", 0, dict(rec=(215.5, 223.8, "fit"), box=(320, 175, 1.25), box2=(320, 160, 1.6))),
  ],
  # 6 · Claude
  [
    ("A", "Kısa bir test için panel yetiyor. Ama uzun videolarda işi Claude yapıyor.", "Uzun videolar: *Claude*", "chat", 0, {}),
    ("A", "Ona konuyu ve kurallarımı yazıyorum. Bu videonun mesajı tam olarak buydu.", "Konu + *kurallar*", "chat", None, {}),
    ("N", "O da sahne sahne metni yazıyor. Hangi cümlede ekranda ne görüneceğine kadar.", "Her cümle → *ekranda ne var*", "scriptview", 0, {}),
    ("A", "Sonra seslendirmeyi ve avatar videosunu HeyGen'e kendisi gönderiyor. Paneli açmama gerek kalmıyor.", "HeyGen'e *kendisi gönderiyor*", "toolcall", 0, {}),
    ("N", "İngilizce isimleri yanlış okumasın diye bir okunuş sözlüğü de var.", "*Okunuş sözlüğü*", "dict2", 0, {}),
    ("A", "En son kurguyu yapıyor. Altyazı, köşedeki avatar, ses efektleri ve müzik.", "Altyazı · avatar · *müzik*", "edit2", 0, {}),
    ("N", "Kapağı da kendi fotoğrafımdan yapıyoruz. Üstüne üç dört kelime, o kadar.", "Kapak: *3-4 kelime*", "thumbs", 0, {}),
    ("N", "Yüklerken yapay içerik kutusunu da işaretliyorum. Avatar kullanıyorsan bunu atlama.", "*Yapay içerik*: Evet", "upload", 0, {}),
  ],
  # 7 · kredi (avatar videosu üretildikten sonra seslendirilir: rakam kesin olsun)
  [
  ],
  # 8 · kapanış
  [
    ("F", "Sizce avatar olduğu belli oluyor mu? Yorumlara yazın.", "Belli oluyor mu? *Yorumlara yaz*", None, None, {}),
    ("A", "Linkler açıklamada. Abone olmayı unutmayın, görüşürüz.", "Linkler *açıklamada*", "end2", 0, {}),
  ],
]
FINAL_EXTRA = []   # kredi satırları: avatar maliyeti ölçülünce eklenir (nyv2_final.json)

def lines():
    import json, os
    secs = [list(s) for s in SECTIONS]
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nyv2_final.json")
    if os.path.exists(f):
        for ln in json.load(open(f)): secs[7].append((ln[0], ln[1], ln[2], ln[3], ln[4], dict(ln[5])))
    out = []
    for si, sec in enumerate(secs):
        for li, ln in enumerate(sec):
            m, t, c, seg, off, ex = ln
            name = f"l{si}_{li:02d}"
            if seg == "r": seg = "r_" + name   # her kayıt çekimi kendi parçası
            if "x" not in ex and "src" not in ex: ex = dict(ex, src="main")   # tek TTS çağrısı
            out.append(dict(name=name, sec=si, mode=m, text=t, cap=c, seg=seg, off=off, **ex))
    return out

if __name__ == "__main__":
    L = lines(); w = sum(len(l["text"].split()) for l in L if "x" not in l)
    print(len(L), "satır,", w, "TTS kelime; tahmini", round((sum(len(l["text"].split()) for l in L) / 2.6 + len(L) * .15) / 60, 2), "dk")
    from collections import Counter; print(Counter(l["mode"] for l in L))
