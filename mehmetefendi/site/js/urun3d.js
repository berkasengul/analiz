// Ürünlerin 3D modelleri (dokular kaynak/doku.py ve kaynak/model3d.py, sitedeki ürün görsellerinden):
// teneke silindir, kitap cilt, levha/magnet plaka, tepsi kalkık kenarlı; paket, kutu ve cezve
// zeminden ayrılmış fotoğrafa hacim verilerek kurulur (ön yüz fotoğraf, arka yüz temiz baskı).
import * as THREE from 'three';

export const META = window.ME_3D || {};
const loader = new THREE.TextureLoader();
const texCache = new Map();
let maxAniso = 8;

export function setRenderer(r) { maxAniso = r.capabilities.getMaxAnisotropy(); }

function tex(url, srgb = true) {
  if (texCache.has(url)) return texCache.get(url);
  const p = new Promise((res, rej) => loader.load(url, t => {
    if (srgb) t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = maxAniso; res(t);
  }, undefined, rej));
  texCache.set(url, p); return p;
}
function img(url) {
  return new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = rej; i.src = url; });
}
export function canvasTex(w, h, draw) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

export function envMap(renderer) {
  // yumuşak stüdyo ışığı: birkaç parlak panel + sıcak zemin
  const s = new THREE.Scene();
  s.background = new THREE.Color(0x1a0f0b);
  s.add(new THREE.Mesh(new THREE.BoxGeometry(20, 12, 20), new THREE.MeshBasicMaterial({ color: 0x2a1810, side: THREE.BackSide })));
  const panel = (w, h, c, x, y, z, ry = 0, rx = 0) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: c, side: THREE.DoubleSide }));
    m.position.set(x, y, z); m.rotation.set(rx, ry, 0); s.add(m);
  };
  panel(8, 5, 0xfff6ec, -6, 3, 4, Math.PI / 3);
  panel(5, 8, 0xffeedd, 7, 2, 2, -Math.PI / 2.4);
  panel(6, 5, 0xfff3e6, -2, 2, -7, 0);
  panel(12, 3, 0xffffff, 0, 5.8, 0, 0, Math.PI / 2);
  panel(6, 4, 0x8a5a36, 0, 1, -8);
  const pm = new THREE.PMREMGenerator(renderer);
  const rt = pm.fromScene(s, 0.04); pm.dispose();
  return rt.texture;
}

