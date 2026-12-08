// Son sahne için 500 g tenekeyi sitenin 3D modelinden tam karşıdan, şeffaf zeminle çizer
// → kaynak/higgsfield/teneke-3d.png (sonra: python3 kaynak/sahne_son.py).
// Önce site klasöründe sunucu: cd site && python3 -m http.server 8765 ; sonra: node kaynak/teneke_render.js
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1400, height: 1400 } });
  await p.route('**/_render.html', r => r.fulfill({ contentType: 'text/html', body: fs.readFileSync(path.join(__dirname, 'teneke_render.html'), 'utf8') }));
  await p.goto('http://localhost:8765/_render.html');
  await p.waitForFunction(() => window.DONE, null, { timeout: 60000 }); await p.waitForTimeout(500);
  await p.screenshot({ path: path.join(__dirname, 'higgsfield/teneke-3d.png'), omitBackground: true });
  await b.close();
})();
