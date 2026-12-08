// Ürünler sayfası: 3D vitrin. Ürünler kaideler üzerinde yan yana; ortadaki döner, sürüklenir.
import * as THREE from 'three';
import { envMap, buildProduct, setRenderer, shadowTex, canvasTex } from './urun3d.js';

const $ = s => document.getElementById(s);
const host = $('vitrin'); if (!host) throw new Error('vitrin yok');
const stage = host.querySelector('.vitrin__stage');
const byId = id => (window.ME_URUNLER || []).find(u => u.id === id);
let list = (window.ME_LIST ? window.ME_LIST.map(byId).filter(Boolean) : (window.ME_URUNLER || []).slice());
let started = false, running = false, visible = false, renderer, scene, camera, ray = new THREE.Raycaster();
let idx = 0, pos = 0, spin = 0, spinV = 0, drag = null, lastT = 0;
const slots = new Map();   // id -> { root, item, pedestal, loading }
const GAP = 4.3;

function pedestal() {
  const g = new THREE.Group();
  const top = new THREE.Mesh(new THREE.CylinderGeometry(1.75, 1.85, 0.22, 96),
    new THREE.MeshPhysicalMaterial({ color: 0x3a1a14, roughness: 0.35, clearcoat: 0.8, clearcoatRoughness: 0.2 }));
  top.position.y = -1.91; g.add(top);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(1.8, 0.025, 12, 128), new THREE.MeshStandardMaterial({ color: 0xd8b06a, metalness: 1, roughness: 0.25 }));
  ring.rotation.x = Math.PI / 2; ring.position.y = -1.8; g.add(ring);
  const sh = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 3.6), new THREE.MeshBasicMaterial({ map: SH, transparent: true, depthWrite: false, opacity: 0.85 }));
  sh.rotation.x = -Math.PI / 2; sh.position.y = -1.795; g.add(sh);
  return g;
}
let SH;

