/* ==========================================================
   FRUWY — Anasayfa v4
   Tek parça sahne: tek bir 3D paket sabit tuvalde durur ve
   sayfadaki "slot" yer tutucularının arasında süzülür.
   Seçili ürün tüm sayfanın rengini belirler.
   ========================================================== */
(() => {
  'use strict';
  const P3 = window.Pouch3D;
  const PRODUCTS = window.FRUWY_PRODUCTS;
  const N = PRODUCTS.length;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const lerp = (a, b, t) => a + (b - a) * t;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const isTouch = matchMedia('(hover: none)').matches;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const byKey = Object.fromEntries(PRODUCTS.map((p, i) => [p.key, i]));
  const webgl = (() => { try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { return false; } })();
  const pad2 = (n) => String(n).padStart(2, '0');

  /* ---------- Renk yardımcıları ---------- */
  const hex = (h) => { h = h.replace('#', ''); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const mix = (a, b, t) => '#' + hex(a).map((v, i) => Math.round(v + (hex(b)[i] - v) * t).toString(16).padStart(2, '0')).join('');

  /* ---------- Sayfa teması: seçili ürünün rengi ---------- */
  function theme(p) {
    const c = p.color, st = document.documentElement.style;
    st.setProperty('--c1', mix(c, '#ffffff', 0.8));
    st.setProperty('--c2', mix(c, '#ffffff', 0.56));
    st.setProperty('--word', mix(c, '#ffffff', 0.86));
    st.setProperty('--accent', mix(c, '#1b1430', 0.42));
    $('#themeColor').content = mix(c, '#ffffff', 0.56);
  }

  /* ---------- Header, menü, belirme ---------- */
  const hdr = $('#hdr'), nav = $('#nav');
  let lastY = scrollY;
  const onScroll = () => {
    const y = scrollY;
    hdr.classList.toggle('is-scrolled', y > 40);
    if (y > 320 && y > lastY + 4 && !nav.classList.contains('is-open')) hdr.classList.add('is-hidden');
    else if (y < lastY - 4 || y <= 320) hdr.classList.remove('is-hidden');
    lastY = y;
  };
  addEventListener('scroll', onScroll, { passive: true }); onScroll();
  $('#burger').addEventListener('click', () => nav.classList.toggle('is-open'));
  $$('a', nav).forEach(a => a.addEventListener('click', () => nav.classList.remove('is-open')));
  const navIO = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    $$('a', nav).forEach(a => a.classList.toggle('is-active', a.getAttribute('href') === '#' + e.target.id));
  }), { rootMargin: '-45% 0px -50% 0px' });
  ['hero', 'hakkimizda', 'uretim', 'urunler', 'iletisim'].forEach(id => navIO.observe(document.getElementById(id)));

  const rvIO = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    const sib = [...e.target.parentElement.children].filter(el => el.classList.contains('rv'));
    e.target.style.transitionDelay = Math.min(sib.indexOf(e.target), 6) * 70 + 'ms';
    e.target.classList.add('is-in'); rvIO.unobserve(e.target);
  }), { threshold: 0.12 });
  $$('.rv').forEach(el => rvIO.observe(el));

  /* ---------- İçerik: ray, galeri, bant ---------- */
  $('#rail').innerHTML = PRODUCTS.map((p, i) => `
    <button data-i="${i}" data-cat="${p.cat}" aria-label="${p.name}">
      <img src="assets/img/thumb/${p.key}.webp" alt="" loading="lazy"><span>${p.name}</span>
    </button>`).join('');
  const railBtns = $$('#rail button');

  $('#gal').innerHTML = window.FRUWY_GALLERY.map(([k, n], i) => `
    <figure data-key="${k}">
      <div class="ph"><img src="assets/img/gallery/${k}.webp" alt="Fruwy ${n}" loading="lazy"></div>
      <figcaption><span>${n}</span><em>${pad2(i + 1)}</em></figcaption>
    </figure>`).join('');

  const badges = ['%100 Doğal Meyve', 'Katkısız İçerik', 'Sağlıklı Atıştırmalık', 'Vegan Dostu', 'Gluten İçermez', 'Sadef Gıda Güvencesi'];
  const mq = badges.map(b => `<span>${b}</span>`).join('');
  $('#mq').innerHTML = mq + mq;

  /* ---------- Hero yazısı ve bilgi alanları ---------- */
  const word = $('#hWord');
  function fitWord() {
    const sp = word.firstElementChild; if (!sp) return;
    word.style.fontSize = '';
    const max = innerWidth * 0.97, w = sp.offsetWidth;
    if (w > max) word.style.fontSize = parseFloat(getComputedStyle(word).fontSize) * max / w + 'px';
  }
  function setWord(t) { word.innerHTML = `<span>${t}</span>`; fitWord(); }
  addEventListener('resize', fitWord);

  function setHero(p, i, animate) {
    const apply = () => {
      $('#hIdx').textContent = pad2(i + 1);
      $('#hName').textContent = p.name;
      $('#hMeta').textContent = `Net ${p.net} g · ${p.cat === 'sebze' ? 'Sebze' : 'Meyve'}`;
    };
    if (!animate || !window.gsap) { apply(); setWord(p.en); return; }
    gsap.to(['#hIdx', '#hName', '#hMeta'], { opacity: 0, y: -10, duration: 0.25, stagger: 0.03, ease: 'power2.in', onComplete: () => {
      apply(); gsap.fromTo(['#hIdx', '#hName', '#hMeta'], { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.6, stagger: 0.05, ease: 'power3.out' });
    } });
    gsap.to(word, { opacity: 0, duration: 0.35, ease: 'power2.in', onComplete: () => {
      setWord(p.en); gsap.fromTo(word, { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 1, ease: 'power3.out' });
    } });
  }

  function setShop(p, animate) {
    const apply = () => {
      $('#vCat').textContent = (p.cat === 'sebze' ? 'Sebze' : 'Meyve') + ' · Freeze Dried';
      $('#vName').textContent = p.name;
      $('#vEn').textContent = p.en;
      $('#vDesc').textContent = p.desc;
      $('#vNet').textContent = p.net + ' g';
      $('#vIng').textContent = '%100 ' + p.name.toLocaleLowerCase('tr');
      $('#vWeight').textContent = p.net;
      $('#vLink').href = `https://fruwy.com/urunlerimiz/${p.slug}/`;
    };
    if (!animate || !window.gsap) return apply();
    const els = ['#vName', '#vEn', '#vDesc', '#vSpecs', '#vTags'];
    gsap.to(els, { opacity: 0, y: -14, duration: 0.25, stagger: 0.03, ease: 'power2.in', onComplete: () => {
      apply(); gsap.fromTo(els, { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.65, stagger: 0.05, ease: 'power3.out' });
    } });
    gsap.fromTo('.shop__weight', { scale: 0.7, rotate: -40 }, { scale: 1, rotate: -10, duration: 0.9, ease: 'back.out(2)' });
  }

  function setRail(i) {
    railBtns.forEach((b, k) => b.classList.toggle('is-active', k === i));
    const b = railBtns[i], r = $('#rail');
    if (b && !b.hidden) r.scrollTo({ left: b.offsetLeft - r.clientWidth / 2 + b.offsetWidth / 2, behavior: 'smooth' });
  }

  /* ---------- Filtre sekmeleri ---------- */
  const visibleIdx = () => railBtns.filter(b => !b.hidden).map(b => +b.dataset.i);
  $$('#tabs button').forEach(b => b.addEventListener('click', () => {
    $$('#tabs button').forEach(x => x.classList.toggle('is-active', x === b));
    const f = b.dataset.filter;
    railBtns.forEach(t => { t.hidden = !(f === 'all' || t.dataset.cat === f); });
    const vis = visibleIdx();
    if (!vis.includes(state.i)) select(vis[0]);
  }));
  railBtns.forEach(b => b.addEventListener('click', () => select(+b.dataset.i)));
  $$('[data-pick]').forEach(a => a.addEventListener('click', () => { const i = byKey[a.dataset.pick]; if (i !== undefined) select(i); }));
  $$('#gal figure').forEach(f => f.addEventListener('click', () => { select(byKey[f.dataset.key]); $('#urunler').scrollIntoView({ behavior: 'smooth' }); }));

  /* ---------- Galeri: dikey kaydırma → yatay akış ---------- */
  const gal = $('#galeri'), track = $('#gal');
  let galExtra = 0;
  function galSize() {
    if (innerWidth <= 900) { gal.style.height = ''; track.style.transform = ''; galExtra = 0; return; }
    track.style.transform = '';
    galExtra = Math.max(0, track.scrollWidth - track.clientWidth + parseFloat(getComputedStyle(track).paddingLeft));
    gal.style.height = innerHeight + galExtra + 'px';
  }
  function galScroll() {
    if (!galExtra) return;
    const r = gal.getBoundingClientRect();
    const t = clamp(-r.top / (r.height - innerHeight));
    track.style.transform = `translate3d(${-t * galExtra}px,0,0)`;
  }
  addEventListener('resize', galSize); addEventListener('load', galSize); galSize();
  addEventListener('scroll', galScroll, { passive: true });

  /* ==========================================================
     3D SAHNE
     ========================================================== */
  const state = { i: 0, busy: false, queued: null };
  let scene3d = null;

  function select(i) {
    if (i === undefined || i === state.i && !state.busy) return;
    if (state.busy) { state.queued = i; return; }
    const prev = state.i; state.i = i;
    const p = PRODUCTS[i];
    theme(p); setHero(p, i, true); setShop(p, true); setRail(i);
    if (!scene3d) return;
    state.busy = true;
    scene3d.show(i, i > prev || (prev === N - 1 && i === 0) ? 1 : -1).then(() => {
      state.busy = false;
      if (state.queued !== null && state.queued !== state.i) { const q = state.queued; state.queued = null; select(q); } else state.queued = null;
    });
  }
  const step = (d, list) => { const vis = list || [...Array(N).keys()]; const k = vis.indexOf(state.i); select(vis[(k + d + vis.length) % vis.length]); };
  $('#hPrev').addEventListener('click', () => { step(-1); heroIdle = performance.now(); });
  $('#hNext').addEventListener('click', () => { step(1); heroIdle = performance.now(); });
  $('#vPrev').addEventListener('click', () => step(-1, visibleIdx()));
  $('#vNext').addEventListener('click', () => step(1, visibleIdx()));

  // İlk durum
  theme(PRODUCTS[0]); setHero(PRODUCTS[0], 0, false); setShop(PRODUCTS[0], false); railBtns[0].classList.add('is-active');

  // Otomatik ürün değişimi (yalnızca hero görünürken)
  let heroIdle = performance.now(), heroHover = false;
  $('.slot--hero').addEventListener('pointerenter', () => { heroHover = true; });
  $('.slot--hero').addEventListener('pointerleave', () => { heroHover = false; });
  setInterval(() => {
    if (reduce || document.hidden || heroHover || scrollY > innerHeight * 0.35) { heroIdle = performance.now(); return; }
    if (performance.now() - heroIdle > 6500) { heroIdle = performance.now(); step(1); }
  }, 250);

  if (!webgl) {
    // WebGL yoksa: slotlara ürün görseli
    const imgs = $$('[data-slot]').map(s => { const im = document.createElement('img'); im.style.cssText = 'width:100%;height:100%;object-fit:contain'; s.appendChild(im); return im; });
    const upd = () => imgs.forEach(im => { im.src = `assets/img/thumb/${PRODUCTS[state.i].key}-lg.webp`; });
    upd(); const _sel = select; scene3d = { show: () => { upd(); return Promise.resolve(); } };
    return;
  }

  scene3d = (function createScene() {
    const canvas = $('#scene');
    const renderer = P3.createRenderer(canvas);
    renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75));
    const env = P3.studioEnv(renderer);
    const scene = new THREE.Scene(); P3.addLights(scene);
    const FOV = 22, D = 34;
    const camera = new THREE.PerspectiveCamera(FOV, 1, 0.1, 200); camera.position.set(0, 0, D);
    const HW = 2 * D * Math.tan(THREE.MathUtils.degToRad(FOV / 2));   // z=0 düzleminde görünen yükseklik

    const holder = new THREE.Group(); scene.add(holder);
    const pouch = P3.createPouch(P3.pouchGeometry(1), env);
    holder.add(pouch.root);
    const shadow = P3.shadowMesh(4.6, 1.3, 0.2); shadow.rotation.x = -Math.PI / 2 + 0.22; shadow.position.set(0, -P3.PH / 2 - 0.5, -0.2); holder.add(shadow);
    holder.visible = false;

    // Paketin etrafında derinlikte duran freeze-dry parçalar (paket birimiyle)
    const kit = P3.pieceKit(env, renderer.capabilities.getMaxAnisotropy());
    const SLOTS = [
      [-3.5, 1.9, 1.6, 1.15], [3.3, 2.3, 1.1, 1.05], [-2.5, 3.1, -2.2, 0.9], [3.0, -0.5, 2.8, 1.2],
      [-3.9, -0.4, -1.4, 1.0], [3.9, 1.0, -2.6, 0.9], [1.8, 3.4, -1.2, 0.85], [-4.7, 2.7, -3.2, 0.85],
      [-2.3, -1.7, 3.2, 1.25], [4.5, -1.9, -0.6, 1.0], [1.0, -2.8, 3.4, 1.15], [-1.5, -3.0, 1.9, 1.0],
    ];
    const pieces = SLOTS.map(([x, y, z, sc], i) => {
      const m = new THREE.Mesh(kit.geo.segment, kit.mat.segment);
      m.userData = { x, y, z, sc, ph: i * 1.7, mul: 0, rs: [0.22 + (i % 4) * 0.05, 0.3 - (i % 3) * 0.06, 0.1 + (i % 2) * 0.08] };
      m.rotation.set(i, i * 2.1, i * 0.6); holder.add(m); return m;
    });
    function setPieces(p, animate) {
      pieces.forEach((m, i) => {
        const t = p.pieces[i % p.pieces.length];
        gsap.killTweensOf(m.userData);
        if (!animate) { m.geometry = kit.geo[t]; m.material = kit.mat[t]; gsap.to(m.userData, { mul: 1, duration: 1.2, delay: 0.3 + i * 0.05, ease: 'back.out(1.8)' }); return; }
        gsap.to(m.userData, { mul: 0, duration: 0.3, delay: i * 0.025, ease: 'power2.in', onComplete: () => {
          m.geometry = kit.geo[t]; m.material = kit.mat[t];
          gsap.to(m.userData, { mul: 1, duration: 0.9, ease: 'back.out(2)' });
        } });
      });
    }

    // Dokular
    const texCache = {};
    const getTex = (i) => {
      const p = PRODUCTS[i];
      return texCache[p.key] || (texCache[p.key] = Promise.all([P3.getImage(p.key, 'lg'), P3.logoReady, document.fonts ? document.fonts.ready : null])
        .then(([img]) => ({ f: P3.texFromImage(img, renderer), b: P3.backTexture(img, p, renderer) })));
    };
    const preload = (i) => [1, -1, 2].forEach((d, k) => setTimeout(() => getTex((i + d + N) % N), 500 + k * 400));

    // Slotlar
    const slots = $$('[data-slot]').map(el => ({ el, ry: +el.dataset.ry || 0, rz: +el.dataset.rz || 0, sp: +el.dataset.spread || 1, n: el.dataset.n !== undefined ? +el.dataset.n : 12 }));
    const cur = { x: 0, y: 0, h: 0, ry: 0, rz: 0, sp: 1, n: 12 }; let snapped = false;
    function target() {
      const mid = innerHeight / 2;
      const R = slots.map(s => { const r = s.el.getBoundingClientRect(); return { s, x: r.left + r.width / 2, y: r.top + r.height / 2, h: r.height }; });
      const k = R.findIndex(r => r.y > mid);
      let A, B, t = 0;
      if (k === -1) A = B = R[R.length - 1];
      else if (k === 0) A = B = R[0];
      else { A = R[k - 1]; B = R[k]; t = P3.smooth(0.2, 0.8, (mid - A.y) / (B.y - A.y)); }
      return { x: lerp(A.x, B.x, t), y: lerp(A.y, B.y, t), h: lerp(A.h, B.h, t), ry: lerp(A.s.ry, B.s.ry, t), rz: lerp(A.s.rz, B.s.rz, t), sp: lerp(A.s.sp, B.s.sp, t), n: lerp(A.s.n, B.s.n, t) };
    }

    // Etkileşim: fare paralaksı + sürükleyerek çevirme
    const ctl = { rot: 0, vel: 0, base: 0, spin: 0, drag: null, lastX: 0, moved: 0, idleT: 0 };
    const mouse = { x: 0, y: 0, sx: 0, sy: 0 };
    addEventListener('pointermove', e => { mouse.x = e.clientX / innerWidth * 2 - 1; mouse.y = -(e.clientY / innerHeight * 2 - 1); }, { passive: true });
    slots.filter(s => 'drag' in s.el.dataset).forEach(({ el }) => {
      el.addEventListener('pointerdown', e => { ctl.drag = el; ctl.lastX = e.clientX; ctl.moved = 0; ctl.idleT = 0; el.setPointerCapture(e.pointerId); el.classList.add('is-grab'); });
      el.addEventListener('pointermove', e => { if (ctl.drag !== el) return; const dx = e.clientX - ctl.lastX; ctl.lastX = e.clientX; ctl.moved += Math.abs(dx); ctl.vel = dx * 0.012; ctl.rot += ctl.vel; ctl.idleT = 0; });
      const up = () => {
        if (ctl.drag !== el) return; ctl.drag = null; el.classList.remove('is-grab');
        if (ctl.moved < 5 && el.dataset.go) $(el.dataset.go).scrollIntoView({ behavior: 'smooth' });
      };
      el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
    });
    $('#vFlip').addEventListener('click', () => {
      ctl.idleT = 0;
      const back = Math.round(ctl.base / Math.PI) % 2 === 0;
      gsap.to(ctl, { base: ctl.base + Math.PI, duration: 1.1, ease: 'power3.inOut' });
      $('#vFlip').textContent = back ? 'Önünü gör' : 'Arkasını gör';
    });

    function resize() {
      const w = canvas.clientWidth, h = canvas.clientHeight;
      renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
    }
    addEventListener('resize', resize); resize();

    const clock = new THREE.Clock();
    (function loop() {
      requestAnimationFrame(loop);
      const dt = Math.min(clock.getDelta(), 0.05), t = clock.elapsedTime;
      if (document.hidden || !holder.visible) return;
      const T = target();
      const k = snapped ? 1 - Math.pow(0.0006, dt) : 1; snapped = true;
      for (const key in T) cur[key] = lerp(cur[key], T[key], k);

      const cw = canvas.clientWidth, ch = canvas.clientHeight, u = HW / ch;
      holder.position.set((cur.x - cw / 2) * u, -(cur.y - ch / 2) * u, 0);
      holder.scale.setScalar(Math.max(0.0001, cur.h * u / P3.PH));
      const onScreen = cur.x > -cw * 0.4 && cur.x < cw * 1.4 && cur.y > -ch * 0.6 && cur.y < ch * 1.6;

      mouse.sx = lerp(mouse.sx, isTouch ? 0 : mouse.x, 0.05); mouse.sy = lerp(mouse.sy, isTouch ? 0 : mouse.y, 0.05);
      ctl.idleT += dt;
      if (!ctl.drag) { ctl.vel *= 0.93; ctl.rot += ctl.vel; if (ctl.idleT > 2.5) ctl.rot = lerp(ctl.rot, Math.round(ctl.rot / (Math.PI * 2)) * Math.PI * 2, 0.03); }
      const sway = Math.sin(t * 0.55) * 0.16;
      pouch.spinner.rotation.y = cur.ry + ctl.base + ctl.rot + mouse.sx * 0.28 + sway;
      pouch.spinner.rotation.x = -mouse.sy * 0.08;
      pouch.spinner.rotation.z = cur.rz;
      pouch.root.rotation.y = ctl.spin;
      pouch.root.position.y = Math.sin(t * 1.05) * 0.07;

      pieces.forEach((m, i) => {
        const d = m.userData, depth = 1 + d.z * 0.18;
        m.position.set(d.x * cur.sp + mouse.sx * 0.35 * depth, d.y * (0.75 + cur.sp * 0.25) + Math.sin(t * 0.8 + d.ph) * 0.16 + mouse.sy * 0.25 * depth, d.z);
        m.rotation.x += d.rs[0] * dt; m.rotation.y += d.rs[1] * dt; m.rotation.z += d.rs[2] * dt;
        m.scale.setScalar(Math.max(0.0001, d.sc * d.mul * P3.smooth(0, 1, cur.n - i)));
      });
      if (onScreen) renderer.render(scene, camera); else renderer.clear();
    })();

    // İlk ürün: önce küçük doku, sonra yüksek çözünürlük
    Promise.all([P3.getImage(PRODUCTS[0].key, 'sm'), P3.logoReady]).then(([img]) => {
      pouch.setTextures(P3.texFromImage(img, renderer), P3.backTexture(img, PRODUCTS[0], renderer));
      holder.visible = true; setPieces(PRODUCTS[0], false);
      gsap.from(pouch.root.position, { z: -6, duration: 1.6, ease: 'power3.out' });
      gsap.from(ctl, { spin: -Math.PI * 1.5, duration: 1.8, ease: 'power3.out' });
      getTex(0).then(tx => { if (state.i === 0) pouch.setTextures(tx.f, tx.b); preload(0); });
    });

    return {
      show(i, dir) {
        setPieces(PRODUCTS[i], true);
        return getTex(i).then(tx => new Promise(res => {
          let swapped = false; const o = { v: 0 };
          gsap.to(o, { v: 1, duration: 1.1, ease: 'power3.inOut',
            onUpdate: () => { ctl.spin = o.v * Math.PI * 2 * dir; if (!swapped && o.v > 0.25) { swapped = true; pouch.setTextures(tx.f, tx.b); } },
            onComplete: () => { ctl.spin = 0; preload(i); res(); } });
        }));
      },
    };
  })();
})();
