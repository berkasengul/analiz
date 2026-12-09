// Açılış: katlı iki pijama kaydırdıkça açılır (Higgsfield videosundan kareler, canvas'ta kaydırmaya bağlı)
const sec = document.querySelector('.unfold');
if (sec) init(sec);

function init(sec) {
  const cv = sec.querySelector('.unfold-cv');
  const ctx = cv.getContext('2d');
  const tags = [...sec.querySelectorAll('.unfold-tag')];
  const bar = sec.querySelector('.unfold-bar i');
  const N = 61, SW = 1280, SH = 720;
  const BG = '#b7cdb0';
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const small = matchMedia('(max-width: 700px)').matches;
  const dir = `assets/acilis/${small ? 'm' : 'd'}/`;
  const frames = new Array(N);
  let cur = -1, want = still ? N - 1 : 0, box = null, raf = 0;

  const src = (i) => `${dir}${String(i + 1).padStart(3, '0')}.webp`;
  const load = (i) => new Promise((ok) => {
    const im = new Image();
    im.decoding = 'async';
    im.onload = () => { frames[i] = im; ok(); };
    im.onerror = () => ok();
    im.src = src(i);
  });

  // İlk ve son kare önce, gerisi sırayla
  (async () => {
    await load(still ? N - 1 : 0);
    paint(true);
    if (still) return;
    await load(N - 1);
    for (let i = 1; i < N - 1; i += 4) await Promise.all([1, 2, 3, 4].map((k) => i + k - 1 < N - 1 && load(i + k - 1)));
    paint(true);
  })();

  function layout() {
    const W = cv.clientWidth, H = cv.clientHeight;
    const dpr = Math.min(devicePixelRatio || 1, 2);
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    let w, h, x, y;
    if (W / H >= 1.15) {
      // Geniş ekran: kapla, kırpma ürün tarafını korur
      const s = Math.max(W / SW, H / SH);
      w = SW * s; h = SH * s;
      x = Math.min(0, Math.max(W - w, W * 0.62 - w * 0.66));
      y = (H - h) / 2;
    } else {
      // Dikey ekran: iki takım genişliğe sığar, yazı üstte kalır
      w = W / 0.52; h = w * SH / SW;
      x = W / 2 - w * 0.685;
      y = Math.max(H - h - H * 0.04, H * 0.3);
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

  function paint(force) {
    if (!box) return;
    let i = want;
    while (i > 0 && !frames[i]) i--;
    if (!frames[i] || (i === cur && !force)) return;
    cur = i;
    const { W, H, x, y, w, h } = box;
    ctx.fillStyle = BG; ctx.fillRect(0, 0, W, H);
    ctx.drawImage(frames[i], x, y, w, h);
    if (y > 0) fade(y, 1); // dikeyde karenin üst kenarını zemine erit
    if (y + h < H) fade(y + h, -1);
  }
  function fade(edge, dirn) {
    const d = 48 * dirn;
    const g = ctx.createLinearGradient(0, edge, 0, edge + d);
    g.addColorStop(0, BG); g.addColorStop(1, 'rgba(183,205,176,0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, Math.min(edge, edge + d), box.W, Math.abs(d));
  }

  function onScroll() {
    raf = 0;
    const r = sec.getBoundingClientRect();
    const span = sec.offsetHeight - innerHeight;
    const p = still ? 1 : Math.min(1, Math.max(0, -r.top / Math.max(1, span)));
    const v = Math.min(1, p / 0.78);
    want = Math.round(v * (N - 1));
    sec.style.setProperty('--p', p.toFixed(3));
    sec.classList.toggle('is-open', p > 0.8);
    sec.classList.toggle('is-moving', p > 0.03);
    if (bar) bar.style.transform = `scaleX(${p})`;
    paint(false);
  }
  const kick = () => { if (!raf) raf = requestAnimationFrame(onScroll); };

  if (still) sec.classList.add('is-still');
  addEventListener('scroll', kick, { passive: true });
  addEventListener('resize', layout);
  new ResizeObserver(layout).observe(cv);
  layout();
  onScroll();
}
