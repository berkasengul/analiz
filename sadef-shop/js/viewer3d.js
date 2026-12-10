/* ==========================================================
   SADEF — 3D paket görüntüleyici
   - Poşet (Fruwy doypack, Melmond draje/şerit): gerçek ön yüz + besin değerli arka yüz
   - Kova (Fruwy): ön fotoğraf silindire izdüşürülür, kapakta logo
   SadefViewer.single(el, id, opts) → tek paket (sürükle-çevir, ön/arka, load() ile ürün değiştir)
   SadefViewer.snapshot(ids, opts)  → şeffaf zeminli render (tools/render3d.js kullanır)
   Dokular tex/<ürün>.js içinde data URI olarak durur (dosyadan açınca da çalışsın diye).
   ========================================================== */
window.SadefViewer = (() => {
  'use strict';
  const BASE = document.documentElement.dataset.base || '';
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const smooth = (e0, e1, x) => { const t = clamp((x - e0) / (e1 - e0)); return t * t * (3 - 2 * t); };
  const lerp = (a, b, t) => a + (b - a) * t;
  const ease = (t) => 1 - Math.pow(1 - clamp(t), 3);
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
  let brandP = null;
  const brandReady = () => brandP || (brandP = loadScript(`${BASE}tex/_brand.js`).then(() => loadImg(window.SADEF_TEX._fruwy)).catch(() => null));

  /* ---------- renderer, stüdyo ışığı ---------- */
  function createRenderer(canvas, keep) {
    const r = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance', preserveDrawingBuffer: !!keep });
    r.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
    r.outputColorSpace = THREE.SRGBColorSpace;
    r.toneMapping = THREE.NoToneMapping;
    r.setClearColor(0x000000, 0);
    return r;
  }
  // yumuşak kutu ışıklı stüdyo: folyoda uzun, temiz parlama çizgileri verir
  function studioEnv(renderer) {
    const pm = new THREE.PMREMGenerator(renderer), sc = new THREE.Scene();
    sc.add(new THREE.Mesh(new THREE.BoxGeometry(30, 30, 30), new THREE.MeshBasicMaterial({ color: 0x55505a, side: THREE.BackSide })));
    const box = (w, h, x, y, z, i) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(i, i, i), side: THREE.DoubleSide }));
      m.position.set(x, y, z); m.lookAt(0, 0, 0); sc.add(m);
    };
    box(16, 4, 0, 12, 5, 4.5);     // tepe softbox
    box(2.6, 16, -10, 1, 8, 4.2);  // sol şerit — ön yüzde dikey parlama
    box(1.8, 14, 11, 1, 6, 2.6);   // sağ şerit
    box(14, 2.5, 0, -4, 13, 1.2);  // alt dolgu
    box(6, 10, 0, 2, -13, 2.0);    // arka kontur
    const env = pm.fromScene(sc, 0.02).texture; pm.dispose(); return env;
  }
  function addLights(scene, rim) {
    scene.add(new THREE.HemisphereLight(0xffffff, 0xa898aa, 0.75));
    const key = new THREE.DirectionalLight(0xffffff, 1.25); key.position.set(4, 6, 8); scene.add(key);
    const fill = new THREE.DirectionalLight(0xfff4ea, 0.35); fill.position.set(-6, 1, 6); scene.add(fill);
    const back = new THREE.DirectionalLight(rim ? new THREE.Color(rim) : 0xfff0e0, rim ? 1.8 : 1.0); back.position.set(-5, 4, -6); scene.add(back);
    const back2 = new THREE.DirectionalLight(rim ? new THREE.Color(rim) : 0xffffff, rim ? 1.3 : 0.7); back2.position.set(6, 2, -5); scene.add(back2);
    return { back, back2 };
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
    const g = new THREE.PlaneGeometry(PW, PH, 110, 160);
    const pos = g.attributes.position, uv = g.attributes.uv;
    const D = 0.52, seal = 0.024, top = 0.885;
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
      z += 0.009 * Math.sin(u * 23 + v * 7) * Math.sin(v * 31) * sx * smooth(0.6, 0.86, v);   // üstte hafif kırışıklık
      z -= 0.08 * sx * smooth(0.12, 0, v) * Math.pow(Math.abs(2 * uu - 1), 3);          // körük
      pos.setZ(i, z);
    }
    g.computeVertexNormals();
    return (geoCache[key] = g);
  }
  function foilMaterial(map, env) {
    return new THREE.MeshPhysicalMaterial({
      map, emissiveMap: map, emissive: 0xffffff, emissiveIntensity: 0.16,
      color: 0xf4f4f4, roughness: 0.4, metalness: 0, clearcoat: 0.7, clearcoatRoughness: 0.28,
      envMap: env, envMapIntensity: 0.6, alphaTest: 0.5,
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
    const geo = new THREE.LatheGeometry(prof, 180).toNonIndexed();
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
      map: m, emissiveMap: m, emissive: 0xffffff, emissiveIntensity: 0.16, color: 0xf2f2f2,
      roughness: 0.38, clearcoat: 0.8, clearcoatRoughness: 0.2, envMap: env, envMapIntensity: 0.75, side: THREE.DoubleSide,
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
    const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, `rgba(20,8,28,${alpha})`); g.addColorStop(1, 'rgba(20,8,28,0)');
    x.fillStyle = g; x.fillRect(0, 0, 128, 128);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false }));
    m.rotation.x = -Math.PI / 2; return m;
  }

  /* ---------- ortak sahne kurulumu ---------- */
  function stage(el, fov, rim) {
    const canvas = document.createElement('canvas'); canvas.className = 'v3d__canvas'; el.appendChild(canvas);
    const renderer = createRenderer(canvas), env = studioEnv(renderer), scene = new THREE.Scene();
    const lights = addLights(scene, rim);
    const camera = new THREE.PerspectiveCamera(fov, 1, 0.1, 200);
    let W = 1, H = 1, visible = true;
    const resize = () => { const r = el.getBoundingClientRect(); W = Math.max(1, r.width); H = Math.max(1, r.height); renderer.setSize(W, H, false); camera.aspect = W / H; camera.updateProjectionMatrix(); };
    new ResizeObserver(resize).observe(el); resize();
    new IntersectionObserver(([e]) => { visible = e.isIntersecting; }, { rootMargin: '120px' }).observe(el);
    return { canvas, renderer, env, scene, camera, lights, get visible() { return visible && !document.hidden; } };
  }
  const fitDistance = (camera, w, h, pad = 1.3) => {
    const vf = THREE.MathUtils.degToRad(camera.fov);
    return Math.max((h * pad) / 2 / Math.tan(vf / 2), (w * pad) / 2 / (Math.tan(vf / 2) * camera.aspect));
  };

  /* ==========================================================
     TEK ÜRÜN (ürün sayfası, anasayfa vitrini)
     opts: { pad, rim, ry, shadow, onReady }
     api: front(), back(), spin(), side(), load(id, rim), preload(ids)
     ========================================================== */
  function single(el, id, opts = {}) {
    if (!webgl) { el.classList.add('v3d--off'); return null; }
    const S = stage(el, 22, opts.rim);
    const root = new THREE.Group(); S.scene.add(root);
    const sh = opts.shadow === false ? null : shadowMesh(4.6, 1.4, 0.42); if (sh) root.add(sh);
    let obj = null, size = { w: 3.3, h: 5 }, swap = null, loadSeq = 0;
    const st = { ry: 0, rx: 0, vy: 0, target: null, drag: false, idle: 0, t: 0, enter: 0 };

    const build = (nid) => Promise.all([getTex(nid), brandReady()]).then(([t, logo]) => makeObject(t, S.env, S.renderer, logo));
    const place = (o) => {
      size = o.userData.size;
      if (sh) { sh.scale.set(size.w / 3.1, 1, 1); }
    };
    build(id).then((o) => { if (obj || loadSeq) return; obj = o; place(o); root.add(o); el.classList.add('is-ready'); if (opts.onReady) opts.onReady(); })
      .catch(() => el.classList.add('v3d--off'));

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
      el,
      front() { st.target = nearest(0); st.idle = 0; },
      back() { st.target = nearest(Math.PI); st.idle = 0; },
      spin() { st.target = st.ry + Math.PI * 2; st.idle = 0; },
      side() { return Math.cos(st.ry) >= 0 ? 'front' : 'back'; },
      load(nid, rim) {
        const seq = ++loadSeq;
        return build(nid).then((o) => {
          if (seq !== loadSeq) return;
          if (!obj) { obj = o; place(o); root.add(o); el.classList.add('is-ready'); return; }   // ilk paket henüz gelmemişti
          if (rim) { S.lights.back.color.set(rim); S.lights.back2.color.set(rim); }
          if (swap) { root.remove(swap.old); obj = swap.nu; obj.scale.setScalar(1); }
          st.ry = nearest(0); st.target = null; st.vy = 0;
          swap = { old: obj, nu: o, t: 0 };
          o.scale.setScalar(0.001); root.add(o);
        });
      },
      preload(ids) { ids.forEach((i) => getTex(i)); },
    };

    let last = performance.now();
    (function loop(now) {
      requestAnimationFrame(loop);
      const dt = Math.min(0.05, (now - last) / 1000); last = now;
      if (!S.visible || !obj) return;
      st.t += dt; st.idle += dt; st.enter = Math.min(1, st.enter + dt * 1.2);
      if (!st.drag) {
        if (st.target !== null) { st.ry = lerp(st.ry, st.target, 1 - Math.pow(0.004, dt)); if (Math.abs(st.ry - st.target) < 0.002) st.target = null; }
        else { st.vy *= Math.pow(0.04, dt); st.ry += st.vy; }
        st.rx = lerp(st.rx, 0, 1 - Math.pow(0.1, dt));
      }
      const base = opts.ry || 0;
      const sway = reduce ? 0 : smooth(2.5, 4, st.idle) * Math.sin(st.t * 0.55) * 0.3;
      // ürün değişimi: eski paket dönerek küçülür, yenisi dönerek gelir
      if (swap) {
        swap.t += dt * (reduce ? 10 : 1.5);
        const a = ease(swap.t * 2.2), b = ease((swap.t - 0.3) * 1.6);
        if (swap.old) { swap.old.scale.setScalar(Math.max(0.001, 1 - a)); swap.old.rotation.y += dt * 8 * (1 - a); }
        swap.nu.scale.setScalar(Math.max(0.001, b));
        swap.nu.rotation.y = st.ry + base + (1 - b) * -2.4;
        if (b >= 1) {
          if (swap.old) root.remove(swap.old);
          obj = swap.nu; place(obj); swap = null; st.idle = 0;
        } else if (b > 0.3) place(swap.nu);
      }
      if (!swap) { obj.rotation.y = st.ry + base + sway; obj.rotation.x = st.rx; }
      const fl = reduce ? 0 : Math.sin(st.t * 1.1) * 0.07;
      root.children.forEach((c) => { if (c !== sh) c.position.y = fl; });
      if (sh) { sh.position.y = -size.h / 2 - 0.05; sh.material.opacity = 1 - fl * 2; }
      root.scale.setScalar(0.92 + 0.08 * ease(st.enter));
      S.camera.position.set(0, 0.1, fitDistance(S.camera, 3.6, 5.3, opts.pad || 1.3));
      S.camera.lookAt(0, -0.1, 0);
      S.renderer.render(S.scene, S.camera);
      el.dataset.side = api.side();
    })(last);
    return api;
  }

  /* ==========================================================
     RENDER (araç): şeffaf zeminli PNG kareleri
     snapshot(['freeze-dried-mango'], { angles: [-.5, 0, .5], w: 480, h: 640 }) → { id: [dataURL, …] }
     ========================================================== */
  async function snapshot(ids, o = {}) {
    const w = o.w || 480, h = o.h || 640, angles = o.angles || [0];
    const canvas = document.createElement('canvas'); canvas.width = w; canvas.height = h;
    const renderer = createRenderer(canvas, true); renderer.setPixelRatio(1); renderer.setSize(w, h, false);
    const env = studioEnv(renderer), out = {};
    const logo = await brandReady();
    for (const id of ids) {
      const t = await getTex(id);
      const scene = new THREE.Scene(); addLights(scene, o.rim);
      const obj = makeObject(t, env, renderer, logo); scene.add(obj);
      const cam = new THREE.PerspectiveCamera(20, w / h, 0.1, 200);
      const sz = obj.userData.size;
      cam.position.set(0, o.cy == null ? 0.5 : o.cy, fitDistance(cam, sz.w + 0.5, sz.h + 0.3, o.pad || 1.04));
      cam.lookAt(0, 0, 0);
      out[id] = angles.map((a) => { obj.rotation.y = a; renderer.render(scene, cam); return canvas.toDataURL('image/png'); });
    }
    renderer.dispose();
    return out;
  }

  return { single, snapshot, webgl, getTex };
})();
