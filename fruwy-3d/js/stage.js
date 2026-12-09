/* ==========================================================
   FRUWY — 3D sahne bileşeni (anasayfa hero'su + ürünler vitrini)
   Bir kutunun (container) içine kendi canvas'ını kurar.
   Paketler, kutudaki [slot] öğelerinin yerine ve boyuna oturur.
   - main: ana paket (hale + uçuşan meyve parçaları + sürükleyerek çevirme)
   - statics: yan paketler (üzerine gelince hafif yükselir)
   - show(key): paket bir tur dönerek yeni ürüne dönüşür
   Sayfa kaydırmasıyla hiçbir şey hareket etmez.
   ========================================================== */
window.FruwyStage = (container, opts = {}) => {
  const P3 = window.Pouch3D, byKey = window.FRUWY_UI.byKey;
  const lerp = (a, b, t) => a + (b - a) * t;
  const isTouch = matchMedia('(hover: none)').matches;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const webgl = (() => { try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { return false; } })();

  const mainEl = opts.main || null, staticEls = opts.statics || [];
  let key = opts.key || (mainEl && mainEl.dataset.key);

  /* ---------- WebGL yoksa: düz görsel ---------- */
  if (!webgl || !window.THREE) {
    const put = (el, k) => { if (!el) return; let im = el.querySelector('img'); if (!im) { im = document.createElement('img'); im.style.cssText = 'width:100%;height:100%;object-fit:contain;filter:drop-shadow(0 30px 30px rgba(0,0,0,.25))'; el.appendChild(im); } im.src = `assets/img/thumb/${k}-lg.webp`; };
    put(mainEl, key); staticEls.forEach(el => put(el, el.dataset.key));
    return { show(k) { key = k; put(mainEl, k); return Promise.resolve(); }, flip() {}, get key() { return key; } };
  }

  /* ---------- Renderer / kamera ---------- */
  const canvas = document.createElement('canvas');
  canvas.className = 'stage__canvas'; canvas.setAttribute('aria-hidden', 'true');
  container.prepend(canvas);
  const renderer = P3.createRenderer(canvas);
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75));
  const env = P3.studioEnv(renderer);
  const scene = new THREE.Scene(); P3.addLights(scene);
  const FOV = 22, D = 34;
  const camera = new THREE.PerspectiveCamera(FOV, 1, 0.1, 200); camera.position.set(0, 0, D);
  const HW = 2 * D * Math.tan(THREE.MathUtils.degToRad(FOV / 2));

  // Paketin arkasındaki beyaz hale: paket renkli zeminden ayrışsın
  const haloMat = (() => {
    const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d');
    const g = x.createRadialGradient(256, 256, 0, 256, 256, 256);
    g.addColorStop(0, 'rgba(255,255,255,.95)'); g.addColorStop(0.45, 'rgba(255,255,255,.66)'); g.addColorStop(0.7, 'rgba(255,255,255,.16)'); g.addColorStop(1, 'rgba(255,255,255,0)');
    x.fillStyle = g; x.fillRect(0, 0, 512, 512);
    x.strokeStyle = 'rgba(255,255,255,.95)'; x.lineWidth = 5; x.setLineDash([18, 16]); x.beginPath(); x.arc(256, 256, 236, 0, Math.PI * 2); x.stroke();
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    return new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false });
  })();

  function makeHolder(geo, halo) {
    const holder = new THREE.Group(); scene.add(holder);
    const pouch = P3.createPouch(geo, env); holder.add(pouch.root);
    const sh = P3.shadowMesh(4.6, 1.3, 0.26); sh.rotation.x = -Math.PI / 2 + 0.22; sh.position.set(0, -P3.PH / 2 - 0.5, -0.2); holder.add(sh);
    let h = null;
    if (halo) { h = new THREE.Mesh(new THREE.PlaneGeometry(P3.PH * 1.32, P3.PH * 1.32), haloMat); h.position.set(0, 0.1, -2.2); holder.add(h); }
    holder.visible = false;
    return { holder, pouch, halo: h };
  }

  /* ---------- Dokular ---------- */
  const tex = {};
  const getTex = (k, size) => {
    const id = size + k;
    return tex[id] || (tex[id] = Promise.all([P3.getImage(k, size), P3.logoReady, document.fonts ? document.fonts.ready : null])
      .then(([img]) => { const v = { f: P3.texFromImage(img, renderer), b: P3.backTexture(img, byKey[k], renderer) }; tex[id].v = v; return v; }));
  };
  const best = (k) => (tex['lg' + k] && tex['lg' + k].v) || (tex['sm' + k] && tex['sm' + k].v) || null;
  // önce elde olanı (küçük doku) ver, büyüğü gelince yükselt
  const fastTex = (k) => best(k) ? Promise.resolve(best(k)) : Promise.race([getTex(k, 'lg'), getTex(k, 'sm')]);

  /* ---------- Ana paket + parçalar ---------- */
  const M = mainEl ? makeHolder(P3.pouchGeometry(1), opts.halo !== false) : null;
  const kit = M ? P3.pieceKit(env, renderer.capabilities.getMaxAnisotropy()) : null;
  const spread = opts.spread || 1, nPieces = opts.pieces === undefined ? 10 : opts.pieces;
  const SL = [
    [-3.5, 1.9, 1.6, 1.15], [3.3, 2.3, 1.1, 1.05], [-2.5, 3.1, -2.2, 0.9], [3.0, -0.5, 2.8, 1.2],
    [-3.9, -0.4, -1.4, 1.0], [3.9, 1.0, -2.6, 0.9], [1.8, 3.4, -1.2, 0.85], [-4.7, 2.7, -3.2, 0.85],
    [-2.3, -1.7, 3.2, 1.25], [4.5, -1.9, -0.6, 1.0], [1.0, -2.8, 3.4, 1.15], [-1.5, -3.0, 1.9, 1.0],
  ].slice(0, nPieces);
  const pieces = M ? SL.map(([x, y, z, sc], i) => {
    const m = new THREE.Mesh(kit.geo.segment, kit.mat.segment);
    m.userData = { x, y, z, sc, ph: i * 1.7, mul: 0, rs: [0.22 + (i % 4) * 0.05, 0.3 - (i % 3) * 0.06, 0.1 + (i % 2) * 0.08] };
    m.rotation.set(i, i * 2.1, i * 0.6); M.holder.add(m); return m;
  }) : [];
  function setPieces(p, instant) {
    pieces.forEach((m, i) => {
      const t = p.pieces[i % p.pieces.length];
      gsap.killTweensOf(m.userData);
      if (instant) { m.geometry = kit.geo[t]; m.material = kit.mat[t]; gsap.to(m.userData, { mul: 1, duration: 1.1, delay: 0.3 + i * 0.05, ease: 'back.out(1.8)' }); return; }
      gsap.to(m.userData, { mul: 0, duration: 0.2, delay: i * 0.015, ease: 'power2.in', onComplete: () => {
        m.geometry = kit.geo[t]; m.material = kit.mat[t];
        gsap.to(m.userData, { mul: 1, duration: 0.8, ease: 'back.out(2.2)' });
      } });
    });
  }

  /* ---------- Yan paketler ---------- */
  const geoSm = staticEls.length ? P3.pouchGeometry(0.6) : null;
  const statics = staticEls.map((el, i) => {
    const s = { el, key: el.dataset.key, ry: +el.dataset.ry || 0, hover: 0, isHover: false, i, ...makeHolder(geoSm, false) };
    el.addEventListener('pointerenter', () => { s.isHover = true; }); el.addEventListener('pointerleave', () => { s.isHover = false; });
    return s;
  });

  /* ---------- Etkileşim: sürükleyerek çevirme + fare ---------- */
  const ctl = { rot: 0, vel: 0, drag: false, lastX: 0, moved: 0, idle: 0, back: 0, spin: 0 };
  const mouse = { x: 0, y: 0, sx: 0, sy: 0 };
  addEventListener('pointermove', e => { mouse.x = e.clientX / innerWidth * 2 - 1; mouse.y = -(e.clientY / innerHeight * 2 - 1); }, { passive: true });
  if (mainEl) {
    mainEl.addEventListener('pointerdown', e => { ctl.drag = true; ctl.lastX = e.clientX; ctl.moved = 0; ctl.idle = 0; mainEl._dragged = false; mainEl.setPointerCapture(e.pointerId); mainEl.classList.add('is-grab'); });
    mainEl.addEventListener('pointermove', e => { if (!ctl.drag) return; const dx = e.clientX - ctl.lastX; ctl.lastX = e.clientX; ctl.moved += Math.abs(dx); ctl.vel = dx * 0.012; ctl.rot += ctl.vel; ctl.idle = 0; if (ctl.moved > 6) mainEl._dragged = true; });
    const up = () => { if (!ctl.drag) return; ctl.drag = false; mainEl.classList.remove('is-grab'); setTimeout(() => { mainEl._dragged = false; }, 0); };
    mainEl.addEventListener('pointerup', up); mainEl.addEventListener('pointercancel', up);
  }

  /* ---------- Boyut ve görünürlük ---------- */
  let visible = true;
  function resize() { const w = container.clientWidth, h = container.clientHeight; if (!w || !h) return; renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); }
  new ResizeObserver(resize).observe(container); resize();
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; }, { rootMargin: '80px' }).observe(container);

  const place = (holder, r, cr, u) => {
    holder.position.set((r.left + r.width / 2 - cr.left - cr.width / 2) * u, -(r.top + r.height / 2 - cr.top - cr.height / 2) * u, 0);
    holder.scale.setScalar(Math.max(0.0001, r.height * u / P3.PH));
  };

  /* ---------- Döngü ---------- */
  const clock = new THREE.Clock();
  (function loop() {
    requestAnimationFrame(loop);
    const dt = Math.min(clock.getDelta(), 0.05), t = clock.elapsedTime;
    if (!visible || document.hidden) return;
    const cr = container.getBoundingClientRect(), u = HW / cr.height;
    mouse.sx = lerp(mouse.sx, isTouch ? 0 : mouse.x, 0.05); mouse.sy = lerp(mouse.sy, isTouch ? 0 : mouse.y, 0.05);

    statics.forEach(s => {
      if (!s.ready) return;
      const r = s.el.getBoundingClientRect();
      s.holder.visible = r.width > 0; if (!s.holder.visible) return;
      place(s.holder, r, cr, u);
      s.hover = lerp(s.hover, s.isHover ? 1 : 0, 0.12);
      s.holder.position.y += Math.sin(t * 0.9 + s.i * 1.4) * 0.05 * s.holder.scale.x + s.hover * 0.35 * s.holder.scale.x;
      s.pouch.spinner.rotation.y = lerp(s.ry, 0, s.hover) + mouse.sx * 0.18;
      s.pouch.spinner.rotation.x = -mouse.sy * 0.05;
    });

    if (M && M.ready) {
      const r = mainEl.getBoundingClientRect();
      place(M.holder, r, cr, u);
      ctl.idle += dt;
      if (!ctl.drag) {
        ctl.vel *= Math.pow(0.02, dt); ctl.rot += ctl.vel * dt * 60;
        // bir süre dokunulmazsa ön (veya "arkasını gör" ile arka) yüze yumuşakça döner
        if (ctl.idle > 2.5) { const F = Math.round((ctl.rot - ctl.back) / (Math.PI * 2)) * Math.PI * 2 + ctl.back; ctl.rot = lerp(ctl.rot, F, 1 - Math.pow(0.15, dt)); }
      }
      const ry = mainEl.dataset.ry ? +mainEl.dataset.ry : 0;
      M.pouch.spinner.rotation.y = ry + ctl.rot + mouse.sx * 0.26 + (reduce ? 0 : Math.sin(t * 0.55) * 0.12);
      M.pouch.spinner.rotation.x = -mouse.sy * 0.07;
      M.pouch.root.rotation.y = ctl.spin;
      M.pouch.root.position.y = reduce ? 0 : Math.sin(t * 1.05) * 0.07;
      if (M.halo) { M.halo.rotation.z = t * 0.1; M.halo.scale.setScalar(1 + Math.sin(t * 1.3) * 0.025); }
      pieces.forEach(m => {
        const d = m.userData, depth = 1 + d.z * 0.18;
        m.position.set(d.x * spread + mouse.sx * 0.35 * depth, d.y * (0.75 + spread * 0.25) + Math.sin(t * 0.8 + d.ph) * 0.16 + mouse.sy * 0.25 * depth, d.z);
        m.rotation.x += d.rs[0] * dt; m.rotation.y += d.rs[1] * dt; m.rotation.z += d.rs[2] * dt;
        m.scale.setScalar(Math.max(0.0001, d.sc * d.mul));
      });
    }
    renderer.render(scene, camera);
  })();

  /* ---------- Yükleme ---------- */
  let shown = null;
  const apply = (k, v) => { M.pouch.setTextures(v.f, v.b); shown = k; };
  const upgrade = (k) => getTex(k, 'lg').then(v => { if (key === k && M) apply(k, v); });
  if (M && key) {
    fastTex(key).then(v => {
      apply(key, v); M.ready = true; M.holder.visible = true;
      gsap.from(M.pouch.root.position, { z: -8, duration: 1.6, ease: 'power3.out' });
      gsap.from(ctl, { rot: -Math.PI * 2, duration: 2, ease: 'power3.out' });
      setPieces(byKey[key], true); upgrade(key);
      opts.onReady && opts.onReady();
    });
  }
  statics.forEach((s, i) => getTex(s.key, 'sm').then(v => {
    s.pouch.setTextures(v.f, v.b); s.ready = true; s.holder.visible = true;
    gsap.from(s.pouch.root.position, { y: -6, duration: 1.3, delay: 0.15 + Math.abs(i - 1.5) * 0.12, ease: 'power3.out' });
  }));

  /* ---------- Ürün değiştirme: bir tur dönerek ---------- */
  let busy = null;
  function show(k, dir = 1) {
    if (!M || !byKey[k]) return Promise.resolve();
    key = k;
    const go = fastTex(k).then(v => {
      if (key !== k) return;
      if (busy) busy.kill();
      ctl.back = 0; ctl.idle = 3;
      let swapped = false;
      const st = { p: 0 };
      if (reduce) { apply(k, v); setPieces(byKey[k]); upgrade(k); return; }
      busy = gsap.to(st, {
        p: 1, duration: 1.15, ease: 'power2.inOut',
        onUpdate: () => {
          ctl.spin = st.p * Math.PI * 2 * dir;
          // paket yan döndüğü anda (çeyrek tur) yeni ürüne geçer
          if (!swapped && st.p > 0.25) { swapped = true; apply(k, best(k) || v); setPieces(byKey[k]); upgrade(k); }
        },
        onComplete: () => { ctl.spin = 0; busy = null; },
      });
    });
    return go;
  }
  // arka yüzü göster / ön yüze dön
  function flip() { ctl.back = ctl.back ? 0 : Math.PI; ctl.idle = 3; return !!ctl.back; }
  // sırada açılacak ürünleri arkadan yükle
  function preload(keys) { keys.forEach((k, i) => setTimeout(() => getTex(k, 'lg'), 600 + i * 300)); }

  return { show, flip, preload, get key() { return key; } };
};
