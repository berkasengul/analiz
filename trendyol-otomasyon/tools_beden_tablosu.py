"""elmas kids beden tablosu görseli (1200x1800)."""
from PIL import Image, ImageDraw, ImageFont
F = "/usr/share/fonts/opentype/inter/"
def f(w, s): return ImageFont.truetype(F + {"b": "Inter-ExtraBold.otf", "s": "Inter-SemiBold.otf", "r": "Inter-Regular.otf", "k": "Inter-Black.otf"}[w], s)
YAS = ["1-2", "2-3", "3-4", "4-5", "5-6", "6-7", "7-8", "8-9", "9-10", "10-11", "11-12", "12-13"]
OLCU = [("Üst\nGöğüs", [30, 31.5, 33, 34.5, 36, 37.5, 39, 40, 41.5, 42.5, 44.5, 46]),
        ("Üst\nBoy", [40, 42, 44.5, 46, 48, 50, 51.5, 53.5, 56, 58, 60.5, 62]),
        ("Alt\nBoy", [54, 57.5, 61, 64.5, 68, 71.5, 75, 78.5, 82, 85.5, 89, 93]),
        ("Alt\nBasen", [29.5, 31.5, 32.5, 34, 35.5, 37.5, 38.5, 40, 41.5, 42.5, 44.5, 46])]
LAC, PEM, MAV, KRM = (38, 52, 99), (236, 120, 150), (214, 234, 240), (255, 251, 245)
W, H = 1200, 1800
im = Image.new("RGB", (W, H), MAV); d = ImageDraw.Draw(im)
for x, y, r, c in [(80, 90, 60, (255, 255, 255)), (1120, 160, 90, (255, 228, 236)), (70, 1790, 90, (255, 228, 236))]:
    d.ellipse([x - r, y - r, x + r, y + r], fill=c)
def orta(y, t, ft, c): d.text(((W - d.textlength(t, font=ft)) / 2, y), t, font=ft, fill=c)
orta(70, "elmas kids", f("k", 46), PEM)
orta(140, "Beden Tablosu", f("b", 92), LAC)
orta(258, "Doğru beden, rahat uyku", f("s", 36), (90, 100, 130))
# kart
d.rounded_rectangle([60, 330, W - 60, 1590], 40, fill=KRM)
# ölçü çizimleri
def ok(x1, y1, x2, y2):
    d.line([x1, y1, x2, y2], fill=PEM, width=5)
    for (ax, ay, bx, by) in [(x1, y1, x2, y2), (x2, y2, x1, y1)]:
        if ay == by: d.polygon([(ax, ay), (ax + (14 if bx > ax else -14), ay - 9), (ax + (14 if bx > ax else -14), ay + 9)], fill=PEM)
        else: d.polygon([(ax, ay), (ax - 9, ay + (14 if by > ay else -14)), (ax + 9, ay + (14 if by > ay else -14))], fill=PEM)
# üst (sweat)
sx, sy = 190, 380
d.polygon([(sx, sy + 15), (sx + 65, sy), (sx + 100, sy + 22), (sx + 135, sy), (sx + 200, sy + 15), (sx + 255, sy + 235), (sx + 222, sy + 245), (sx + 200, sy + 110),
           (sx + 200, sy + 250), (sx, sy + 250), (sx, sy + 110), (sx - 22, sy + 245), (sx - 55, sy + 235)], fill=(255, 205, 220), outline=LAC, width=4)
ok(sx + 10, sy + 115, sx + 190, sy + 115); d.text((sx + 40, sy + 125), "Göğüs", font=f("s", 26), fill=LAC)
ok(sx + 290, sy + 15, sx + 290, sy + 250); d.text((sx + 305, sy + 110), "Üst Boy", font=f("s", 26), fill=LAC)
# alt (pantolon)
px, py = 760, 380
d.polygon([(px, py), (px + 200, py), (px + 215, py + 250), (px + 125, py + 250), (px + 100, py + 90), (px + 75, py + 250), (px - 15, py + 250)], fill=(190, 222, 240), outline=LAC, width=4)
d.rectangle([px, py, px + 200, py + 22], outline=LAC, width=4)
ok(px + 5, py + 45, px + 195, py + 45); d.text((px + 55, py + 55), "Basen", font=f("s", 26), fill=LAC)
ok(px + 245, py, px + 245, py + 250); d.text((px + 262, py + 110), "Alt\nBoy", font=f("s", 26), fill=LAC)
# tablo
x0, y0, ch = 95, 680, 62
cw = [190] + [205] * 4
bas = ["Yaş"] + [a for a, _ in OLCU]
x = x0
for i, t in enumerate(bas):
    d.rounded_rectangle([x + 4, y0, x + cw[i] - 4, y0 + 96], 18, fill=LAC)
    t = t.replace("\n", " ")
    ft = f("b", 30); d.text((x + (cw[i] - d.textlength(t, font=ft)) / 2, y0 + 30), t, font=ft, fill="white")
    x += cw[i]
for r, yas in enumerate(YAS):
    y = y0 + 106 + r * ch
    if r % 2 == 0: d.rounded_rectangle([x0, y, x0 + sum(cw), y + ch - 6], 14, fill=(253, 232, 240))
    vals = [yas + " yaş"] + [("%g" % v[1][r]).replace(".", ",") for v in OLCU]
    x = x0
    for i, t in enumerate(vals):
        ft = f("b" if i == 0 else "s", 32); c = PEM if i == 0 else LAC
        d.text((x + (cw[i] - d.textlength(t, font=ft)) / 2, y + 12), t, font=ft, fill=c); x += cw[i]
d.text((x0 + 20, y0 + 106 + 12 * ch + 14), "Tüm ölçüler cm'dir, ürün düz serilerek ölçülmüştür. ±1 cm fark olabilir.", font=f("r", 24), fill=(90, 100, 130))
# ipuçları
ip = [("Arada mı kaldınız?", "Bir büyük bedeni seçin."), ("Rahat kalıp", "Beli lastikli, rahat kesim."), ("Kolay bakım", "30°C'de ters yıkayın.")]
for i, (a, b) in enumerate(ip):
    x = 60 + i * 366; y = 1625
    d.rounded_rectangle([x, y, x + 348, y + 130], 28, fill="white")
    d.text((x + 24, y + 24), a, font=f("b", 28), fill=PEM); d.text((x + 24, y + 70), b, font=f("r", 22), fill=LAC)
im.save("veri/gorseller/beden-tablosu.jpg", quality=93)
