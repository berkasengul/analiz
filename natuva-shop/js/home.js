/* ==========================================================
   NATUVA — ana sayfa: kaydırıcılar + 3D koreografi
   Tek bir sabit WebGL sahnesi tüm bölümlerin arasında durur. Bölüm değişince ürünler
   içerikle birlikte yukarı/aşağı süzülür, yeni bölümün ürünleri yerine oturur.
   ========================================================== */
(() => {
  'use strict';
  const { $, $$ } = window.NAT;
  const FP = window.FP;
  const CH = Object.fromEntries(FP.chs.map((c, k) => [c.dataset.ch, k]));
  const mob = () => innerWidth / innerHeight < .8 || innerWidth < 760;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------------- hero kaydırıcı ---------------- */
  const hs = $$('[data-hs]'), hbg = $$('.hbg'), htabs = $$('[data-hs-go]'), bar = $('[data-hs-bar]');
  const heroIds = hs.map((h) => h.querySelector('[data-add]').dataset.add);
  let hi = 0, hT0 = performance.now(), hPause = false;
  const HDUR = 7000;
  function heroGo(n, dir = 1) {
    n = (n + hs.length) % hs.length;
    if (n === hi) return;
    const prev = hi; hi = n;
    hs[prev].classList.add('is-out');
    setTimeout(() => hs[prev].classList.remove('is-out'), 600);
    hs.forEach((h, k) => h.classList.toggle('is-on', k === n));
    hbg.forEach((h, k) => h.classList.toggle('is-on', k === n));
    htabs.forEach((h, k) => h.classList.toggle('is-on', k === n));
    hT0 = performance.now();
    swap('hero', heroIds[n], dir);
  }
  htabs.forEach((b) => b.addEventListener('click', () => heroGo(+b.dataset.hsGo, +b.dataset.hsGo > hi ? 1 : -1)));
  $('[data-hs-next]').addEventListener('click', () => heroGo(hi + 1, 1));
  $('[data-hs-prev]').addEventListener('click', () => heroGo(hi - 1, -1));
  $('.hero__txt').addEventListener('pointerenter', () => { hPause = true; });
  $('.hero__txt').addEventListener('pointerleave', () => { hPause = false; hT0 = performance.now() - (bar._p || 0) * HDUR; });
  (function tick(now) {
    const on = FP.i === CH.hero && !hPause && !document.hidden && !reduce;
    if (on) {
      const p = Math.min(1, (now - hT0) / HDUR);
      bar._p = p; bar.style.transform = `scaleX(${p})`;
      if (p >= 1) heroGo(hi + 1, 1);
    } else if (!hPause) hT0 = now - (bar._p || 0) * HDUR;
    requestAnimationFrame(tick);
  })(performance.now());

  /* ---------------- favori kaydırıcı ---------------- */
  const fv = $$('[data-fv]'), fvb = $$('[data-fvb]'), fth = $$('[data-fv-go]'), favBg = $('[data-fav-bg]');
  const favIds = fv.map((f) => f.dataset.id);
  let fi = 0;
  function favPaint() {
    const f = fv[fi];
    favBg.style.setProperty('--fav', f.dataset.bg);
    favBg.style.setProperty('--favc', f.dataset.col);
    $('.ch--favori').style.setProperty('--favc', f.dataset.col);
  }
  function favGo(n, dir = 1) {
    n = (n + fv.length) % fv.length;
    if (n === fi) return;
    fi = n;
    fv.forEach((x, k) => x.classList.toggle('is-on', k === n));
    fvb.forEach((x, k) => x.classList.toggle('is-on', k === n));
    fth.forEach((x, k) => x.classList.toggle('is-on', k === n));
    favPaint();
    swap('fav', favIds[n], dir);
  }
  $('[data-fv-next]').addEventListener('click', () => favGo(fi + 1, 1));
  fth.forEach((b) => b.addEventListener('click', () => favGo(+b.dataset.fvGo, +b.dataset.fvGo > fi ? 1 : -1)));
  favPaint();

  /* ---------------- hediye kaydırıcı ---------------- */
  const gf = $$('[data-gf]'), gn = $('[data-gf-n]');
  let gi = 0;
  function giftGo(n) {
    n = (n + gf.length) % gf.length;
    const prev = gi; gi = n;
    gf.forEach((g, k) => { g.classList.toggle('is-on', k === n); g.classList.toggle('is-prev', k === prev && k !== n); });
    gn.textContent = String(n + 1).padStart(2, '0');
  }
  $('[data-gf-next]').addEventListener('click', () => giftGo(gi + 1));
  $('[data-gf-prev]').addEventListener('click', () => giftGo(gi - 1));
  // yatay kaydırma hareketi (dokunmatik)
  [[$('.gift__stage'), giftGo, () => gi], [$('.fav .drag'), null, null]].forEach(([el, fn, get]) => {
    if (!el || !fn) return;
    let x0 = null;
    el.addEventListener('touchstart', (e) => { x0 = e.touches[0].clientX; }, { passive: true });
    el.addEventListener('touchend', (e) => { if (x0 === null) return; const dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 50) fn(get() + (dx < 0 ? 1 : -1)); x0 = null; }, { passive: true });
  });

  /* ---------------- sayaç ---------------- */
  function countUp() {
    $$('[data-count]').forEach((el) => {
      const to = +el.dataset.count, t0 = performance.now();
      const f = (now) => { const p = Math.min(1, (now - t0 - 500) / 1400); const e = 1 - Math.pow(1 - Math.max(0, p), 3); el.textContent = Math.round(to * e).toLocaleString('tr-TR'); if (p < 1) requestAnimationFrame(f); };
      requestAnimationFrame(f);
    });
  }

  /* ---------------- büyük yazı paralaksı ---------------- */
  const bw = $('.bigword');
  addEventListener('pointermove', (e) => {
    if (!bw || mob()) return;
    bw.style.setProperty('--px', `${(e.clientX / innerWidth - .5) * -40}px`);
    bw.style.setProperty('--py', `${(e.clientY / innerHeight - .5) * -24}px`);
  }, { passive: true });

  /* ---------------- 3D sahne ---------------- */
  const canvas = $('[data-stage]');
  let st = null;
  // her yuvanın ait olduğu bölüm ve o bölümdeki pozu
  const POSE = {
    hero: { ch: 'hero', d: { x: .42, y: -.02, s: .64, ry: -.12, auto: 0, sway: .5, wmax: .5 }, m: { x: 0, y: .36, s: .42, ry: -.1, auto: 0, sway: .5, wmax: .42 } },
    g1: { ch: 'hero', d: { x: .76, y: .5, s: .24, rz: .35, rx: .1, auto: .45, shadow: 0 }, m: { x: .62, y: .74, s: .14, rz: .35, auto: .45, shadow: 0 } },
    g2: { ch: 'hero', d: { x: .12, y: .6, s: .13, rz: -.5, auto: -.35, shadow: 0 }, m: { x: -.66, y: .2, s: .09, rz: -.5, auto: -.35, shadow: 0 } },
    story: { ch: 'hikaye', d: { x: -.48, y: .02, s: .74, rz: .1, auto: .2, shadow: 0 }, m: { x: .12, y: .6, s: .3, rz: .1, auto: .2, shadow: 0 } },
    fav: { ch: 'favori', d: { x: .16, y: -.04, s: .6, ry: -.12, auto: 0, sway: .55, wmax: .48 }, m: { x: 0, y: .38, s: .4, ry: -.1, auto: 0, sway: .55, wmax: .42 } },
  };
  // değiştirilebilir yuvalar iki kopya ile çalışır (biri çıkarken diğeri girer)
  const ALT = { hero: ['heroA', 'heroB'], fav: ['favA', 'favB'] };
  const live = { hero: 'heroA', fav: 'favA' };
  const keyOf = (k) => live[k] || k;

  function pose(name, cur) {
    const P = POSE[name];
    const base = mob() ? P.m : P.d;
    const h = CH[P.ch];
    if (cur === h) return { ...base, o: 1, k: 3.4 };
    const away = Math.sign(h - cur);          // +: bölüm aşağıda, nesne aşağıda bekler
    return { ...base, y: base.y - away * 2.3, o: Math.abs(h - cur) > 1 ? 0 : 1, k: 3.4 };
  }
  function layout() {
    if (!st) return;
    const cur = FP.i;
    for (const name in POSE) {
      const key = keyOf(name);
      if (!st.slots[key]) continue;
      st.set(key, pose(name, cur));
      const alt = ALT[name] && ALT[name].find((x) => x !== key);
      if (alt && st.slots[alt]) st.set(alt, { ...pose(name, cur), o: 0 });
    }
  }
  // ürün değiştir: eski yan tarafa dönerek çıkar, yenisi öbür yandan dönerek gelir
  let swapSeq = 0;
  async function swap(name, id, dir) {
    if (!st) return;
    const seq = ++swapSeq;
    const [a, b] = ALT[name];
    const out = live[name], inn = out === a ? b : a;
    const P = pose(name, FP.i);
    const off = mob() ? .5 : .32;
    await st.setProduct(inn, id);
    if (seq !== swapSeq && name === 'hero') { /* daha yeni bir değişim başladı */ }
    const si = st.slots[inn];
    si.cur = { ...si.cur, x: P.x + off * dir, y: P.y - .04, s: P.s * .72, ry: P.ry - 1.4 * dir, o: 0 };
    si.spin.rotation.y = 0;
    live[name] = inn;
    st.set(out, { x: P.x - off * dir, s: P.s * .7, ry: (P.ry || 0) + 1.4 * dir, o: 0, k: 4.2 });
    st.set(inn, { ...P, k: 3.6 });
  }

  async function init3d() {
    if (!window.N3D || !N3D.ok) { canvas.remove(); return; }
    st = new N3D.Stage(canvas, { fov: 22 });
    const cur = FP.i;
    await Promise.all([
      st.add('heroA', heroIds[0], pose('hero', cur)),
      st.add('heroB', null, { ...pose('hero', cur), o: 0 }),
      st.add('g1', 'grapes', pose('g1', cur)),
      st.add('g2', 'grapes', pose('g2', cur)),
      st.add('story', 'grapes', pose('story', cur)),
      st.add('favA', favIds[0], pose('fav', cur)),
      st.add('favB', null, { ...pose('fav', cur), o: 0 }),
    ]);
    // ilk girişte aşağıdan yükselerek gelsin
    for (const k of ['heroA', 'g1', 'g2']) { const s = st.slots[k]; s.cur.y -= .6; s.cur.o = 0; }
    st.draggable(() => live.hero, $('[data-drag="hero"]'));
    st.draggable('story', $('[data-drag="grapes"]'));
    st.draggable(() => live.fav, $('[data-drag="fav"]'));
    layout();
    // diğer ürünlerin dokularını boşta önden yükle
    setTimeout(() => {
      [...new Set([...heroIds, ...favIds])].forEach((k) => { const t = window.NATUVA_DATA.p3d[k]; if (t && t.label) N3D.tex(t.label).catch(() => {}); });
    }, 2500);
  }
  // ürün kimliğini 3D tanımına çevir (ürün id → p3d anahtarı)
  const P3 = Object.fromEntries(window.NATUVA_DATA.items.filter((x) => x.p3d).map((x) => [x.id, x.p3d]));
  heroIds.forEach((id, k) => { heroIds[k] = P3[id] || id; });
  favIds.forEach((id, k) => { favIds[k] = P3[id] || id; });

  document.addEventListener('fp:change', (e) => {
    layout();
    if (e.detail.name === 'hikaye') countUp();
  });
  addEventListener('resize', layout);
  init3d().catch((err) => { console.warn('3D başlatılamadı', err); });
})();
