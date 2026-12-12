# TCL v4 videosu (~6:50, 1.10x): v3 metninin kısaltılmış hali + uygulama adlarının doğru okunuşu.
# Satırlar tcl3_script.SECTIONS'tan gelir; adları v3'teki gibi l{bölüm}_{sıra} kalır.
#  CUT : videodan çıkarılan satırlar (site turu ayrıntıları, gündem cümlesi, tekrarlar)
#  NEW : yeniden seslendirilen satırlar (uygulama adı geçenler + o satırları içeren avatar blokları)
#  diğer satırların sesi ve avatar videoları v3'ten aynen kullanılır.
import importlib.util, os
_spec = importlib.util.spec_from_file_location("tcl3_script", os.path.join(os.path.dirname(os.path.abspath(__file__)), "tcl3_script.py"))
_v3 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_v3)

CUT = {
    "l0_08", "l0_09",                       # "bu videoda şunu anlatacağım" (izleyici kaybettiren gündem cümlesi)
    "l1_02", "l1_04", "l1_08",               # marka ayrıntıları, şehirler, kafe sitesi
    "l2_05", "l2_06", "l2_08",               # tat bulucu soruları, alt bölümler, ilk sitede Netlify
    "l3_02", "l3_08", "l3_09", "l3_12", "l3_13", "l3_14", "l3_15", "l3_16",   # yeni site turu ayrıntıları
    "l3_18", "l3_19", "l3_21", "l3_23", "l3_24",
    "l4_09",                                 # başlangıç / bitiş karesi ipucu
    "l5_06", "l5_11",                        # tekrarlar
}

NEW = {
    "l1_00", "l1_05", "l2_03", "l3_04",
    "l3_25", "l3_26", "l3_27", "l3_28",      # avatar bloğu b03 ("Bu sitenin kodunu da Claude yazdı" …)
    "l4_01", "l4_02", "l4_06", "l4_07", "l4_13", "l4_16", "l4_18",
    "l5_03", "l5_04", "l5_05", "l5_07", "l5_08",
    "l6_04", "l6_05",                        # avatar bloğu b08 ("Higgsfield linki yorumda")
}

# Seslendirmede kullanılan IPA okunuşları (yazı değişmez, sadece telaffuz)
IPA = {
    "Higgsfield": "/ˈhiɡsfiːld/", "Kling": "/kliŋɡ/", "Seedream": "/ˈsiːdɾiːm/", "Claude": "/kloːd/",
    "GPT Image": "/dʒi pi ti ˈimidʒ/", "Isekai": "/iseˈkaj/", "Magi": "/ˈmadʒi/", "Netlify": "/ˈnetlifaj/",
    "Turkish Coffee Lady": "/ˈtœɾkiʃ ˈkofi ˈlejdi/", "Shopify": "/ˈʃopifaj/",
}
SAY = {"Kling 3.0": "Kling üç", "Magi 2": "Magi iki"}

# Kesilen satırlar yüzünden başlangıcı değişen parçalar
OFF = {"l5_12": 0}

def lines():
    """(ad, bölüm, satır) listesi; kesilenler hariç."""
    out = []
    for si, sec in enumerate(_v3.SECTIONS):
        for li, ln in enumerate(sec):
            name = f"l{si}_{li:02d}"
            if name in CUT: continue
            ln = list(ln[:5])
            if name in OFF: ln[4] = OFF[name]
            out.append((name, si, tuple(ln)))
    return out
