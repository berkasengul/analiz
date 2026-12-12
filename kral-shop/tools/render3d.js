// 3D paketlerin kare şeritlerini üretir: img/p/<ürün>/spin.webp (+ still.webp)
// Kullanım: node tools/render3d.js [id,id,...]   (Playwright + Chromium gerekir)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..');
const FRAMES = 9, W = 420, H = 560, STILL = 3;
const angles = Array.from({ length: FRAMES }, (_, i) => -0.8 + (1.6 * i) / (FRAMES - 1));
(async () => {
  const cat = JSON.parse(fs.readFileSync(path.join(ROOT, 'tools', 'catalog.json'), 'utf8'));
  let ids = cat.items.filter((i) => ['pouch', 'kova', 'stick', 'box', 'jar', 'bottle'].includes(i.k)).map((i) => i.id);
  if (process.argv[2]) ids = process.argv[2].split(',');
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--allow-file-access-from-files'] });
  const pg = await b.newPage();
  pg.on('pageerror', (e) => console.log('HATA', e.message));
  await pg.goto('file://' + path.join(ROOT, 'tools', 'render.html'));
  for (const id of ids) {
    const r = await pg.evaluate(([id, o]) => window.renderStrip(id, o), [id, { angles, w: W, h: H, still: STILL, cy: 0.35 }]);
    const d = path.join(ROOT, 'img', 'p', id);
    fs.writeFileSync(path.join(d, 'spin.webp'), Buffer.from(r.strip.split(',')[1], 'base64'));
    fs.writeFileSync(path.join(d, 'still.webp'), Buffer.from(r.still.split(',')[1], 'base64'));
    process.stdout.write('.');
  }
  console.log(`\n${ids.length} ürün render edildi`);
  await b.close();
})();
