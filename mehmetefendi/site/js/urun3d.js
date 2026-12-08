// Ürünlerin 3D modelleri. Tenekeler silindir (gövde dokusu kaynak/doku.py), diğer ürünler
// kesilmiş fotoğraftan hacim verilerek kurulur (derinlik haritası kaynak/model3d.py).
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
  panel(8, 5, 0xfff1dc, -6, 3, 4, Math.PI / 3);
  panel(5, 8, 0xffd9a8, 7, 2, 2, -Math.PI / 2.4);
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
let lidTopTex = null;
async function buildTin(s = 1) {
  const g = new THREE.Group();
  const R = 1, BODY = 3.41 * s, LID = 0.42;
  const map = (await tex('img/sahne/teneke-doku.jpg')).clone();
  map.needsUpdate = true;
  if (s < 1) { map.repeat.set(1, 1); }
  const body = new THREE.Mesh(new THREE.CylinderGeometry(R, R, BODY, 160, 1, true, -Math.PI, Math.PI * 2),
    new THREE.MeshStandardMaterial({ map, metalness: 0.45, roughness: 0.36, envMapIntensity: 1.1 }));
  g.add(body);
  const gold = new THREE.MeshStandardMaterial({ color: 0xb8894a, metalness: 0.9, roughness: 0.28 });
  const bottom = new THREE.Mesh(new THREE.CircleGeometry(R, 96), gold); bottom.rotation.x = Math.PI / 2; bottom.position.y = -BODY / 2; g.add(bottom);
  const rimB = new THREE.Mesh(new THREE.TorusGeometry(R * 0.995, 0.03, 16, 128), gold); rimB.rotation.x = Math.PI / 2; rimB.position.y = -BODY / 2 + 0.01; g.add(rimB);
  const maroon = new THREE.MeshPhysicalMaterial({ color: 0x5e241c, roughness: 0.32, clearcoat: 0.6, clearcoatRoughness: 0.25 });
  const lidSide = new THREE.Mesh(new THREE.CylinderGeometry(R * 1.035, R * 1.035, LID, 128, 1, true), maroon);
  lidSide.position.y = BODY / 2 + LID / 2 - 0.12; g.add(lidSide);
  lidTopTex = lidTopTex || canvasTex(1024, 1024, (x, w, h) => {
    const gr = x.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    gr.addColorStop(0, '#6a2a21'); gr.addColorStop(0.85, '#5a2219'); gr.addColorStop(1, '#3e150f');
    x.fillStyle = gr; x.fillRect(0, 0, w, h);
    x.strokeStyle = 'rgba(0,0,0,.25)'; x.lineWidth = 10;
    [0.86, 0.62].forEach(r => { x.beginPath(); x.arc(w / 2, h / 2, w / 2 * r, 0, Math.PI * 2); x.stroke(); });
    x.strokeStyle = 'rgba(255,220,200,.08)'; x.lineWidth = 4;
    [0.85, 0.61].forEach(r => { x.beginPath(); x.arc(w / 2 - 3, h / 2 - 3, w / 2 * r, 0, Math.PI * 2); x.stroke(); });
  });
  const lidTop = new THREE.Mesh(new THREE.CircleGeometry(R * 1.035, 128), new THREE.MeshPhysicalMaterial({ map: lidTopTex, roughness: 0.34, clearcoat: 0.6, clearcoatRoughness: 0.3 }));
  lidTop.rotation.x = -Math.PI / 2; lidTop.position.y = BODY / 2 + LID - 0.12; g.add(lidTop);
  const logo = await tex('img/marka/logo.png');
  const emb = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.6), new THREE.MeshStandardMaterial({ map: logo, transparent: true, opacity: 0.16, roughness: 0.5, color: 0x2a0d08, depthWrite: false }));
  emb.rotation.x = -Math.PI / 2; emb.position.y = lidTop.position.y + 0.002; g.add(emb);
  const lidRim = new THREE.Mesh(new THREE.TorusGeometry(R * 1.03, 0.028, 16, 128), maroon); lidRim.rotation.x = Math.PI / 2; lidRim.position.y = lidTop.position.y - 0.01; g.add(lidRim);
  return g;
}

/* ---------------- fotoğraftan hacimli model ---------------- */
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
  let H = 3.6, W = H * asp;
  if (W > 3.9) { W = 3.9; H = W / asp; }
  const T = m.t * W;                       // toplam kalınlık
  const nx = Math.max(24, Math.round(150 * Math.min(1, asp))), ny = Math.max(24, Math.round(150 * Math.min(1, 1 / asp)));
  const geo = (sign) => {
    const pos = [], uv = [], idx = [];
    for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) {
      const u = i / nx, v = j / ny;
      const d = depthAt(u, v);
      pos.push((u - 0.5) * W * sign, (v - 0.5) * H, sign * d * T / 2);
      uv.push(sign > 0 ? u : u, v);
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
  const mat = (map) => new THREE.MeshStandardMaterial({ map, alphaTest: 0.5, roughness: bag ? 0.48 : 0.62, metalness: bag ? 0.12 : 0.02, envMapIntensity: 0.9 });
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
    const g = !m ? await buildTin(1) : m.k === 'tin' ? await buildTin(m.s) : await buildRelief(id, m);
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
