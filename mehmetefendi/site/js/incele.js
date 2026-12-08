// 3D İncele: tüm ürünler. #/incele?u=<ürün-id> ile doğrudan açılır.
import * as THREE from 'three';
import { OrbitControls } from '../vendor/addons/controls/OrbitControls.js';
import { envMap, buildProduct, setRenderer, shadowTex, META } from './urun3d.js';

const $ = s => document.getElementById(s);
const host = $('viewer');
const URUN = window.ME_URUNLER || [];
// tenekeler başta, sonra katalog sırası
const ORDER = [...URUN].sort((a, b) => (META[b.id]?.k === 'tin') - (META[a.id]?.k === 'tin'));
let started = false, running = false, renderer, scene, camera, controls, holder, shadow, anim = null;
let curId = null, swap = null, token = 0;

const VIEWS = { front: [0, 1.52], side: [Math.PI / 2, 1.52], back: [Math.PI, 1.52], top: [0.25, 0.45] };
let sway = 1, swayT = 0;   // tam karşıdan, hafif salınım; kullanıcı dokununca durur
function goView(name) {
  const [az, pol] = VIEWS[name];
  const sph = new THREE.Spherical().setFromVector3(camera.position.clone().sub(controls.target));
  const from = { az: sph.theta, pol: sph.phi, r: sph.radius };
  let toAz = az; while (toAz - from.az > Math.PI) toAz -= Math.PI * 2; while (toAz - from.az < -Math.PI) toAz += Math.PI * 2;
  anim = { t0: performance.now(), d: 900, from, to: { az: toAz, pol, r: Math.min(Math.max(from.r, 9.5), 13) } };
  controls.autoRotate = false; sway = 0;
  document.querySelectorAll('#views button').forEach(b => b.classList.toggle('is-on', b.dataset.v === name));
}

function start() {
  started = true;
  renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.22;
  setRenderer(renderer);
  host.prepend(renderer.domElement);
  scene = new THREE.Scene();
  scene.environment = envMap(renderer);
  camera = new THREE.PerspectiveCamera(30, 1, 0.1, 100);
  camera.position.set(0, 0.45, 11.5);
  const key = new THREE.DirectionalLight(0xfff6ee, 1.8); key.position.set(-3, 4, 8); scene.add(key);
  const fill = new THREE.DirectionalLight(0xffe2c0, 0.7); fill.position.set(5, 1, 6); scene.add(fill);
  const rim = new THREE.DirectionalLight(0xffcf9a, 0.7); rim.position.set(5, 2, -4); scene.add(rim);
  const back = new THREE.DirectionalLight(0xfff2e4, 1.5); back.position.set(-3, 3, -8); scene.add(back);
  scene.add(new THREE.AmbientLight(0x5a3c2a, 0.8));
  holder = new THREE.Group(); scene.add(holder);
  shadow = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 4.2), new THREE.MeshBasicMaterial({ map: shadowTex(), transparent: true, depthWrite: false }));
  shadow.rotation.x = -Math.PI / 2; shadow.position.y = -1.82; scene.add(shadow);
  controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true; controls.dampingFactor = 0.08; controls.enablePan = false;
  controls.minDistance = 5.5; controls.maxDistance = 16; controls.minPolarAngle = 0.15; controls.maxPolarAngle = 1.78;
  controls.target.set(0, 0, 0); controls.autoRotate = false;
  controls.addEventListener('start', () => { anim = null; sway = 0; });
  document.querySelectorAll('#views button').forEach(b => b.addEventListener('click', () => goView(b.dataset.v)));
  $('vPrev').addEventListener('click', () => step(-1));
  $('vNext').addEventListener('click', () => step(1));
  addEventListener('keydown', e => { if (!running) return; if (e.key === 'ArrowLeft') step(-1); if (e.key === 'ArrowRight') step(1); });
  buildStrip();
  addEventListener('resize', size); size();
}
function size() {
  if (!renderer) return;
  const w = host.clientWidth, h = host.clientHeight;
  renderer.setSize(w, h, false); camera.aspect = w / h;
  camera.fov = w < h ? 46 : 30; camera.updateProjectionMatrix();
  camera.setViewOffset(w, h, w > 1000 ? -w * 0.06 : 0, w < h ? -h * 0.08 : h * 0.03, w, h);
}

