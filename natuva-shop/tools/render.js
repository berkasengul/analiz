// 3D ürünlerin kart görsellerini üretir: img/p/<id>-3d.webp (şeffaf zemin, 600×800)
// Kullanım: node tools/render.js   (Playwright + Chromium; WebGL için swiftshader bayrakları)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..');
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] });
  const pg = await b.newPage({ viewport: { width: 800, height: 900 } });
  pg.on('pageerror', (e) => console.log('ERR', e.message));
  await pg.goto('file://' + path.join(ROOT, 'tools', 'render.html'));
  const items = await pg.evaluate(() => NATUVA_DATA.items.filter((i) => i.p3d).map((i) => [i.id, i.p3d]));
  for (const [id, p] of items) {
    const url = await pg.evaluate(([p]) => N3D.snapshot(p, 600, 800, { type: 'image/webp', s: p === 'misir-unu' ? .7 : .84, ry: p === 'misir-unu' ? -.45 : -.28 }), [p]);
    fs.writeFileSync(path.join(ROOT, 'img', 'p', `${id}-3d.webp`), Buffer.from(url.split(',')[1], 'base64'));
    console.log(id);
  }
  await b.close();
})();
