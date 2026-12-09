/* ==========================================================
   SADEF — 3D paket görüntüleyici
   - Poşet (Fruwy doypack, Melmond draje/çubuk): gerçek ön yüz + besin değerli arka yüz
   - Kova (Fruwy): ön fotoğraf silindire izdüşürülür, kapakta logo
   SadefViewer.single(el, id)  → ürün sayfası (sürükleyerek çevir, ön/arka)
   SadefViewer.hero(el, items) → anasayfa sahnesi (hafif süzülme, tıklayınca ürüne git)
   Dokular tex/<ürün>.js içinde data URI olarak durur (dosyadan açınca da çalışsın diye).
   ========================================================== */
window.SadefViewer = (() => {
  'use strict';
  const BASE = document.documentElement.dataset.base || '';
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const smooth = (e0, e1, x) => { const t = clamp((x - e0) / (e1 - e0)); return t * t * (3 - 2 * t); };
  const lerp = (a, b, t) => a + (b - a) * t;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  const webgl = (() => { try { const c = document.createElement('canvas'); return !!(window.THREE && (c.getContext('webgl2') || c.getContext('webgl'))); } catch (e) { return false; } })();

  /* ---------- yükleme ---------- */
  const scripts = {};
  const loadScript = (src) => scripts[src] || (scripts[src] = new Promise((res, rej) => {
    const s = document.createElement('script'); s.src = src; s.onload = res; s.onerror = rej; document.head.appendChild(s);
  }));
  const loadImg = (src) => new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = rej; i.src = src; });
  const texCache = {};
  function getTex(id) {
    return texCache[id] || (texCache[id] = loadScript(`${BASE}tex/${id}.js`).then(() => {
      const t = window.SADEF_TEX[id];
      return Promise.all([loadImg(t.f), t.b ? loadImg(t.b) : null]).then(([f, b]) => Object.assign({}, t, { fi: f, bi: b }));
    }));
  }
  const brandReady = loadScript(`${BASE}tex/_brand.js`).then(() => loadImg(window.SADEF_TEX._fruwy)).catch(() => null);

  /* ---------- renderer, stüdyo ışığı ---------- */
  function createRenderer(canvas) {
    const r = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
    r.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
    r.outputColorSpace = THREE.SRGBColorSpace;
    r.toneMapping = THREE.NoToneMapping;
    return r;
  }
  function studioEnv(renderer) {
    const pm = new THREE.PMREMGenerator(renderer), sc = new THREE.Scene();
    sc.add(new THREE.Mesh(new THREE.BoxGeometry(30, 30, 30), new THREE.MeshBasicMaterial({ color: 0x8a8580, side: THREE.BackSide })));
    const box = (w, h, x, y, z, i) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(i, i, i), side: THREE.DoubleSide }));
      m.position.set(x, y, z); m.lookAt(0, 0, 0); sc.add(m);
    };
    box(14, 5, 0, 12, 4, 5); box(4, 14, -12, 2, 6, 3.2); box(4, 14, 12, 2, 5, 2.4); box(12, 3, 0, -3, 13, 1.3);
    const env = pm.fromScene(sc, 0.035).texture; pm.dispose(); return env;
  }
  function addLights(scene) {
    scene.add(new THREE.HemisphereLight(0xffffff, 0xb9a99a, 0.95));
    const key = new THREE.DirectionalLight(0xffffff, 1.35); key.position.set(3, 6, 8); scene.add(key);
    const rim = new THREE.DirectionalLight(0xfff3e6, 1.0); rim.position.set(-6, 3, -5); scene.add(rim);
  }
  function tex(img, renderer) {
    const t = new THREE.Texture(img); t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = renderer.capabilities.getMaxAnisotropy(); t.needsUpdate = true; return t;
  }

  /* ---------- poşet ---------- */
  const PH = 5;
  const geoCache = {};
  function pouchGeometry(aspect) {
    const key = aspect.toFixed(3);
    if (geoCache[key]) return geoCache[key];
    const PW = PH * aspect;
    const g = new THREE.PlaneGeometry(PW, PH, 90, 136);
    const pos = g.attributes.position, uv = g.attributes.uv;
    const D = 0.5, seal = 0.024, top = 0.885;
    for (let i = 0; i < pos.count; i++) {
      const u = uv.getX(i), v = uv.getY(i);
      const inSeal = u < seal || u > 1 - seal;
      const uu = clamp((u - seal) / (1 - 2 * seal));
      const sx = inSeal ? 0 : Math.pow(Math.max(0, 1 - Math.pow(Math.abs(2 * uu - 1), 2.3)), 0.6);
      const t = clamp(v / top);
      let sy = Math.pow(Math.max(0, Math.sin(Math.PI * Math.pow(t, 0.72))), 0.42);
      sy *= 1 - smooth(top - 0.06, top, v);
      let z = D * sx * sy;
      if (!inSeal) z += Math.exp(-Math.pow((v - 0.918) / 0.006, 2)) * 0.03;            // zip
      z += 0.012 * Math.sin(u * 31 + v * 9) * Math.sin(v * 42) * sx * smooth(0.55, 0.85, v);  // kırışıklık
      z -= 0.08 * sx * smooth(0.12, 0, v) * Math.pow(Math.abs(2 * uu - 1), 3);          // körük
      pos.setZ(i, z);
    }
    g.computeVertexNormals();
    return (geoCache[key] = g);
  }
  function foilMaterial(map, env) {
    return new THREE.MeshPhysicalMaterial({
      map, emissiveMap: map, emissive: 0xffffff, emissiveIntensity: 0.3,
      color: 0xd8d8d8, roughness: 0.34, metalness: 0, clearcoat: 0.75, clearcoatRoughness: 0.22,
      envMap: env, envMapIntensity: 0.85, alphaTest: 0.5,
    });
  }
  function makePouch(t, env, renderer) {
    const geo = pouchGeometry(t.a);
    const front = new THREE.Mesh(geo, foilMaterial(tex(t.fi, renderer), env));
    const back = new THREE.Mesh(geo, foilMaterial(tex(t.bi || t.fi, renderer), env)); back.scale.z = -1;
    const g = new THREE.Group(); g.add(front, back);
    g.userData.size = { w: PH * t.a, h: PH, d: 1 };
    return g;
  }

  /* ---------- kova ---------- */
  function lidCanvas(color, logo) {
    const S = 512, c = document.createElement('canvas'); c.width = c.height = S; const x = c.getContext('2d');
    const col = new THREE.Color(color), hsl = {}; col.getHSL(hsl);
    const light = new THREE.Color().setHSL(hsl.h, hsl.s * 0.9, Math.min(0.92, hsl.l + 0.12));
    const g = x.createRadialGradient(S / 2, S / 2, 0, S / 2, S / 2, S / 2);
    g.addColorStop(0, '#' + light.getHexString()); g.addColorStop(0.86, '#' + col.getHexString()); g.addColorStop(0.9, 'rgba(255,255,255,.35)'); g.addColorStop(0.94, '#' + col.getHexString());
    x.fillStyle = g; x.fillRect(0, 0, S, S);
    if (logo) {
      const w = S * 0.5, h = w * logo.height / logo.width;
      x.globalAlpha = 0.95; x.drawImage(logo, S / 2 - w / 2, S / 2 - h / 2, w, h);
    }
    return c;
  }
  function makeKova(t, env, renderer, logo) {
    const Y0 = -0.82, Y1 = 0.825;
    const prof = [[0.80, Y0], [0.83, -0.80], [0.95, 0.55], [0.975, 0.575], [1.0, 0.60], [1.0, 0.79], [0.985, 0.812], [0.96, Y1]]
      .map(([r, y]) => new THREE.Vector2(r, y));
    const geo = new THREE.LatheGeometry(prof, 160).toNonIndexed();
    const pos = geo.attributes.position, uv = new Float32Array(pos.count * 2);
    for (let i = 0; i < pos.count; i += 3) {
      const front = pos.getZ(i) + pos.getZ(i + 1) + pos.getZ(i + 2) >= 0;
      for (let k = 0; k < 3; k++) {
        const x = pos.getX(i + k), y = pos.getY(i + k);
        uv[(i + k) * 2] = front ? 0.5 + x / 2 : 0.5 - x / 2;      // ön fotoğrafın dik izdüşümü; arkada aynası
        uv[(i + k) * 2 + 1] = (y - Y0) / (Y1 - Y0);
      }
    }
    geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    geo.computeVertexNormals();
    const map = tex(t.fi, renderer);
    const plastic = (m) => new THREE.MeshPhysicalMaterial({
      map: m, emissiveMap: m, emissive: 0xffffff, emissiveIntensity: 0.28, color: 0xdedede,
      roughness: 0.4, clearcoat: 0.55, clearcoatRoughness: 0.3, envMap: env, envMapIntensity: 0.7, side: THREE.DoubleSide,
    });
    const body = new THREE.Mesh(geo, plastic(map));
    const lidTex = new THREE.CanvasTexture(lidCanvas(t.c, logo)); lidTex.colorSpace = THREE.SRGBColorSpace;
    const lid = new THREE.Mesh(new THREE.CircleGeometry(0.962, 96), plastic(lidTex));
    lid.rotation.x = -Math.PI / 2; lid.position.y = Y1 - 0.002;
    const bottom = new THREE.Mesh(new THREE.CircleGeometry(0.8, 64), new THREE.MeshStandardMaterial({ color: t.c, roughness: 0.6 }));
    bottom.rotation.x = Math.PI / 2; bottom.position.y = Y0;
    const inner = new THREE.Group(); inner.add(body, lid, bottom);
    const s = (PH * 0.56) / (Y1 - Y0); inner.scale.setScalar(s);
    const g = new THREE.Group(); g.add(inner);
    g.userData.size = { w: 2 * s, h: (Y1 - Y0) * s, d: 2 * s };
    return g;
  }

  function makeObject(t, env, renderer, logo) {
    return t.k === 'kova' ? makeKova(t, env, renderer, logo) : makePouch(t, env, renderer);
  }

  function shadowMesh(w, h, alpha = 0.3) {
    const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d');
    const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, `rgba(30,15,40,${alpha})`); g.addColorStop(1, 'rgba(30,15,40,0)');
    x.fillStyle = g; x.fillRect(0, 0, 128, 128);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false }));
    m.rotation.x = -Math.PI / 2; return m;
  }

  /* ---------- ortak sahne kurulumu ---------- */
  function stage(el, fov = 24) {
    const canvas = document.createElement('canvas'); canvas.className = 'v3d__canvas'; el.appendChild(canvas);
    const renderer = createRenderer(canvas), env = studioEnv(renderer), scene = new THREE.Scene();
    addLights(scene);
    const camera = new THREE.PerspectiveCamera(fov, 1, 0.1, 200);
    let W = 1, H = 1, visible = true;
    const resize = () => { const r = el.getBoundingClientRect(); W = Math.max(1, r.width); H = Math.max(1, r.height); renderer.setSize(W, H, false); camera.aspect = W / H; camera.updateProjectionMatrix(); };
    new ResizeObserver(resize).observe(el); resize();
    new IntersectionObserver(([e]) => { visible = e.isIntersecting; }, { rootMargin: '120px' }).observe(el);
    return { canvas, renderer, env, scene, camera, get W() { return W; }, get H() { return H; }, get visible() { return visible && !document.hidden; } };
  }
  const fitDistance = (camera, w, h, pad = 1.3) => {
    const vf = THREE.MathUtils.degToRad(camera.fov);
    return Math.max((h * pad) / 2 / Math.tan(vf / 2), (w * pad) / 2 / (Math.tan(vf / 2) * camera.aspect));
  };

  /* ==========================================================
     TEK ÜRÜN (ürün sayfası)
     ========================================================== */
  function single(el, id) {
    if (!webgl) { el.classList.add('v3d--off'); return null; }
    const S = stage(el, 22);
    const root = new THREE.Group(); S.scene.add(root);
    let obj = null, size = { w: 3, h: 5 };
    const st = { ry: 0, rx: 0, vy: 0, target: null, drag: false, idle: 0, t: 0, enter: 0 };

    Promise.all([getTex(id), brandReady]).then(([t, logo]) => {
      obj = makeObject(t, S.env, S.renderer, logo); size = obj.userData.size;
      root.add(obj);
      const sh = shadowMesh(size.w * 1.5, size.w * 0.5, 0.34); sh.position.y = -size.h / 2 - 0.02; root.add(sh);
      el.classList.add('is-ready');
    }).catch(() => el.classList.add('v3d--off'));

    // sürükleyerek çevirme
    let px = 0, py = 0;
    S.canvas.addEventListener('pointerdown', (e) => { st.drag = true; st.target = null; px = e.clientX; py = e.clientY; S.canvas.setPointerCapture(e.pointerId); el.classList.add('is-drag'); });
    S.canvas.addEventListener('pointermove', (e) => {
      if (!st.drag) return;
      const dx = e.clientX - px, dy = e.clientY - py; px = e.clientX; py = e.clientY;
      st.vy = dx * 0.011; st.ry += st.vy; st.rx = clamp(st.rx + dy * 0.004, -0.35, 0.35); st.idle = 0;
    });
    const up = () => { st.drag = false; el.classList.remove('is-drag'); };
    S.canvas.addEventListener('pointerup', up); S.canvas.addEventListener('pointercancel', up);

    const nearest = (face) => { const k = Math.round((st.ry - face) / (Math.PI * 2)); return face + k * Math.PI * 2; };
    const api = {
      front() { st.target = nearest(0); st.idle = 0; },
      back() { st.target = nearest(Math.PI); st.idle = 0; },
      spin() { st.target = st.ry + Math.PI * 2; st.idle = 0; },
      side() { return Math.cos(st.ry) >= 0 ? 'front' : 'back'; },
    };

    let last = performance.now();
    (function loop(now) {
      requestAnimationFrame(loop);
      const dt = Math.min(0.05, (now - last) / 1000); last = now;
      if (!S.visible || !obj) return;
      st.t += dt; st.idle += dt; st.enter = Math.min(1, st.enter + dt * 1.4);
      if (!st.drag) {
        if (st.target !== null) { st.ry = lerp(st.ry, st.target, 1 - Math.pow(0.004, dt)); if (Math.abs(st.ry - st.target) < 0.002) st.target = null; }
        else { st.vy *= Math.pow(0.04, dt); st.ry += st.vy; }
        st.rx = lerp(st.rx, 0, 1 - Math.pow(0.1, dt));
      }
      const sway = reduce ? 0 : smooth(2.5, 4, st.idle) * Math.sin(st.t * 0.6) * 0.28;
      obj.rotation.y = st.ry + sway; obj.rotation.x = st.rx;
      obj.position.y = reduce ? 0 : Math.sin(st.t * 1.1) * 0.06;
      const e = 1 - Math.pow(1 - st.enter, 3);
      root.scale.setScalar(0.9 + 0.1 * e);
      S.camera.position.set(0, size.h * 0.02, fitDistance(S.camera, size.w, size.h, 1.32));
      S.camera.lookAt(0, -size.h * 0.02, 0);
      S.renderer.render(S.scene, S.camera);
      el.dataset.side = api.side();
    })(last);
    return api;
  }

  /* ==========================================================
     ANASAYFA SAHNESİ
     items: [{id, x, y, z, ry, s}]  (x,y: sahne birimi; paket yüksekliği 5)
     ========================================================== */
  function hero(el, items, opts = {}) {
    if (!webgl) { el.classList.add('v3d--off'); return null; }
    const S = stage(el, 22);
    const group = new THREE.Group(); S.scene.add(group);
    const objs = [];
    const ray = new THREE.Raycaster(), mouse = new THREE.Vector2(9, 9), m2 = { x: 0, y: 0, sx: 0, sy: 0 };
    let hover = null;

    Promise.all(items.map(it => getTex(it.id))).then(async (ts) => {
      const logo = await brandReady;
      ts.forEach((t, i) => {
        const it = items[i], o = makeObject(t, S.env, S.renderer, logo);
        const holder = new THREE.Group(); holder.add(o);
        holder.position.set(it.x, it.y, it.z || 0); holder.scale.setScalar(it.s || 1);
        const sh = shadowMesh(o.userData.size.w * 1.6, o.userData.size.w * 0.55, 0.28); sh.position.y = -o.userData.size.h / 2 - 0.05; holder.add(sh);
        o.traverse(m => { m.userData.pick = i; });
        group.add(holder);
        objs.push({ it, o, holder, sh, h: 0, ph: i * 1.7, enter: -i * 0.12 });
      });
      el.classList.add('is-ready');
    }).catch(() => el.classList.add('v3d--off'));

    el.addEventListener('pointermove', (e) => {
      const r = el.getBoundingClientRect();
      mouse.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
      m2.x = mouse.x; m2.y = mouse.y;
    });
    el.addEventListener('pointerleave', () => { mouse.set(9, 9); m2.x = m2.y = 0; });
    el.addEventListener('click', (e) => {
      if (!opts.onPick || !objs.length) return;
      const r = el.getBoundingClientRect(), p = new THREE.Vector2(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
      ray.setFromCamera(p, S.camera);
      const hit = ray.intersectObjects(group.children, true).find(h => h.object.userData.pick !== undefined);
      if (hit) opts.onPick(items[hit.object.userData.pick].id);
    });

    let last = performance.now(), t = 0;
    (function loop(now) {
      requestAnimationFrame(loop);
      const dt = Math.min(0.05, (now - last) / 1000); last = now;
      if (!S.visible || !objs.length) return;
      t += dt;
      // kamerayı sahne genişliğine göre uzaklaştır (dar ekranda paketler küçülür)
      const span = opts.span || { w: 14, h: 8 };
      S.camera.position.set(m2.sx * 0.6, 0.4 + m2.sy * 0.3, fitDistance(S.camera, span.w, span.h, 1.0));
      S.camera.lookAt(0, 0, 0);
      m2.sx = lerp(m2.sx, reduce ? 0 : m2.x, 0.05); m2.sy = lerp(m2.sy, reduce ? 0 : m2.y, 0.05);
      // fareyle gösterilen paket
      ray.setFromCamera(mouse, S.camera);
      const hit = ray.intersectObjects(group.children, true).find(h => h.object.userData.pick !== undefined);
      const nh = hit ? hit.object.userData.pick : null;
      if (nh !== hover && opts.onHover) opts.onHover(nh === null ? null : items[nh].id);
      hover = nh;
      el.style.cursor = hover !== null ? 'pointer' : '';
      objs.forEach((s, i) => {
        s.enter = Math.min(1, s.enter + dt * 0.9);
        const e = reduce ? 1 : 1 - Math.pow(1 - clamp(s.enter), 3);
        s.h = lerp(s.h, hover === i ? 1 : 0, 0.1);
        const fl = reduce ? 0 : Math.sin(t * 0.9 + s.ph) * 0.09;
        s.o.position.y = fl + s.h * 0.3 - (1 - e) * 6;
        s.o.rotation.y = lerp(s.it.ry || 0, 0, s.h) + Math.sin(t * 0.35 + s.ph) * (reduce ? 0 : 0.12) + m2.sx * 0.2;
        s.o.rotation.z = (1 - e) * 0.3;
        s.sh.material.opacity = e * (1 - s.h * 0.35);
      });
      S.renderer.render(S.scene, S.camera);
    })(last);
    return { el };
  }

  return { single, hero, webgl };
})();
