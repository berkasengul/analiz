// 3D İncele: altın teneke. Gövde dokusu kaynak/doku.py ile 500 g teneke fotoğrafından açıldı.
import * as THREE from 'three';
import { OrbitControls } from '../vendor/addons/controls/OrbitControls.js';

const host = document.getElementById('viewer');
let started = false, running = false, renderer, scene, camera, controls, tinGroup, anim = null;

function canvasTex(w, h, draw) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

function envMap(renderer) {
  // yumuşak stüdyo ışığı: birkaç parlak panel + sıcak zemin
  const s = new THREE.Scene();
  s.background = new THREE.Color(0x1a0f0b);
  const box = new THREE.Mesh(new THREE.BoxGeometry(20, 12, 20), new THREE.MeshBasicMaterial({ color: 0x2a1810, side: THREE.BackSide }));
  s.add(box);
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

function buildTin() {
  const g = new THREE.Group();
  const R = 1, BODY = 3.41, LID = 0.42;
  const loader = new THREE.TextureLoader();
  const map = loader.load('img/sahne/teneke-doku.jpg', t => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = renderer.capabilities.getMaxAnisotropy(); });
  const bodyMat = new THREE.MeshStandardMaterial({ map, metalness: 0.45, roughness: 0.36, envMapIntensity: 1.1 });
  const body = new THREE.Mesh(new THREE.CylinderGeometry(R, R, BODY, 160, 1, true, -Math.PI, Math.PI * 2), bodyMat);
  g.add(body);

  const gold = new THREE.MeshStandardMaterial({ color: 0xb8894a, metalness: 0.9, roughness: 0.28 });
  // alt kapak ve kenar
  const bottom = new THREE.Mesh(new THREE.CircleGeometry(R, 96), gold); bottom.rotation.x = Math.PI / 2; bottom.position.y = -BODY / 2; g.add(bottom);
  const rimB = new THREE.Mesh(new THREE.TorusGeometry(R * 0.995, 0.03, 16, 128), gold); rimB.rotation.x = Math.PI / 2; rimB.position.y = -BODY / 2 + 0.01; g.add(rimB);

  // kapak: bordo plastik
  const maroon = new THREE.MeshPhysicalMaterial({ color: 0x5e241c, roughness: 0.32, metalness: 0.0, clearcoat: 0.6, clearcoatRoughness: 0.25 });
  const lidSide = new THREE.Mesh(new THREE.CylinderGeometry(R * 1.035, R * 1.035, LID, 128, 1, true), maroon);
  lidSide.position.y = BODY / 2 + LID / 2 - 0.12; g.add(lidSide);
  const lidTopTex = canvasTex(1024, 1024, (x, w, h) => {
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
  // kapak üstünde kabartma logo
  const logo = loader.load('img/marka/logo.png', t => { t.colorSpace = THREE.SRGBColorSpace; });
  const emb = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.6), new THREE.MeshStandardMaterial({ map: logo, transparent: true, opacity: 0.16, roughness: 0.5, color: 0x2a0d08, depthWrite: false }));
  emb.rotation.x = -Math.PI / 2; emb.position.y = lidTop.position.y + 0.002; g.add(emb);
  const lidRim = new THREE.Mesh(new THREE.TorusGeometry(R * 1.03, 0.028, 16, 128), maroon); lidRim.rotation.x = Math.PI / 2; lidRim.position.y = lidTop.position.y - 0.01; g.add(lidRim);

  g.position.y = -0.1;
  return g;
}

function contactShadow() {
  const t = canvasTex(256, 256, (x, w, h) => {
    const gr = x.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    gr.addColorStop(0, 'rgba(0,0,0,.75)'); gr.addColorStop(0.45, 'rgba(0,0,0,.35)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = gr; x.fillRect(0, 0, w, h);
  });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 4.2), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false }));
  m.rotation.x = -Math.PI / 2; m.position.y = -1.82; return m;
}

const VIEWS = { front: [0, 1.45], side: [Math.PI / 2, 1.45], back: [Math.PI, 1.45], top: [0.25, 0.35] };
function goView(name) {
  const [az, pol] = VIEWS[name];
  const sph = new THREE.Spherical().setFromVector3(camera.position.clone().sub(controls.target));
  let from = { az: sph.theta, pol: sph.phi, r: sph.radius };
  let toAz = az; while (toAz - from.az > Math.PI) toAz -= Math.PI * 2; while (toAz - from.az < -Math.PI) toAz += Math.PI * 2;
  anim = { t0: performance.now(), d: 900, from, to: { az: toAz, pol, r: Math.min(Math.max(from.r, 9.5), 13) } };
  controls.autoRotate = false;
  document.querySelectorAll('#views button').forEach(b => b.classList.toggle('is-on', b.dataset.v === name));
}

function start() {
  started = true;
  renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  host.prepend(renderer.domElement);
  scene = new THREE.Scene();
  scene.environment = envMap(renderer);
  camera = new THREE.PerspectiveCamera(30, 1, 0.1, 100);
  camera.position.set(0, 0.9, 11.5);
  const key = new THREE.DirectionalLight(0xffe6c4, 1.6); key.position.set(-4, 5, 6); scene.add(key);
  const rim = new THREE.DirectionalLight(0xffb070, 1.2); rim.position.set(5, 2, -4); scene.add(rim);
  scene.add(new THREE.AmbientLight(0x3a2418, 0.6));
  tinGroup = buildTin(); scene.add(tinGroup); scene.add(contactShadow());
  controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true; controls.dampingFactor = 0.08; controls.enablePan = false;
  controls.minDistance = 5.5; controls.maxDistance = 16; controls.minPolarAngle = 0.15; controls.maxPolarAngle = 1.78;
  controls.target.set(0, 0, 0); controls.autoRotate = true; controls.autoRotateSpeed = 0.9;
  controls.addEventListener('start', () => { controls.autoRotate = false; anim = null; });
  document.querySelectorAll('#views button').forEach(b => b.addEventListener('click', () => goView(b.dataset.v)));
  addEventListener('resize', size); size();
}
function size() {
  if (!renderer) return;
  const w = host.clientWidth, h = host.clientHeight;
  renderer.setSize(w, h, false); camera.aspect = w / h;
  // dar ekranda tenekeyi sığdır
  camera.fov = w < h ? 46 : 30; camera.updateProjectionMatrix();
  // yazı alanı solda: masaüstünde nesneyi biraz sağa kaydır
  camera.setViewOffset(w, h, w > 1000 ? -w * 0.06 : 0, w < h ? -h * 0.12 : 0, w, h);
}
function loop() {
  if (!running) return;
  requestAnimationFrame(loop);
  if (anim) {
    const k = Math.min(1, (performance.now() - anim.t0) / anim.d), e = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
    const az = anim.from.az + (anim.to.az - anim.from.az) * e, pol = anim.from.pol + (anim.to.pol - anim.from.pol) * e, r = anim.from.r + (anim.to.r - anim.from.r) * e;
    camera.position.copy(controls.target).add(new THREE.Vector3().setFromSphericalCoords(r, pol, az));
    if (k >= 1) anim = null;
  }
  controls.update();
  renderer.render(scene, camera);
}
function onPage(p) {
  if (p === 'incele') { if (!started) start(); if (!running) { running = true; size(); loop(); } }
  else running = false;
}
document.addEventListener('me:page', e => onPage(e.detail));
onPage(document.body.dataset.page);
