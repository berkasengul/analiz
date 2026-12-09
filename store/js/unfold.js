// Açılış: kaydırdıkça kurdele çözülür, kutu açılır, sonra çocuklar takımlarla (Higgsfield videoları, kare kare canvas)
const sec = document.querySelector('.unfold');
if (sec) init(sec);

function init(sec) {
  const cv = sec.querySelector('.unfold-cv');
  const ctx = cv.getContext('2d');
  const tags = [...sec.querySelectorAll('.unfold-tag')];
  const bar = sec.querySelector('.unfold-bar i');
  const SW = 1280, SH = 716;
  const BG = '#2a1d18';
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const small = matchMedia('(max-width: 700px)').matches;
  const size = small ? 'm' : 'd';
  // İki çekim: a = kutu açılışı, b = çocuklar. Kaydırma aralıkları (0–1).
  const CLIPS = [
    { id: 'a', n: +sec.dataset.na || 61, from: 0, to: 0.42 },
    { id: 'b', n: +sec.dataset.nb || 61, from: 0.6, to: 0.94 },
  ];
  const MIX = [0.5, 0.6]; // a'nın son karesinden b'nin ilk karesine geçiş
  const frames = { a: [], b: [] };
  let state = null, box = null, raf = 0, lastKey = '';

  const src = (c, i) => `assets/acilis/${c}/${size}/${String(i + 1).padStart(3, '0')}.webp`;
  const load = (c, i) => new Promise((ok) => {
    const im = new Image();
    im.decoding = 'async';
    im.onload = () => { frames[c][i] = im; ok(); };
    im.onerror = () => ok();
    im.src = src(c, i);
  });
  async function loadAll(c, n) {
    for (let i = 1; i < n - 1; i += 4) await Promise.all([0, 1, 2, 3].map((k) => i + k < n - 1 && load(c, i + k)));
  }

  (async () => {
    const [A, B] = CLIPS;
    if (still) { await load('b', 0); paint(true); return; }
    await load('a', 0); paint(true);
    await Promise.all([load('a', A.n - 1), load('b', 0)]);
    await loadAll('a', A.n); paint(true);
    await load('b', B.n - 1);
    await loadAll('b', B.n); paint(true);
  })();

  function layout() {
    const W = cv.clientWidth, H = cv.clientHeight;
    const dpr = Math.min(devicePixelRatio || 1, 2);
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    let w, h, xa, xb, y;
    if (W / H >= 1.15) {
      const s = Math.max(W / SW, H / SH);
      w = SW * s; h = SH * s;
      xa = xb = Math.min(0, Math.max(W - w, W * 0.64 - w * 0.68));
      y = (H - h) / 2;
    } else {
      // Dikey ekran: alt %62'ye sahne; kutu sahnesi kutuya, çocuk sahnesi iki çocuğa ortalanır
      h = H * 0.62; w = h * SW / SH;
      if (w < W) { w = W; h = w * SH / SW; }
      const at = (c) => Math.min(0, Math.max(W - w, W / 2 - w * c));
      xa = at(0.7); xb = at(0.56);
      y = H - h;
    }
    const x = xa;
    box = { W, H, x, y, w, h, xa, xb };
    placeTags();
    paint(true);
  }

  function placeTags() {
    if (!box) return;
    for (const t of tags) {
      const half = t.offsetWidth / 2 + 10;
      const x = (t.dataset.on === 'end' ? box.xb : box.xa) + box.w * +t.dataset.x;
      t.style.left = `${Math.min(box.W - half, Math.max(half, x))}px`;
      t.style.top = `${box.y + box.h * +t.dataset.y}px`;
    }
  }

  const pick = (c, i) => { while (i > 0 && !frames[c][i]) i--; return frames[c][i]; };

  function frameAt(p) {
    const [A, B] = CLIPS;
    if (still) return { c: 'b', i: 0, mix: 0 };
    if (p <= A.to) return { c: 'a', i: Math.round((p - A.from) / (A.to - A.from) * (A.n - 1)), mix: 0 };
    if (p < MIX[0]) return { c: 'a', i: A.n - 1, mix: 0 };
    if (p < MIX[1]) return { c: 'a', i: A.n - 1, mix: (p - MIX[0]) / (MIX[1] - MIX[0]) };
    const v = Math.min(1, Math.max(0, (p - B.from) / (B.to - B.from)));
    return { c: 'b', i: Math.round(v * (B.n - 1)), mix: 0 };
  }

  function paint(force) {
    if (!box || !state) return;
    const { c, i, mix } = state;
    const im = pick(c, i);
    if (!im) return;
    const key = `${c}${i}${mix.toFixed(2)}${frames[c][i] ? 1 : 0}`;
    if (key === lastKey && !force) return;
    lastKey = key;
    const { W, H, y, w, h, xa, xb } = box;
    const x = c === 'b' ? xb : xa;
    ctx.globalAlpha = 1;
    ctx.fillStyle = BG; ctx.fillRect(0, 0, W, H);
    ctx.drawImage(im, x, y, w, h);
    if (mix > 0) {
      const nb = pick('b', 0);
      if (nb) { ctx.globalAlpha = mix * mix * (3 - 2 * mix); ctx.drawImage(nb, xb, y, w, h); ctx.globalAlpha = 1; }
    }
    if (y > 0) fade(y, 1);
  }
  function fade(edge, dirn) {
    const d = 70 * dirn;
    const g = ctx.createLinearGradient(0, edge, 0, edge + d);
    g.addColorStop(0, BG); g.addColorStop(1, 'rgba(42,29,24,0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, Math.min(edge, edge + d), box.W, Math.abs(d));
  }

  function onScroll() {
    raf = 0;
    const r = sec.getBoundingClientRect();
    const span = sec.offsetHeight - innerHeight;
    const p = still ? 1 : Math.min(1, Math.max(0, -r.top / Math.max(1, span)));
    state = frameAt(p);
    const stage = still ? 'kids' : p < 0.4 ? 'gift' : p < 0.52 ? 'box' : p < 0.9 ? 'kids' : 'end';
    if (sec.dataset.stage !== stage) sec.dataset.stage = stage;
    sec.classList.toggle('is-moving', p > 0.02);
    if (bar) bar.style.transform = `scaleX(${p})`;
    paint(false);
  }
  const kick = () => { if (!raf) raf = requestAnimationFrame(onScroll); };

  if (still) sec.classList.add('is-still');
  addEventListener('scroll', kick, { passive: true });
  addEventListener('resize', layout);
  new ResizeObserver(layout).observe(cv);
  onScroll();
  layout();
}
