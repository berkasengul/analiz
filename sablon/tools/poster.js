// Anasayfa podyumunun afişi: 3D yüklenene kadar (ve WebGL yoksa) gösterilen şeffaf PNG → img/site/hero-packs.webp
// Kullanım: (sadef-shop içinde) python3 -m http.server 8765 &  node tools/poster.js
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] });
  const pg = await b.newPage({ viewport: { width: 1672, height: 1200 }, deviceScaleFactor: 1.5 });
  await pg.goto('http://localhost:8765/index.html', { waitUntil: 'networkidle' });
  await pg.waitForFunction(() => window.SADEF_PODIUM && document.querySelector('.hero__stage.is-3d'), null, { timeout: 120000 });
  const url = await pg.evaluate(async () => {
    const png = window.SADEF_PODIUM.snapshot();
    const im = await new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.src = png; });
    const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; c.getContext('2d').drawImage(im, 0, 0);
    return c.toDataURL('image/webp', 0.86);
  });
  fs.writeFileSync(path.resolve(__dirname, '..', 'img', 'site', 'hero-packs.webp'), Buffer.from(url.split(',')[1], 'base64'));
  console.log('afiş yazıldı');
  await b.close();
})();