export function shadowTex() {
  return canvasTex(256, 256, (x, w, h) => {
    const gr = x.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    gr.addColorStop(0, 'rgba(0,0,0,.75)'); gr.addColorStop(0.45, 'rgba(0,0,0,.35)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = gr; x.fillRect(0, 0, w, h);
  });
}

/* ---------------- teneke ---------------- */
// Gövde dokusu kaynak/doku.py: sitedeki 1200 px fotoğrafın silindir açılımı (ön ve arka etiket).
let lidTopTex = null;
function lidTex() {
  return lidTopTex = lidTopTex || canvasTex(1024, 1024, (x, w, h) => {
    const gr = x.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    gr.addColorStop(0, '#6e2f25'); gr.addColorStop(0.8, '#5f261d'); gr.addColorStop(1, '#43170f');
    x.fillStyle = gr; x.fillRect(0, 0, w, h);
    x.strokeStyle = 'rgba(0,0,0,.28)'; x.lineWidth = 10;
    [0.9, 0.7].forEach(r => { x.beginPath(); x.arc(w / 2, h / 2, w / 2 * r, 0, Math.PI * 2); x.stroke(); });
    x.strokeStyle = 'rgba(255,220,200,.09)'; x.lineWidth = 5;
    [0.89, 0.69].forEach(r => { x.beginPath(); x.arc(w / 2 - 3, h / 2 - 3, w / 2 * r, 0, Math.PI * 2); x.stroke(); });
  });
}
async function buildTin(m) {
  const g = new THREE.Group();
  const R = m.r || 1, BODY = m.h || 3.5, LID = 0.34;
  const map = await tex(`img/sahne/teneke-doku-${m.s || '500'}.jpg`);
  const body = new THREE.Mesh(new THREE.CylinderGeometry(R, R, BODY, 192, 1, true, -Math.PI, Math.PI * 2),
    new THREE.MeshPhysicalMaterial({ map, metalness: 0.2, roughness: 0.38, clearcoat: 0.45, clearcoatRoughness: 0.25, envMapIntensity: 0.9 }));
  g.add(body);
  const gold = new THREE.MeshStandardMaterial({ color: 0xd2b16e, metalness: 0.95, roughness: 0.22 });
  const bottom = new THREE.Mesh(new THREE.CircleGeometry(R, 96), gold); bottom.rotation.x = Math.PI / 2; bottom.position.y = -BODY / 2; g.add(bottom);
  const rimB = new THREE.Mesh(new THREE.TorusGeometry(R * 0.995, 0.035, 16, 160), gold); rimB.rotation.x = Math.PI / 2; rimB.position.y = -BODY / 2 + 0.015; g.add(rimB);
  const maroon = new THREE.MeshPhysicalMaterial({ color: 0x5c241c, roughness: 0.38, clearcoat: 0.7, clearcoatRoughness: 0.22 });
  const lidSide = new THREE.Mesh(new THREE.CylinderGeometry(R * 1.045, R * 1.045, LID, 160, 1, true), maroon);
  lidSide.position.y = BODY / 2 + LID / 2 - 0.1; g.add(lidSide);
  const top = BODY / 2 + LID - 0.1;
  const lidTop = new THREE.Mesh(new THREE.CircleGeometry(R * 1.045, 160), new THREE.MeshPhysicalMaterial({ map: lidTex(), roughness: 0.36, clearcoat: 0.7, clearcoatRoughness: 0.25 }));
  lidTop.rotation.x = -Math.PI / 2; lidTop.position.y = top; g.add(lidTop);
  const logo = await tex('img/marka/logo.png');
  const emb = new THREE.Mesh(new THREE.PlaneGeometry(0.9 * R, 0.6 * R), new THREE.MeshStandardMaterial({ map: logo, transparent: true, opacity: 0.16, roughness: 0.5, color: 0x2a0d08, depthWrite: false }));
  emb.rotation.x = -Math.PI / 2; emb.position.y = top + 0.002; g.add(emb);
  const lidRim = new THREE.Mesh(new THREE.TorusGeometry(R * 1.04, 0.032, 16, 160), maroon); lidRim.rotation.x = Math.PI / 2; lidRim.position.y = top - 0.012; g.add(lidRim);
  const lidLow = new THREE.Mesh(new THREE.TorusGeometry(R * 1.04, 0.028, 16, 160), maroon); lidLow.rotation.x = Math.PI / 2; lidLow.position.y = BODY / 2 - 0.1; g.add(lidLow);
  return g;
}

/* ---------------- yardımcılar ---------------- */
function fit(asp, H = 3.6, Wmax = 3.9) { let W = H * asp; if (W > Wmax) { W = Wmax; H = W / asp; } return [W, H]; }
function roundRect(w, h, r) {
  const s = new THREE.Shape(), x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r);
  s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y);
  return s;
}
function planarUV(geo, w, h, flip = false) {
  const p = geo.attributes.position, uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) { const u = p.getX(i) / w + 0.5; uv[i * 2] = flip ? 1 - u : u; uv[i * 2 + 1] = p.getY(i) / h + 0.5; }
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); return geo;
}
const PAGES = () => canvasTex(512, 64, (x, w, h) => {
  x.fillStyle = '#efe6d2'; x.fillRect(0, 0, w, h);
  for (let i = 0; i < h; i += 2) { x.fillStyle = `rgba(120,96,70,${0.05 + Math.random() * 0.08})`; x.fillRect(0, i, w, 1); }
});

/* ---------------- kitap: tam karşıdan kapak + gerçek cilt ---------------- */
async function buildBook(id, m) {
  const [front, back] = await Promise.all([tex(`img/3d/${id}.webp`), tex(`img/3d/${id}-b.webp`)]);
  const [W, H] = fit(m.w / m.h, 3.5, 3.6), T = id.startsWith('1871') ? 0.42 : 0.26;
  const col = new THREE.Color(m.c || '#6a3a2a');
  const cover = map => new THREE.MeshPhysicalMaterial({ map, roughness: 0.55, clearcoat: 0.25, clearcoatRoughness: 0.5 });
  const pages = PAGES(); const pagesV = pages.clone(); pagesV.rotation = Math.PI / 2; pagesV.center.set(0.5, 0.5);
  const pageMat = new THREE.MeshStandardMaterial({ map: pages, roughness: 0.85 });
  const spine = new THREE.MeshStandardMaterial({ color: col, roughness: 0.6 });
  const g = new THREE.Group();
  const block = new THREE.Mesh(new THREE.BoxGeometry(W - 0.04, H - 0.06, T - 0.05),
    [pageMat, spine, pageMat, pageMat, pageMat, pageMat]);
  g.add(block);
  const c1 = new THREE.Mesh(new THREE.BoxGeometry(W, H, 0.03), [spine, spine, spine, spine, cover(front), spine]); c1.position.z = T / 2 - 0.015; g.add(c1);
  const c2 = new THREE.Mesh(new THREE.BoxGeometry(W, H, 0.03), [spine, spine, spine, spine, spine, cover(back)]); c2.position.z = -T / 2 + 0.015; g.add(c2);
  const sp = new THREE.Mesh(new THREE.BoxGeometry(0.03, H, T), spine); sp.position.x = -W / 2 + 0.015; g.add(sp);
  g.rotation.x = -0.06;
  return g;
}