function start() {
  started = true;
  renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.2;
  setRenderer(renderer);
  stage.prepend(renderer.domElement);
  scene = new THREE.Scene();
  scene.environment = envMap(renderer);
  scene.fog = new THREE.Fog(0x1a0e0b, 14, 30);
  SH = shadowTex();
  camera = new THREE.PerspectiveCamera(32, 1, 0.1, 100);
  const key = new THREE.DirectionalLight(0xfff6ee, 1.7); key.position.set(-3, 5, 8); scene.add(key);
  const fill = new THREE.DirectionalLight(0xffe2c0, 0.6); fill.position.set(5, 1, 7); scene.add(fill);
  const rim = new THREE.DirectionalLight(0xffcf9a, 0.7); rim.position.set(5, 3, -5); scene.add(rim);
  const back = new THREE.DirectionalLight(0xfff2e4, 1.5); back.position.set(-3, 3, -8); scene.add(back);
  scene.add(new THREE.AmbientLight(0x3a2418, 0.7));
  // zemin: sıcak, ortası aydınlık
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 30), new THREE.MeshBasicMaterial({
    map: canvasTex(512, 256, (x, w, h) => {
      const g = x.createRadialGradient(w / 2, h * 0.42, 0, w / 2, h * 0.42, w * 0.5);
      g.addColorStop(0, 'rgba(120,70,40,.55)'); g.addColorStop(0.5, 'rgba(50,26,18,.35)'); g.addColorStop(1, 'rgba(20,11,8,0)');
      x.fillStyle = g; x.fillRect(0, 0, w, h);
    }), transparent: true, depthWrite: false
  }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -2.03; scene.add(floor);

  const el = renderer.domElement;
  el.addEventListener('pointerdown', e => { drag = { x: e.clientX, y: e.clientY, t: performance.now(), moved: 0 }; el.setPointerCapture(e.pointerId); spinV = 0; });
  el.addEventListener('pointermove', e => {
    if (!drag) return;
    const dx = e.clientX - drag.x; drag.moved += Math.abs(dx); drag.x = e.clientX;
    spin += dx * 0.012; spinV = dx * 0.012;
  });
  el.addEventListener('pointerup', e => {
    if (!drag) return;
    const click = drag.moved < 6; drag = null;
    if (click) pick(e);
  });
  $('vtPrev').addEventListener('click', () => go(idx - 1));
  $('vtNext').addEventListener('click', () => go(idx + 1));
  host.addEventListener('keydown', e => { if (e.key === 'ArrowLeft') go(idx - 1); if (e.key === 'ArrowRight') go(idx + 1); });
  // dokunmatikte iki parmakla değil, hızlı kaydırmayla ürün değiştir
  let sw = null;
  el.addEventListener('touchstart', e => { sw = { x: e.touches[0].clientX, t: performance.now() }; }, { passive: true });
  el.addEventListener('touchend', e => {
    if (!sw) return; const dx = e.changedTouches[0].clientX - sw.x, dt = performance.now() - sw.t; sw = null;
    if (dt < 350 && Math.abs(dx) > 60) { spin -= dx * 0.012; go(idx + (dx < 0 ? 1 : -1)); }
  }, { passive: true });
  addEventListener('resize', size); size();
}
function size() {
  if (!renderer) return;
  const w = stage.clientWidth, h = stage.clientHeight;
  renderer.setSize(w, h, false); camera.aspect = w / h;
  const narrow = w < 700;
  camera.fov = narrow ? 44 : 30;
  camera.position.set(0, 0.9, narrow ? 13 : 13.5); camera.lookAt(0, -0.05, 0);
  // yazı alanı: masaüstünde solda (sahne sağa), dar ekranda altta (sahne yukarı)
  camera.setViewOffset(w, h, w > 1000 ? -w * 0.1 : 0, narrow ? h * 0.15 : 0, w, h);
  camera.updateProjectionMatrix();
}
function pick(e) {
  const r = renderer.domElement.getBoundingClientRect();
  const v = new THREE.Vector2(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
  ray.setFromCamera(v, camera);
  const roots = [...slots.values()].map(s => s.root);
  const hit = ray.intersectObjects(roots, true)[0];
  if (!hit) return;
  let o = hit.object; while (o && !o.userData.vid) o = o.parent;
  if (!o) return;
  const k = list.findIndex(u => u.id === o.userData.vid);
  if (k === idx) location.hash = '#/incele?u=' + list[k].id; else go(k);
}

function go(k) {
  if (!list.length) return;
  idx = (k + list.length) % list.length;
  // uçtan uca atlarken konumu da sar
  if (Math.abs(idx - pos) > list.length / 2) pos += idx > pos ? list.length : -list.length;
  spin = 0; spinV = 0;
  info(); ensure();
}
function ensure() {
  const want = new Set();
  for (let d = -3; d <= 3; d++) want.add(list[(idx + d + list.length * 10) % list.length].id);
  for (const [id, s] of slots) if (!want.has(id)) { scene.remove(s.root); slots.delete(id); }
  for (const id of want) if (!slots.has(id)) {
    const root = new THREE.Group(); root.userData.vid = id;
    root.add(pedestal());
    const s = { root, item: null }; slots.set(id, s); scene.add(root);
    buildProduct(id).then(g => {
      if (slots.get(id) !== s) return;
      g.scale.setScalar(0.001); s.item = g; s.born = performance.now(); root.add(g);
    }).catch(e => console.warn(e));
  }
}
const fmt = n => n.toLocaleString('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' TL';
function info() {
  const u = list[idx]; if (!u) return;
  $('vtName').textContent = u.ad;
  $('vtKat').textContent = window.ME_katAd ? ME_katAd(u.kat) : u.kat;
  $('vtPrice').textContent = fmt(u.fiyat);
  $('vt3d').href = '#/incele?u=' + u.id;
  $('vtBuy').href = u.url;
  $('vtNum').textContent = String(idx + 1).padStart(2, '0') + ' / ' + String(list.length).padStart(2, '0');
  host.querySelector('.vitrin__info').classList.remove('is-in'); void host.offsetWidth;
  host.querySelector('.vitrin__info').classList.add('is-in');
}

function loop(t) {
  if (!running) return;
  requestAnimationFrame(loop);
  const dt = Math.min(0.05, (t - (lastT || t)) / 1000); lastT = t;
  pos += (idx - pos) * Math.min(1, dt * 6);
  if (!drag) { spinV *= 0.94; spin += spinV; const f = Math.round(spin / (Math.PI * 2)) * Math.PI * 2; if (Math.abs(spinV) < 0.01) spin += (f - spin) * Math.min(1, dt * 1.6); }
  const n = list.length;
  for (const [id, s] of slots) {
    const k = list.findIndex(u => u.id === id);
    let d = k - pos; if (d > n / 2) d -= n; if (d < -n / 2) d += n;
    const ad = Math.abs(d);
    s.root.position.set(Math.sign(d) * Math.pow(ad, 0.85) * GAP, -0.1 * ad, -ad * 2.4);
    s.root.rotation.y = -d * 0.32;
    const sc = 1 - Math.min(ad, 3) * 0.08; s.root.scale.setScalar(sc);
    s.root.visible = ad < 3.6;
    if (s.item) {
      const grow = Math.min(1, (t - s.born) / 600), e = 1 - Math.pow(1 - grow, 3);
      s.item.scale.setScalar(Math.max(0.001, e));
      const focus = Math.max(0, 1 - ad);
      s.item.rotation.y = (spin + Math.sin(t / 2200) * 0.3) * focus + (1 - focus) * Math.sin(t / 2600 + k) * 0.2 + (1 - e) * -1.2;
      s.item.position.y = Math.sin(t / 1300) * 0.04 * focus;
    }
  }
  renderer.render(scene, camera);
}
function setRunning(v) {
  if (v === running) return; running = v;
  if (v) { size(); lastT = 0; requestAnimationFrame(loop); }
}
function update() {
  const on = document.body.dataset.page === 'urunler' && visible;
  if (on && !started) { start(); go(0); }
  setRunning(on);
}
new IntersectionObserver(es => { visible = es[0].isIntersecting; update(); }, { rootMargin: '100px' }).observe(host);
document.addEventListener('me:page', update);
document.addEventListener('me:list', e => {
  const ids = e.detail;
  list = ids.map(byId).filter(Boolean);
  if (!started) return;
  for (const [, s] of slots) scene.remove(s.root); slots.clear();
  idx = 0; pos = 0; go(0);
});
document.addEventListener('me:lang', () => started && info());
update();
