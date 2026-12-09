/* ==========================================================
   FRUWY — Anasayfa v3
   Hero: 3D podyum karuseli · Vitrin: ürüne özel temalı 3D görüntüleyici
   ========================================================== */
(() => {
  'use strict';
  const P3 = window.Pouch3D;
  const PRODUCTS = window.FRUWY_PRODUCTS;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const lerp = (a, b, t) => a + (b - a) * t;
  const isTouch = matchMedia('(hover: none)').matches;
  const byKey = Object.fromEntries(PRODUCTS.map((p, i) => [p.key, i]));
  const webgl = (() => { try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { return false; } })();

  /* --------------------------------------------------------
     Genel arayüz (menü, görünürken belirme, galeri, bant)
  -------------------------------------------------------- */
  const header = $('#header');
  let lastY = window.scrollY;
  const onScroll = () => {
    const y = window.scrollY;
    header.classList.toggle('is-scrolled', y > 30);
    header.classList.toggle('is-hidden', y > 240 && y > lastY + 2 && !$('#nav').classList.contains('is-open'));
    if (y < lastY - 2) header.classList.remove('is-hidden');
    lastY = y;
  };
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();
  $('#burger').addEventListener('click', () => $('#nav').classList.toggle('is-open'));
  $$('#nav a').forEach(a => a.addEventListener('click', () => $('#nav').classList.remove('is-open')));
  // menüde etkin bölüm
  const navMap = { top: '#top', hero: '#top', urunler: '#urunler', uretim: '#uretim', iletisim: '#iletisim' };
  const navIO = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    const href = navMap[e.target.id];
    $$('#nav a').forEach(a => a.classList.toggle('is-active', a.getAttribute('href') === href));
  }), { rootMargin: '-45% 0px -50% 0px' });
  ['hero', 'uretim', 'urunler', 'iletisim'].forEach(id => { const el = document.getElementById(id); if (el) navIO.observe(el); });

  const io = new IntersectionObserver((es) => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } }), { threshold: 0.15 });
  const observeFades = () => $$('.fade:not(.is-in)').forEach((el, i) => { el.style.transitionDelay = (el.closest('.prod__steps') ? (i % 8) * 60 : 0) + 'ms'; io.observe(el); });

  $('#gal').innerHTML = window.FRUWY_GALLERY.map(([k, n]) => `
    <a class="gal__item fade" href="#urunler" data-key="${k}">
      <img src="assets/img/gallery/${k}.webp" alt="Fruwy ${n}" loading="lazy">
      <span>${n}<i>→</i></span>
    </a>`).join('');
  const badges = ['%100 Doğal Meyveler', 'Katkısız İçerik', 'Sağlıklı Atıştırmalık', 'Vegan Dostu', 'Gluten İçermez', 'Sadef Gıda Güvencesi'];
  const mq = badges.map(b => `<span>${b}</span>`).join('');
  $('#mq').innerHTML = mq + mq;
  observeFades();

  /* --------------------------------------------------------
     Ürün vitrini: küçük resimler + sekmeler
  -------------------------------------------------------- */
  $('#thumbs').innerHTML = PRODUCTS.map((p, i) => `
    <button class="thumb" data-i="${i}" data-cat="${p.cat}" style="--c:${p.color}" aria-label="${p.name}">
      <span class="thumb__img"><img src="assets/img/thumb/${p.key}.webp" alt="" loading="lazy"></span>
      <span class="thumb__name">${p.name}</span>
    </button>`).join('');
  const thumbs = $$('.thumb');
  let filter = 'all';
  const visibleIdx = () => thumbs.filter(t => !t.hidden).map(t => +t.dataset.i);

  $$('#tabs button').forEach(b => b.addEventListener('click', () => {
    $$('#tabs button').forEach(x => x.classList.toggle('is-active', x === b));
    filter = b.dataset.filter;
    thumbs.forEach(t => { t.hidden = !(filter === 'all' || t.dataset.cat === filter); });
    const vis = visibleIdx();
    if (!vis.includes(viewer.index)) viewer.select(vis[0]);
  }));
  thumbs.forEach(t => t.addEventListener('click', () => viewer.select(+t.dataset.i)));

  /* --------------------------------------------------------
     ÜRÜN VİTRİNİ (3D)
  -------------------------------------------------------- */
  let viewer = null;

  $$('.gal__item').forEach(a => a.addEventListener('click', () => { const i = byKey[a.dataset.key]; if (i !== undefined) viewer.select(i); }));
  $$('[data-pick]').forEach(a => a.addEventListener('click', () => { const i = byKey[a.dataset.pick]; if (i !== undefined) viewer.select(i); }));
  if (!isTouch) $$('.gal__item').forEach(a => {
    a.addEventListener('pointermove', e => { const r = a.getBoundingClientRect(); a.style.setProperty('--ry', (((e.clientX - r.left) / r.width) - .5) * 10 + 'deg'); a.style.setProperty('--rx', -(((e.clientY - r.top) / r.height) - .5) * 10 + 'deg'); });
    a.addEventListener('pointerleave', () => { a.style.setProperty('--rx', '0deg'); a.style.setProperty('--ry', '0deg'); });
  });

  function setInfo(p, animate) {
    const els = [$('#vCat'), $('#vName'), $('#vEn'), $('#vDesc'), $('#vNet'), $('#vIng')];
    const apply = () => {
      $('#vCat').textContent = p.cat === 'sebze' ? 'Sebze' : 'Meyve';
      $('#vName').textContent = p.name;
      $('#vEn').textContent = p.en;
      $('#vDesc').textContent = p.desc;
      $('#vNet').textContent = p.net + ' g';
      $('#vIng').textContent = '%100 ' + p.name.toLocaleLowerCase('tr');
      $('#vWeight b').textContent = p.net;
      $('#vWord').textContent = p.en;
      $('#vLink').href = `https://fruwy.com/urunlerimiz/${p.slug}/`;
      $('#viewer').style.setProperty('--c', p.color);
    };
    if (!animate || !window.gsap) return apply();
    gsap.to([...els.slice(1, 4), '.specs', '.chips'], { opacity: 0, y: -12, duration: 0.22, stagger: 0.03, ease: 'power2.in', onComplete: () => {
      apply();
      gsap.fromTo([...els.slice(1, 4), '.specs', '.chips'], { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.55, stagger: 0.05, ease: 'power3.out' });
    }});
    gsap.fromTo('#vWeight', { scale: 0.6, rotate: -25 }, { scale: 1, rotate: -8, duration: 0.8, ease: 'back.out(2.2)' });
    gsap.fromTo('#vWord', { opacity: 0, x: 40 }, { opacity: 0.13, x: 0, duration: 1, ease: 'power3.out' });
  }

  // Her ürünün kendine ait arka planı (iki katman arasında yumuşak geçiş)
  function bgCSS(p) {
    const [a, b, c1, c2] = p.bg;
    return `radial-gradient(circle at 70% 48%, rgba(255,255,255,.95) 0, rgba(255,255,255,0) 30%),
            radial-gradient(circle at 92% 88%, ${c1}cc 0, ${c1}00 34%),
            radial-gradient(circle at 54% 6%, ${c2}aa 0, ${c2}00 30%),
            radial-gradient(circle at 4% 96%, ${c2}88 0, ${c2}00 36%),
            radial-gradient(circle at 8% 18%, ${c1}55 0, ${c1}00 26%),
            linear-gradient(135deg, ${a} 0%, ${b} 100%)`;
  }
  function makeTheme(A, B) {
    let front = A, back = B;
    return (p, animate) => {
      const css = bgCSS(p);
      if (!animate) { front.style.background = css; front.style.setProperty('--dot', p.bg[2]); front.style.opacity = 1; back.style.opacity = 0; return; }
      back.style.background = css; back.style.setProperty('--dot', p.bg[2]);
      back.style.opacity = 1; front.style.opacity = 0;
      [front, back] = [back, front];
    };
  }
  const setBg = makeTheme($('#vbgA'), $('#vbgB'));

  function createViewer() {
    const stage = $('#vStage'), canvas = $('#viewerCanvas'), loadingEl = $('#vLoading');
    const state = { index: 0, busy: false, queued: null };
    setInfo(PRODUCTS[0], false); setBg(PRODUCTS[0], false); thumbs[0].classList.add('is-active');

    if (!webgl) {
      stage.classList.add('no-webgl');
      const img = document.createElement('img'); img.className = 'viewer__img'; stage.prepend(img);
      img.src = `assets/img/thumb/${PRODUCTS[0].key}-lg.webp`;
      return { index: 0, select(i) { state.index = this.index = i; const p = PRODUCTS[i]; img.src = `assets/img/thumb/${p.key}-lg.webp`; setInfo(p, true); setBg(p, true); thumbs.forEach((t, k) => t.classList.toggle('is-active', k === i)); } };
    }

    const renderer = P3.createRenderer(canvas);
    const env = P3.studioEnv(renderer);
    const scene = new THREE.Scene(); P3.addLights(scene);
    const camera = new THREE.PerspectiveCamera(28, 1, 0.1, 100); camera.position.set(0, 0.2, 13);
    const pouch = P3.createPouch(P3.pouchGeometry(1), env);
    scene.add(pouch.root);
    const shadow = P3.shadowMesh(4.2, 1.2, 0.3); shadow.rotation.x = -Math.PI / 2 + 0.25; shadow.position.set(0, -P3.PH / 2 - 0.25, 0); pouch.root.add(shadow);

    // Az sayıda meyve parçası (sade)
    const kit = P3.pieceKit(env, renderer.capabilities.getMaxAnisotropy());
    const SLOTS = [[-2.7, 1.5, -1.2], [2.6, 2.0, -1.5], [-2.9, -1.3, 0.3], [2.8, -1.1, 0.5], [-1.9, -2.7, 1.1], [1.6, 2.95, -2.4], [3.2, 0.4, -2.8]];
    const pieces = SLOTS.map((s, i) => {
      const m = new THREE.Mesh(kit.geo.segment, kit.mat.segment);
      m.userData = { base: new THREE.Vector3(...s), ph: i * 1.7, sc: 0.85 + (i % 3) * 0.15, mul: 0, rs: new THREE.Vector3(.2 + i * .03, .3 - i * .02, .1) };
      m.rotation.set(i, i * 2, i * 0.5); scene.add(m); return m;
    });
    function setPieces(p, animate) {
      pieces.forEach((m, i) => {
        const t = p.pieces[i % p.pieces.length];
        if (!animate) { m.geometry = kit.geo[t]; m.material = kit.mat[t]; m.userData.mul = 1; return; }
        gsap.to(m.userData, { mul: 0, duration: 0.3, delay: i * 0.03, ease: 'power2.in', onComplete: () => {
          m.geometry = kit.geo[t]; m.material = kit.mat[t];
          gsap.to(m.userData, { mul: 1, duration: 0.8, ease: 'back.out(2)' });
        }});
      });
    }

    // Doku hazırlığı
    const texCache = {};
    function getTextures(i) {
      const p = PRODUCTS[i];
      if (texCache[p.key]) return texCache[p.key];
      return (texCache[p.key] = Promise.all([P3.getImage(p.key, 'lg'), P3.logoReady, document.fonts ? document.fonts.ready : null])
        .then(([img]) => ({ front: P3.texFromImage(img, renderer), back: P3.backTexture(img, p, renderer) })));
    }
    const preload = (i) => { [i - 1, i + 1].forEach(k => { const j = (k + PRODUCTS.length) % PRODUCTS.length; setTimeout(() => getTextures(j), 400); }); };

    // Etkileşim durumu
    const ctl = { rot: 0, vel: 0, base: 0, spin: 0, drag: false, lastX: 0, idleT: 0, mx: 0, my: 0, mxs: 0, mys: 0, ready: false };
    stage.addEventListener('pointerdown', (e) => { if (e.target.closest('button')) return; ctl.drag = true; ctl.lastX = e.clientX; ctl.idleT = 0; stage.setPointerCapture(e.pointerId); stage.classList.add('is-grab'); });
    stage.addEventListener('pointermove', (e) => {
      const r = stage.getBoundingClientRect();
      ctl.mx = ((e.clientX - r.left) / r.width) * 2 - 1; ctl.my = -(((e.clientY - r.top) / r.height) * 2 - 1);
      if (ctl.drag) { const dx = e.clientX - ctl.lastX; ctl.lastX = e.clientX; ctl.vel = dx * 0.011; ctl.rot += ctl.vel; ctl.idleT = 0; }
    });
    const end = () => { ctl.drag = false; stage.classList.remove('is-grab'); };
    stage.addEventListener('pointerup', end); stage.addEventListener('pointercancel', end);
    stage.addEventListener('pointerleave', () => { ctl.mx = ctl.my = 0; });
    $('#vFlip').addEventListener('click', () => { ctl.idleT = 0; const flipped = Math.round(ctl.base / Math.PI) % 2 !== 0; gsap.to(ctl, { base: ctl.base + Math.PI, duration: 1, ease: 'power3.inOut' }); $('#vFlip').textContent = flipped ? 'Arkasını Gör' : 'Önünü Gör'; });
    $('#vPrev').addEventListener('click', () => step(-1));
    $('#vNext').addEventListener('click', () => step(1));
    function step(d) { const vis = visibleIdx(); const k = vis.indexOf(state.index); api.select(vis[(k + d + vis.length) % vis.length]); }

    // Boyut
    function resize() {
      const w = stage.clientWidth, h = stage.clientHeight;
      if (!w || !h) return;
      renderer.setSize(w, h, false);
      camera.aspect = w / h;
      // paket + parçalar sahneye sığsın
      const small = w < 600; const needH = small ? 3.3 : 3.9, needW = small ? 2.25 : 3.6;
      const tan = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
      camera.position.z = Math.max(needH / tan, needW / (tan * camera.aspect));
      camera.updateProjectionMatrix();
    }
    new ResizeObserver(resize).observe(stage); resize();

    // Görünürken çiz
    let visible = true;
    new IntersectionObserver(es => { visible = es[0].isIntersecting; }, { rootMargin: '100px' }).observe(stage);

    const clock = new THREE.Clock();
    (function loop() {
      requestAnimationFrame(loop);
      const dt = Math.min(clock.getDelta(), 0.05), t = clock.elapsedTime;
      if (!visible || !ctl.ready) return;
      ctl.idleT += dt;
      if (!ctl.drag) { ctl.vel *= 0.93; ctl.rot += ctl.vel; if (ctl.idleT > 2.5) ctl.rot = lerp(ctl.rot, 0, 0.02); }
      ctl.mxs = lerp(ctl.mxs, ctl.mx, 0.06); ctl.mys = lerp(ctl.mys, ctl.my, 0.06);
      const sway = isTouch || ctl.idleT > 2.5 ? Math.sin(t * 0.6) * 0.28 : 0;
      pouch.spinner.rotation.y = lerp(pouch.spinner.rotation.y, ctl.base + ctl.rot + ctl.mxs * 0.35 + sway, 0.12);
      pouch.spinner.rotation.x = lerp(pouch.spinner.rotation.x, -ctl.mys * 0.12, 0.08);
      pouch.root.rotation.y = ctl.spin;
      pouch.root.position.y = Math.sin(t * 1.1) * 0.06;
      pieces.forEach((m) => {
        const u = m.userData;
        m.position.set(u.base.x + ctl.mxs * 0.25 * (1 + u.base.z * 0.2), u.base.y + Math.sin(t * 0.8 + u.ph) * 0.12 + ctl.mys * 0.15, u.base.z);
        m.rotation.x += u.rs.x * dt; m.rotation.y += u.rs.y * dt; m.rotation.z += u.rs.z * dt;
        m.scale.setScalar(Math.max(0.0001, u.sc * u.mul));
      });
      camera.position.x = ctl.mxs * 0.25;
      camera.lookAt(0, 0, 0);
      renderer.render(scene, camera);
    })();

    // İlk ürün
    getTextures(0).then(tx => { pouch.setTextures(tx.front, tx.back); setPieces(PRODUCTS[0], false); ctl.ready = true; loadingEl.classList.add('is-hidden'); preload(0); });

    const api = {
      index: 0,
      select(i) {
        if (i === state.index && !state.busy) return;
        if (state.busy) { state.queued = i; return; }
        state.busy = true;
        const dir = (i > state.index) ? 1 : -1;
        state.index = api.index = i;
        const p = PRODUCTS[i];
        thumbs.forEach((t, k) => t.classList.toggle('is-active', k === i));
        const at = thumbs[i]; if (at && at.parentElement.scrollWidth > at.parentElement.clientWidth) at.parentElement.scrollTo({ left: at.offsetLeft - at.parentElement.clientWidth / 2 + at.offsetWidth / 2, behavior: 'smooth' });
        setInfo(p, true); setBg(p, true); setPieces(p, true);
        const slow = setTimeout(() => loadingEl.classList.remove('is-hidden'), 180);
        getTextures(i).then(tx => {
          clearTimeout(slow); loadingEl.classList.add('is-hidden');
          let swapped = false; const o = { v: 0 };
          gsap.to(o, { v: 1, duration: 1.05, ease: 'power3.inOut',
            onUpdate: () => { ctl.spin = o.v * Math.PI * 2 * dir; if (!swapped && o.v > 0.25) { swapped = true; pouch.setTextures(tx.front, tx.back); } },
            onComplete: () => {
              ctl.spin = 0; state.busy = false; preload(i);
              if (state.queued !== null && state.queued !== i) { const q = state.queued; state.queued = null; api.select(q); } else state.queued = null;
            } });
        });
      },
    };
    return api;
  }

  viewer = createViewer();

  /* --------------------------------------------------------
     HERO: 3D podyum karuseli — öndeki ürün sahneyi boyar
  -------------------------------------------------------- */
  (function hero() {
    const ORDER = ['mandalina', 'cilek', 'mango', 'muz', 'seftali', 'incir'];
    const N = ORDER.length;
    const stage = $('#heroStage'), canvas = $('#heroCanvas'), heroEl = $('#hero');
    const theme = makeTheme($('#hbgA'), $('#hbgB'));
    let front = 0;

    function paint(i, animate) {
      const p = PRODUCTS[byKey[ORDER[i]]];
      theme(p, animate);
      heroEl.style.setProperty('--c', p.color);
      const now = $('#hNow');
      now.querySelector('b').textContent = p.name;
      now.querySelector('em').textContent = p.net + ' g';
      const w = $('#hWord');
      if (animate && window.gsap) {
        gsap.to(w, { opacity: 0, y: 30, duration: 0.3, ease: 'power2.in', onComplete: () => { w.textContent = p.en; gsap.to(w, { opacity: 0.12, y: 0, duration: 0.8, ease: 'power3.out' }); } });
        gsap.fromTo(now, { scale: 0.92 }, { scale: 1, duration: 0.6, ease: 'back.out(2.4)' });
      } else w.textContent = p.en;
    }
    paint(0, false);
    $('#hNow').addEventListener('click', () => viewer.select(byKey[ORDER[front]]));

    const fallback = () => {
      $('#heroFallback').innerHTML = ORDER.slice(0, 5).map(k => `<img src="assets/img/thumb/${k}-lg.webp" alt="">`).join('');
      stage.classList.add('no-webgl');
      let k = 0;
      const go = (d) => { k = (k + d + N) % N; front = k; paint(k, true); };
      $('#hPrev').addEventListener('click', () => go(-1)); $('#hNext').addEventListener('click', () => go(1));
    };
    if (!webgl) return fallback();

    const renderer = P3.createRenderer(canvas);
    const env = P3.studioEnv(renderer);
    const scene = new THREE.Scene(); P3.addLights(scene);
    const camera = new THREE.PerspectiveCamera(24, 1, 0.1, 100);
    const geo = P3.pouchGeometry(0.85);
    const ring = new THREE.Group(); scene.add(ring);
    const BASE_Y = -P3.PH / 2 - 0.05;

    // Podyum (öndeki ürünün rengini alır)
    const podCol = new THREE.Color('#4fb5b4');
    const podMat = new THREE.MeshPhysicalMaterial({ color: podCol.clone(), roughness: 0.35, clearcoat: 0.6, clearcoatRoughness: 0.3, envMap: env, envMapIntensity: 0.9 });
    const topMat = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.4, clearcoat: 0.8, envMap: env, envMapIntensity: 0.8 });
    const podium = new THREE.Group(); scene.add(podium);
    const tier1 = new THREE.Mesh(new THREE.CylinderGeometry(2.3, 2.36, 0.36, 80), [podMat, topMat, podMat]); tier1.position.y = -0.18;
    const tier2Mat = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.45, clearcoat: 0.5, envMap: env, envMapIntensity: 0.8, transparent: true, opacity: 0.85 });
    const tier2 = new THREE.Mesh(new THREE.CylinderGeometry(2.75, 2.85, 0.22, 80), tier2Mat); tier2.position.y = -0.47;
    const lip = new THREE.Mesh(new THREE.TorusGeometry(2.3, 0.045, 12, 120), podMat); lip.rotation.x = Math.PI / 2; lip.position.y = 0.0;
    const dots = new THREE.Group();
    for (let k = 0; k < 24; k++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.05, 10, 8), topMat); const a = k / 24 * Math.PI * 2; d.position.set(Math.cos(a) * 2.57, -0.36, Math.sin(a) * 2.57); dots.add(d); }
    podium.add(tier1, tier2, lip, dots);
    podium.position.set(0, BASE_Y - 0.02, -0.4); podium.rotation.x = 0.2; podium.scale.setScalar(0.9);
    const podShadow = P3.shadowMesh(7, 1.8, 0.25); podShadow.rotation.x = -Math.PI / 2 + 0.3; podShadow.position.set(0, BASE_Y - 0.7, -0.4); scene.add(podShadow);

    const items = ORDER.map((k, i) => {
      const pch = P3.createPouch(geo, env);
      pch.root.userData = { key: k, i, lift: 0, enter: 0, hq: false };
      pch.root.visible = false;
      ring.add(pch.root);
      return pch;
    });

    // Öndeki ürünün yüzen parçaları
    const kit = P3.pieceKit(env, renderer.capabilities.getMaxAnisotropy());
    const SLOTS = [[-2.45, 1.6, 0.9], [2.5, 1.1, 0.8], [-2.2, -1.4, 1.3], [2.35, -1.7, 1.2], [2.6, 2.6, -0.6]];
    const pieces = SLOTS.map((s, i) => {
      const m = new THREE.Mesh(kit.geo.segment, kit.mat.segment);
      m.userData = { base: new THREE.Vector3(...s), ph: i * 1.9, sc: 0.62 + (i % 3) * 0.1, mul: 0, rs: new THREE.Vector3(.25 + i * .04, .3 - i * .03, .12) };
      m.rotation.set(i, i * 2, i * .5); scene.add(m); return m;
    });
    function setPieces(p) {
      pieces.forEach((m, i) => {
        const t = p.pieces[i % p.pieces.length];
        gsap.killTweensOf(m.userData);
        gsap.to(m.userData, { mul: 0, duration: 0.25, delay: i * 0.03, ease: 'power2.in', onComplete: () => {
          m.geometry = kit.geo[t]; m.material = kit.mat[t];
          gsap.to(m.userData, { mul: 1, duration: 0.9, ease: 'back.out(2)' });
        }});
      });
    }

    // Kart dokuları: önce küçük, öne gelince yüksek çözünürlük
    const upgrade = (i) => {
      const u = items[i].root.userData; if (u.hq) return; u.hq = true;
      const p = PRODUCTS[byKey[ORDER[i]]];
      P3.getImage(p.key, 'lg').then(img => items[i].setTextures(P3.texFromImage(img, renderer), P3.backTexture(img, p, renderer))).catch(() => {});
    };
    Promise.all([P3.logoReady, ...ORDER.map(k => P3.getImage(k, 'sm'))]).then(([, ...imgs]) => {
      imgs.forEach((img, i) => {
        const p = PRODUCTS[byKey[ORDER[i]]];
        if (!items[i].root.userData.hq) items[i].setTextures(P3.texFromImage(img, renderer), P3.backTexture(img, p, renderer));
        items[i].root.visible = true;
        gsap.to(items[i].root.userData, { enter: 1, duration: 1.3, delay: 0.1 + Math.abs(offOf(i, 0)) * 0.12, ease: 'power3.out' });
      });
      setPieces(PRODUCTS[byKey[ORDER[0]]]);
      upgrade(0);
    }).catch(fallback);

    // Dizilim: pos sürekli değer; her paketin öne göre konumu off
    const ctl = { pos: 0, tgt: 0, drag: false, moved: 0, lastX: 0, hoverStage: false, idle: performance.now() + 1500 };
    function offOf(i, pos) { let o = ((i - pos) % N + N) % N; if (o >= N / 2) o -= N; return o; }
    let GAP = 3.0, SIDE = 2.25;
    function layout(o) {
      const a = Math.abs(o), s = Math.sign(o);
      const x = s * (a <= 1 ? a * GAP : GAP + (a - 1) * SIDE);
      const z = -Math.min(a, 2.2) * 1.9;
      const fade = P3.clamp(2.75 - a, 0, 1);
      return { x, z, ry: -s * Math.min(a, 1.5) * 0.42, sc: (1.06 - Math.min(a, 1) * 0.14) * fade };
    }

    function resize() {
      const w = stage.clientWidth, h = stage.clientHeight;
      if (!w || !h) return;
      renderer.setSize(w, h, false); camera.aspect = w / h;
      const narrow = camera.aspect < 1.15;
      GAP = narrow ? 2.6 : 3.05; SIDE = narrow ? 1.9 : 2.3;
      const tan = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
      // üst boşluk + alt podyum ve etiket payı
      const top = P3.PH / 2 + 0.3, bottom = P3.PH / 2 + 2.0;
      const halfH = (top + bottom) / 2;
      const halfW = narrow ? 2.6 : GAP + SIDE * 0.55 + P3.PW * 0.5;
      const dist = Math.max(halfH / tan, halfW / (tan * camera.aspect));
      const cy = (top - bottom) / 2;
      camera.position.set(0, cy + 0.15, dist);
      camera.lookAt(0, cy, 0);
      camera.updateProjectionMatrix();
    }
    new ResizeObserver(resize).observe(stage); resize();

    // Etkileşim
    const ray = new THREE.Raycaster(), m = new THREE.Vector2(9, 9), ms = new THREE.Vector2();
    let hover = -1, visible = true;
    const toNdc = (e) => { const r = stage.getBoundingClientRect(); m.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1); };
    const pick = () => {
      ray.setFromCamera(m, camera);
      const hit = ray.intersectObjects(items.flatMap(p => [p.front, p.back]), false)[0];
      return hit ? items.findIndex(p => p.front === hit.object || p.back === hit.object) : -1;
    };
    stage.addEventListener('pointerenter', () => { ctl.hoverStage = true; });
    stage.addEventListener('pointermove', e => {
      toNdc(e);
      if (ctl.drag) { const dx = e.clientX - ctl.lastX; ctl.lastX = e.clientX; ctl.moved += Math.abs(dx); ctl.pos -= dx / (stage.clientWidth * 0.22); ctl.tgt = ctl.pos; }
    });
    stage.addEventListener('pointerleave', () => { m.set(9, 9); ctl.hoverStage = false; });
    stage.addEventListener('pointerdown', e => {
      if (e.target.closest('button,a')) return;
      ctl.drag = true; ctl.moved = 0; ctl.lastX = e.clientX; ctl.idle = performance.now();
      if (e.pointerType !== 'mouse') ctl.touchId = e.pointerId; else stage.setPointerCapture(e.pointerId);
    });
    const release = (e) => {
      if (!ctl.drag) return; ctl.drag = false; ctl.idle = performance.now();
      if (ctl.moved > 6) { ctl.tgt = Math.round(ctl.pos); return; }
      if (e.target.closest && e.target.closest('button,a')) return;
      toNdc(e);
      const i = pick();
      if (i < 0) return;
      const o = offOf(i, ctl.pos);
      if (Math.abs(o) < 0.5) { viewer.select(byKey[ORDER[i]]); $('#urunler').scrollIntoView({ behavior: 'smooth' }); }
      else ctl.tgt = Math.round(ctl.pos + o);
    };
    stage.addEventListener('pointerup', release);
    stage.addEventListener('pointercancel', () => { ctl.drag = false; ctl.tgt = Math.round(ctl.pos); });
    $('#hPrev').addEventListener('click', () => { ctl.tgt = Math.round(ctl.tgt) - 1; ctl.idle = performance.now(); });
    $('#hNext').addEventListener('click', () => { ctl.tgt = Math.round(ctl.tgt) + 1; ctl.idle = performance.now(); });
    new IntersectionObserver(es => { visible = es[0].isIntersecting; }).observe(stage);

    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const clock = new THREE.Clock();
    const tmpCol = new THREE.Color();
    (function loop() {
      requestAnimationFrame(loop);
      const dt = Math.min(clock.getDelta(), 0.05), t = clock.elapsedTime;
      if (!visible) return;

      // otomatik dönüş (fare sahnedeyken durur)
      const nowMs = performance.now();
      if (ctl.drag || ctl.hoverStage || reduce || document.hidden) ctl.idle = nowMs;
      else if (nowMs - ctl.idle > 4200) { ctl.idle = nowMs; ctl.tgt = Math.round(ctl.tgt) + 1; }
      if (!ctl.drag) ctl.pos = lerp(ctl.pos, ctl.tgt, 1 - Math.pow(0.0015, dt));

      const f = ((Math.round(ctl.pos) % N) + N) % N;
      if (f !== front) {
        front = f; paint(f, true); upgrade(f);
        const p = PRODUCTS[byKey[ORDER[f]]];
        setPieces(p);
      }
      tmpCol.set(PRODUCTS[byKey[ORDER[front]]].color).lerp(new THREE.Color('#ffffff'), 0.25);
      podMat.color.lerp(tmpCol, 0.06);

      const inside = Math.abs(m.x) <= 1 && Math.abs(m.y) <= 1;
      ms.lerp(inside ? m : new THREE.Vector2(0, 0), 0.05);
      hover = -1;
      if (inside && !isTouch && !ctl.drag) hover = pick();
      stage.style.cursor = ctl.drag ? 'grabbing' : hover >= 0 ? 'pointer' : 'grab';

      ring.rotation.y = ms.x * 0.06; ring.rotation.x = -ms.y * 0.03;
      items.forEach((p, i) => {
        const u = p.root.userData, o = offOf(i, ctl.pos), L = layout(o), e = u.enter;
        u.lift = lerp(u.lift, hover === i ? 1 : 0, 0.12);
        const isFront = Math.abs(o) < 0.5;
        p.root.position.set(L.x, Math.sin(t * 0.9 + i * 1.3) * (isFront ? 0.05 : 0.08) + u.lift * 0.25 + (1 - e) * -7, L.z + u.lift * 0.3);
        p.root.scale.setScalar(Math.max(0.0001, L.sc * (1 + u.lift * 0.04)));
        p.root.visible = L.sc > 0.01 && e > 0;
        p.spinner.rotation.y = L.ry + (isFront ? Math.sin(t * 0.5) * 0.14 + ms.x * 0.3 : 0) + (1 - e) * 1.4;
        p.spinner.rotation.x = isFront ? -ms.y * 0.06 : 0;
      });
      dots.rotation.y = t * 0.2;
      pieces.forEach((pm) => {
        const u = pm.userData;
        pm.position.set(u.base.x + ms.x * 0.2, u.base.y + Math.sin(t * 0.8 + u.ph) * 0.14 + ms.y * 0.12, u.base.z);
        pm.rotation.x += u.rs.x * dt; pm.rotation.y += u.rs.y * dt; pm.rotation.z += u.rs.z * dt;
        pm.scale.setScalar(Math.max(0.0001, u.sc * u.mul));
      });
      renderer.render(scene, camera);
    })();
  })();
})();
