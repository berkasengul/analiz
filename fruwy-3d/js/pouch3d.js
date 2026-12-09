/* ==========================================================
   FRUWY — 3D paket yardımcıları (hero ve ürün vitrini ortak)
   - Doku yükleme (dosyadan açıldığında da çalışsın diye data URI)
   - Stüdyo ışığı ortam haritası (parlak paket yansımaları)
   - Doypack paket geometrisi: yan dikişler, zip, şişkin gövde
   - Paket arka yüzü, freeze-dry meyve parçaları
   ========================================================== */
window.Pouch3D = (() => {
  'use strict';
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const smooth = (e0, e1, x) => { const t = clamp((x - e0) / (e1 - e0)); return t * t * (3 - 2 * t); };

  /* ---------- Doku yükleme ---------- */
  const scriptCache = {};
  const loadScript = (src) => scriptCache[src] || (scriptCache[src] = new Promise((res, rej) => {
    const s = document.createElement('script'); s.src = src; s.onload = res; s.onerror = rej; document.head.appendChild(s);
  }));
  const loadImg = (src) => new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = rej; i.src = src; });
  const imgCache = {};
  function getImage(key, size) {
    const id = size + key;
    if (imgCache[id]) return imgCache[id];
    const store = size === 'lg' ? 'FRUWY_TEX_LG' : 'FRUWY_TEX_SM';
    const dir = size === 'lg' ? 'tex' : 'tex-sm';
    return (imgCache[id] = loadScript(`js/${dir}/${key}.js`).then(() => loadImg(window[store][key])));
  }
  let logoImg = null;
  const logoReady = window.FRUWY_LOGO ? loadImg(window.FRUWY_LOGO).then(i => (logoImg = i)) : Promise.resolve();

  /* ---------- Renderer + stüdyo ortamı ---------- */
  function createRenderer(canvas) {
    const r = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
    r.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    r.outputColorSpace = THREE.SRGBColorSpace;
    r.toneMapping = THREE.NoToneMapping;
    return r;
  }
  function studioEnv(renderer) {
    const pm = new THREE.PMREMGenerator(renderer);
    const sc = new THREE.Scene();
    sc.add(new THREE.Mesh(new THREE.BoxGeometry(30, 30, 30), new THREE.MeshBasicMaterial({ color: 0x8a8580, side: THREE.BackSide })));
    const box = (w, h, x, y, z, i) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(i, i, i), side: THREE.DoubleSide }));
      m.position.set(x, y, z); m.lookAt(0, 0, 0); sc.add(m);
    };
    box(14, 5, 0, 12, 4, 5);      // tepe softbox
    box(4, 14, -12, 2, 6, 3.2);   // sol şerit
    box(4, 14, 12, 2, 5, 2.4);    // sağ şerit
    box(12, 3, 0, -3, 13, 1.3);   // ön dolgu
    const env = pm.fromScene(sc, 0.035).texture;
    pm.dispose();
    return env;
  }
  function addLights(scene) {
    scene.add(new THREE.HemisphereLight(0xffffff, 0xb9a99a, 0.9));
    const key = new THREE.DirectionalLight(0xffffff, 1.4); key.position.set(3, 6, 8); scene.add(key);
    const rim = new THREE.DirectionalLight(0xfff3e6, 1.0); rim.position.set(-6, 3, -5); scene.add(rim);
  }

  /* ---------- Paket geometrisi ---------- */
  const PH = 5, ASPECT = 0.662, PW = PH * ASPECT;
  function pouchGeometry(detail = 1) {
    const g = new THREE.PlaneGeometry(PW, PH, Math.round(90 * detail), Math.round(136 * detail));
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
      // zip şeridi
      if (!inSeal) z += Math.exp(-Math.pow((v - 0.918) / 0.006, 2)) * 0.03;
      // üst köşelere doğru hafif kırışıklık
      z += 0.014 * Math.sin(u * 31 + v * 9) * Math.sin(v * 42) * sx * smooth(0.55, 0.85, v);
      // alt köşelerde körük kıvrımı
      z -= 0.08 * sx * smooth(0.12, 0, v) * Math.pow(Math.abs(2 * uu - 1), 3);
      pos.setZ(i, z);
    }
    g.computeVertexNormals();
    return g;
  }

  function pouchMaterial(tex, env) {
    return new THREE.MeshPhysicalMaterial({
      map: tex, emissiveMap: tex, emissive: 0xffffff, emissiveIntensity: 0.3,
      color: 0xd6d6d6, roughness: 0.34, metalness: 0, clearcoat: 0.75, clearcoatRoughness: 0.22,
      envMap: env, envMapIntensity: 0.85, alphaTest: 0.5,
    });
  }
  function texFromImage(img, renderer) {
    const t = new THREE.Texture(img); t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = renderer.capabilities.getMaxAnisotropy(); t.needsUpdate = true; return t;
  }

  /* ---------- Paket arka yüzü ---------- */
  function roundRect(x, X, Y, W, H, r) { x.beginPath(); x.moveTo(X + r, Y); x.arcTo(X + W, Y, X + W, Y + H, r); x.arcTo(X + W, Y + H, X, Y + H, r); x.arcTo(X, Y + H, X, Y, r); x.arcTo(X, Y, X + W, Y, r); x.closePath(); }
  function backCanvas(img, p) {
    const W = img.width, H = img.height;
    const c = document.createElement('canvas'); c.width = W; c.height = H;
    const x = c.getContext('2d');
    x.translate(W, 0); x.scale(-1, 1);            // arkadan bakıldığında okunur olsun
    x.drawImage(img, 0, 0, W, H);
    x.globalCompositeOperation = 'source-atop';
    x.fillStyle = p.color; x.fillRect(0, 0, W, H);
    const g = x.createLinearGradient(0, 0, W, 0);
    g.addColorStop(0, 'rgba(0,0,0,.16)'); g.addColorStop(.3, 'rgba(255,255,255,.12)'); g.addColorStop(.75, 'rgba(255,255,255,0)'); g.addColorStop(1, 'rgba(0,0,0,.18)');
    x.fillStyle = g; x.fillRect(0, 0, W, H);
    x.fillStyle = 'rgba(0,0,0,.10)'; x.fillRect(0, H * 0.07, W, H * 0.01);
    x.fillStyle = '#fff'; x.textAlign = 'center';
    if (logoImg) { const lw = W * 0.36, lh = lw * logoImg.height / logoImg.width; x.drawImage(logoImg, W / 2 - lw / 2, H * 0.13, lw, lh); }
    x.font = `500 ${W * 0.055}px Fredoka, sans-serif`; x.fillText('freeze dried', W / 2, H * 0.3);
    x.font = `700 ${W * (p.en.length > 12 ? 0.1 : 0.14)}px Caveat, Fredoka, cursive`; x.fillText(p.en, W / 2, H * 0.39);
    const bx = W * 0.12, by = H * 0.46, bw = W * 0.76, bh = H * 0.31;
    x.fillStyle = 'rgba(255,255,255,.17)'; roundRect(x, bx, by, bw, bh, W * 0.04); x.fill();
    x.fillStyle = '#fff';
    x.font = `600 ${W * 0.047}px Fredoka, sans-serif`;
    x.fillText('Dondurularak Kurutulmuş', W / 2, by + bh * 0.19);
    x.fillText(p.name, W / 2, by + bh * 0.33);
    x.font = `400 ${W * 0.033}px "DM Sans", sans-serif`;
    x.fillText(`İçindekiler: %100 ${p.name.toLocaleLowerCase('tr')}`, W / 2, by + bh * 0.52);
    x.fillText('İlave şeker, koruyucu, renklendirici içermez.', W / 2, by + bh * 0.65);
    x.fillText('Açtıktan sonra kilitli ağzını kapatınız.', W / 2, by + bh * 0.78);
    ['vegan', 'gluten free', 'GMO free', 'no sugar'].forEach((b, i) => {
      const r = W * 0.075, cx = W / 2 + (i - 1.5) * r * 2.5, cy = H * 0.85;
      x.beginPath(); x.arc(cx, cy, r, 0, Math.PI * 2); x.strokeStyle = 'rgba(255,255,255,.85)'; x.lineWidth = Math.max(2, W * 0.004); x.stroke();
      x.font = `600 ${W * 0.024}px Fredoka, sans-serif`; x.fillText(b, cx, cy + W * 0.008);
    });
    x.font = `600 ${W * 0.034}px "DM Sans", sans-serif`;
    x.fillText(`Net: ${p.net} g`, W / 2, H * 0.94);
    return c;
  }
  function backTexture(img, p, renderer) {
    const t = new THREE.CanvasTexture(backCanvas(img, p)); t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = renderer.capabilities.getMaxAnisotropy(); return t;
  }

  /* Ön + arka mesh içeren paket grubu */
  function createPouch(geo, env) {
    const front = new THREE.Mesh(geo, pouchMaterial(null, env));
    const back = new THREE.Mesh(geo, pouchMaterial(null, env)); back.scale.z = -1;
    const spinner = new THREE.Group(); spinner.add(front, back);
    const root = new THREE.Group(); root.add(spinner);
    return { root, spinner, front, back,
      setTextures(f, b) {
        front.material.map = front.material.emissiveMap = f;
        back.material.map = back.material.emissiveMap = b;
        front.material.needsUpdate = back.material.needsUpdate = true;
      } };
  }

  function shadowMesh(w = 4, h = 1.1, alpha = 0.32) {
    const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d');
    const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, `rgba(40,20,10,${alpha})`); g.addColorStop(1, 'rgba(40,20,10,0)');
    x.fillStyle = g; x.fillRect(0, 0, 128, 128);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false }));
    return m;
  }

  /* ---------- Freeze-dry meyve parçaları ---------- */
  function pieceKit(env, aniso) {
    const S = 256;
    const porous = (x) => { for (let i = 0; i < 800; i++) { x.fillStyle = Math.random() > .5 ? 'rgba(255,255,255,.15)' : 'rgba(0,0,0,.07)'; x.beginPath(); x.arc(Math.random() * S, Math.random() * S, Math.random() * 2.3 + .4, 0, 7); x.fill(); } };
    const mk = (draw) => { const c = document.createElement('canvas'); c.width = c.height = S; const x = c.getContext('2d'); draw(x, S); porous(x); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = aniso; return t; };
    const grad = (x, s, stops, vertical = true) => { const g = vertical ? x.createLinearGradient(0, 0, 0, s) : x.createLinearGradient(0, 0, s, s); stops.forEach((c, i) => g.addColorStop(i / (stops.length - 1), c)); x.fillStyle = g; x.fillRect(0, 0, s, s); };
    const radial = (x, s, stops, cy = .5) => { const g = x.createRadialGradient(s / 2, s * cy, 2, s / 2, s * cy, s * .5); stops.forEach(([o, c]) => g.addColorStop(o, c)); x.fillStyle = g; x.fillRect(0, 0, s, s); };
    const dots = (x, s, col, n, r, rad = .38, cy = .5) => { x.fillStyle = col; for (let i = 0; i < n; i++) { const a = Math.random() * 7, d = Math.random() * s * rad; x.beginPath(); x.arc(s / 2 + Math.cos(a) * d, s * cy + Math.sin(a) * d, r, 0, 7); x.fill(); } };

    const T = {
      segment: mk((x, s) => { grad(x, s, ['#ffcf7a', '#ffa43a', '#ff8d1f', '#f7a548']); for (let i = 0; i < 340; i++) { const px = Math.random() * s, py = Math.random() * s; x.fillStyle = Math.random() > .45 ? 'rgba(255,236,190,.34)' : 'rgba(214,92,6,.2)'; x.beginPath(); x.ellipse(px, py, 1.6 + Math.random() * 2.4, 7 + Math.random() * 12, (Math.random() - .5) * .25, 0, 7); x.fill(); } x.strokeStyle = 'rgba(255,246,226,.5)'; x.lineWidth = 2; for (let i = 0; i < 5; i++) { const px = s * (.1 + i * .2); x.beginPath(); x.moveTo(px, 0); x.bezierCurveTo(px + 8, s * .35, px - 8, s * .65, px + 4, s); x.stroke(); } }),
      strawberry: mk((x, s) => { x.fillStyle = '#c8102e'; x.fillRect(0, 0, s, s); radial(x, s, [[0, '#fff3ee'], [.45, '#ff9aa6'], [.85, '#e0283f'], [1, 'rgba(200,16,46,0)']], .55); x.fillStyle = '#ffe28a'; for (let i = 0; i < 18; i++) { const a = i / 18 * 7; x.beginPath(); x.ellipse(s / 2 + Math.cos(a) * s * .4, s * .55 + Math.sin(a) * s * .4, 2.5, 4, a, 0, 7); x.fill(); } }),
      fig: mk((x, s) => { x.fillStyle = '#5a2a52'; x.fillRect(0, 0, s, s); radial(x, s, [[0, '#f7d6c4'], [.3, '#e2566e'], [.8, '#b8314e'], [.92, '#f2e3c8'], [1, '#5a2a52']]); dots(x, s, '#ffe9a8', 160, 1.6, .3); }),
      chunk: mk((x, s) => grad(x, s, ['#ffd84f', '#f6a80e'], false)),
      banana: mk((x, s) => { radial(x, s, [[0, '#fff6d8'], [.7, '#f6e3a6'], [.95, '#e9cf82'], [1, '#d9b860']]); x.fillStyle = 'rgba(160,120,60,.45)'; for (let i = 0; i < 3; i++) { const a = i / 3 * 7; x.beginPath(); x.ellipse(s / 2 + Math.cos(a) * 16, s / 2 + Math.sin(a) * 16, 9, 4, a, 0, 7); x.fill(); } }),
      peach: mk((x, s) => grad(x, s, ['#ffcf5a', '#ff9a2e', '#f06a2c', '#d9402e'])),
      raspberry: mk((x, s) => { grad(x, s, ['#ff6b8f', '#e3285a', '#c41a49']); dots(x, s, 'rgba(255,220,230,.5)', 120, 3, .6); }),
      blackberry: mk((x, s) => { grad(x, s, ['#4a2a5e', '#2b1638', '#3a1f4a']); dots(x, s, 'rgba(200,170,230,.35)', 120, 3, .6); }),
      apple: mk((x, s) => { x.fillStyle = '#fbf3d9'; x.fillRect(0, 0, s, s); x.fillStyle = '#d8393a'; x.fillRect(0, 0, s, s * .14); x.fillStyle = '#9cc94e'; x.fillRect(0, s * .86, s, s * .14); }),
      pineapple: mk((x, s) => { grad(x, s, ['#fff0a0', '#ffd43a', '#f2b90f']); x.strokeStyle = 'rgba(255,255,255,.35)'; x.lineWidth = 2; for (let i = 0; i < 30; i++) { x.beginPath(); x.moveTo(i * 9, 0); x.lineTo(i * 9 + 20, s); x.stroke(); } }),
      dragon: mk((x, s) => { radial(x, s, [[0, '#e0287f'], [.85, '#c0136a'], [.93, '#ff7fb6'], [1, '#e04090']]); dots(x, s, '#1a0d12', 220, 1.8, .42); }),
      persimmon: mk((x, s) => { radial(x, s, [[0, '#fff5e0'], [.6, '#ffd79a'], [.88, '#ffb24d'], [1, '#f08a1c']]); x.strokeStyle = 'rgba(210,140,60,.5)'; x.lineWidth = 4; for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; x.beginPath(); x.moveTo(s / 2, s / 2); x.lineTo(s / 2 + Math.cos(a) * s * .3, s / 2 + Math.sin(a) * s * .3); x.stroke(); } }),
      pea: mk((x, s) => grad(x, s, ['#a9dc5a', '#6fb33a', '#4f8f28'])),
      corn: mk((x, s) => grad(x, s, ['#ffe680', '#ffcc2e', '#f2b10c'])),
      carrot: mk((x, s) => grad(x, s, ['#ffad5a', '#ff7f1f', '#e8640c'])),
    };

    const planarUV = (geo) => { geo.computeBoundingBox(); const b = geo.boundingBox, p = geo.attributes.position, uv = new Float32Array(p.count * 2); for (let i = 0; i < p.count; i++) { uv[i * 2] = (p.getX(i) - b.min.x) / (b.max.x - b.min.x); uv[i * 2 + 1] = (p.getY(i) - b.min.y) / (b.max.y - b.min.y); } geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); return geo; };
    const jitter = (geo, amt) => { const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const k = 1 + Math.sin(p.getX(i) * 13.1 + p.getY(i) * 7.3) * Math.cos(p.getZ(i) * 9.7) * amt; p.setXYZ(i, p.getX(i) * k, p.getY(i) * k, p.getZ(i) * k); } geo.computeVertexNormals(); return geo; };
    const roundCube = (r, k = 0.75) => { const g = new THREE.SphereGeometry(r, 32, 24), p = g.attributes.position, v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).normalize(); const m = Math.max(Math.abs(v.x), Math.abs(v.y), Math.abs(v.z)); v.multiplyScalar(r / Math.pow(m, k)); p.setXYZ(i, v.x, v.y, v.z); } g.computeVertexNormals(); return g; };
    const berry = (r, n, amp) => { const g = new THREE.SphereGeometry(r, 64, 48), p = g.attributes.position, v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const th = Math.atan2(v.z, v.x), ph = Math.acos(clamp(v.y / r, -1, 1)); const b = Math.pow(Math.abs(Math.sin(th * n) * Math.sin(ph * n)), 0.6); v.multiplyScalar(1 + b * amp); p.setXYZ(i, v.x, v.y * 1.12, v.z); } g.computeVertexNormals(); return g; };
    const disc = (r, h) => new THREE.CylinderGeometry(r, r * 1.03, h, 40, 2).rotateX(Math.PI / 2);
    const extr = (shape, d) => { const g = planarUV(new THREE.ExtrudeGeometry(shape, { depth: d, bevelEnabled: true, bevelThickness: d * .7, bevelSize: .03, bevelSegments: 3, curveSegments: 24 })); g.center(); return g; };

    const heart = new THREE.Shape(); heart.moveTo(0, -0.42); heart.bezierCurveTo(0.42, -0.1, 0.42, 0.34, 0.16, 0.38); heart.bezierCurveTo(0.06, 0.4, 0, 0.34, 0, 0.32); heart.bezierCurveTo(0, 0.34, -0.06, 0.4, -0.16, 0.38); heart.bezierCurveTo(-0.42, 0.34, -0.42, -0.1, 0, -0.42);
    const figS = new THREE.Shape(); figS.moveTo(0, 0.46); figS.bezierCurveTo(0.2, 0.42, 0.42, 0.1, 0.4, -0.12); figS.bezierCurveTo(0.38, -0.36, 0.2, -0.44, 0, -0.44); figS.bezierCurveTo(-0.2, -0.44, -0.38, -0.36, -0.4, -0.12); figS.bezierCurveTo(-0.42, 0.1, -0.2, 0.42, 0, 0.46);
    const segment = (() => { const g = new THREE.SphereGeometry(0.3, 56, 32).scale(1.3, 0.9, 0.74); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), s = x / 0.39, tp = 1 - s * s * 0.12; p.setXYZ(i, x * (1 - (y < 0 ? 0.08 : 0)), (y * (y < 0 ? 0.32 : 1)) * tp - s * s * 0.07, z * tp); } g.computeVertexNormals(); g.center(); return g; })();

    const G = {
      segment, strawberry: extr(heart, 0.05), fig: extr(figS, 0.05),
      chunk: jitter(new THREE.SphereGeometry(0.32, 28, 18).scale(1.5, 0.75, 1), 0.09),
      banana: jitter(disc(0.37, 0.12), 0.03),
      peach: jitter(new THREE.SphereGeometry(0.34, 28, 18).scale(1.35, 0.95, 0.7), 0.1),
      raspberry: berry(0.3, 7, 0.1), blackberry: berry(0.28, 8, 0.13).scale(1, 1.1, 1),
      apple: jitter(roundCube(0.26), 0.04),
      pineapple: jitter(roundCube(0.3, 0.6).scale(1.2, 0.9, 0.8), 0.05),
      dragon: jitter(disc(0.4, 0.1), 0.02), persimmon: jitter(disc(0.4, 0.1), 0.02),
      pea: new THREE.SphereGeometry(0.17, 24, 16), corn: jitter(roundCube(0.15, 0.6).scale(1, 1.2, 0.8), 0.06), carrot: jitter(roundCube(0.2), 0.05),
    };
    const bump = (() => { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#808080'; x.fillRect(0, 0, 256, 256); for (let i = 0; i < 2600; i++) { const v = Math.random() * 255 | 0; x.fillStyle = `rgb(${v},${v},${v})`; x.beginPath(); x.arc(Math.random() * 256, Math.random() * 256, Math.random() * 3 + .5, 0, 7); x.fill(); } return new THREE.CanvasTexture(c); })();
    const M = {};
    Object.keys(T).forEach(k => { M[k] = new THREE.MeshStandardMaterial({ map: T[k], bumpMap: bump, bumpScale: 0.5, roughness: 0.88, metalness: 0, envMap: env, envMapIntensity: 0.35, side: THREE.DoubleSide }); });
    ['pea', 'raspberry', 'blackberry'].forEach(k => { M[k].roughness = 0.7; });
    return { geo: G, mat: M };
  }

  return { getImage, logoReady, createRenderer, studioEnv, addLights, pouchGeometry, createPouch, texFromImage, backTexture, shadowMesh, pieceKit, PW, PH, clamp, smooth };
})();