/* ---------------- metal levha / magnet ---------------- */
async function buildPlate(id, m) {
  const art = await tex(`img/3d/${id}.webp`);
  const mag = !!m.m;
  const [W, H] = mag ? fit(m.w / m.h, 2.2, 3.0) : fit(m.w / m.h, 3.5, 4.1), T = mag ? 0.06 : 0.035;
  const r = Math.min(W, H) * (mag ? 0.05 : 0.035);
  const shape = roundRect(W, H, r);
  const g = new THREE.Group();
  const edgeMat = mag ? new THREE.MeshStandardMaterial({ color: 0x2a2624, roughness: 0.6 }) : new THREE.MeshStandardMaterial({ color: 0xd6b263, metalness: 0.9, roughness: 0.25 });
  const side = new THREE.Mesh(new THREE.ExtrudeGeometry(shape, { depth: T, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012, bevelSegments: 3, curveSegments: 10 }), edgeMat);
  side.position.z = -T / 2; g.add(side);
  const face = new THREE.Mesh(planarUV(new THREE.ShapeGeometry(shape, 12), W, H),
    new THREE.MeshPhysicalMaterial({ map: art, roughness: 0.5, metalness: 0, clearcoat: 0.3, clearcoatRoughness: 0.4, envMapIntensity: 0.5 }));
  face.position.z = T / 2 + 0.013; g.add(face);
  if (!mag) {   // köşe delikleri
    const hole = new THREE.MeshStandardMaterial({ color: 0x1b120d, roughness: 0.6 });
    for (const sx of [-1, 1]) for (const sy of [-1, 1]) {
      const h = new THREE.Mesh(new THREE.CircleGeometry(0.035, 20), hole);
      h.position.set(sx * (W / 2 - 0.09), sy * (H / 2 - 0.09), T / 2 + 0.015); g.add(h);
    }
  }
  g.rotation.x = -0.05;
  return g;
}

/* ---------------- tepsi: kalkık kenarlı altın tepsi, tabanında tam karşıdan baskı ---------------- */
async function buildTray(id, m) {
  const art = await tex(`img/3d/${id}.webp`);
  const [W, H] = fit(m.w / m.h, 2.7, 3.4);
  const r0 = Math.min(W, H) * 0.08;
  const N = 24;                                         // köşe başına nokta
  const ring = (d) => {                                // yuvarlak köşeli dikdörtgen çevresi (d kadar dışarı)
    const a = W / 2 - r0, b = H / 2 - r0, r = r0 + d, pts = [];
    const cs = [[a, b, 0], [-a, b, Math.PI / 2], [-a, -b, Math.PI], [a, -b, Math.PI * 1.5]];
    for (const [cx, cy, s] of cs) for (let i = 0; i <= N; i++) { const t = s + (i / N) * Math.PI / 2; pts.push([cx + Math.cos(t) * r, cy + Math.sin(t) * r]); }
    return pts;
  };
  const prof = [[0, 0], [0.06, 0.1], [0.2, 0.26], [0.3, 0.33], [0.4, 0.35], [0.46, 0.31], [0.47, 0.27]];
  const rings = prof.map(([d, z]) => ring(d).map(([x, y]) => [x, y, z]));
  const pos = [], idx = [], L = rings[0].length;
  rings.forEach(rg => rg.forEach(p => pos.push(...p)));
  for (let k = 0; k < rings.length - 1; k++) for (let i = 0; i < L; i++) {
    const j = (i + 1) % L, a = k * L + i, b = k * L + j, c = (k + 1) * L + i, d = (k + 1) * L + j;
    idx.push(a, c, b, b, c, d);
  }
  const wall = new THREE.BufferGeometry();
  wall.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); wall.setIndex(idx); wall.computeVertexNormals();
  const goldC = new THREE.Color(m.c || '#e9cf86');
  const metal = new THREE.MeshPhysicalMaterial({ color: goldC, metalness: 0.35, roughness: 0.3, clearcoat: 0.8, clearcoatRoughness: 0.15, side: THREE.DoubleSide });
  const g = new THREE.Group();
  g.add(new THREE.Mesh(wall, metal));
  const floor = new THREE.Mesh(planarUV(new THREE.ShapeGeometry(roundRect(W, H, r0), 12), W, H),
    new THREE.MeshPhysicalMaterial({ map: art, roughness: 0.5, metalness: 0, clearcoat: 0.3, clearcoatRoughness: 0.4, envMapIntensity: 0.5 }));
  floor.position.z = 0.001; g.add(floor);
  const under = new THREE.Mesh(new THREE.ShapeGeometry(roundRect(W + 0.94, H + 0.94, r0 + 0.47), 12), new THREE.MeshStandardMaterial({ color: goldC, metalness: 0.6, roughness: 0.3, side: THREE.BackSide }));
  under.position.z = -0.002; g.add(under);
  g.rotation.x = -0.12;
  return g;
}

