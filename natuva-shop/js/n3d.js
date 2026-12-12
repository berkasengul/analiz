/* ==========================================================
   NATUVA — 3D şişe ve kavanoz motoru (Three.js r158)
   Cam gövde (kenarlarda koyulaşan, yansıyan), içinde sıvı / koruk taneleri / marmelat,
   etrafına sarılı etiket, tırtıklı metal kapak. Ölçüler santimetre; sahnede ölçeklenir.
   N3D.make(id)               → Promise<THREE.Group> (yüksekliği userData.h)
   N3D.grapes(opts)           → 3D üzüm salkımı
   new N3D.Stage(canvas, o)   → renderer + sahne + döngü, hedef pozlara yumuşak geçiş
   N3D.snapshot(id, w, h)     → şeffaf PNG data URL (tools/render.js kullanır)
   ========================================================== */
window.N3D = (() => {
  'use strict';
  const BASE = document.documentElement.dataset.base || '';
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const ok = (() => { try { const c = document.createElement('canvas'); return !!(window.THREE && (c.getContext('webgl2') || c.getContext('webgl'))); } catch (e) { return false; } })();

  /* ---------- şekiller (cm) ---------- */
  const GOLD = '#c8a24e';
  const SHAPES = {
    b720: { prof: [[0, 0], [3.5, .04], [3.84, .3], [3.9, 1], [3.9, 15], [3.76, 16.5], [3.2, 18.4], [2.3, 20.2], [1.74, 21.5], [1.6, 22.3], [1.62, 22.7]],
      label: [2.6, 13.87], cap: { r: 1.8, y: 22.45, h: 2.05, kind: 'twist' }, fill: 21.2 },
    b250: { prof: [[0, 0], [2.7, .04], [2.95, .3], [3.0, .9], [3.0, 9.6], [2.86, 10.6], [2.5, 11.6], [2.2, 12.4], [2.15, 12.9]],
      label: [1.15, 9.45], cap: { r: 2.33, y: 12.6, h: 1.9, kind: 'twist' }, fill: 12.1 },
    dorica: { prof: [[0, 0], [2.5, .04], [2.71, .3], [2.75, .9], [2.75, 12.4], [2.6, 13.4], [2.0, 14.5], [1.42, 15.6], [1.26, 16.6], [1.26, 18.6]],
      label: [1.45, 12.17], cap: { r: 1.44, y: 18.2, h: 3.3, kind: 'plastic', col: '#21422c', top: '#93c45a' }, fill: 15.6, clear: true },
    jar500: { prof: [[0, 0], [3.6, .04], [3.87, .35], [3.9, 1], [3.9, 14.6], [3.72, 15.2], [3.56, 15.5], [3.56, 15.8]],
      label: [3.4, 13.2], cap: { r: 3.74, y: 15.45, h: 1.75, kind: 'lug' }, fill: 15.2, content: 'koruk' },
    jar300: { prof: [[0, 0], [4.1, .04], [4.37, .35], [4.4, 1], [4.4, 7.0], [4.18, 7.25], [4.1, 7.45]],
      label: [1.15, 6.68], cap: { r: 4.28, y: 7.1, h: 1.55, kind: 'lug' }, fill: 7.05, content: 'koruk' },
    jarM: { prof: [[0, 0], [3.55, .04], [3.82, .35], [3.85, 1], [3.85, 7.2], [3.58, 7.45], [3.46, 7.62]],
      label: [.62, 7.03], cap: { r: 3.76, y: 7.3, h: 2.15, kind: 'lug', top: 'lid-marmelat' }, fill: 7.25, content: 'jam' },
  };

  /* ---------- yükleme ---------- */
  const scripts = {};
  const loadScript = (src) => scripts[src] || (scripts[src] = new Promise((res, rej) => {
    const s = document.createElement('script'); s.src = src; s.onload = res; s.onerror = rej; document.head.appendChild(s);
  }));
  const texCache = {};
  function tex(name, srgb = true) {
    return texCache[name] || (texCache[name] = loadScript(`${BASE}tex/${name}.js`).then(() => new Promise((res) => {
      const img = new Image();
      img.onload = () => {
        const t = new THREE.Texture(img);
        if (srgb) t.colorSpace = THREE.SRGBColorSpace;
        t.anisotropy = 8; t.needsUpdate = true; res(t);
      };
      img.src = window.NAT_TEX[name];
    })));
  }

  /* ---------- stüdyo yansıması ---------- */
  const envs = new WeakMap();   // PMREM dokusu renderer'a (WebGL bağlamına) bağlıdır
  function studioEnv(renderer) {
    if (envs.has(renderer)) return envs.get(renderer);
    const pm = new THREE.PMREMGenerator(renderer), sc = new THREE.Scene();
    sc.add(new THREE.Mesh(new THREE.BoxGeometry(30, 30, 30), new THREE.MeshBasicMaterial({ color: 0x4a4244, side: THREE.BackSide })));
    const box = (w, h, x, y, z, i) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(i, i * .97, i * .92), side: THREE.DoubleSide }));
      m.position.set(x, y, z); m.lookAt(0, 0, 0); sc.add(m);
    };
    box(16, 4, 0, 12, 4, 5);        // tepe
    box(2.2, 18, -9, 1, 9, 6);      // sol uzun şerit → camda dikey parlama
    box(1.2, 16, 10, 1, 7, 3.5);    // sağ ince şerit
    box(14, 3, 0, -5, 12, 1.0);     // alt dolgu
    box(6, 12, -4, 2, -13, 2.4);    // arka kontur
    box(5, 12, 9, 0, -9, 1.8);
    const envTex = pm.fromScene(sc, 0.03).texture;
    pm.dispose();
    envs.set(renderer, envTex);
    return envTex;
  }

  /* ---------- geometri yardımcıları ---------- */
  function smoothProfile(pts, n = 120) {
    const v = pts.map(([r, y]) => new THREE.Vector2(r, y));
    const curve = new THREE.SplineCurve(v);
    return curve.getSpacedPoints(n).map((p) => new THREE.Vector2(Math.max(0, p.x), p.y));
  }
  function insetProfile(pts, d, top) {
    // sıvı: camın d kadar içinde, top yüksekliğinde düz yüzey
    const out = [];
    for (const p of pts) {
      if (p.y > top) break;
      out.push(new THREE.Vector2(Math.max(0, p.x - d), Math.max(d * .8, p.y)));
    }
    const last = out[out.length - 1];
    out.push(new THREE.Vector2(last.x * .995, top), new THREE.Vector2(0, top));
    out[0] = new THREE.Vector2(0, d * .8);
    return out;
  }

  // camın kenarları koyulaşsın / parlasın (fresnel): görüş açısına göre opaklık artar
  function glassMat(env, tint = '#eef3ef', base = .1) {
    const m = new THREE.MeshPhysicalMaterial({
      color: tint, roughness: .04, metalness: 0, transparent: true, opacity: base, envMap: env, envMapIntensity: 1.7,
      clearcoat: 1, clearcoatRoughness: .02, depthWrite: false, side: THREE.FrontSide,
    });
    m.userData.fade = 1;
    m.onBeforeCompile = (sh) => {
      sh.uniforms.uFade = { get value() { return m.userData.fade; } };
      sh.fragmentShader = 'uniform float uFade;\n' + sh.fragmentShader.replace('#include <dithering_fragment>',
        `#include <dithering_fragment>
        float fr = pow(1.0 - clamp(abs(dot(normalize(vNormal), normalize(vViewPosition))), 0.0, 1.0), 2.6);
        gl_FragColor.a = clamp(gl_FragColor.a + fr * 0.75 * uFade, 0.0, 0.92 * uFade);
        gl_FragColor.rgb = mix(gl_FragColor.rgb, gl_FragColor.rgb * vec3(0.78, 0.86, 0.8), fr * 0.6);`);
    };
    return m;
  }

  function capMesh(c, env, topTex) {
    const g = new THREE.Group();
    const metal = c.kind !== 'plastic';
    const seg = 160;
    const geo = new THREE.CylinderGeometry(c.r, c.r, c.h, seg, 4, true);
    // tırtık: yan yüzeyde ince dikey oluklar
    const pos = geo.attributes.position;
    const ridges = c.kind === 'twist' ? 72 : c.kind === 'lug' ? 0 : 48;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i), z = pos.getZ(i), y = pos.getY(i);
      const a = Math.atan2(x, z);
      let k = 1;
      if (ridges) k += 0.012 * Math.max(0, Math.sin(a * ridges)) ** 0.5;
      if (c.kind === 'lug') k += -0.012 * (Math.abs(y) > c.h * .38 ? 1 : 0) + 0.006 * Math.cos(a * 4) ** 8;
      pos.setX(i, x * k); pos.setZ(i, z * k);
    }
    geo.computeVertexNormals();
    const mat = metal
      ? new THREE.MeshPhysicalMaterial({ color: GOLD, metalness: 1, roughness: .3, envMap: env, envMapIntensity: 1.6, clearcoat: .6, clearcoatRoughness: .15 })
      : new THREE.MeshPhysicalMaterial({ color: c.col || '#222', metalness: 0, roughness: .35, envMap: env, envMapIntensity: .8, clearcoat: .6 });
    const side = new THREE.Mesh(geo, mat);
    side.position.y = c.y + c.h / 2;
    g.add(side);
    // üst disk (baskılı kapak üstü ya da metal)
    let topMat = mat;
    if (topTex) {
      topMat = new THREE.MeshPhysicalMaterial({ map: topTex, roughness: .42, metalness: 0, envMap: env, envMapIntensity: .6, clearcoat: .5 });
    } else if (c.top) {
      topMat = new THREE.MeshPhysicalMaterial({ color: c.top, roughness: .45, metalness: 0, envMap: env, envMapIntensity: .6, clearcoat: .4 });
    }
    const top = new THREE.Mesh(new THREE.CircleGeometry(c.r * .995, seg), topMat);
    top.rotation.x = -Math.PI / 2;
    top.rotation.z = Math.PI;
    top.position.y = c.y + c.h + .002;
    g.add(top);
    // alt kenar halkası (kapak eteği)
    const rim = new THREE.Mesh(new THREE.TorusGeometry(c.r * 1.002, c.h * .05, 10, seg), mat);
    rim.rotation.x = Math.PI / 2; rim.position.y = c.y + c.h * .04;
    g.add(rim);
    const rim2 = rim.clone(); rim2.position.y = c.y + c.h * .97; rim2.scale.setScalar(.996);
    g.add(rim2);
    return g;
  }

  /* ---------- ürün nesnesi ---------- */
  const DATA = () => (window.NATUVA_DATA && window.NATUVA_DATA.p3d) || {};
  async function make(id, renderer) {
    const spec = DATA()[id];
    if (!spec) throw new Error('3D ürün yok: ' + id);
    const env = studioEnv(renderer);
    if (spec.shape === 'box') return makeBox(spec, env);
    const S = SHAPES[spec.shape];
    const [labelT, contentT, topT] = await Promise.all([
      tex(spec.label),
      S.content === 'koruk' ? tex(spec.content || 'koruk') : null,
      S.cap.top && S.cap.top.startsWith('lid') ? tex(S.cap.top) : null,
    ]);
    const g = new THREE.Group();
    const prof = smoothProfile(S.prof);
    const R = Math.max(...S.prof.map((p) => p[0]));
    // içerik
    const inner = insetProfile(prof, .22, S.fill);
    let contentMat;
    if (S.content === 'koruk') {
      contentT.wrapS = contentT.wrapT = THREE.RepeatWrapping; contentT.repeat.set(3, 1.6);
      contentMat = new THREE.MeshPhysicalMaterial({ map: contentT, roughness: .3, clearcoat: .7, envMap: env, envMapIntensity: .6 });
    } else if (S.content === 'jam') {
      contentMat = new THREE.MeshPhysicalMaterial({ color: spec.liquid || '#3b0d22', roughness: .18, clearcoat: 1, envMap: env, envMapIntensity: .7 });
    } else {
      contentMat = new THREE.MeshPhysicalMaterial({
        color: spec.liquid || '#3b0d22', roughness: .08, metalness: 0, clearcoat: 1, clearcoatRoughness: .05, envMap: env, envMapIntensity: .9,
        transparent: !!S.clear, opacity: S.clear ? .82 : 1, sheen: .3, sheenColor: new THREE.Color(spec.liquid || '#3b0d22').multiplyScalar(2.2),
      });
    }
    const liq = new THREE.Mesh(new THREE.LatheGeometry(inner, 96), contentMat);
    liq.renderOrder = 1;
    g.add(liq);
    // etiket: düz gövde bölümünü saran açık silindir; u=0.5 kameraya (+z) bakar
    const [l0, l1] = S.label;
    const lr = R * 1.006;
    const lg = new THREE.CylinderGeometry(lr, lr, l1 - l0, 180, 1, true, Math.PI, Math.PI * 2);
    labelT.wrapS = THREE.RepeatWrapping;
    const lmat = new THREE.MeshPhysicalMaterial({ map: labelT, roughness: .62, metalness: 0, envMap: env, envMapIntensity: .55, clearcoat: .25, clearcoatRoughness: .5 });
    const lab = new THREE.Mesh(lg, lmat);
    lab.position.y = (l0 + l1) / 2;
    lab.renderOrder = 2;
    g.add(lab);
    // cam
    const glass = new THREE.Mesh(new THREE.LatheGeometry(prof, 128), glassMat(env, spec.glass || '#eef3ef'));
    glass.renderOrder = 3;
    g.add(glass);
    // kapak
    g.add(capMesh(S.cap, env, topT));
    const h = S.cap.y + S.cap.h;
    g.userData = { h, r: R, id, shape: spec.shape };
    return g;
  }

  // karton kutu (mısır unu): ön/arka gerçek ambalaj fotoğrafı, yanlar
  async function makeBox(spec, env) {
    const [w, h, d] = spec.dims;
    const [f, b, sd, s2, tp] = await Promise.all([tex(spec.front), tex(spec.back), tex(spec.side), tex(spec.side2 || spec.side), tex(spec.top)]);
    const mat = (t) => new THREE.MeshPhysicalMaterial({ map: t, roughness: .55, metalness: 0, clearcoat: .35, clearcoatRoughness: .4, envMap: env, envMapIntensity: .5 });
    const geo = new THREE.BoxGeometry(w, h, d, 1, 1, 1);
    // köşeleri hafif yuvarlatmak yerine kenarlarda ince koyu çizgi hissi için normal haritası kullanılmaz; sade karton
    const m = new THREE.Mesh(geo, [mat(s2), mat(sd), mat(tp), mat(tp), mat(f), mat(b)]);
    m.position.y = h / 2;
    const g = new THREE.Group();
    g.add(m);
    g.userData = { h, r: Math.max(w, d) / 2, id: spec.id, shape: 'box' };
    return g;
  }

  /* ---------- 3D üzüm salkımı ---------- */
  function grapes(renderer, o = {}) {
    const env = studioEnv(renderer);
    const g = new THREE.Group();
    const col = new THREE.Color(o.color || '#3a1838');
    const mat = new THREE.MeshPhysicalMaterial({
      color: col, roughness: .38, metalness: 0, clearcoat: .55, clearcoatRoughness: .35,
      sheen: 1, sheenRoughness: .6, sheenColor: new THREE.Color('#9b8fb0'), envMap: env, envMapIntensity: .9,
    });
    const geo = new THREE.SphereGeometry(1, 40, 28);
    const rows = o.rows || [6, 7, 6, 6, 5, 5, 4, 3, 2, 1];
    let seed = o.seed || 7;
    const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    const r = o.r || .62;
    rows.forEach((n, i) => {
      const y = -i * r * 1.45;
      const ring = Math.max(.001, (n - 1) * r * .52);
      for (let j = 0; j < n; j++) {
        const a = j / n * Math.PI * 2 + i * .7;
        const m = new THREE.Mesh(geo, mat);
        const rr = r * (.9 + rnd() * .2);
        m.scale.set(rr, rr * 1.06, rr);
        m.position.set(Math.cos(a) * ring + (rnd() - .5) * .12, y + (rnd() - .5) * .2, Math.sin(a) * ring + (rnd() - .5) * .12);
        g.add(m);
      }
    });
    // sap
    const stem = new THREE.TubeGeometry(new THREE.CatmullRomCurve3([
      new THREE.Vector3(0, -1.2, 0), new THREE.Vector3(.1, .9, 0), new THREE.Vector3(.5, 1.9, .2), new THREE.Vector3(1.2, 2.4, .1)]), 24, .11, 8);
    g.add(new THREE.Mesh(stem, new THREE.MeshStandardMaterial({ color: '#5b4a2c', roughness: .8 })));
    if (o.leaf !== false) {
      tex('leaf').then((t) => {
        const lm = new THREE.MeshStandardMaterial({ map: t, transparent: true, alphaTest: .4, side: THREE.DoubleSide, roughness: .6, envMap: env, envMapIntensity: .4 });
        const lf = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 4.2), lm);
        lf.position.set(-1.6, 1.6, -.8); lf.rotation.set(-.5, .6, .5);
        g.add(lf);
      }).catch(() => {});
    }
    g.userData.h = rows.length * r * 1.45 + 2.4;
    g.userData.r = 2.2;
    return g;
  }

  // yere düşen yumuşak gölge
  let shadowTex = null;
  function shadow(w) {
    if (!shadowTex) {
      const c = document.createElement('canvas'); c.width = c.height = 256;
      const x = c.getContext('2d'); const gr = x.createRadialGradient(128, 128, 0, 128, 128, 128);
      gr.addColorStop(0, 'rgba(0,0,0,0.55)'); gr.addColorStop(.45, 'rgba(0,0,0,0.22)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
      x.fillStyle = gr; x.fillRect(0, 0, 256, 256);
      shadowTex = new THREE.CanvasTexture(c);
    }
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, w * .42), new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false, opacity: .7 }));
    m.rotation.x = -Math.PI / 2;
    return m;
  }

  function createRenderer(canvas, keep) {
    const r = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance', preserveDrawingBuffer: !!keep });
    r.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
    r.outputColorSpace = THREE.SRGBColorSpace;
    r.toneMapping = THREE.ACESFilmicToneMapping;
    r.toneMappingExposure = 1.08;
    r.setClearColor(0x000000, 0);
    return r;
  }
  function lights(scene) {
    scene.add(new THREE.HemisphereLight(0xfff6ea, 0x3a2a30, .55));
    const key = new THREE.DirectionalLight(0xfff1e0, 1.5); key.position.set(-4, 6, 7); scene.add(key);
    const rim = new THREE.DirectionalLight(0xe8dcff, .9); rim.position.set(6, 3, -5); scene.add(rim);
    const fill = new THREE.DirectionalLight(0xffffff, .35); fill.position.set(3, -2, 6); scene.add(fill);
  }

  /* ---------- sahne: ürün yuvaları + hedef pozlara yumuşak geçiş ----------
     Her yuva (slot) bir pivot: x,y (sahne birimi), s (ölçek), ry (dönüş), o (görünürlük)
     set(slot, pose) hedefi değiştirir; döngü her karede yaklaşır (kritik sönümlü yay). */
  class Stage {
    constructor(canvas, o = {}) {
      this.canvas = canvas;
      this.o = o;
      this.r = createRenderer(canvas, o.keep);
      this.scene = new THREE.Scene();
      this.cam = new THREE.PerspectiveCamera(o.fov || 24, 1, .1, 400);
      this.cam.position.set(0, 0, o.dist || 60);
      lights(this.scene);
      this.slots = {};
      this.pointer = { x: 0, y: 0, tx: 0, ty: 0 };
      this.t0 = performance.now();
      this.running = false;
      this.resize();
      new ResizeObserver(() => this.resize()).observe(canvas);
      if (o.pointer !== false) addEventListener('pointermove', (e) => { this.pointer.tx = e.clientX / innerWidth * 2 - 1; this.pointer.ty = e.clientY / innerHeight * 2 - 1; }, { passive: true });
      document.addEventListener('visibilitychange', () => (document.hidden ? this.stop() : this.start()));
    }
    resize() {
      const w = this.canvas.clientWidth || 1, h = this.canvas.clientHeight || 1;
      this.r.setSize(w, h, false);
      this.cam.aspect = w / h;
      this.cam.updateProjectionMatrix();
      // sahne birimi: ekran yüksekliği = 20 birim (dikey), genişlik orana göre
      this.unit = 20;
      this.cam.position.z = (this.unit / 2) / Math.tan(THREE.MathUtils.degToRad(this.cam.fov / 2));
      this.aspect = w / h;
      this.render();
    }
    // ekran koordinatı (−1..1) → sahne
    sx(v) { return v * this.unit / 2 * this.aspect; }
    sy(v) { return v * this.unit / 2; }
    async add(key, id, pose = {}) {
      if (this.slots[key]) return this.slots[key];
      const piv = new THREE.Group();
      const spin = new THREE.Group();
      piv.add(spin);
      const slot = this.slots[key] = { piv, spin, obj: null, id: null, cur: { x: 0, y: 0, s: 1, ry: 0, rx: 0, rz: 0, o: 0, ...pose }, tgt: { x: 0, y: 0, s: 1, ry: 0, rx: 0, rz: 0, o: 1, ...pose }, vel: {}, auto: pose.auto || 0, float: pose.float ?? 1, drag: 0 };
      this.scene.add(piv);
      if (id) await this.setProduct(key, id);
      this.start();
      return slot;
    }
    async setProduct(key, id, obj) {
      const slot = this.slots[key];
      if (slot.id === id && slot.obj) return;
      slot.id = id;
      const o = obj || (id === 'grapes' ? grapes(this.r) : await make(id, this.r));
      if (slot.id !== id) return;
      if (slot.obj) { slot.spin.remove(slot.obj); }
      const h = o.userData.h;
      const wrap = new THREE.Group();
      o.position.y = id === 'grapes' ? 0 : -h / 2;
      wrap.add(o);
      if (id !== 'grapes' && this.o.shadow !== false) {
        const sh = shadow(o.userData.r * 4.2);
        sh.position.y = -h / 2 - .02;
        wrap.add(sh);
        wrap.userData.sh = sh;
      }
      // normalize: yükseklik 1 birim → poz ölçeği s doğrudan ekran yüksekliği oranı
      // normalize: varsayılan olarak yükseklik 1 birim; real:true → gerçek boy oranı (24 cm = 1 birim)
      const tg = this.slots[key].tgt;
      const wmax = tg.wmax || 9;                     // genişlik sınırı (yükseklik birimiyle)
      wrap.scale.setScalar(1 / (tg.real ? 24 : Math.max(h, (o.userData.r * 2) / wmax)));
      slot.obj = wrap;
      slot.spin.add(wrap);
      this.setOpacity(slot, slot.cur.o);
      this.render();
    }
    set(key, pose) { const s = this.slots[key]; if (s) Object.assign(s.tgt, pose); this.start(); }
    setOpacity(slot, o) {
      slot.piv.visible = o > .01;
      if (!slot.obj) return;
      slot.obj.traverse((m) => {
        if (!m.material) return;
        if (m.userData.baseOp == null) m.userData.baseOp = m.material.opacity;
        const t = m.material.transparent;
        if (o < .999 && !t) { m.material.transparent = true; m.material.needsUpdate = true; m.userData.madeT = true; }
        if (o >= .999 && m.userData.madeT) { m.material.transparent = false; m.material.needsUpdate = true; m.userData.madeT = false; }
        m.material.opacity = m.userData.baseOp * o;
        if (m.material.userData.fade !== undefined) m.material.userData.fade = o;
      });
    }
    start() { if (!this.running) { this.running = true; this.last = performance.now(); requestAnimationFrame((t) => this.loop(t)); } }
    stop() { this.running = false; }
    loop(now) {
      if (!this.running) return;
      const dt = Math.min(.1, (now - this.last) / 1000);
      this.last = now;
      const T = (now - this.t0) / 1000;
      const p = this.pointer;
      p.x = lerp(p.x, p.tx, 1 - Math.exp(-dt * 4)); p.y = lerp(p.y, p.ty, 1 - Math.exp(-dt * 4));
      let moving = false;
      for (const k in this.slots) {
        const s = this.slots[k];
        const k1 = 1 - Math.exp(-dt * (s.tgt.k || 5.2));
        for (const f of ['x', 'y', 's', 'ry', 'rx', 'rz', 'o']) {
          const d = s.tgt[f] - s.cur[f];
          if (Math.abs(d) > 1e-4) { s.cur[f] += d * k1; moving = true; } else s.cur[f] = s.tgt[f];
        }
        const c = s.cur;
        const fl = reduce ? 0 : (s.tgt.float ?? 1);
        s.piv.position.set(this.sx(c.x), this.sy(c.y) + Math.sin(T * 1.1 + c.x * 3) * .12 * fl, 0);
        s.piv.scale.setScalar(Math.max(1e-3, c.s * this.unit));
        s.piv.rotation.set(c.rx + p.y * .06 * fl, c.ry, c.rz + Math.sin(T * .8 + c.x) * .02 * fl);
        if (!s.drag && !reduce) s.spin.rotation.y += (s.tgt.auto || 0) * dt;
        s.spin.rotation.y += (s.spinV || 0) * dt; s.spinV = (s.spinV || 0) * Math.exp(-dt * 2.5);
        if (!s.tgt.auto && !s.drag && Math.abs(s.spinV || 0) < .05) {
          // otomatik dönmeyen ürün: öne dön (en yakın tam tura), istenirse hafifçe salınır
          const r = s.spin.rotation.y, tgt = Math.round(r / (Math.PI * 2)) * Math.PI * 2 + (reduce ? 0 : Math.sin(T * .55 + c.x * 2) * (s.tgt.sway || 0));
          s.spin.rotation.y = lerp(r, tgt, 1 - Math.exp(-dt * 3));
        }
        s.piv.rotation.y += p.x * .25 * fl;
        this.setOpacity(s, c.o);
        if (s.obj && s.obj.userData.sh) s.obj.userData.sh.visible = (s.tgt.shadow ?? 1) > 0;
      }
      const vis = Object.values(this.slots).some((s) => s.cur.o > .01 || s.tgt.o > .01);
      if (vis || this.wasVis) this.r.render(this.scene, this.cam);
      this.wasVis = vis;
      requestAnimationFrame((t) => this.loop(t));
    }
    render() { this.r.render(this.scene, this.cam); }
    // sürükleyerek döndür (el: dinlenecek eleman)
    draggable(key, el) {
      let x0 = 0, last = 0, lt = 0, cur = null;
      const K = () => (typeof key === 'function' ? key() : key);
      el.addEventListener('pointerdown', (e) => {
        cur = K();
        const s = this.slots[cur]; if (!s) return;
        s.drag = 1; x0 = last = e.clientX; lt = performance.now();
        el.setPointerCapture(e.pointerId);
      });
      el.addEventListener('pointermove', (e) => {
        const s = this.slots[cur]; if (!s || !s.drag) return;
        const dx = e.clientX - last; last = e.clientX;
        s.spin.rotation.y += dx * .012;
        const now = performance.now(); s.spinV = dx * .012 / Math.max(.008, (now - lt) / 1000); lt = now;
      });
      const up = () => { const s = this.slots[cur]; if (s) s.drag = 0; };
      el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
    }
  }

  /* ---------- tek seferlik render (mağaza kartları için) ---------- */
  async function snapshot(id, w = 600, h = 800, o = {}) {
    const c = document.createElement('canvas');
    c.width = w; c.height = h;
    c.style.width = w + 'px'; c.style.height = h + 'px';
    document.body.appendChild(c);
    const st = new Stage(c, { keep: true, pointer: false, shadow: o.shadow });
    st.r.setPixelRatio(1);
    st.r.setSize(w, h, false);
    st.resize();
    await st.add('a', id, { x: 0, y: o.y ?? -.02, s: o.s ?? .86, ry: o.ry ?? -.35, o: 1, float: 0, auto: 0, wmax: (w / h) * .86 / (o.s ?? .86) });
    const s = st.slots.a; s.cur = { ...s.tgt };
    s.piv.position.set(0, st.sy(s.cur.y), 0); s.piv.scale.setScalar(s.cur.s * st.unit); s.piv.rotation.set(0, s.cur.ry, 0);
    st.stop();
    st.render();
    const url = c.toDataURL(o.type || 'image/png', .9);
    c.remove();
    return url;
  }

  return { ok, make, grapes, Stage, snapshot, SHAPES, tex };
})();
