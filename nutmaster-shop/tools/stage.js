// Anasayfa kaide sahnesini render eder → tools/.cache/src/hero-stage.png (1672×941) ve hero-stage-x.png (2952×1741,
// aynı kamera, kenarlardan genişletilmiş; CSS'teki konum payları tools/stage_ext.py EXT ile aynı).
// Kaidelerin podyum değerlerini (cx, by, h, etiket konumu) yazdırır: tools/pages.py → PODIUM.
// Kullanım: node tools/stage.js   (Playwright + Chromium)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..');
const EXT = [640, 600, 640, 200];
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--allow-file-access-from-files'] });
  const pg = await b.newPage();
  pg.on('pageerror', (e) => console.log('HATA', e.message));
  await pg.goto('file://' + path.join(ROOT, 'tools', 'stage.html'));
  const out = path.join(ROOT, 'tools', '.cache', 'src');
  fs.mkdirSync(out, { recursive: true });
  const S = +(process.env.SS || 2);
  const a = await pg.evaluate(([S]) => window.renderStage(1672, 941, 836, 490, S), [S]);
  fs.writeFileSync(path.join(out, 'hero-stage.png'), Buffer.from(a.split(',')[1], 'base64'));
  const [l, t, r, bb] = EXT;
  const x = await pg.evaluate(([W, H, px, py, S]) => window.renderStage(W, H, px, py, S), [1672 + l + r, 941 + t + bb, 836 + l, 490 + t, S]);
  fs.writeFileSync(path.join(out, 'hero-stage-x.png'), Buffer.from(x.split(',')[1], 'base64'));
  console.log(JSON.stringify(await pg.evaluate(() => window.podiumInfo())));
  await b.close();
})();
