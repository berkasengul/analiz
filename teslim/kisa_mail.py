#!/usr/bin/env python3
"""
Kısa tanıtım maili: her firmaya 3 satırlık mesaj + 3 görsel (anasayfa, ürün sayfası, mobil).

Çıktı (teslim/<firma>/):
  kisa-mesaj.txt          mail, WhatsApp ve Instagram için aynı kısa metin
  gorseller/1..3-*.jpg    eklenecek görseller
  kisa-mail-taslak.eml    açınca alıcısı, konusu, metni ve 3 görseli ekli taslak mail

  python3 teslim/kisa_mail.py
"""
import os
import shutil
import sys
from email.message import EmailMessage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import firmalar as F  # noqa: E402

# firma: (ürünler, ürün sayfası görseli, demo linki ya da None)
EK = {
    'antebella': ('Kavanozlarınız', 'd-urun_ezme-320_html.jpg', None),
    'moms': ('Granola paketleriniz', 'd-urun_granola-cilek-chia_html.jpg', None),
    'mixmey': ('Meyve barlarınız', 'd-urun_bar-cilek_html.jpg', 'https://mixmey.netlify.app'),
    'antrec': ('Reçel kavanozlarınız', 'd-urun_cilek_html.jpg', 'https://antalyarecelcisi.netlify.app'),
    'datca': ('Kavanoz ve şişeleriniz', 'd-urun_cam-bali_html.jpg', 'https://ballibadem.netlify.app'),
    'dokuru': ('Meyve cipsi kaplarınız', 'd-urun_cilek_html.jpg', None),
    'haphug': ('Poşetleriniz', 'd-urun_cilek_html.jpg', 'https://haphug.netlify.app'),
}
KONU = 'Firmanız için 3D online mağaza tasarımı'


def metin(urun, link):
    return (f'Merhaba,\n\n'
            f'Firmanız için 3D bir online mağaza tasarladık. {urun} sitede 3D sergileniyor; '
            f'müşteri ürünü çevirip her yönden inceleyebiliyor.\n\n'
            f'Göz atmak isterseniz: {link or "[DEMO LİNKİ]"}\n')


def main():
    for f in F.FIRMALAR:
        k = f['key']
        urun, urun_img, link = EK[k]
        d = os.path.join(HERE, k)
        g = os.path.join(d, 'gorseller')
        os.makedirs(g, exist_ok=True)
        src = os.path.join(ROOT, f'onizleme-{k}')
        imgs = [('1-anasayfa.jpg', 'd-home-poster.jpg'), ('2-urun-sayfasi.jpg', urun_img), ('3-mobil.jpg', 'm-home-poster.jpg')]
        for dst, s in imgs:
            shutil.copy(os.path.join(src, s), os.path.join(g, dst))
        txt = metin(urun, link)
        open(os.path.join(d, 'kisa-mesaj.txt'), 'w').write(txt)
        m = EmailMessage()
        m['To'] = f['to']
        m['Subject'] = KONU
        m['X-Unsent'] = '1'
        m.set_content(txt)
        for dst, _ in imgs:
            m.add_attachment(open(os.path.join(g, dst), 'rb').read(), maintype='image', subtype='jpeg', filename=dst)
        open(os.path.join(d, 'kisa-mail-taslak.eml'), 'wb').write(bytes(m))
        print(k, f['to'], 'link' if link else '[DEMO LİNKİ]')


if __name__ == '__main__':
    main()