/* ---------------- fotoğraftan hacimli model (paket, kutu, cezve) ---------------- */
async function buildRelief(id, m) {
  const [front, back, dimg] = await Promise.all([tex(`img/3d/${id}.webp`), tex(`img/3d/${id}-b.webp`), img(`img/3d/${id}-d.png`)]);
  const c = document.createElement('canvas'); c.width = dimg.width; c.height = dimg.height;
  const cx = c.getContext('2d', { willReadFrequently: true }); cx.drawImage(dimg, 0, 0);
  const D = cx.getImageData(0, 0, c.width, c.height).data, dw = c.width, dh = c.height;
  const depthAt = (u, v) => { // çift doğrusal örnekleme
    const x = u * (dw - 1), y = (1 - v) * (dh - 1), x0 = Math.floor(x), y0 = Math.floor(y), x1 = Math.min(dw - 1, x0 + 1), y1 = Math.min(dh - 1, y0 + 1), fx = x - x0, fy = y - y0;
    const p = (xx, yy) => D[(yy * dw + xx) * 4] / 255;
    return (p(x0, y0) * (1 - fx) + p(x1, y0) * fx) * (1 - fy) + (p(x0, y1) * (1 - fx) + p(x1, y1) * fx) * fy;
  };
  const asp = m.w / m.h;
  const [W, H] = fit(asp);
  const T = m.t * W;                       // toplam kalınlık
  const nx = Math.max(32, Math.round(220 * Math.min(1, asp))), ny = Math.max(32, Math.round(220 * Math.min(1, 1 / asp)));
  const geo = (sign) => {
    const pos = [], uv = [], idx = [];
    for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) {
      const u = i / nx, v = j / ny;
      const d = depthAt(sign > 0 ? u : 1 - u, v);
      pos.push((u - 0.5) * W * sign, (v - 0.5) * H, sign * d * T / 2);
      uv.push(u, v);
    }
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
      const a = j * (nx + 1) + i, b = a + 1, c2 = a + nx + 1, d2 = c2 + 1;
      idx.push(a, b, d2, a, d2, c2);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.setIndex(idx); g.computeVertexNormals();
    return g;
  };
  const bag = m.k === 'bag';
  const mat = (map) => new THREE.MeshPhysicalMaterial({ map, alphaTest: 0.5, roughness: bag ? 0.42 : 0.55, metalness: 0, clearcoat: bag ? 0.35 : 0.1, clearcoatRoughness: 0.35, envMapIntensity: 0.7 });
  const g = new THREE.Group();
  g.add(new THREE.Mesh(geo(1), mat(front)));
  g.add(new THREE.Mesh(geo(-1), mat(back)));
  g.userData.size = [W, H, T];
  return g;
}

/* Ürünün 3D grubunu kurar: tabanı y = -1.8, merkezi x = z = 0. */
const modelCache = new Map();
export function buildProduct(id) {
  if (modelCache.has(id)) return modelCache.get(id).then(g => g.clone());
  const m = META[id];
  const p = (async () => {
    const g = !m ? await buildTin({}) : m.k === 'tin' ? await buildTin(m) : m.k === 'book' ? await buildBook(id, m)
      : m.k === 'plate' ? await buildPlate(id, m) : m.k === 'tray' ? await buildTray(id, m) : await buildRelief(id, m);
    const box = new THREE.Box3().setFromObject(g);
    const wrap = new THREE.Group(); wrap.add(g);
    g.position.y -= box.min.y + 1.8;
    wrap.userData.height = box.max.y - box.min.y;
    wrap.userData.width = Math.max(box.max.x - box.min.x, box.max.z - box.min.z);
    return wrap;
  })();
  modelCache.set(id, p);
  return p.then(g => g.clone());
}
export const has3D = id => !!META[id] || id === 'turk-kahvesi-500g';
