/* ==========================================================
   FRUWY — Anasayfa
   Anasayfa sade; 3D etkileşim ve geçişler ürün vitrininde.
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
  if (window.gsap && window.ScrollTrigger) gsap.registerPlugin(ScrollTrigger);

  /* --------------------------------------------------------
     Genel arayüz (menü, görünürken belirme, galeri, bant)
  -------------------------------------------------------- */
  const header = $('#header');
  const onScroll = () => header.classList.toggle('is-scrolled', window.scrollY > 30);
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();
  $('#burger').addEventListener('click', () => $('#nav').classList.toggle('is-open'));
  $$('#nav a').forEach(a => a.addEventListener('click', () => $('#nav').classList.remove('is-open')));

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
  let bgFront = $('#vbgA'), bgBack = $('#vbgB');
  function bgCSS(p) {
    const [a, b, c1, c2] = p.bg;
    return `radial-gradient(circle at 68% 46%, rgba(255,255,255,.95) 0, rgba(255,255,255,0) 30%),
            radial-gradient(circle at 92% 88%, ${c1}cc 0, ${c1}00 34%),
            radial-gradient(circle at 54% 8%, ${c2}aa 0, ${c2}00 30%),
            radial-gradient(circle at 4% 96%, ${c2}88 0, ${c2}00 36%),
            linear-gradient(135deg, ${a} 0%, ${b} 100%)`;
  }
  function setBg(p, animate) {
    bgBack.style.background = bgCSS(p);
    bgBack.style.setProperty('--dot', p.bg[2]);
    if (!animate) { bgFront.style.background = bgCSS(p); bgFront.style.setProperty('--dot', p.bg[2]); return; }
    bgBack.style.opacity = 1; bgFront.style.opacity = 0;
    [bgFront, bgBack] = [bgBack, bgFront];
  }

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
     HERO: 6 paketlik sade 3D dizilim
  -------------------------------------------------------- */
  (function hero() {
    const ORDER = ['seftali', 'muz', 'mango', 'cilek', 'mandalina', 'incir'];
    const stage = $('#heroStage'), canvas = $('#heroCanvas');
    const fallback = () => { $('#heroFallback').innerHTML = ORDER.map(k => `<img src="assets/img/thumb/${k}-lg.webp" alt="">`).join(''); stage.classList.add('no-webgl'); };
    if (!webgl) return fallback();

    const renderer = P3.createRenderer(canvas);
    const env = P3.studioEnv(renderer);
    const scene = new THREE.Scene(); P3.addLights(scene);
    const camera = new THREE.PerspectiveCamera(26, 1, 0.1, 100);
    const geo = P3.pouchGeometry(0.6);
    const group = new THREE.Group(); scene.add(group);
    let SP = 2.35; const N = ORDER.length;
    const items = ORDER.map((k, i) => {
      const pch = P3.createPouch(geo, env);
      const off = i - (N - 1) / 2;
      pch.root.userData = { key: k, i, off, y: (i % 2 ? -0.12 : 0.1), z: -Math.abs(off) * 0.45, ry: -off * 0.11, rz: (i % 2 ? 0.035 : -0.03), lift: 0, enter: 0 };
      pch.root.visible = false;
      group.add(pch.root);
      const sh = P3.shadowMesh(3.4, 0.9, 0.22); sh.rotation.x = -Math.PI / 2 + 0.3; sh.position.set(0, -P3.PH / 2 - 0.2, 0); pch.root.add(sh);
      return pch;
    });

    Promise.all([P3.logoReady, ...ORDER.map(k => P3.getImage(k, 'sm'))]).then(([, ...imgs]) => {
      imgs.forEach((img, i) => {
        const p = PRODUCTS[byKey[ORDER[i]]];
        items[i].setTextures(P3.texFromImage(img, renderer), P3.backTexture(img, p, renderer));
        items[i].root.visible = true;
        gsap.to(items[i].root.userData, { enter: 1, duration: 1.4, delay: 0.15 + i * 0.09, ease: 'power3.out' });
      });
    }).catch(fallback);

    function resize() {
      const w = stage.clientWidth, h = stage.clientHeight;
      renderer.setSize(w, h, false); camera.aspect = w / h;
      SP = camera.aspect < 1.2 ? 1.25 : camera.aspect < 1.8 ? 1.8 : 2.35;
      const tan = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
      const halfW = ((N - 1) * SP + P3.PW) / 2 + 0.35, halfH = P3.PH / 2 + 0.45;
      camera.position.set(0, 0, Math.max(halfH / tan, halfW / (tan * camera.aspect)));
      camera.updateProjectionMatrix();
    }
    new ResizeObserver(resize).observe(stage); resize();

    const ray = new THREE.Raycaster(), m = new THREE.Vector2(9, 9), ms = new THREE.Vector2();
    let hover = -1, visible = true;
    stage.addEventListener('pointermove', e => { const r = stage.getBoundingClientRect(); m.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1); });
    stage.addEventListener('pointerleave', () => m.set(9, 9));
    stage.addEventListener('click', () => {
      if (hover < 0) return;
      viewer.select(byKey[ORDER[hover]]);
      $('#urunler').scrollIntoView({ behavior: 'smooth' });
    });
    new IntersectionObserver(es => { visible = es[0].isIntersecting; }).observe(stage);

    const clock = new THREE.Clock();
    (function loop() {
      requestAnimationFrame(loop);
      const t = clock.getElapsedTime();
      if (!visible) return;
      const inside = Math.abs(m.x) <= 1;
      ms.lerp(inside ? m : new THREE.Vector2(0, 0), 0.05);
      // fare üzerindeki paket
      hover = -1;
      if (inside && !isTouch) {
        ray.setFromCamera(m, camera);
        const hit = ray.intersectObjects(items.flatMap(p => [p.front, p.back]), false)[0];
        if (hit) hover = items.findIndex(p => p.front === hit.object || p.back === hit.object);
      }
      stage.style.cursor = hover >= 0 ? 'pointer' : '';
      group.rotation.y = ms.x * 0.12; group.rotation.x = -ms.y * 0.05;
      items.forEach((p, i) => {
        const u = p.root.userData;
        u.lift = lerp(u.lift, hover === i ? 1 : 0, 0.1);
        const e = u.enter;
        p.root.position.set(u.off * SP, u.y + Math.sin(t * 0.9 + i * 1.3) * 0.07 + u.lift * 0.35 + (1 - e) * -6, u.z + u.lift * 0.6);
        p.spinner.rotation.y = lerp(u.ry, ms.x * 0.3, u.lift) + (1 - e) * 1.2;
        p.spinner.rotation.z = u.rz * (1 - u.lift);
        p.root.scale.setScalar(1 + u.lift * 0.05);
      });
      renderer.render(scene, camera);
    })();
  })();
})();
