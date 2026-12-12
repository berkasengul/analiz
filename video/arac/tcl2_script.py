# TCL v2 videosu: son metin.
# Her blok tek seferde seslendirilir: "N" anlatıcı, "A" köşe avatarı (dudak senkronu).
# Satır: (yazılan metin, alt yazı (*vurgu*), görsel parça, parça içi başlangıç sn | None = önceki satırdan devam)
SAY = {  # okunuş sözlüğü (sadece seslendirmeye gider)
    "Claude": "Klod", "Higgsfield": "Higsfild", "Turkish Coffee Lady": "Törkiş Kofi Leydi",
    "Instagram": "İnstagram", "Seedream": "Sidrim", "GPT Image": "Ci Pi Ti İmeyc", "Isekai": "İsekay",
    "Magi 2": "Maci iki", "Kling 3.0": "Kling üç", "Nano Banana": "Nano Banana", "Bold": "Bold",
}
BLOCKS = [
  # 1 · giriş
  ("N", [
    ("Arkadaşlar, bu bir web sitesi.", "Bu bir *web sitesi*", "new_film", 0),
    ("Amerika'daki bir Türk kahvesi markası için yapıyorum. Haftaya teslim ediyorum.", "Haftaya *teslim*", "new_film", None),
  ]),
  ("A", [
    ("Bu siteye otuz beş bin lira fiyat vereceğim.", "*35.000 TL*", "new_film", None),
    ("Ama ilk yaptığım site bu değildi. İlkini gördüler, numaralarını bıraktılar.", "İlk site *bu değildi*", "first_domes", 0),
    ("Telefonda konuştuk ve şunu dediler: tasarımı komple değiştir.", "\"Komple *değiştir*\"", "first_domes", None),
  ]),
  ("N", [
    ("Bir de şu var: bu görüntülerin hiçbiri kamerayla çekilmedi.", "Hiçbiri *çekilmedi*", "hf4_isekai", 2.6),
  ]),
  # 2 · marka ve eski site
  ("N", [
    ("Markayı bundan bir iki ay önce Claude buldu. Turkish Coffee Lady. Amerika'da Türk kahvesi satıyorlar.", "Markayı *Claude buldu*", "old_hero", 0),
    ("Bu, şu an kullandıkları site. Açar açmaz beş dolarlık indirim penceresi çıkıyor.", "Şu anki *site*", "old_hero", None),
    ("Ürünler düz bir listede duruyor. Yeni çıkardıkları kutu kahveyi anlatan bir sayfa yok.", "Yeni ürünün *sayfası yok*", "old_shop", 0),
  ]),
  # 3 · ilk site ve mail
  ("N", [
    ("Ben de bunu yaptım. İlk site.", "*İlk site*", "first_domes", 0),
    ("Beş tat, her kutu kendi şehrinin önünde. Nasıl yaptığımı ayrı bir videoda anlattım, linki yukarıda.", "Videosu *yukarıda*", "first_quiz", 0),
    ("Maili ben attım, siteyi de içine koydum.", "Maili *ben attım*", "first_detail", 0),
    ("Maili gördüler. İletişime geçeyim diye telefon numaralarını bıraktılar.", "Numaralarını *bıraktılar*", "first_detail", None),
  ]),
  # 4 · telefon
  ("A", [
    ("Aradım, detaylı konuştuk. Siteyi beğenmişler ama istedikleri şey başka.", "Detaylı *konuştuk*", "first_detail", None),
    ("Tasarımın komple değişmesini istediler. Yani baştan yapacağım.", "Baştan *yapacağım*", "ba_dark_light", 0),
    ("Şunu söyleyeyim: beğenmeyen biri telefon numarası bırakmaz. Değiştir diyorsa ilgileniyor demektir.", "\"Değiştir\" = *ilgileniyor*", "new_film", 0),
  ]),
  # 5 · ilk site → yeni site
  ("N", [
    ("İlk site karanlıktı. Yenisi gündüz, İstanbul manzarası.", "Karanlık → *gündüz*", "ba_dark_light", 0),
    ("İlkinde beş kutu vardı. Yenisinde önce paket geliyor, kaydırdıkça kaşık giriyor, kahve dökülüyor, sonra kutu.", "Paket, kaşık, *kutu*", "ba_five_one", 0),
    ("Tat değiştirince bütün sayfanın rengi değişiyor.", "Tat değişir, *renk değişir*", "new_flavor", 0),
    ("İlk sitede satın alma yoktu. Şimdi her ürünün fiyatı var, sepete ekleniyor. Yılbaşı paketi bile var.", "Artık *satış yapıyor*", "ba_shop", 0),
    ("Ürün sayfasında kutuyu çeviriyorsun: önü, yanı, arkası.", "Kutuyu *çevir*", "new_product", 0),
    ("Telefonda da aynısı. Paket açılıyor, kaşık giriyor, kutu geliyor.", "Telefonda da *aynısı*", "phone_side", 0),
    ("Tat değiştirince renk değişiyor.", "Telefonda *tat seçimi*", "phone_flavor", 0),
  ]),
  ("A", [
    ("Bu bir buçuk aydır böyle gidiyor. Mailden yazıyorlar, Instagram'dan yazıyorum.", "*1,5 aydır* böyle", "new_shop", 0),
    ("Ne istiyorlarsa ekliyorum, yeni linki gönderiyorum.", "İste, *ekle*, gönder", "new_allprod", 0),
  ]),
  # 6 · Higgsfield
  ("N", [
    ("Baştaki konuya geleyim. Bu paket, kaşık, dökülen kahve, hiçbiri çekilmedi.", "Hiçbiri *çekilmedi*", "phone_film", 0),
    ("Elimde sadece ürünlerin fotoğrafı vardı. Hepsini Higgsfield'da yaptım.", "Hepsi *Higgsfield*", "hf1_nanobanana", 0),
    ("Önce paketin fotoğrafını yükledim. İstanbul'a bakan bir pencere, masada cezve dedim. Bu çıktı. Nano Banana, iki kredi.", "Nano Banana 2.1 · *2 kredi*", "hf1_nanobanana", None),
    ("Sonra bunu videoya çevirdim. Bir el paketi alıyor, kaşık kahveye giriyor. Kling 3.0, sekiz saniye, yirmi kredi.", "Kling 3.0 · *20 kredi*", "hf2_kling", 0),
    ("Bak, Türkçe yazıyorum: paketteki Bold yazısı okunmuyor, biraz sağa kaydır. Seedream düzeltti. Bir kredi.", "Seedream 5.5 · *1 kredi*", "hf3_seedream", 0),
    ("Bu da geçiş. Dört görseli verdim, kahve dökülsün, tek bir video gibi gözüksün dedim. Higgsfield Isekai, yirmi beş kredi.", "Isekai · *25 kredi*", "hf4_isekai", 0),
    ("Ekranda gördüğünüz dördü toplam kırk sekiz kredi.", "Toplam *48 kredi*", "hf_sum", 0),
    ("Hangi modeli ne için kullandım, onu da söyleyeyim.", "Hangi model, *ne için?*", "models", 0),
    ("Ürün görselleri Nano Banana. En çok bunu kullandım. Arka planlar ve İstanbul manzarası GPT Image.", "Ürün: *Nano Banana*", "models", None),
    ("Küçük düzeltmeler Seedream. Türkçe yazıyorsun, düzeltiyor.", "Düzeltme: *Seedream*", "models", None),
    ("Videoların çoğu Kling 3.0. Bir kısmını Magi 2 ile denedim. Geçiş videosu Higgsfield Isekai.", "Video: *Kling 3.0*", "models", None),
    ("Ama ekranda gördükleriniz tutanlar. Bu site için kırk dört video, yetmişe yakın görsel ürettim. Hepsi yaklaşık bin seksen kredi.", "Toplam *~1.080 kredi*", "hf_total", 0),
    ("Ben kırk dokuz dolarlık Artı paketini kullanıyorum, ayda bin kredi veriyor. Yani bu sitenin bütün görüntüleri bir aylık paketten biraz fazlasına çıktı.", "Artı · *49 $ / ay*", "hf_plan", 0),
  ]),
  ("A", [
    ("Linki sabitlenmiş yoruma koydum. Açık konuşayım: o linkten girerseniz bana da komisyon geliyor. Size ek bir ücreti yok.", "Link *sabit yorumda*", "hf2_kling", 0),
  ]),
  # 7 · para
  ("A", [
    ("Peki para? Henüz konuşmadık.", "Para? *Henüz konuşmadık*", "new_allprod", 0),
    ("Haftaya siteyi teslim ediyorum ve otuz beş bin lira fiyat vereceğim.", "Teslim + *35.000 TL*", "new_product", 0),
  ]),
  # 8 · sen nasıl yaparsın
  ("N", [
    ("Üç şey söyleyeyim.", "*3 şey*", "tips", 0),
    ("Bir: yeni ürün çıkaran markaya bak. Yeni ürünün sayfası yoksa orada iş var.", "1. Yeni ürün = *iş*", "tips", None),
    ("İki: teklif yazma, demo gönder. Ben de mailin içine siteyi koydum, dönüş öyle geldi.", "2. Teklif değil *demo*", "tips", None),
    ("Üç: komple değiştir derlerse bozulma. Telefonu açtılarsa ilgileniyorlar demektir.", "3. *Bozulma*", "tips", None),
  ]),
  # 9 · kapanış
  ("N", [
    ("Solda şu an kullandıkları site, ortada ilk yaptığım, sağda yenisi. Siz hangisini seçerdiniz? Yorumlara yazın.", "Siz *hangisini* seçerdiniz?", "three", 0),
  ]),
  ("A", [
    ("Bir de şunu yazın: sizce otuz beş bin lira az mı, çok mu? Teslim ettiğim anı da çekeceğim. Higgsfield linki yorumda. Görüşürüz.", "35.000 TL *az mı, çok mu?*", "three", None),
  ]),
]
