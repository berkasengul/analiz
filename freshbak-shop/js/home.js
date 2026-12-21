/* ==========================================================
   FRESHBAK — anasayfa: tam ekran bölümler arasında yolculuk eden 3D poşet
   Kaidelerden sonra tek bir kavanoz sahneye girer: "Yakından" bölümünde ürünler arasında
   dönerek değişir, "Kavanozu çevir"de arka etiketini gösterir, "Fatsa'dan"da küçülüp süzülür,
   sonraki bölümlerde içerikle birlikte yukarı çıkar. Tüm kavanozlar js/viewer3d.js modelidir.
   ========================================================== */
(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const FP = window.FP;
  if (!FP) return;
  const CH = Object.fromEntries(FP.chs.map((c, k) => [c.dataset.ch, k]));
  const mob = () => innerWidth / innerHeight < .8 || innerWidth < 760;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const lerp = (a, b, t) => a + (b - a) * t;
  const TAU = Math.PI * 2;

  /* ---------------- meyveni seç ---------------- */
  const MZ = JSON.parse($('[data-mz-data]').textContent);
  const mzBg = $('[data-mz-bg]'), mzBgs = $$('.mz__bg', mzBg), mzTabs = $$('[data-mz]');
  const mzCh = $('.ch--mz');
  const set = (sel, fn) => $$(sel).forEach(fn);
  let mi = 0;
  function mzPaint() {
    const x = MZ[mi];
    mzBg.style.setProperty('--fc', x.c); mzBg.style.setProperty('--fd', x.d);
    mzCh.style.setProperty('--fc', x.c);
    document.documentElement.style.setProperty('--fruit', x.c);
    mzBgs.forEach((b, k) => b.classList.toggle('is-on', k === mi));
    mzTabs.forEach((b, k) => { b.classList.toggle('is-on', k === mi); b.setAttribute('aria-selected', k === mi ? 'true' : 'false'); });
    const word = $('[data-mz-word]'); word.classList.remove('is-in'); void word.offsetWidth; word.textContent = x.t; word.classList.add('is-in');
    // metin: kısa bir maske geçişiyle değişir
    mzCh.classList.add('is-swap');
    clearTimeout(mzPaint.t);
    mzPaint.t = setTimeout(() => {
      $('[data-mz-n]').textContent = String(mi + 1).padStart(2, '0');
      $('[data-mz-name]').textContent = x.t;
      $('[data-mz-line]').textContent = x.line;
      $('[data-mz-price]').textContent = x.p;
      $('[data-mz-old]').textContent = x.o;
      $('[data-mz-sub]').textContent = x.sub;
      $('[data-mz-add]').dataset.add = x.id;
      $('[data-mz-add]').hidden = !x.av; $('[data-mz-tel]').hidden = !!x.av;
      $('[data-mz-facts]').innerHTML = x.f.map(([a, b]) => `<li><b>${a}</b><span>${b}</span></li>`).join('');
      $('[data-mz-link]').href = `urun/${x.id}.html`;
      fdPaint(x);
      mzCh.classList.remove('is-swap');
    }, 260);
  }
  // freeze-dry rozetindeki sayı seçili ürünü izler (paket kalorisi ya da 100 g'daki lif)
  function fdPaint(x) {
    const n = $('[data-fd-n]'); if (!n) return;
    const net = (x.f[0] || [])[0] || '';
    const kc = x.f.find((r) => /kcal/.test(r[0])), lf = x.f.find((r) => /lif/.test(r[1]));
    const name = x.t.toLocaleLowerCase('tr');
    let val, pre, lbl, sub;
    if (kc) { val = kc[0].replace(/[^0-9,]/g, ''); pre = '~'; lbl = 'kalori'; sub = `(1 paket ${name}, ${net})`; }
    else if (lf) { val = lf[0].replace(/[^0-9,]/g, ''); pre = ''; lbl = 'g lif'; sub = `(100 g ${name} içinde)`; }
    else return;
    n.dataset.to = parseInt(val, 10); n.dataset.txt = val; n.dataset.pre = pre; n.textContent = pre + val;
    $('[data-fd-lbl]').textContent = lbl; $('[data-fd-sub]').textContent = sub;
  }
  function mzGo(n, dir) {
    n = (n + MZ.length) % MZ.length;
    if (n === mi) return;
    dir = dir || (n > mi ? 1 : -1);
    mi = n; mzPaint();
    swap(MZ[n].id, dir);
  }
  mzTabs.forEach((b) => b.addEventListener('click', () => mzGo(+b.dataset.mz)));
  $('[data-mz-prev]').addEventListener('click', () => mzGo(mi - 1, -1));
  $('[data-mz-next]').addEventListener('click', () => mzGo(mi + 1, 1));
  addEventListener('keydown', (e) => {
    if (FP.i !== CH['yakindan'] || /INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) return;
    if (e.key === 'ArrowRight') mzGo(mi + 1, 1);
    if (e.key === 'ArrowLeft') mzGo(mi - 1, -1);
  });
  // dokunmatik: poşetin üstünde yatay kaydırma → meyve değiştir (sürükleme ayrıca döndürür)
  const mzDrag = $('[data-drag="mz"]');
  {
    let x0 = null, t0 = 0;
    mzDrag.addEventListener('touchstart', (e) => { x0 = e.touches[0].clientX; t0 = performance.now(); }, { passive: true });
    mzDrag.addEventListener('touchend', (e) => {
      if (x0 === null) return;
      const dx = e.changedTouches[0].clientX - x0;
      if (Math.abs(dx) > 70 && performance.now() - t0 < 450) mzGo(mi + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1);
      x0 = null;
    }, { passive: true });
  }
  mzPaint();
  mzCh.classList.remove('is-swap');
  // kaidelerde seçilen ürün "Yakından" bölümüne taşınır
  document.addEventListener('nm:pick', (e) => { const k = MZ.findIndex((x) => x.k === e.detail.k); if (k >= 0) mzGo(k); });

  /* ---------------- kavanozu çevir ---------------- */
  const faceBtns = $$('[data-face]');
  let face = 'back';
  function setFace(f) {
    face = f;
    faceBtns.forEach((b) => b.classList.toggle('is-on', b.dataset.face === f));
    const s = st && st.slots[live];
    if (!s) return;
    if (f === 'spin') { s.spinV = 7.5; setTimeout(() => { if (face === 'spin') setFace('front'); }, 1600); }
    layout();
  }
  faceBtns.forEach((b) => b.addEventListener('click', () => setFace(b.dataset.face)));

  /* ---------------- setler kaydırıcı ---------------- */
  const track = $('[data-sets]');
  const step = () => { const c = track.querySelector('.sc'); return c ? c.getBoundingClientRect().width + 20 : 320; };
  $('[data-sets-prev]').addEventListener('click', () => track.scrollBy({ left: -step(), behavior: 'smooth' }));
  $('[data-sets-next]').addEventListener('click', () => track.scrollBy({ left: step(), behavior: 'smooth' }));
  const setsEdge = () => {
    $('[data-sets-prev]').disabled = track.scrollLeft < 4;
    $('[data-sets-next]').disabled = track.scrollLeft + track.clientWidth > track.scrollWidth - 4;
  };
  track.addEventListener('scroll', setsEdge, { passive: true }); addEventListener('resize', setsEdge); setsEdge();
  // fareyle sürükleyerek kaydır
  {
    let x0 = null, s0 = 0, moved = false;
    track.addEventListener('pointerdown', (e) => { if (e.pointerType !== 'mouse') return; x0 = e.clientX; s0 = track.scrollLeft; moved = false; });
    addEventListener('pointermove', (e) => { if (x0 === null) return; const dx = e.clientX - x0; if (Math.abs(dx) > 5) { moved = true; track.classList.add('is-drag'); } track.scrollLeft = s0 - dx; });
    addEventListener('pointerup', () => { x0 = null; setTimeout(() => track.classList.remove('is-drag'), 0); });
    track.addEventListener('click', (e) => { if (moved) { e.preventDefault(); e.stopPropagation(); moved = false; } }, true);
  }

  /* ---------------- sayaç (2012) ---------------- */
  function countUp() {
    $$('[data-to]').forEach((el) => {
      const to = +el.dataset.to, t0 = performance.now();
      const pre = el.dataset.pre != null ? el.dataset.pre : '%', from = +(el.dataset.from || (to > 1000 ? to - 40 : 0));
      const f = (now) => { const p = Math.min(1, Math.max(0, (now - t0 - 650) / 1500)); const e = 1 - Math.pow(1 - p, 3); el.textContent = p < 1 ? pre + Math.round(from + (to - from) * e) : pre + (el.dataset.txt || to); if (p < 1) requestAnimationFrame(f); };
      requestAnimationFrame(f);
    });
  }

  /* ---------------- 3D sahne ---------------- */
  const V = window.SadefViewer;
  const canvas = $('[data-stage]');
  let st = null, live = 'A';
  const other = () => (live === 'A' ? 'B' : 'A');

  // poz: x,y ekran koordinatı (−1…1, y yukarı), s = kavanoz yüksekliğinin ekran yüksekliğine oranı
  const POSE = {
    'yakindan': { d: { x: .34, y: .02, s: .6, ry: -.28, sway: .22 }, m: { x: 0, y: .4, s: .32, ry: -.2, sway: .22 } },
    'paketi-cevir': { d: { x: -.4, y: -.08, s: .64, ry: Math.PI - .32, sway: .12 }, m: { x: 0, y: .4, s: .3, ry: Math.PI - .25, sway: .12 } },
    'freeze-dry': { d: { x: .5, y: .04, s: .44, ry: -.3, rz: .08, sway: .6 }, m: { x: .62, y: .6, s: .17, ry: -.3, rz: .12, sway: .6 } },
  };
  const ORDER = Object.keys(POSE).map((k) => CH[k]);
  function poseFor(cur) {
    const name = FP.chs[cur].dataset.ch;
    if (POSE[name]) {
      const P = { ...(mob() ? POSE[name].m : POSE[name].d), o: 1 };
      if (name === 'paketi-cevir') P.ry = face === 'front' ? -.32 : Math.PI - .32;
      return P;
    }
    // bölüm dışı: en yakın pozdan ekranın dışına (içerikle aynı yöne) kayar
    const first = Math.min(...ORDER), last = Math.max(...ORDER);
    const near = cur < first ? first : last;
    const P = { ...(mob() ? POSE[FP.chs[near].dataset.ch].m : POSE[FP.chs[near].dataset.ch].d) };
    const away = Math.sign(near - cur);            // +: poz aşağıda bekler
    return { ...P, y: P.y - away * 2.3, ry: P.ry + away * 1.2, o: Math.abs(near - cur) > 1 ? 0 : 1 };
  }
  function layout() {
    if (!st) return;
    st.set(live, poseFor(FP.i));
    st.set(other(), { ...poseFor(FP.i), o: 0 });
  }
  let swapSeq = 0;
  async function swap(id, dir) {
    if (!st) return;
    const seq = ++swapSeq;
    const out = live, inn = other();
    await st.product(inn, id);
    if (seq !== swapSeq) return;
    const P = poseFor(FP.i), off = mob() ? .7 : .42;
    const si = st.slots[inn];
    Object.assign(si.cur, { x: P.x + off * dir, y: P.y - .06, s: P.s * .7, ry: P.ry - 1.8 * dir, o: 0 });
    si.spin.rotation.y = 0;
    live = inn;
    st.set(out, { x: P.x - off * dir, y: P.y + .04, s: P.s * .7, ry: P.ry + 1.8 * dir, o: 0, k: 5 });
    st.set(inn, { ...P, k: 4.2 });
  }

  function Stage(cv) {
    const K = V.kit;
    const r = K.createRenderer(cv);
    const env = K.studioEnv(r);
    const scene = new THREE.Scene();
    K.addLights(scene, '#fff3dc');
    const warm = new THREE.DirectionalLight(0xfff1df, .7); warm.position.set(-7, 7, 5); scene.add(warm);
    const cam = new THREE.PerspectiveCamera(22, 1, .1, 400);
    const U = 20;
    let aspect = 1;
    const resize = () => {
      const w = cv.clientWidth || 1, h = cv.clientHeight || 1;
      r.setSize(w, h, false); cam.aspect = aspect = w / h; cam.updateProjectionMatrix();
      cam.position.set(0, 0, (U / 2) / Math.tan(THREE.MathUtils.degToRad(11)));
    };
    resize(); new ResizeObserver(resize).observe(cv);
    const ptr = { x: 0, y: 0, tx: 0, ty: 0 };
    addEventListener('pointermove', (e) => { ptr.tx = e.clientX / innerWidth * 2 - 1; ptr.ty = e.clientY / innerHeight * 2 - 1; }, { passive: true });
    const slots = {};
    const api = {
      slots,
      add(key, pose) {
        const piv = new THREE.Group(), spin = new THREE.Group(); piv.add(spin); scene.add(piv);
        const base = { x: 0, y: 0, s: .5, ry: 0, rz: 0, o: 0 };
        slots[key] = { piv, spin, obj: null, id: null, cur: { ...base, ...pose }, tgt: { ...base, ...pose }, spinV: 0, drag: 0 };
      },
      async product(key, id) {
        const s = slots[key];
        if (s.id === id && s.obj) return;
        s.id = id;
        const t = await V.getTex(id);
        if (s.id !== id) return;
        const o = K.makeObject(t, env, r, null); K.vivid(o);
        const sz = o.userData.size;
        const wrap = new THREE.Group(); wrap.add(o); wrap.scale.setScalar(1 / sz.h);
        if (s.obj) s.spin.remove(s.obj);
        s.obj = wrap; s.spin.add(wrap); s.mats = null;
      },
      set(key, pose) { const s = slots[key]; if (s) Object.assign(s.tgt, { k: 3.2, auto: 0, sway: 0, rz: 0 }, pose); },
      draggable(getKey, el) {
        let last = 0, lt = 0, key = null;
        el.addEventListener('pointerdown', (e) => {
          key = getKey(); const s = slots[key]; if (!s) return;
          s.drag = 1; last = e.clientX; lt = performance.now();
          el.setPointerCapture(e.pointerId); el.classList.add('is-grab');
        });
        el.addEventListener('pointermove', (e) => {
          const s = slots[key]; if (!s || !s.drag) return;
          const dx = e.clientX - last; last = e.clientX;
          s.spin.rotation.y += dx * .011;
          const now = performance.now(); s.spinV = dx * .011 / Math.max(.008, (now - lt) / 1000); lt = now;
        });
        const up = () => { const s = slots[key]; if (s) s.drag = 0; el.classList.remove('is-grab'); };
        el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
      },
    };
    const fade = (s, o) => {
      s.piv.visible = o > .01;
      if (!s.obj) return;
      if (!s.mats) { s.mats = []; s.obj.traverse((m) => { if (m.material) [].concat(m.material).forEach((mt) => { mt.userData.op0 = mt.opacity; s.mats.push(mt); }); }); }
      const tr = o < .999;
      s.mats.forEach((mt) => {
        if (mt.transparent !== (tr || mt.userData.t0)) { if (mt.userData.t0 == null) mt.userData.t0 = mt.transparent; mt.transparent = tr || mt.userData.t0; mt.needsUpdate = true; }
        mt.opacity = mt.userData.op0 * o;
      });
    };
    let lastT = performance.now(), wasVis = true;
    const t0 = lastT;
    (function loop(now) {
      requestAnimationFrame(loop);
      if (document.hidden) { lastT = now; return; }
      const dt = Math.min(.1, (now - lastT) / 1000); lastT = now;
      const T = (now - t0) / 1000;
      ptr.x = lerp(ptr.x, ptr.tx, 1 - Math.exp(-dt * 3)); ptr.y = lerp(ptr.y, ptr.ty, 1 - Math.exp(-dt * 3));
      let vis = false;
      for (const k in slots) {
        const s = slots[k], c = s.cur, g = s.tgt;
        const k1 = 1 - Math.exp(-dt * (g.k || 3.2));
        for (const f of ['x', 'y', 's', 'ry', 'rz', 'o']) c[f] += (g[f] - c[f]) * k1;
        const fl = reduce ? 0 : 1;
        s.piv.position.set(c.x * U / 2 * aspect, c.y * U / 2 + Math.sin(T * 1.1 + c.x * 3) * .1 * fl, 0);
        s.piv.scale.setScalar(Math.max(1e-3, c.s * U));
        s.piv.rotation.set(ptr.y * .05 * fl, c.ry + ptr.x * .22 * fl, c.rz + Math.sin(T * .8 + c.x) * .02 * fl);
        if (!s.drag) {
          if (g.auto && !reduce) s.spin.rotation.y += g.auto * dt;
          s.spin.rotation.y += s.spinV * dt; s.spinV *= Math.exp(-dt * 2.2);
          if (!g.auto && Math.abs(s.spinV) < .06) {
            // bırakınca en yakın tam tura döner, hafifçe salınır
            const rr = s.spin.rotation.y, home = Math.round(rr / TAU) * TAU + (reduce ? 0 : Math.sin(T * .5 + c.x * 2) * (g.sway || 0));
            s.spin.rotation.y = lerp(rr, home, 1 - Math.exp(-dt * 2.6));
          }
        }
        fade(s, Math.max(0, Math.min(1, c.o)));
        if (c.o > .01) vis = true;
      }
      if (vis || wasVis) r.render(scene, cam);
      wasVis = vis;
    })(lastT);
    return api;
  }

  async function init3d() {
    if (!V || !V.webgl || !canvas) { if (canvas) canvas.remove(); document.body.classList.add('no3d'); return; }
    st = Stage(canvas);
    st.add('A', poseFor(FP.i)); st.add('B', { ...poseFor(FP.i), o: 0 });
    await st.product('A', MZ[0].id);
    // ilk girişte aşağıdan yükselsin
    const a = st.slots.A; a.cur.y -= .5; a.cur.o = 0;
    st.draggable(() => live, mzDrag);
    st.draggable(() => live, $('[data-drag="turn"]'));
    layout();
    document.body.classList.add('has3d');
    // diğer kavanozlar boşta önden yüklensin
    setTimeout(() => MZ.forEach((x) => V.getTex(x.id).catch(() => {})), 1800);
  }

  document.addEventListener('fp:change', (e) => {
    if (e.detail.name === 'paketi-cevir' && e.detail.dir > 0) face = 'back', faceBtns.forEach((b) => b.classList.toggle('is-on', b.dataset.face === 'back'));
    layout();
    if (e.detail.name === 'freeze-dry') countUp();
    if (e.detail.name === 'urunler') setsEdge();
  });
  addEventListener('resize', layout);
  if (FP.chs[FP.i].dataset.ch === 'freeze-dry') countUp();
  const boot = () => init3d().catch((err) => { console.warn('3D başlatılamadı', err); });
  if (window.THREE) boot(); else addEventListener('load', boot);
})();