/* ---------- ürün seçimi ---------- */
const fmt = n => n.toLocaleString('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' TL';
const T = (k, tr) => (window.ME_t ? ME_t(k, tr) : tr);
const PAK = { tin: 'Metal teneke', bag: 'Valfli paket', box: 'Kutu', flat: 'Levha / kitap', relief: 'Obje' };
function buildStrip() {
  $('vStrip').innerHTML = ORDER.map(u => `<button data-id="${u.id}" title="${u.ad}"><img src="${u.img}" alt="" loading="lazy"></button>`).join('');
  $('vStrip').addEventListener('click', e => { const b = e.target.closest('button'); if (b) location.hash = '#/incele?u=' + b.dataset.id; });
}
function step(d) {
  const i = ORDER.findIndex(u => u.id === curId);
  const n = ORDER[(i + d + ORDER.length) % ORDER.length];
  location.hash = '#/incele?u=' + n.id;
}
function info(u) {
  const k = META[u.id]?.k || 'tin';
  $('vName').textContent = u.ad;
  $('vBuy').href = u.url;
  $('vKat').textContent = window.ME_katAd ? ME_katAd(u.kat) : u.kat;
  $('vPak').textContent = T('p.' + k, PAK[k]);
  $('vFiyat').textContent = fmt(u.fiyat);
  $('vSira').textContent = (ORDER.indexOf(u) + 1) + ' / ' + ORDER.length;
  const strip = $('vStrip');
  strip.querySelectorAll('button').forEach(b => {
    const on = b.dataset.id === u.id; b.classList.toggle('is-on', on);
    if (on) strip.scrollTo({ left: b.offsetLeft - strip.clientWidth / 2 + b.clientWidth / 2, behavior: 'smooth' });
  });
}
async function show(id) {
  const u = ORDER.find(x => x.id === id) || ORDER.find(x => x.id === 'turk-kahvesi-500g') || ORDER[0];
  if (!u) return;
  if (u.id === curId) { info(u); return; }
  curId = u.id; info(u);
  const my = ++token;
  $('vLoad').classList.add('is-on');
  let g;
  try { g = await buildProduct(u.id); } catch (e) { console.warn(e); $('vLoad').classList.remove('is-on'); return; }
  if (my !== token) return;
  $('vLoad').classList.remove('is-on');
  if (swap) { if (swap.old) holder.remove(swap.old); swap.neu.scale.setScalar(1); swap.neu.rotation.y = 0; swap = null; }
  const old = holder.children[holder.children.length - 1];
  holder.children.slice(0, -1).forEach(c => holder.remove(c));
  g.scale.setScalar(0.001);
  holder.add(g);
  swap = { t0: performance.now(), d: 750, old, neu: g };
  if (sway === 0) goView('front');
  sway = 1; swayT = performance.now();
  const w = g.userData.width || 2; shadow.scale.setScalar(Math.max(0.8, w / 2.2));
}
function fromHash() {
  const m = location.hash.match(/^#\/incele(?:\?(.*))?$/); if (!m) return;
  show(new URLSearchParams(m[1] || '').get('u') || 'turk-kahvesi-500g');
}

function loop() {
  if (!running) return;
  requestAnimationFrame(loop);
  const now = performance.now();
  if (anim) {
    const k = Math.min(1, (now - anim.t0) / anim.d), e = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
    const az = anim.from.az + (anim.to.az - anim.from.az) * e, pol = anim.from.pol + (anim.to.pol - anim.from.pol) * e, r = anim.from.r + (anim.to.r - anim.from.r) * e;
    camera.position.copy(controls.target).add(new THREE.Vector3().setFromSphericalCoords(r, pol, az));
    if (k >= 1) anim = null;
  }
  if (swap) {
    const k = Math.min(1, (now - swap.t0) / swap.d), e = 1 - Math.pow(1 - k, 3);
    if (swap.old) { swap.old.scale.setScalar(Math.max(0.001, 1 - Math.min(1, k * 2))); swap.old.rotation.y = e * 1.2; }
    swap.neu.scale.setScalar(Math.max(0.001, e)); swap.neu.rotation.y = (1 - e) * -1.4;
    if (k >= 1) { if (swap.old) holder.remove(swap.old); swap = null; }
  }
  holder.rotation.y += ((sway ? Math.sin((now - swayT) / 2200) * 0.38 : holder.rotation.y * 0.0) - holder.rotation.y) * 0.05;
  controls.update();
  renderer.render(scene, camera);
}
function onPage(p) {
  if (p === 'incele') { if (!started) start(); fromHash(); if (!running) { running = true; size(); loop(); } }
  else running = false;
}
document.addEventListener('me:page', e => onPage(e.detail));
addEventListener('hashchange', () => { if (running) fromHash(); });
document.addEventListener('me:lang', () => { const u = ORDER.find(x => x.id === curId); if (u) info(u); });
onPage(document.body.dataset.page);
