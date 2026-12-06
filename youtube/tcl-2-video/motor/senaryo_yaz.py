import sys, importlib.util
spec = importlib.util.spec_from_file_location("s", sys.argv[1]); s = importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
out = ["# BerkAİ · Turkish Coffee Lady 2: \"Müşteri geri döndü, sıfırdan yaptık, 30.000 TL'ye sattık\"", "",
"**Taslak v2.** Seslendirme bu metinden yapılır (`tcl2v/script.py` ile aynı).", "",
"- Avatar yok, tamamı ElevenLabs \"Berkay\" sesi + ekran.",
"- **Satış rakamı ilk 10 saniyede:** \"Bu siteyi gerçek bir firmaya otuz bin liraya sattık.\" (kanal kuralı 7 bu bölüm için senin kararınla kaldırıldı).",
"- **Higgsfield ortaklık linki:** Açılış videosu bölümünde ve kapanışta izleyici açıklamaya yönlendirilir; \"ortaklık linkim, oradan üye olursan bana küçük bir pay geliyor\" açıklaması sesli olarak da var.",
"- Müşteri mailleri gösterilmez, sadece anlatılır.", ""]
n = 0
for it in s.SCRIPT:
    if it[0] == "ch": out += ["", f"## {it[1]} {it[2]}".rstrip(), ""]; continue
    if not it[0]: continue
    n += 1; out.append(f"{n}. {it[0]}  ")
    out.append(f"   *alt yazı:* {it[1].replace('*', '')} · *görsel:* `{it[2][0]}`")
out += ["", "---", "", "## Değişenler (v1 → v2)",
"- Açılışa satış cümlesi eklendi (30.000 TL), 7. cümle \"parasını ödedi\" ile bitiyor.",
"- \"Bir önceki videoda anlattım\" cümlesi çıkarıldı (bölüm yayında değilse yanlış olurdu).",
"- Yıl dönümü cümlesinde sayı yok.",
"- Para bölümü 30.000 TL ile yeniden yazıldı; \"demo ücretsizdi\" çıkarıldı, kazanç garantisi yok uyarısı eklendi.",
"- Ödeme hatası: \"müşteri görebilirdi\" (kesin olmayan ifade).",
"- Higgsfield ortaklık linki yönlendirmesi + açıklama eklendi.", "",
"## Seslendirme sözlüğü (SAY)"] + [f"- {k} → {v}" for k, v in s.SAY.items()]
open(sys.argv[2], "w").write("\n".join(out) + "\n"); print(n, "cümle")
