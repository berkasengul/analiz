// Açılış: tek sahne, üç kesintisiz çekim (Higgsfield / Kling 3.0). Her çekim bir öncekinin son karesinden başlar.
// a: kurdele çözülür, kutu açılır · b: çocuklar gelir, takımları kaldırır · c: saklanıp takımları giymiş çıkarlar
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
  const n = (k) => +sec.dataset[`n${k}`] || 61;
  // Kaydırma aralıkları; aralardaki boşlukta önceki çekimin son karesi bekler (etiketler o an görünür)
  const CLIPS = [
    { id: 'a', n: n('a'), from: 0.02, to: 0.3 },
    { id: 'b', n: n('b'), from: 0.36, to: 0.6 },
    { id: 'c', n: n('c'), from: 0.68, to: 0.92 },
  ];
  const STAGES = [[0.3, 'gift'], [0.36, 'box'], [0.6, 'lift'], [0.68, 'hold'], [0.92, 'wear'], [1.01, 'end']];
  const frames = Object.fromEntries(CLIPS.map((c) => [c.id, []]));
  let state = null, box = null, raf = 0, lastKey = '';

  const src = (c, i) => `assets/acilis/${c}/${size}/${String(i + 1).padStart(3, '0')}.webp`;
  const load = (c, i) => new Promise((ok) => {
    const im = new Image();
    im.decoding = 'async';
    im.onload = () => { frames[c][i] = im; ok(); };
    im.onerror = () => ok();
    im.src = src(c, i);
  });
  async function loadClip({ id, n: count }) {
    await load(id, count - 1);
    for (let i = 1; i < count - 1; i += 4) await Promise.all([0, 1, 2, 3].map((k) => i + k < count - 1 && load(id, i + k)));
  }

  (async () => {
    const last = CLIPS[CLIPS.length - 1];
    if (still) { await load(last.id, last.n - 1); paint(true); return; }
    await load('a', 0); paint(true);
    for (const c of CLIPS) { if (c.id !== 'a') await load(c.id, 0); await loadClip(c); paint(true); }
  })();

  function layout() {
    const W = cv.clientWidth, H = cv.clientHeight;
    const dpr = Math.min(devicePixelRatio || 1, 2);
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    let w, h, x, y;
    if (W / H >= 1.15) {
      const s = Math.max(W / SW, H / SH);
      w = SW * s; h = SH * s;
      x = Math.min(0, Math.max(W - w, W * 0.64 - w * 0.68));
      y = (H - h) / 2;
    } else {
      // Dikey ekran: sahne alt %62'de, kutu ve çocuklar ortada; yazı üstte
      h = H * 0.62; w = h * SW / SH;
      if (w < W) { w = W; h = w * SH / SW; }
      x = Math.min(0, Math.max(W - w, W / 2 - w * 0.68));
      y = H - h;
    }
    box = { W, H, x, y, w, h };
    placeTags();
    paint(true);
  }

  function placeTags() {
    if (!box) return;
    for (const t of tags) {
      const half = t.offsetWidth / 2 + 10;
      const x = box.x + box.w * +t.dataset.x;
      t.style.left = `${Math.min(box.W - half, Math.max(half, x))}px`;
      t.style.top = `${box.y + box.h * +t.dataset.y}px`;
    }
  }

  const pick = (c, i) => { while (i > 0 && !frames[c][i]) i--; return frames[c][i]; };

  function frameAt(p) {
    if (still) { const L = CLIPS[CLIPS.length - 1]; return { c: L.id, i: L.n - 1 }; }
    let out = { c: 'a', i: 0 };
    for (const c of CLIPS) {
      if (p < c.from) break;
      const v = Math.min(1, (p - c.from) / (c.to - c.from));
      out = { c: c.id, i: Math.round(v * (c.n - 1)) };
    }
    return out;
  }

  function paint(force) {
    if (!box || !state) return;
    const { c, i } = state;
    const im = pick(c, i);
    if (!im) return;
    const key = `${c}${i}${frames[c][i] ? 1 : 0}`;
    if (key === lastKey && !force) return;
    lastKey = key;
    const { W, H, x, y, w, h } = box;
    ctx.fillStyle = BG; ctx.fillRect(0, 0, W, H);
    ctx.drawImage(im, x, y, w, h);
    if (y > 0) {
      const g = ctx.createLinearGradient(0, y, 0, y + 70);
      g.addColorStop(0, BG); g.addColorStop(1, 'rgba(42,29,24,0)');
      ctx.fillStyle = g; ctx.fillRect(0, y, W, 70);
    }
  }

  function onScroll() {
    raf = 0;
    const r = sec.getBoundingClientRect();
    const span = sec.offsetHeight - innerHeight;
    const p = still ? 1 : Math.min(1, Math.max(0, -r.top / Math.max(1, span)));
    state = frameAt(p);
    const stage = still ? 'end' : STAGES.find(([to]) => p < to)[1];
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
