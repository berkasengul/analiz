/* ==========================================================
   FRUWY — Anasayfa v7
   Koyu turkuaz hero: turuncu 3D podyum üzerinde 4 paket.
   Kaydırınca öndeki mandalina paketi podyumdan kalkar, havada
   bir tur dönerek aşağıdaki "öne çıkan lezzet" bölümüne iner.
   Sayfadaki tek kaydırma hareketi budur; diğer bölümler sadece belirir.
   ========================================================== */
(() => {
  'use strict';
  const UI = window.FRUWY_UI, P3 = window.Pouch3D, byKey = UI.byKey;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const lerp = (a, b, t) => a + (b - a) * t;
  const reduce = UI.reduce;
  const isTouch = matchMedia('(hover: none)').matches;

  /* ---------- İçerik ---------- */
  $('#featPrice').innerHTML = `${UI.money(byKey.mandalina.price)}<small>15 g · Kilitli doypack</small>`;
  const FEATURED = ['mandalina', 'cilek', 'mango', 'muz', 'seftali', 'ahududu', 'ejder', 'sebze'];
  UI.renderGrid($('#grid'), FEATURED.map(k => byKey[k]));
  UI.renderBundles($('#bundles'));
  $('#gallery').innerHTML = window.FRUWY_GALLERY.slice(0, 8).map(([k, n], i) =>
    `<a class="gallery__item g${i} rv" href="urunler.html?urun=${k}"><img src="assets/img/gallery/${k}.webp" alt="Fruwy ${n}" loading="lazy"><span>${n}<i>→</i></span></a>`).join('');
  UI.observe();
  $$('.ps').forEach(a => a.addEventListener('dragstart', e => e.preventDefault()));

  const webgl = (() => { try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { return false; } })();
  if (!webgl || !window.THREE) {
    document.body.classList.add('no-webgl');
    $$('.ps, .feat__slot').forEach(s => { const im = document.createElement('img'); im.src = `assets/img/thumb/${s.dataset.key}-lg.webp`; im.alt = ''; s.appendChild(im); });
    return;
  }

  /* ==========================================================
     3D SAHNE (ekranı kaplayan sabit canvas; nesneler DOM yuvalarına oturur)
     ========================================================== */
  const canvas = $('#scene'), dark = $('.dark');
  const renderer = P3.createRenderer(canvas);
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75));
  const env = P3.studioEnv(renderer);
  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xffffff, 0x0d6f72, 0.95));
  const key = new THREE.DirectionalLight(0xfff4e6, 1.5); key.position.set(4, 7, 9); scene.add(key);
  const rim = new THREE.DirectionalLight(0x9ff6f2, 1.1); rim.position.set(-7, 4, -6); scene.add(rim);
  const FOV = 22, D = 34;
  const camera = new THREE.PerspectiveCamera(FOV, 1, 0.1, 200); camera.position.set(0, 0, D);
  const HW = 2 * D * Math.tan(THREE.MathUtils.degToRad(FOV / 2));

  /* ---------- Podyum ---------- */
  const TILT = 0.24;   // üst yüzü görünsün diye kameraya doğru eğik
  const podMats = [
    new THREE.MeshStandardMaterial({ color: 0xe8701f, roughness: 0.55, envMap: env, envMapIntensity: 0.55 }),  // yan yüz
    new THREE.MeshStandardMaterial({ color: 0xf6913a, roughness: 0.62, envMap: env, envMapIntensity: 0.5 }),   // üst yüz
    new THREE.MeshStandardMaterial({ color: 0xb9541a, roughness: 0.7 }),                                      // alt
  ];
  const podium = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 128, 1), podMats);
  podium.rotation.x = TILT; scene.add(podium);
  // kenar yuvarlatması: üst kenarda ince açık renkli halka
  const lip = new THREE.Mesh(new THREE.TorusGeometry(1, 0.012, 12, 160), new THREE.MeshStandardMaterial({ color: 0xffb06a, roughness: 0.5 }));
  lip.rotation.x = Math.PI / 2; podium.add(lip); lip.position.y = 0.5;
  // podyumun üst yüzeyi: gölgeler ve meyve parçaları bunun üstünde durur (dünya ölçüsünde, eğik)
  const top = new THREE.Group(); top.rotation.x = TILT; scene.add(top);
  // podyumun zemine düşen yumuşak gölgesi
  const floorSh = P3.shadowMesh(1, 1, 0.5); floorSh.material.color = new THREE.Color(0x02282b); scene.add(floorSh);

  /* ---------- Paketler ---------- */
  const geo = P3.pouchGeometry(1), geoSm = P3.pouchGeometry(0.7);
  const tex = {};
  const getTex = (k, size) => tex[size + k] || (tex[size + k] = Promise.all([P3.getImage(k, size), P3.logoReady, document.fonts ? document.fonts.ready : null])
    .then(([img]) => { const v = { f: P3.texFromImage(img, renderer), b: P3.backTexture(img, byKey[k], renderer) }; tex[size + k].v = v; return v; }));

  const packs = $$('.ps').map((el, i) => {
    const holder = new THREE.Group(); scene.add(holder);
    const pouch = P3.createPouch(el.hasAttribute('data-travel') ? geo : geoSm, env); holder.add(pouch.root);
    const sh = P3.shadowMesh(1, 1, 0.42); sh.rotation.x = -Math.PI / 2; top.add(sh);
    holder.visible = false;
    const s = { el, key: el.dataset.key, ry: +el.dataset.ry || 0, z: +el.dataset.z || 0, holder, pouch, sh, hover: 0, isHover: false, i, travel: el.hasAttribute('data-travel') };
    el.addEventListener('pointerenter', () => { s.isHover = true; }); el.addEventListener('pointerleave', () => { s.isHover = false; });
    return s;
  });
  const T = packs.find(p => p.travel);       // gezgin: mandalina
  const featEl = $('#featSlot');

  /* ---------- Meyve parçaları ---------- */
  const kit = P3.pieceKit(env, renderer.capabilities.getMaxAnisotropy());
  // podyum üstünde, her paketin önünde duran parçalar (yerel: x = podyum yarıçapına oranla, z = öne doğru)
  const LAY = [
    ['chunk', -0.74, 0.5, 1.0, 0.3], ['chunk', -0.56, 0.7, 0.9, 1.9],
    ['strawberry', -0.3, 0.72, 1.0, 0.6], ['strawberry', -0.12, 0.84, 0.9, 2.4],
    ['segment', 0.12, 0.86, 1.1, 0.2], ['segment', 0.32, 0.84, 1.0, 1.4],
    ['banana', 0.62, 0.66, 1.0, 0.9], ['banana', 0.8, 0.46, 0.9, 2.2],
  ];
  const laid = LAY.map(([t, x, z, sc, r]) => { const m = new THREE.Mesh(kit.geo[t], kit.mat[t]); m.userData = { x, z, sc, r }; top.add(m); return m; });
  // gezgin paketin etrafında, inerken toplanan mandalina dilimleri
  const ORB = [[-3.4, 1.8, 1.4, 1.1], [3.2, 2.2, 1.0, 1.0], [-2.6, -1.6, 2.8, 1.2], [3.0, -0.8, 2.4, 1.1], [-3.9, -0.2, -1.6, 0.9], [3.8, 1.0, -2.4, 0.9], [1.6, 3.2, -1.0, 0.85], [-1.4, -2.9, 1.8, 1.0]];
  const orbit = ORB.map(([x, y, z, sc], i) => { const m = new THREE.Mesh(kit.geo.segment, kit.mat.segment); m.userData = { x, y, z, sc, ph: i * 1.7 }; m.rotation.set(i, i * 2, i * 0.6); T.holder.add(m); return m; });

  // gezginin arkasında yumuşak ışık halesi (öne çıkan bölümde belirir)
  const halo = (() => {
    const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d');
    const g = x.createRadialGradient(256, 256, 0, 256, 256, 256);
    g.addColorStop(0, 'rgba(170,255,250,.55)'); g.addColorStop(0.5, 'rgba(120,240,235,.22)'); g.addColorStop(1, 'rgba(120,240,235,0)');
    x.fillStyle = g; x.fillRect(0, 0, 512, 512);
    x.strokeStyle = 'rgba(255,255,255,.55)'; x.lineWidth = 3; x.setLineDash([14, 14]); x.beginPath(); x.arc(256, 256, 232, 0, 7); x.stroke();
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(P3.PH * 1.4, P3.PH * 1.4), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, opacity: 0 }));
    m.position.z = -2.4; T.holder.add(m); return m;
  })();

  /* ---------- Etkileşim ---------- */
  const mouse = { x: 0, y: 0, sx: 0, sy: 0 };
  addEventListener('pointermove', e => { mouse.x = e.clientX / innerWidth * 2 - 1; mouse.y = -(e.clientY / innerHeight * 2 - 1); }, { passive: true });
  // öne çıkan bölümde paketi sürükleyerek çevirme
  const ctl = { rot: 0, vel: 0, drag: false, lastX: 0, idle: 0 };
  featEl.addEventListener('pointerdown', e => { ctl.drag = true; ctl.lastX = e.clientX; ctl.idle = 0; featEl.setPointerCapture(e.pointerId); featEl.classList.add('is-grab'); });
  featEl.addEventListener('pointermove', e => { if (!ctl.drag) return; const dx = e.clientX - ctl.lastX; ctl.lastX = e.clientX; ctl.vel = dx * 0.012; ctl.rot += ctl.vel; ctl.idle = 0; });
  const up = () => { ctl.drag = false; featEl.classList.remove('is-grab'); };
  featEl.addEventListener('pointerup', up); featEl.addEventListener('pointercancel', up);

  function resize() { renderer.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); }
  addEventListener('resize', resize); resize();

  /* ---------- Yardımcılar ---------- */
  let u = 1, cw = innerWidth, ch = innerHeight;
  const wx = (px) => (px - cw / 2) * u, wy = (py) => -(py - ch / 2) * u;
  const ease = (t) => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;

  // kaydırma ilerlemesi: mandalina yuvası ile öne çıkan yuvası arasında
  function travelT() {
    const a = T.el.getBoundingClientRect(), b = featEl.getBoundingClientRect();
    const ay = a.top + a.height / 2, by = b.top + b.height / 2;
    const mid = innerHeight * (innerWidth < 900 ? 0.42 : 0.5);
    return P3.clamp((mid - ay) / (by - ay));
  }

  /* ---------- Döngü ---------- */
  const clock = new THREE.Clock();
  let cur = null, active = true;
  new IntersectionObserver(([e]) => { active = e.isIntersecting; if (!active) renderer.clear(); }, { rootMargin: '100px' }).observe(dark);

  (function loop() {
    requestAnimationFrame(loop);
    const dt = Math.min(clock.getDelta(), 0.05), t = clock.elapsedTime;
    if (!active || document.hidden) return;
    cw = innerWidth; ch = innerHeight; u = HW / ch;
    mouse.sx = lerp(mouse.sx, isTouch ? 0 : mouse.x, 0.05); mouse.sy = lerp(mouse.sy, isTouch ? 0 : mouse.y, 0.05);

    // podyum: #podium kutusunun genişliği = çap, üst kenarı = elipsin üstü
    const pr = $('#podium').getBoundingClientRect();
    const R = pr.width / 2 * u, H = R * 0.2, ca = Math.cos(TILT), sa = Math.sin(TILT);
    const cx = wx(pr.left + pr.width / 2), topY = wy(pr.top);
    podium.scale.set(R, H, R);
    podium.position.set(cx, topY - (H / 2 * ca + R * sa), -R * 0.25);
    top.position.set(cx, podium.position.y + H / 2 * ca, podium.position.z + H / 2 * sa);
    floorSh.scale.set(R * 2.5, R * 0.75, 1); floorSh.position.set(cx, podium.position.y - H / 2 * ca - R * sa * 0.6, podium.position.z - 1);
    laid.forEach(m => { const d = m.userData; m.position.set(d.x * R, 0.2 * d.sc * R / 3.4, d.z * R); m.rotation.set(-Math.PI / 2 + 0.25, 0, d.r); m.scale.setScalar(d.sc * R / 3.4); });

    // kaydırma ilerlemesi
    const raw = travelT(), k = reduce ? (raw > 0.5 ? 1 : 0) : ease(P3.smooth(0.04, 0.96, raw));

    packs.forEach(s => {
      if (!s.ready) return;
      s.holder.visible = true;
      const r = s.el.getBoundingClientRect();
      const x = wx(r.left + r.width / 2), y = wy(r.top + r.height / 2), sc = r.height * u / P3.PH;
      s.hover = lerp(s.hover, s.isHover && !s.travel ? 1 : 0, 0.12);
      // podyum üstündeki gölge (paketin tabanında)
      s.sh.scale.set(r.width * u * 1.25, r.width * u * 0.5, 1); s.sh.position.set(x - cx, 0.01, s.z * R * 0.35 + 0.15);
      if (!s.travel) {
        s.holder.position.set(x, y + s.hover * 0.25 * sc, top.position.z + s.z);
        s.holder.scale.setScalar(sc);
        s.pouch.spinner.rotation.y = lerp(s.ry, 0, s.hover) + mouse.sx * 0.12;
        s.pouch.spinner.rotation.x = -mouse.sy * 0.04;
        return;
      }
      // GEZGİN: podyumdan kalk → bir tur dön → öne çıkan bölüme in
      const f = featEl.getBoundingClientRect();
      const fx = wx(f.left + f.width / 2), fy = wy(f.top + f.height / 2), fsc = f.height * u / P3.PH;
      const target = { x: lerp(x, fx, k), y: lerp(y, fy, k), s: lerp(sc, fsc, k) };
      if (!cur) cur = { ...target };
      const kk = reduce ? 1 : 1 - Math.pow(0.0008, dt);
      cur.x = lerp(cur.x, target.x, kk); cur.y = lerp(cur.y, target.y, kk); cur.s = lerp(cur.s, target.s, kk);
      const arc = Math.sin(Math.PI * k);                    // yolun ortasında öne doğru yükselir
      s.holder.position.set(cur.x + arc * 0.8 * (innerWidth < 900 ? 0 : -1), cur.y, lerp(top.position.z + s.z, 0, k) + arc * 2.2);
      s.holder.scale.setScalar(cur.s);
      ctl.idle += dt;
      if (!ctl.drag) { ctl.vel *= Math.pow(0.02, dt); ctl.rot += ctl.vel * dt * 60; if (ctl.idle > 2.5) ctl.rot = lerp(ctl.rot, Math.round(ctl.rot / (Math.PI * 2)) * Math.PI * 2, 1 - Math.pow(0.2, dt)); }
      s.pouch.root.rotation.y = k * Math.PI * 2;            // inerken tam tur
      s.pouch.root.rotation.z = arc * 0.18;
      s.pouch.spinner.rotation.y = lerp(s.ry, +featEl.dataset.ry, k) + ctl.rot + mouse.sx * (0.1 + 0.18 * k) + Math.sin(t * 0.6) * 0.05 * k;
      s.pouch.spinner.rotation.x = -mouse.sy * 0.05;
      s.pouch.root.position.y = Math.sin(t * 1.05) * 0.07 * k;
      s.sh.material.opacity = 1 - P3.smooth(0, 0.12, k);
      halo.material.opacity = P3.smooth(0.7, 1, k);
      halo.rotation.z = t * 0.08;
      orbit.forEach((m, i) => {
        const d = m.userData, g = P3.smooth(0.45 + i * 0.03, 0.85 + i * 0.015, k);
        m.position.set(d.x + mouse.sx * 0.3 * (1 + d.z * 0.15), d.y + Math.sin(t * 0.8 + d.ph) * 0.15, d.z);
        m.rotation.x += 0.25 * dt; m.rotation.y += 0.32 * dt;
        m.scale.setScalar(Math.max(0.0001, d.sc * g));
      });
    });
    renderer.render(scene, camera);
  })();

  /* ---------- Yükleme: önce küçük dokular, sonra büyük ---------- */
  packs.forEach((s, i) => getTex(s.key, 'sm').then(v => {
    s.pouch.setTextures(v.f, v.b); s.ready = true;
    if (!reduce) gsap.from(s.pouch.spinner.position, { y: 7, duration: 1.4, delay: 0.1 + i * 0.12, ease: 'power3.out' });
    getTex(s.key, 'lg').then(L => s.pouch.setTextures(L.f, L.b));
  }));
})();
