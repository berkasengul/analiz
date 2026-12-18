/* ==========================================================
   SADEF — 3D paket görüntüleyici
   - Poşet (doypack): gerçek ön yüz + besin değerli arka yüz
   - Kova: ön fotoğraf silindire izdüşürülür, kapakta logo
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
  // birden çok ürün aynı poşeti paylaşır (5'li/10'lu paketler): ürün → doku anahtarı
  const texKey = (id) => { const p = ((window.SADEF_DATA || {}).products || []).find((x) => x.id === id); return (p && p.tx) || id; };
  function getTex(pid) {
    const id = texKey(pid);
    return texCache[id] || (texCache[id] = loadScript(`${BASE}tex/${id}.js`).then(() => {
      const t = window.SADEF_TEX[id];
      return Promise.all([loadImg(t.f), t.b ? loadImg(t.b) : null]).then(([f, b]) => Object.assign({}, t, { fi: f, bi: b }));
    }));
  }
  let brandP = null;
  // kova kapağı logosu: bu katalogda kova yok, yüklenecek logo yok
  const brandReady = () => brandP || (brandP = Promise.resolve(null));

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

  /* ---------- poşet (doypack) ----------
     Ön ve arka yaprak ayrı ızgaralar: yan dikişler düz, gövde şişkin, altta körük açılır,
     üstte kilit (zip) ve tırtıklı kaynak. Kırışık normal haritası + kenarlarda ortam gölgesi. */
  const PH = 5;
  const SEAL = 0.024, ZIP = 0.872, TOPF = 0.9;
  const geoCache = {};
  function sheet(w, h, depth, side) {
    const NX = 64, NY = 120, pos = [], uv = [], col = [], idx = [];
    for (let j = 0; j <= NY; j++) {
      const v = j / NY;
      for (let i = 0; i <= NX; i++) {
        const u = i / NX;
        const seal = u < SEAL || u > 1 - SEAL;
        const uu = clamp((u - SEAL) / (1 - 2 * SEAL));
        const A = seal ? 0 : Math.pow(Math.sin(Math.PI * uu), 0.45);          // yatay şişkinlik
        const top = 1 - smooth(ZIP - 0.1, TOPF, v);                               // tepeye doğru yassılır
        const body = 0.74 + 0.26 * smooth(0, 0.18, v) - 0.17 * smooth(0.3, 0.8, v); // altta dolgun, yukarı incelir
        const curl = 1 - smooth(0, 0.07, v);                                      // alt kenar körüğe kıvrılır
        let D = depth * A * top * body * (1 - 0.24 * curl * curl);
        const zip = seal ? 0 : Math.exp(-Math.pow((v - ZIP) / 0.0075, 2)) * depth * 0.05;
        const wr = 0.012 * depth * Math.sin(u * 29 + v * 11) * smooth(0.55, 0.8, v) * (1 - smooth(0.82, 0.9, v)) * A;
        const pull = 1 - 0.07 * (D / depth);                                       // şişince kenarlar içe çekilir
        const x = (u - 0.5) * w * pull;
        const y = (v - 0.5) * h + curl * curl * 0.03 * h * A;
        pos.push(x, y, side * (D + zip + wr + 0.006));
        uv.push(u, v);
        const ao = (0.84 + 0.2 * Math.pow(Math.sin(Math.PI * uu), 0.7)) *
          (1 - 0.34 * (1 - smooth(0, 0.12, v)) - 0.14 * (1 - smooth(0, 0.05, u)) - 0.14 * (1 - smooth(1, 0.95, u)) - 0.05 * smooth(0.92, 1, v));
        col.push(ao, ao, ao);
      }
    }
    const R = NX + 1;
    for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) {
      const a = j * R + i, b = a + 1, c = a + R, d = c + 1;
      if (side > 0) idx.push(a, b, d, a, d, c); else idx.push(a, d, b, a, c, d);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    g.setIndex(idx); g.computeVertexNormals();
    return g;
  }
  // alt körük: ön ve arka yaprağın alt kenarını hafif sarkık bir şeritle birleştirir
  function gusset(fg, bg) {
    const NX = 64, NS = 8, fp = fg.attributes.position, bp = bg.attributes.position, pos = [], idx = [];
    for (let i = 0; i <= NX; i++) {
      const fz = fp.getZ(i), bz = bp.getZ(i);
      for (let k = 0; k <= NS; k++) {
        const t = k / NS, sag = Math.sin(Math.PI * t) * Math.min(0.09, Math.abs(fz - bz) * 0.22);
        pos.push(lerp(fp.getX(i), bp.getX(i), t), lerp(fp.getY(i), bp.getY(i), t) - sag, lerp(fz, bz, t));
      }
    }
    const R = NS + 1;
    for (let i = 0; i < NX; i++) for (let k = 0; k < NS; k++) {
      const a = i * R + k, b = a + 1, c = a + R, d = c + 1; idx.push(a, c, b, b, c, d);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setIndex(idx); g.computeVertexNormals();
    return g;
  }
  function pouchGeometry(aspect) {
    const key = aspect.toFixed(3);
    if (geoCache[key]) return geoCache[key];
    const w = PH * aspect, depth = w * 0.17;
    const f = sheet(w, PH, depth, 1), b = sheet(w, PH, depth, -1);
    return (geoCache[key] = { f, b, g: gusset(f, b) });
  }
  // folyo kırışıkları ve tepe kaynağının tırtıkları (normal + pürüzlülük haritası), bir kez üretilir
  let foilMaps = null;
  function getFoilMaps() {
    if (foilMaps) return foilMaps;
    const N = 512, hgt = new Float32Array(N * N), rough = new Uint8ClampedArray(N * N * 4);
    let seed = 11; const rnd = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296;
    const folds = [];
    for (let k = 0; k < 30; k++) {
      const q = k % 4, cx = N * (q % 2 ? 0.82 + rnd() * 0.12 : 0.06 + rnd() * 0.12), cy = N * (q < 2 ? 0.1 + rnd() * 0.22 : 0.8 + rnd() * 0.14);
      const an = (q % 2 ? 2.3 : 0.8) + (rnd() - 0.5) * 0.7;
      folds.push({ cx, cy, dx: Math.cos(an), dy: Math.sin(an), len: N * (0.06 + rnd() * 0.16), amp: 0.4 + rnd() * 0.6 });
    }
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const u = x / N, v = 1 - y / N;
      let hh = 0, r = 0.24;
      if (v > TOPF + 0.02) { hh += 0.3 * Math.sin(x * 1.6); r = 0.5; }
      if (u < SEAL || u > 1 - SEAL) r = 0.6;
      if (v < 0.03) r = 0.55;
      for (const f of folds) {
        const ax = x - f.cx, ay = y - f.cy, along = ax * f.dx + ay * f.dy;
        if (along < 0 || along > f.len) continue;
        const across = -ax * f.dy + ay * f.dx;
        hh += f.amp * Math.exp(-(across * across) / 18) * Math.sin((along / f.len) * Math.PI);
      }
      hgt[y * N + x] = hh;
      const o = (y * N + x) * 4, val = Math.round(Math.min(1, r + Math.abs(hh) * 0.05) * 255);
      rough[o] = rough[o + 1] = rough[o + 2] = val; rough[o + 3] = 255;
    }
    const nrm = new Uint8ClampedArray(N * N * 4), H = (x, y) => hgt[clamp(y, 0, N - 1) * N + clamp(x, 0, N - 1)];
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const dx = (H(x + 1, y) - H(x - 1, y)) * 0.9, dy = (H(x, y + 1) - H(x, y - 1)) * 0.9, l = Math.hypot(dx, dy, 1), o = (y * N + x) * 4;
      nrm[o] = (-dx / l * 0.5 + 0.5) * 255; nrm[o + 1] = (dy / l * 0.5 + 0.5) * 255; nrm[o + 2] = (1 / l * 0.5 + 0.5) * 255; nrm[o + 3] = 255;
    }
    const mk = (data) => { const c = document.createElement('canvas'); c.width = c.height = N; c.getContext('2d').putImageData(new ImageData(data, N, N), 0, 0); const t = new THREE.CanvasTexture(c); t.anisotropy = 4; return t; };
    return (foilMaps = { normalMap: mk(nrm), roughnessMap: mk(rough) });
  }
  function foilMaterial(map, env) {
    const fm = getFoilMaps();
    return new THREE.MeshPhysicalMaterial({
      map, emissiveMap: map, emissive: 0xffffff, emissiveIntensity: 0.22, vertexColors: true,
      roughness: 0.9, roughnessMap: fm.roughnessMap, normalMap: fm.normalMap, normalScale: new THREE.Vector2(0.5, 0.5),
      metalness: 0.08, clearcoat: 0.8, clearcoatRoughness: 0.12,
      envMap: env, envMapIntensity: 0.55, alphaTest: 0.5, alphaToCoverage: true,
    });
  }
  function makePouch(t, env, renderer) {
    const geo = pouchGeometry(t.a);
    const front = new THREE.Mesh(geo.f, foilMaterial(tex(t.fi, renderer), env));
    const back = new THREE.Mesh(geo.b, foilMaterial(tex(t.bi || t.fi, renderer), env));
    const base = new THREE.Mesh(geo.g, new THREE.MeshPhysicalMaterial({
      color: new THREE.Color(t.c).multiplyScalar(0.62), roughness: 0.45, metalness: 0.08, clearcoat: 0.6, envMap: env, envMapIntensity: 0.5, side: THREE.DoubleSide,
    }));
    const g = new THREE.Group(); g.add(front, back, base);
    g.userData.size = { w: PH * t.a, h: PH, d: PH * t.a * 0.34 };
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
        const x = pos.getX(i + k), y = pos.getY(i + k), z = pos.getZ(i + k);
        // ön fotoğraf silindirin dik izdüşümüdür: ortada birebir (u = ½ + ½·sinθ); 60°'den sonra açı
        // sıkıştırılır ki yanlarda fotoğrafın en kenarındaki parlama çizgileri sündürülmesin. Arkada aynası.
        let a = Math.atan2(Math.abs(x), Math.abs(z));
        a = Math.min(a, Math.PI / 2);
        const g = a <= 1.047 ? a : 1.047 + (a - 1.047) * 0.35;
        const sx = Math.hypot(x, z) * Math.sin(g) * Math.sign(x) * 0.5;   // kova konik: yarıçap kadar daralır
        uv[(i + k) * 2] = front ? 0.5 + sx : 0.5 - sx;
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

  /* ---------- kavanoz ----------
     Profil (t.pr: [r, y], r ∈ 0…1 en geniş yarıçapa göre, y ∈ 0…1 alttan üste) fotoğrafın silüetinden okunur
     (tools/jar.py). Ön yarıya ön fotoğraf, arka yarıya arka etiket dokusu dik izdüşümle oturur:
     u = ½ ± ½·(r/R)·sin θ; 60°'den sonra açı sıkıştırılır ki kenardaki pikseller sündürülmesin.
     Normaller profilden analitik hesaplanır (pürüzsüz gölgelendirme). */
  const JH = 3.6, JSEG = 160;
  const jarGeo = {};
  // açı → yatay doku konumu: 60°'ye kadar dik izdüşüm, sonrası sıkıştırılır; 90°'den sonra kenarda durur
  const jarU = (a, rn) => { a = Math.min(a, Math.PI / 2); const g = a <= 1.047 ? a : 1.047 + (a - 1.047) * 0.35; return rn * Math.sin(g) * 0.5; };
  function jarGeometry(t) {
    const key = t.pr.length + ':' + t.a + ':' + t.pr[(t.pr.length / 2) | 0][0];
    if (jarGeo[key]) return jarGeo[key];
    const R = t.a * JH / 2, P = t.pr.map(([r, y]) => [r * R, y * JH - JH / 2, r, y]);
    // profil teğetinden normal (r, y düzleminde)
    const N = P.map((p, i) => {
      const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)];
      const dr = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dr, dy) || 1;
      return [dy / l, -dr / l];
    });
    // Tek parça yüzey: her köşe hem ön (uv) hem arka (uvb) doku koordinatını taşır; yanlarda (75°–105°)
    // iki doku yumuşakça karışır (bw), böylece ön fotoğraf ile arka etiket arasında dikiş görünmez.
    const pos = [], nrm = [], uv = [], uvb = [], bw = [], idx = [], C = JSEG + 1;
    for (let i = 0; i < P.length; i++) for (let j = 0; j <= JSEG; j++) {
      const th = (j / JSEG) * Math.PI * 2, c = Math.cos(th), s = Math.sin(th);
      const [r, y, rn, yn] = P[i], [nr, ny] = N[i];
      pos.push(r * s, y, r * c); nrm.push(nr * s, ny, nr * c);
      const a = Math.acos(Math.max(-1, Math.min(1, c))), sg = th <= Math.PI ? 1 : -1;
      // uçları kapatan noktalar (r = 0): kapak üstü / dip, kapağın ve tabanın rengini alır
      let v = yn; if (rn < 0.02) v = yn > 0.5 ? 0.985 : 0.01;
      uv.push(0.5 + sg * jarU(a, rn), v);
      uvb.push(0.5 - sg * jarU(Math.PI - a, rn), v);
      bw.push(smooth(1.31, 1.83, a));
    }
    for (let i = 0; i < P.length - 1; i++) for (let j = 0; j < JSEG; j++) {
      const A = i * C + j, B = A + 1, D = A + C, E = D + 1;
      idx.push(A, E, D, A, B, E);                                            // dışarıdan saat yönünün tersi
    }
    const g = new THREE.BufferGeometry();
    g.setIndex(idx);
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(nrm, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.setAttribute('uvb', new THREE.Float32BufferAttribute(uvb, 2));
    g.setAttribute('bw', new THREE.Float32BufferAttribute(bw, 1));
    return (jarGeo[key] = { g, R });
  }
  function makeJar(t, env, renderer) {
    const { g: geo, R } = jarGeometry(t);
    const mf = tex(t.fi, renderer), mb = tex(t.bi || t.fi, renderer);
    const mat = new THREE.MeshPhysicalMaterial({
      map: mf, emissiveMap: mf, emissive: 0xffffff, emissiveIntensity: 0.2, roughness: 0.32, metalness: 0,
      clearcoat: 1, clearcoatRoughness: 0.12, envMap: env, envMapIntensity: 0.55, side: THREE.FrontSide,
    });
    mat.onBeforeCompile = (sh) => {
      sh.uniforms.mapB = { value: mb };
      sh.vertexShader = 'attribute vec2 uvb;\nattribute float bw;\nvarying vec2 vUvb;\nvarying float vBw;\n' +
        sh.vertexShader.replace('#include <uv_vertex>', '#include <uv_vertex>\nvUvb = uvb; vBw = bw;');
      const pick = 'mix(texture2D(map, vMapUv), texture2D(mapB, vUvb), vBw)';
      sh.fragmentShader = 'uniform sampler2D mapB;\nvarying vec2 vUvb;\nvarying float vBw;\n' + sh.fragmentShader
        .replace('#include <map_fragment>', 'vec4 jarTex = ' + pick + ';\ndiffuseColor *= jarTex;')
        .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance *= jarTex.rgb;');
    };
    mat.customProgramCacheKey = () => 'jar2';
    const body = new THREE.Mesh(geo, mat);
    // kapağın üstü: kapak renginde hafif kubbeli disk (fotoğraftaki üst sıra sadece kenarı gösterir)
    const top = t.pr[t.pr.length - 2];
    const lidR = top[0] * R * 0.985;
    const lid = new THREE.Mesh(new THREE.CircleGeometry(Math.max(0.01, lidR), 64),
      new THREE.MeshPhysicalMaterial({ color: new THREE.Color(t.c).multiplyScalar(0.9), roughness: 0.4, clearcoat: 0.8, envMap: env, envMapIntensity: 0.5 }));
    lid.rotation.x = -Math.PI / 2; lid.position.y = top[1] * JH - JH / 2 + 0.003;
    const gr = new THREE.Group(); gr.add(body, lid);
    gr.userData.size = { w: 2 * R, h: JH, d: 2 * R };
    return gr;
  }

  function makeObject(t, env, renderer, logo) {
    if (t.k === 'jar') return makeJar(t, env, renderer);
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
    let obj = null, size = { w: 3.3, h: 5 }, swap = null, flip = null, loadSeq = 0;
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
      // ürün geçişi (Genç Anadolu sergisi gibi): paket gidilen yöne tam tur döner, yan döndüğü anda yenisine geçer
      flip(nid, dir, rim) {
        const seq = ++loadSeq;
        return build(nid).then((o) => {
          if (seq !== loadSeq) return;
          if (rim) { S.lights.back.color.set(rim); S.lights.back2.color.set(rim); }
          if (swap) { if (swap.old) root.remove(swap.old); obj = swap.nu; obj.scale.setScalar(1); swap = null; }
          if (flip && !flip.done) { root.remove(obj); obj = flip.nu; root.add(obj); place(obj); }
          if (!obj) { obj = o; place(o); root.add(o); el.classList.add('is-ready'); return; }
          st.ry = nearest(0); st.target = null; st.vy = 0; st.drag = false;
          flip = { nu: o, t: 0, dir: dir < 0 ? -1 : 1, done: false };
        });
      },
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
      let lift = 0, dip = 0;
      if (flip) {
        flip.t = Math.min(1, flip.t + dt / (reduce ? 0.3 : 1.05));
        const T = flip.t < 0.5 ? 4 * flip.t ** 3 : 1 - Math.pow(-2 * flip.t + 2, 3) / 2;
        if (!flip.done && T >= 0.25) { root.remove(obj); obj = flip.nu; place(obj); root.add(obj); flip.done = true; }
        const m = Math.sin(Math.PI * flip.t);
        obj.rotation.y = st.ry + base + flip.dir * Math.PI * 2 * T; obj.rotation.x = st.rx - 0.05 * m;
        lift = 0.25 * m; dip = 0.07 * m;
        if (flip.t >= 1) { flip = null; st.idle = 0; }
      } else if (!swap) { obj.rotation.y = st.ry + base + sway; obj.rotation.x = st.rx; }
      const fl = reduce ? 0 : Math.sin(st.t * 1.1) * 0.07;
      root.children.forEach((c) => { if (c !== sh) c.position.y = fl + lift; });
      if (sh) { sh.position.y = -size.h / 2 - 0.05; sh.material.opacity = 1 - fl * 2; }
      root.scale.setScalar((0.92 + 0.08 * ease(st.enter)) * (1 - dip));
      // kamera ürünün boyuna göre yumuşakça yaklaşır: kısa kova da poşet kadar dolu görünür
      const camT = fitDistance(S.camera, Math.max(size.w, 3.3) + 0.3, Math.max(size.h, 3.9) + 0.3, opts.pad || 1.3);
      st.cam = st.cam ? lerp(st.cam, camT, 1 - Math.pow(0.02, dt)) : camT;
      S.camera.position.set(0, 0.1, st.cam);
      S.camera.lookAt(0, -0.1, 0);
      S.renderer.render(S.scene, S.camera);
      el.dataset.side = api.side();
    })(last);
    return api;
  }

  /* ==========================================================
     PODYUM (anasayfa): fotoğraftaki kaidelerin üzerine birebir oturan 3D paketler
     items: [{ id, cx, by, h }] → her kaidenin görsel pikseli cinsinden orta x'i, üst yüzey y'si ve paket yüksekliği;
            başlangıçta i. ürün i. kaidededir.
     opts: { W, H, horizon, fov, center, onReady, onMove(order) }
     api: hover(slot, fx), leave(slot), select(itemIndex) → ürün ortadaki kaideye döner (karusel),
          step(±1), itemAt(slot), snapshot()
     Karusel: ürünler bir halka üzerinde kayar; uçtan çıkan ürün ekran dışından öbür uca girer.
     ========================================================== */
  /* Podyumdaki paketler sahne görselindeki gibi doygun görünsün: beyaz yansıma ve vernik parlaması
     baskı renklerini soldurmasın, baskının kendi rengi (emissive) daha çok taşınsın. */
  function vivid(obj) {
    obj.traverse((m) => {
      const mats = m.material ? [].concat(m.material) : [];
      mats.forEach((mt) => {
        if (mt.userData.vivid) return; mt.userData.vivid = true;
        if ('envMapIntensity' in mt) mt.envMapIntensity *= 0.4;
        if ('clearcoat' in mt) mt.clearcoat *= 0.4;
        if (mt.emissiveMap) mt.emissiveIntensity = Math.max(mt.emissiveIntensity, 0.34);
        mt.needsUpdate = true;
      });
    });
  }
  function podium(el, items, o) {
    if (!webgl) { el.classList.add('v3d--off'); return null; }
    const fov = o.fov || 24, IW = o.W, IH = o.H, N = items.length, C = o.center == null ? (N >> 1) : o.center;
    const S = stage(el, fov, o.rim || '#dfeeff');
    S.lights.back.intensity = 1.2; S.lights.back2.intensity = 0.9;
    const warm = new THREE.DirectionalLight(0xffffff, 0.8); warm.position.set(-7, 7, 5); S.scene.add(warm);
    const F = (IH / 2) / Math.tan(THREE.MathUtils.degToRad(fov / 2));
    const shift = 2 * o.horizon / IH - 1;
    const SL = items.map((it) => ({ cx: it.cx, by: it.by, h: it.h }));          // kaideler
    const offR = { cx: IW + SL[N - 1].h * 0.9, by: SL[N - 1].by, h: SL[N - 1].h };    // ekranın sağ dışı
    const offL = { cx: -SL[0].h * 0.9, by: SL[0].by, h: SL[0].h };
    const slots = items.map((it, i) => ({ it, i, q: i, qt: i, g: new THREE.Group(), obj: null, ry: 0, v: 0, target: 0, hov: 0, hovT: 0, lean: 0 }));
    slots.forEach((s) => S.scene.add(s.g));
    const mod = (x) => ((x % N) + N) % N;
    const mix = (A, B, t) => ({ cx: lerp(A.cx, B.cx, t), by: lerp(A.by, B.by, t), h: lerp(A.h, B.h, t) });
    // halka konumu → görsel konumu; kaideler arasında hafifçe zıplar
    function at(q) {
      const m = mod(q);
      if (m <= N - 1) {
        const k = Math.min(N - 2, Math.floor(m)), f = m - k;
        const P = mix(SL[k], SL[k + 1], f); P.by -= Math.sin(Math.PI * f) * P.h * 0.12; return P;
      }
      const f = m - (N - 1);
      return f < 0.5 ? mix(SL[N - 1], offR, f * 2) : mix(offL, SL[0], (f - 0.5) * 2);
    }
    function put(s) {
      const P = at(s.q), sz = s.obj.userData.size, z = sz.h * F / P.h;
      s.g.position.set((P.cx - IW / 2) * z / F, (o.horizon - P.by) * z / F + sz.h / 2, -z);
    }
    let ready = 0, still = false, sel = C;
    const loads = slots.map((s) => Promise.all([getTex(s.it.id), brandReady()]).then(([t, logo]) => {
      s.obj = makeObject(t, S.env, S.renderer, logo); vivid(s.obj); s.g.add(s.obj);
      const sz = s.obj.userData.size;
      const sh = shadowMesh(sz.w * 1.2, Math.max(sz.d, 1.2) * 1.1, 0.5);
      sh.position.set(0, -sz.h / 2 + 0.02, 0); s.g.add(sh); s.sh = sh;
      put(s); ready++;
    }));
    Promise.all(loads).then(() => { el.classList.add('is-ready'); if (o.onReady) o.onReady(); }).catch(() => el.classList.add('v3d--off'));

    const render = () => {
      S.camera.position.set(0, 0, 0); S.camera.lookAt(0, 0, -1);
      S.camera.updateProjectionMatrix(); S.camera.projectionMatrix.elements[9] = shift;
      S.camera.projectionMatrixInverse.copy(S.camera.projectionMatrix).invert();
      S.renderer.render(S.scene, S.camera);
    };
    const bySlot = (k) => slots.find((s) => mod(Math.round(s.qt)) === k);
    let t = 0, last = performance.now();
    (function loop(now) {
      requestAnimationFrame(loop);
      const dt = Math.min(0.05, (now - last) / 1000); last = now;
      if (!S.visible || ready < slots.length || still) return;
      t += dt;
      slots.forEach((s, k) => {
        const q0 = s.q;
        s.q += (s.qt - s.q) * (1 - Math.exp(-dt * 4.2));
        if (Math.abs(s.qt - s.q) < 1e-4) s.q = s.qt;
        const vel = (s.q - q0) / Math.max(dt, 1e-3);
        s.lean = lerp(s.lean, clamp(-vel * 0.32, -0.9, 0.9), 1 - Math.exp(-dt * 8));
        s.hov = lerp(s.hov, s.hovT, 1 - Math.pow(0.05, dt));
        const center = mod(Math.round(s.q)) === C && Math.abs(s.qt - s.q) < 0.05;
        const sway = reduce ? 0 : Math.sin(t * 0.6 + k * 1.3) * (center ? 0.12 : 0.06) * (1 - s.hov);
        spring(s, s.target, dt, s.spinning ? 2.4 : 1.7);
        // tanıtım turu bitince açıyı sıfıra sar (görünmez)
        if (s.spinning && Math.abs(s.ry - s.target) < 0.03 && Math.abs(s.v) < 0.05) { s.ry -= s.target; s.target = 0; s.spinning = false; }
        put(s);
        s.obj.rotation.y = s.ry + sway + s.lean;
        s.obj.position.y = s.hov * s.obj.userData.size.h * 0.08;
        if (s.sh) s.sh.material.opacity = 1 - s.hov * 0.35;
      });
      render();
    })(last);
    const api = {
      hover(k, fx) { const s = bySlot(k); if (!s) return; s.hovT = 1; if (!s.spinning) s.target = clamp(fx, -1, 1) * Math.PI; },
      leave(k) { const s = bySlot(k); if (!s) return; s.hovT = 0; if (!s.spinning) s.target = 0; },
      // 3D olduğunu gösteren tam tur (ör. ilk açılışta ortadaki paket)
      spin(k, dir = 1) { const s = bySlot(k); if (!s || reduce) return; s.spinning = true; s.target = s.ry + dir * Math.PI * 2; },
      // i. ürünü ortadaki kaideye getir: herkes aynı yöne, en kısa yoldan kayar
      select(i) {
        const s = slots[i]; if (!s) return;
        let d = mod(Math.round(s.qt)) - C; if (d > N / 2) d -= N; if (d < -N / 2) d += N;
        if (!d) return;
        sel = i;
        slots.forEach((x) => { x.qt -= d; x.hovT = 0; x.target = 0; });
        if (o.onMove) o.onMove(api.order());
      },
      step(dir) { const s = bySlot(mod(C + dir)); if (s) api.select(s.i); },
      itemAt(k) { const s = bySlot(k); return s ? s.i : -1; },
      order() { return SL.map((_, k) => api.itemAt(k)); },
      get selected() { return sel; },
      snapshot() { still = true; slots.forEach((s) => { if (s.obj) { s.obj.rotation.y = 0; s.obj.position.y = 0; s.q = s.qt; put(s); } }); render(); return S.canvas.toDataURL('image/png'); },
      ready: () => Promise.all(loads),
    };
    return api;
  }

  /* ==========================================================
     ÜZERİNE GELİNCE ÇEVİRME (kartlar, kategori kutuları)
     Sayfada tek bir WebGL tuvali vardır; fare hangi karttaysa oraya taşınır. Kamera, kartta duran
     still.webp render'ı ile birebir aynıdır: geçiş fark edilmez. fx: -1…1 → paket ±180° döner.
     ========================================================== */
  /* Ağır çekim dönüş: kritik sönümlü yay. Fare ne kadar hızlı giderse gitsin paket yumuşakça hızlanır,
     tavan hızı aşmaz ve hedefe yavaşça oturur (w küçüldükçe daha ağır). */
  function spring(s, target, dt, w) {
    for (let k = 0; k < 4; k++) {
      const h = dt / 4;
      s.v += (w * w * (target - s.ry) - 2 * w * s.v) * h;
      s.v = clamp(s.v, -1.5, 1.5);
      s.ry += s.v * h;
    }
  }
  let hov = null;
  function hoverer() {
    if (!webgl) return null;
    if (hov) return hov;
    const box = document.createElement('div'); box.className = 'hv3d'; box.setAttribute('aria-hidden', 'true');
    document.body.appendChild(box);
    const S = stage(box, 20);
    const sp = { ry: 0, v: 0 };
    let host = null, cur = null, obj = null, seq = 0, ry = 0, target = 0, on = false, raf = 0, last = 0;
    const frame = (now) => {
      raf = 0;
      const dt = Math.min(0.05, (now - (last || now)) / 1000); last = now;
      spring(sp, target, dt, 1.9); ry = sp.ry;
      if (obj) {
        obj.rotation.y = ry;
        const sz = obj.userData.size;
        S.camera.position.set(0, 0.35, fitDistance(S.camera, sz.w + 0.5, sz.h + 0.3, 1.04)); S.camera.lookAt(0, 0, 0);
        S.renderer.render(S.scene, S.camera);
        if (host && on) host.classList.add('is-3d');
      }
      if (on || Math.abs(ry - target) > 0.004 || Math.abs(sp.v) > 0.004) raf = requestAnimationFrame(frame);
      else if (host) { host.classList.remove('is-3d'); last = 0; }
    };
    const kick = () => { if (!raf) raf = requestAnimationFrame(frame); };
    hov = {
      attach(h, id, slot) {
        if (host && host !== h) host.classList.remove('is-3d');
        host = h; on = true; (slot || h).appendChild(box);
        S.renderer.setSize(Math.max(1, box.clientWidth), Math.max(1, box.clientHeight), false);
        S.camera.aspect = box.clientWidth / Math.max(1, box.clientHeight); S.camera.updateProjectionMatrix();
        if (id !== cur) {
          cur = id; ry = target = sp.ry = sp.v = 0; const my = ++seq;
          if (obj) { S.scene.remove(obj); obj = null; }
          Promise.all([getTex(id), brandReady()]).then(([t, logo]) => {
            if (my !== seq) return;
            obj = makeObject(t, S.env, S.renderer, logo); S.scene.add(obj); kick();
          });
        }
        kick();
      },
      move(fx) { target = clamp(fx, -1, 1) * Math.PI; kick(); },
      leave() { on = false; target = 0; kick(); },
      preload: (id) => getTex(id),
    };
    return hov;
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

  // tam ekran sahne (anasayfa) için yapı taşları
  const kit = { createRenderer, studioEnv, addLights, makeObject, shadowMesh, vivid, brandReady, fitDistance };
  return { single, podium, hoverer, snapshot, webgl, getTex, kit };
})();
