/* ==========================================================
   FRUWY — Anasayfa v5
   - Hero: 5 paket yan yana. Ortadaki "gezgin" paket kaydırınca
     aşağı iner ve her ürün bölümüne geçerken dönerek o ürüne dönüşür.
   - Sayfa rengi kaydırmayla bölümden bölüme akar (paketle zıt, canlı).
   ========================================================== */
(() => {
  'use strict';
  const UI = window.FRUWY_UI, P3 = window.Pouch3D, PRODUCTS = window.FRUWY_PRODUCTS;
  const byKey = UI.byKey;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const lerp = (a, b, t) => a + (b - a) * t;
  const isTouch = matchMedia('(hover: none)').matches;
  const webgl = (() => { try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { return false; } })();

  /* ---------- Ürün hikâyeleri (her kaydırmada bir ürün) ---------- */
  const STORY = ['mandalina', 'cilek', 'mango', 'muz', 'ejder', 'sebze'];
  $('#stories').innerHTML = STORY.map((k, i) => {
    const p = byKey[k], r = i % 2 === 1;
    return `
    <section class="story ${r ? 'story--r' : 'story--l'}" id="s-${k}" data-pal="${k}">
      <div class="story__word" aria-hidden="true">${p.en}</div>
      <div class="wrap story__grid">
        <div class="story__copy">
          <p class="story__num rv"><b>${String(i + 1).padStart(2, '0')}</b>/ ${String(STORY.length).padStart(2, '0')} · ${p.cat === 'sebze' ? 'Sebze' : 'Meyve'}</p>
          <h2 class="story__name rv">${p.name}</h2>
          <p class="story__tag rv">${p.tag}</p>
          <p class="story__desc rv">${p.desc}</p>
          <ul class="story__facts rv"><li>Net ${p.net} g</li><li>%100 ${p.name.toLocaleLowerCase('tr')}</li><li>Şeker ilavesiz</li><li>Vegan</li></ul>
          <div class="buy rv">
            <p class="price">${UI.money(p.price)}<small>${p.net} g · Kilitli doypack</small></p>
            <div class="qty"><button data-d="-1" aria-label="Azalt">−</button><output>1</output><button data-d="1" aria-label="Artır">+</button></div>
            <button class="btn" data-add="${k}">Sepete ekle <i>+</i></button>
          </div>
          <button class="link story__more rv" data-qv="${k}">Hızlı bak · 360° çevir</button>
        </div>
        <div class="slot" data-slot data-drag data-key="${k}" data-ry="${r ? 0.32 : -0.32}" data-spread="0.95" data-n="10" aria-hidden="true"></div>
      </div>
    </section>`;
  }).join('');

  // hero fiyat etiketleri verilerden
  $$('.hero__row [data-static]').forEach(s => { const p = byKey[s.dataset.key], t = s.nextElementSibling; if (p && t) t.innerHTML = `${p.name}<b>${UI.money(p.price)}</b>`; });

  // mağaza ızgarası + paketler
  const grid = $('#grid');
  UI.renderGrid(grid, PRODUCTS);
  UI.bindTabs(grid);
  UI.renderBundles($('#bundles'));
  UI.observe();

  // hero paketlerine tıklayınca ilgili ürün bölümüne in
  $$('[data-go]').forEach(el => el.addEventListener('click', () => { if (!el._dragged) $(el.dataset.go).scrollIntoView({ behavior: 'smooth', block: 'center' }); }));

  /* ---------- Kaydırmayla akan renk ---------- */
  const hex = (h) => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const mixHex = (a, b, t) => '#' + hex(a).map((v, i) => Math.round(v + (hex(b)[i] - v) * t).toString(16).padStart(2, '0')).join('');
  const anchors = $$('[data-pal]').filter(el => el !== document.body).map(el => ({ el, pal: UI.palOf(el.dataset.pal) }));
  function themeTick() {
    const mid = innerHeight / 2;
    const R = anchors.map(a => { const r = a.el.getBoundingClientRect(); return { a, y: r.top + r.height / 2 }; });
    const k = R.findIndex(r => r.y > mid);
    let A, B, t = 0;
    if (k === -1) A = B = R[R.length - 1]; else if (k === 0) A = B = R[0];
    else { A = R[k - 1]; B = R[k]; t = P3.smooth(0.3, 0.7, (mid - A.y) / (B.y - A.y)); }
    const v = {}; for (const c of ['c1', 'c2', 'c3', 'ink']) v[c] = mixHex(A.a.pal[c], B.a.pal[c], t);
    UI.setVars(v);
  }
  if (!webgl) {
    addEventListener('scroll', themeTick, { passive: true }); themeTick();
    // WebGL yoksa: slotlara görsel
    $$('[data-slot], [data-static]').forEach(s => { if (!s.dataset.key || s.classList.contains('slot--off')) return; const im = document.createElement('img'); im.src = `assets/img/thumb/${s.dataset.key}-lg.webp`; im.style.cssText = 'width:100%;height:100%;object-fit:contain;filter:drop-shadow(0 30px 30px rgba(0,0,0,.25))'; s.appendChild(im); });
    return;
  }

  /* ==========================================================
     3D SAHNE
     ========================================================== */
  const canvas = $('#scene');
  const renderer = P3.createRenderer(canvas);
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75));
  const env = P3.studioEnv(renderer);
  const scene = new THREE.Scene(); P3.addLights(scene);
  const FOV = 22, D = 34;
  const camera = new THREE.PerspectiveCamera(FOV, 1, 0.1, 200); camera.position.set(0, 0, D);
  const HW = 2 * D * Math.tan(THREE.MathUtils.degToRad(FOV / 2));
  const geo = P3.pouchGeometry(1), geoSm = P3.pouchGeometry(0.6);

  // Paketin arkasında beyaz "hale": paket zeminden ayrışsın
  const haloTex = (() => {
    const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d');
    const g = x.createRadialGradient(256, 256, 0, 256, 256, 256);
    g.addColorStop(0, 'rgba(255,255,255,.95)'); g.addColorStop(0.45, 'rgba(255,255,255,.7)'); g.addColorStop(0.7, 'rgba(255,255,255,.18)'); g.addColorStop(1, 'rgba(255,255,255,0)');
    x.fillStyle = g; x.fillRect(0, 0, 512, 512);
    x.strokeStyle = 'rgba(255,255,255,.95)'; x.lineWidth = 5; x.setLineDash([18, 16]); x.beginPath(); x.arc(256, 256, 236, 0, Math.PI * 2); x.stroke();
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
  })();
  const haloMat = new THREE.MeshBasicMaterial({ map: haloTex, transparent: true, depthWrite: false });

  function makeHolder(g, withHalo) {
    const holder = new THREE.Group(); scene.add(holder);
    const pouch = P3.createPouch(g, env); holder.add(pouch.root);
    const sh = P3.shadowMesh(4.6, 1.3, 0.26); sh.rotation.x = -Math.PI / 2 + 0.22; sh.position.set(0, -P3.PH / 2 - 0.5, -0.2); holder.add(sh);
    let halo = null;
    if (withHalo) { halo = new THREE.Mesh(new THREE.PlaneGeometry(P3.PH * 1.32, P3.PH * 1.32), haloMat); halo.position.set(0, 0.1, -2.2); holder.add(halo); }
    holder.visible = false;
    return { holder, pouch, halo };
  }
  const T = makeHolder(geo, true);                      // gezgin paket
  const statics = $$('.hero__row [data-static]').map(el => ({ el, key: el.dataset.key, ry: +el.dataset.ry || 0, hover: 0, isHover: false, ...makeHolder(geoSm, false) }));
  statics.forEach(s => {
    s.el.addEventListener('pointerenter', () => { s.isHover = true; }); s.el.addEventListener('pointerleave', () => { s.isHover = false; });
  });

  // Yüzen parçalar (gezgin paketin etrafında)
  const kit = P3.pieceKit(env, renderer.capabilities.getMaxAnisotropy());
  const SL = [
    [-3.5, 1.9, 1.6, 1.15], [3.3, 2.3, 1.1, 1.05], [-2.5, 3.1, -2.2, 0.9], [3.0, -0.5, 2.8, 1.2],
    [-3.9, -0.4, -1.4, 1.0], [3.9, 1.0, -2.6, 0.9], [1.8, 3.4, -1.2, 0.85], [-4.7, 2.7, -3.2, 0.85],
    [-2.3, -1.7, 3.2, 1.25], [4.5, -1.9, -0.6, 1.0], [1.0, -2.8, 3.4, 1.15], [-1.5, -3.0, 1.9, 1.0],
  ];
  const pieces = SL.map(([x, y, z, sc], i) => {
    const m = new THREE.Mesh(kit.geo.segment, kit.mat.segment);
    m.userData = { x, y, z, sc, ph: i * 1.7, mul: 0, rs: [0.22 + (i % 4) * 0.05, 0.3 - (i % 3) * 0.06, 0.1 + (i % 2) * 0.08] };
    m.rotation.set(i, i * 2.1, i * 0.6); T.holder.add(m); return m;
  });
  function setPieces(p) {
    pieces.forEach((m, i) => {
      const t = p.pieces[i % p.pieces.length];
      gsap.killTweensOf(m.userData);
      gsap.to(m.userData, { mul: 0, duration: 0.18, delay: i * 0.015, ease: 'power2.in', onComplete: () => {
        m.geometry = kit.geo[t]; m.material = kit.mat[t];
        gsap.to(m.userData, { mul: 1, duration: 0.8, ease: 'back.out(2.2)' });
      } });
    });
  }

  // Dokular
  const tex = {};
  const getTex = (key, size) => {
    const id = size + key, p = byKey[key];
    return tex[id] || (tex[id] = Promise.all([P3.getImage(key, size), P3.logoReady, document.fonts ? document.fonts.ready : null])
      .then(([img]) => { const v = { f: P3.texFromImage(img, renderer), b: P3.backTexture(img, p, renderer) }; tex[id].v = v; return v; }));
  };
  const ready = (key) => { const lg = tex['lg' + key], sm = tex['sm' + key]; return (lg && lg.v) || (sm && sm.v) || null; };

  // Gezgin paketin durakları
  const slots = $$('[data-slot]').map(el => ({ el, key: el.dataset.key, ry: +el.dataset.ry || 0, sp: +el.dataset.spread || 1, n: el.dataset.n !== undefined ? +el.dataset.n : 10 }));
  const cur = { x: 0, y: 0, h: 0, ry: 0, sp: 1, n: 0, spin: 0 };
  let curKey = null, shownTex = null, snapped = false;
  function target() {
    // mobilde paket metnin üstünde, metni kapatmasın: yuvası ekrandan çıkana kadar onunla gider, sonra hızla aşağı iner
    const narrow = innerWidth < 900, mid = innerHeight * (narrow ? 0.2 : 0.5), e0 = narrow ? 0.36 : 0.18, e1 = narrow ? 0.64 : 0.82;
    const R = slots.map(s => { const r = s.el.getBoundingClientRect(); return { s, x: r.left + r.width / 2, y: r.top + r.height / 2, h: r.height }; });
    const k = R.findIndex(r => r.y > mid);
    let A, B, t = 0;
    if (k === -1) A = B = R[R.length - 1]; else if (k === 0) A = B = R[0];
    else { A = R[k - 1]; B = R[k]; t = P3.smooth(e0, e1, (mid - A.y) / (B.y - A.y)); }
    const change = A.s.key !== B.s.key;
    return {
      x: lerp(A.x, B.x, t), y: lerp(A.y, B.y, t), h: lerp(A.h, B.h, t), ry: lerp(A.s.ry, B.s.ry, t), sp: lerp(A.s.sp, B.s.sp, t), n: lerp(A.s.n, B.s.n, t),
      // inerken tam tur döner; paket yan döndüğü an (t=0.25) ürün değişir
      spin: change ? t * Math.PI * 2 : 0, key: change && t > 0.25 ? B.s.key : A.s.key,
    };
  }

  // Sürükleyerek çevirme + fare paralaksı
  const ctl = { rot: 0, vel: 0, drag: null, lastX: 0, moved: 0, idleT: 0 };
  const mouse = { x: 0, y: 0, sx: 0, sy: 0 };
  addEventListener('pointermove', e => { mouse.x = e.clientX / innerWidth * 2 - 1; mouse.y = -(e.clientY / innerHeight * 2 - 1); }, { passive: true });
  $$('[data-drag]').forEach(el => {
    el.addEventListener('pointerdown', e => { ctl.drag = el; ctl.lastX = e.clientX; ctl.moved = 0; ctl.idleT = 0; el._dragged = false; el.setPointerCapture(e.pointerId); el.classList.add('is-grab'); });
    el.addEventListener('pointermove', e => { if (ctl.drag !== el) return; const dx = e.clientX - ctl.lastX; ctl.lastX = e.clientX; ctl.moved += Math.abs(dx); ctl.vel = dx * 0.012; ctl.rot += ctl.vel; ctl.idleT = 0; if (ctl.moved > 6) el._dragged = true; });
    const up = () => { if (ctl.drag !== el) return; ctl.drag = null; el.classList.remove('is-grab'); setTimeout(() => { el._dragged = false; }, 0); };
    el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
  });

  function resize() { const w = canvas.clientWidth, h = canvas.clientHeight; renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); }
  addEventListener('resize', resize); resize();

  const place = (holder, rect, cw, ch, u) => {
    holder.position.set((rect.left + rect.width / 2 - cw / 2) * u, -(rect.top + rect.height / 2 - ch / 2) * u, 0);
    holder.scale.setScalar(Math.max(0.0001, rect.height * u / P3.PH));
  };

  const clock = new THREE.Clock();
  (function loop() {
    requestAnimationFrame(loop);
    const dt = Math.min(clock.getDelta(), 0.05), t = clock.elapsedTime;
    themeTick();
    if (document.hidden) return;
    const cw = canvas.clientWidth, ch = canvas.clientHeight, u = HW / ch;
    mouse.sx = lerp(mouse.sx, isTouch ? 0 : mouse.x, 0.05); mouse.sy = lerp(mouse.sy, isTouch ? 0 : mouse.y, 0.05);
    let anything = false;

    // hero'daki yan paketler
    statics.forEach((s, i) => {
      const r = s.el.getBoundingClientRect();
      const vis = r.bottom > -50 && r.top < ch + 50 && r.width > 0 && s.ready;
      s.holder.visible = !!vis; if (!vis) return; anything = true;
      place(s.holder, r, cw, ch, u);
      s.hover = lerp(s.hover, s.isHover ? 1 : 0, 0.12);
      s.holder.position.y += Math.sin(t * 0.9 + i * 1.4) * 0.05 * s.holder.scale.x + s.hover * 0.35 * s.holder.scale.x;
      s.pouch.spinner.rotation.y = lerp(s.ry, 0, s.hover) + mouse.sx * 0.2 + Math.sin(t * 0.5 + i) * 0.06;
      s.pouch.spinner.rotation.x = -mouse.sy * 0.05;
      s.pouch.root.rotation.z = lerp(i < 2 ? 0.05 : -0.05, 0, s.hover);
    });

    // gezgin paket
    if (T.ready) {
      const G = target();
      const k = snapped ? 1 - Math.pow(0.0005, dt) : 1; snapped = true;
      for (const key of ['x', 'y', 'h', 'ry', 'sp', 'n']) cur[key] = lerp(cur[key], G[key], k);
      cur.spin = lerp(cur.spin, G.spin, k);
      if (G.key !== curKey) {
        const v = ready(G.key);
        if (v) {
          if (shownTex !== v) { T.pouch.setTextures(v.f, v.b); shownTex = v; }
          if (curKey !== null) setPieces(byKey[G.key]); else { const p = byKey[G.key]; pieces.forEach((m, i) => { const ty = p.pieces[i % p.pieces.length]; m.geometry = kit.geo[ty]; m.material = kit.mat[ty]; gsap.to(m.userData, { mul: 1, duration: 1.1, delay: 0.4 + i * 0.05, ease: 'back.out(1.8)' }); }); }
          curKey = G.key;
        } else { getTex(G.key, 'lg'); }
      } else if (shownTex !== ready(curKey) && ready(curKey)) { const v = ready(curKey); T.pouch.setTextures(v.f, v.b); shownTex = v; }
      T.holder.position.set((cur.x - cw / 2) * u, -(cur.y - ch / 2) * u, 0);
      T.holder.scale.setScalar(Math.max(0.0001, cur.h * u / P3.PH));
      const on = cur.x > -cw * 0.5 && cur.x < cw * 1.5 && cur.y > -ch * 0.7 && cur.y < ch * 1.7;
      T.holder.visible = on; if (on) anything = true;

      ctl.idleT += dt;
      if (!ctl.drag) { ctl.vel *= 0.93; ctl.rot += ctl.vel; if (ctl.idleT > 2.5) ctl.rot = lerp(ctl.rot, Math.round(ctl.rot / (Math.PI * 2)) * Math.PI * 2, 0.03); }
      T.pouch.spinner.rotation.y = cur.ry + ctl.rot + mouse.sx * 0.28 + Math.sin(t * 0.55) * 0.14;
      T.pouch.spinner.rotation.x = -mouse.sy * 0.08;
      T.pouch.root.rotation.y = cur.spin;
      T.pouch.root.position.y = Math.sin(t * 1.05) * 0.07;
      T.halo.rotation.z = t * 0.12;
      T.halo.scale.setScalar(1 + Math.sin(t * 1.3) * 0.03);
      pieces.forEach((m, i) => {
        const d = m.userData, depth = 1 + d.z * 0.18;
        m.position.set(d.x * cur.sp + mouse.sx * 0.35 * depth, d.y * (0.75 + cur.sp * 0.25) + Math.sin(t * 0.8 + d.ph) * 0.16 + mouse.sy * 0.25 * depth, d.z);
        m.rotation.x += d.rs[0] * dt; m.rotation.y += d.rs[1] * dt; m.rotation.z += d.rs[2] * dt;
        m.scale.setScalar(Math.max(0.0001, d.sc * d.mul * P3.smooth(0, 1, cur.n - i)));
      });
    }
    if (anything) renderer.render(scene, camera); else renderer.clear();
  })();

  // Yükleme: önce gezgin (küçük → büyük doku), sonra yan paketler, sonra hikâye ürünleri
  getTex(STORY[0], 'sm').then(() => {
    T.ready = true; T.holder.visible = true;
    gsap.from(T.pouch.root.position, { z: -8, duration: 1.6, ease: 'power3.out' });
    gsap.from(ctl, { rot: -Math.PI * 2, duration: 2, ease: 'power3.out' });
    getTex(STORY[0], 'lg');
    statics.forEach((s, i) => getTex(s.key, 'sm').then(v => {
      s.pouch.setTextures(v.f, v.b); s.ready = true;
      gsap.from(s.pouch.root.position, { y: -6, duration: 1.3, delay: 0.15 + Math.abs(i - 1.5) * 0.12, ease: 'power3.out' });
    }));
    STORY.slice(1).forEach((k, i) => setTimeout(() => getTex(k, 'lg'), 800 + i * 350));
  });
})();
