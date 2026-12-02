import * as THREE from 'three';
import { makeIstanbul } from './istanbul.js';
import { makeCan } from '../film/open/opening.js';

export async function mount(el, { canTexture, profile, signal, onInteract }) {
  const loadTexture = url => new Promise((resolve, reject) => {
    let settled = false;
    const finish = (error, value) => {
      if (settled) { value?.dispose(); return; }
      settled = true; clearTimeout(timer); signal?.removeEventListener('abort', abort);
      error ? reject(error) : resolve(value);
    };
    const abort = () => finish(new DOMException('Cancelled', 'AbortError'));
    const timer = setTimeout(() => finish(new Error('Texture timeout')), 15000);
    signal?.addEventListener('abort', abort, { once: true });
    if (signal?.aborted) { abort(); return; }
    new THREE.TextureLoader().load(url, t => finish(null, t), undefined, () => finish(new Error('Texture failed')));
  });
  const loaded=await Promise.allSettled([loadTexture(canTexture),loadTexture(new URL('./photos/front.png',import.meta.url).href)]);
  if(loaded.some(r=>r.status==='rejected')){loaded.forEach(r=>{if(r.status==='fulfilled')r.value.dispose();});throw loaded.find(r=>r.status==='rejected').reason;}
  const [texture,frontTexture]=loaded.map(r=>r.value);
  if (signal?.aborted) { frontTexture.dispose(); texture.dispose(); throw new DOMException('Cancelled', 'AbortError'); }
  let renderer;
  try { renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true, powerPreference: 'high-performance' }); }
  catch (error) { frontTexture.dispose(); texture.dispose(); throw error; }
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = .95;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.setClearColor(0x000000, 0);
  renderer.domElement.setAttribute('aria-hidden', 'true');
  el.appendChild(renderer.domElement);
  frontTexture.colorSpace = THREE.SRGBColorSpace;
  frontTexture.anisotropy=renderer.capabilities.getMaxAnisotropy();
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = renderer.capabilities.getMaxAnisotropy();

  const scene = new THREE.Scene(); scene.fog = new THREE.Fog(0x2b3038,8,24);
  const studio = new THREE.Scene();
  studio.background = new THREE.Color(0x58534c);
  for (const [x,y,z,w,h,intensity] of [[-3,3,3,3,5,3],[3,2,-2,2,5,2],[0,5,0,5,3,2]]) {
    const light = new THREE.Mesh(new THREE.PlaneGeometry(w,h), new THREE.MeshBasicMaterial({ color: new THREE.Color(0xfff5e7).multiplyScalar(intensity), side: THREE.DoubleSide }));
    light.position.set(x,y,z); light.lookAt(0,.6,0); studio.add(light);
  }
  const pm = new THREE.PMREMGenerator(renderer);
  const environment = pm.fromScene(studio, .06);
  scene.environment = environment.texture;
  pm.dispose();
  studio.traverse(o => { o.geometry?.dispose(); o.material?.dispose(); });
  scene.add(new THREE.HemisphereLight(0xfff8ef, 0x292b32, 1.15));
  const key = new THREE.DirectionalLight(0xfff5e6, 2.0);
  key.position.set(-2, 3, 4); key.castShadow = true;
  key.shadow.mapSize.set(1024,1024);
  Object.assign(key.shadow.camera, {left:-2,right:2,top:3,bottom:-2,near:.1,far:12});
  key.shadow.camera.updateProjectionMatrix(); key.shadow.bias = -.0003; key.shadow.normalBias = .015;
  scene.add(key);
  const rim = new THREE.DirectionalLight(0xe8edff, 1.7); rim.position.set(3,2,-2); scene.add(rim);
  const can = makeCan(profile.rows, profile.axis, texture, 1.32);
  can.mats.forEach(m => { m.userData.reveal.value=1.2; if (m.map) { m.color.set(0xffffff); m.emissiveIntensity=.04; m.roughness=.32; m.metalness=.12; } });
  const frontMesh=can.group.children[0],frontUV=frontMesh.geometry.attributes.uv;
  const frontPos=frontMesh.geometry.attributes.position;
  for(let i=0;i<frontUV.count;i++)frontUV.setXY(i,.5+frontPos.getX(i)/(2*can.radius)*.91,.018+frontPos.getY(i)/1.32*.964);
  frontUV.needsUpdate=true;
  frontMesh.material.map=frontTexture;frontMesh.material.emissiveMap=frontTexture;frontMesh.material.needsUpdate=true;
  const pivot = new THREE.Group();
  pivot.position.y=.66; can.group.position.y=-.66; pivot.add(can.group);scene.add(pivot);
  const world=makeIstanbul(scene);
  const platform=new THREE.Mesh(new THREE.CylinderGeometry(.51,.53,.11,128),new THREE.MeshStandardMaterial({color:0x292f38,roughness:.44,metalness:.2}));
  platform.position.y=-.06;platform.receiveShadow=true;scene.add(platform);
  const edge=new THREE.Mesh(new THREE.TorusGeometry(.51,.003,8,128),new THREE.MeshStandardMaterial({color:0xb49a72,roughness:.35,metalness:.8}));
  edge.rotation.x=Math.PI/2;edge.position.y=-.005;scene.add(edge);
  const metal = new THREE.MeshStandardMaterial({color:0xd3d4d3,metalness:.95,roughness:.23});
  for (const y of [.012,1.31]) {
    const ring = new THREE.Mesh(new THREE.TorusGeometry(can.radius*.96,.008,12,96),metal);
    ring.rotation.x=Math.PI/2;ring.position.y=y;can.group.add(ring);
  }
  const tab = new THREE.Mesh(new THREE.TorusGeometry(can.radius*.26,.009,8,40),metal);
  tab.rotation.x=Math.PI/2;tab.scale.y=1.65;tab.position.set(0,1.323,can.radius*.1);can.group.add(tab);
  const shadow = new THREE.Mesh(new THREE.PlaneGeometry(8,8),new THREE.ShadowMaterial({opacity:.24}));
  shadow.rotation.x=-Math.PI/2;shadow.position.y=-.008;shadow.receiveShadow=true;shadow.geometry.dispose();shadow.material.dispose();

  // The camera, arch and pedestal never orbit. Only the can pivots.
  const camera = new THREE.PerspectiveCamera(32,1,.05,50);
  let disposed=false,visible=true,raf=0,targetAngle=0,targetScale=1,drag=null;
  const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  function view(name){targetAngle={front:0,side:-Math.PI/2,back:-Math.PI}[name]??0;}
  function zoom(direction){targetScale=THREE.MathUtils.clamp(targetScale*(direction>0?1.15:1/1.15),.85,1.45);}
  function reset(){targetAngle=0;targetScale=1;}
  function resize(){
    const w=Math.max(1,el.clientWidth),h=Math.max(1,el.clientHeight);
    renderer.setSize(w,h);renderer.domElement.style.width='100%';renderer.domElement.style.height='100%';
    camera.aspect=w/h;camera.updateProjectionMatrix();
    if(w/h>1.25&&!el.closest('.is-expanded'))camera.setViewOffset(w,h,-w*.21,0,w,h);else camera.clearViewOffset();
    const distance=Math.max(3.85,1.35/(camera.aspect*2*Math.tan(THREE.MathUtils.degToRad(16))));
    camera.position.set(0,.95,distance);camera.lookAt(0,.64,0);
  }
  const canvas=renderer.domElement;
  canvas.style.touchAction='pan-y';
  const down=e=>{if(e.button!==0)return;drag={x:e.clientX,angle:targetAngle,id:e.pointerId};canvas.setPointerCapture(e.pointerId);onInteract?.();};
  const move=e=>{if(!drag||drag.id!==e.pointerId)return;targetAngle=drag.angle+(e.clientX-drag.x)*.009;};
  const up=()=>{drag=null;};
  const wheel=e=>{e.preventDefault();zoom(e.deltaY<0?1:-1);};
  canvas.addEventListener('pointerdown',down);canvas.addEventListener('pointermove',move);
  canvas.addEventListener('pointerup',up);canvas.addEventListener('pointercancel',up);canvas.addEventListener('lostpointercapture',up);
  canvas.addEventListener('wheel',wheel,{passive:false});
  const observer=new ResizeObserver(resize);observer.observe(el);resize();
  const intersection=new IntersectionObserver(([entry])=>visible=entry.isIntersecting);intersection.observe(el);
  function loop(t=0){
    if(disposed)return;raf=requestAnimationFrame(loop);if(!visible||document.hidden)return;
    pivot.rotation.y=THREE.MathUtils.lerp(pivot.rotation.y,targetAngle,reduced?1:.13);
    const scale=THREE.MathUtils.lerp(pivot.scale.x,targetScale,reduced?1:.13);
    pivot.scale.setScalar(scale);pivot.position.y=.66*scale;
    world.update(reduced?0:t/1000);
    renderer.render(scene,camera);
  }
  loop();
  function destroy(){
    if(disposed)return;disposed=true;cancelAnimationFrame(raf);observer.disconnect();intersection.disconnect();
    canvas.removeEventListener('pointerdown',down);canvas.removeEventListener('pointermove',move);canvas.removeEventListener('pointerup',up);canvas.removeEventListener('pointercancel',up);canvas.removeEventListener('lostpointercapture',up);canvas.removeEventListener('wheel',wheel);
    const geometries=new Set(),materials=new Set(),textures=new Set([texture,frontTexture]);
    for(const node of [scene])node.traverse(o=>{if(o.geometry)geometries.add(o.geometry);if(o.material)(Array.isArray(o.material)?o.material:[o.material]).forEach(m=>{materials.add(m);for(const value of Object.values(m))if(value?.isTexture)textures.add(value);});});
    geometries.forEach(g=>g.dispose());materials.forEach(m=>m.dispose());textures.forEach(t=>t.dispose());environment.dispose();key.shadow.dispose();renderer.dispose();canvas.remove();signal?.removeEventListener('abort',destroy);
  }
  signal?.addEventListener('abort',destroy,{once:true});
  return {view,zoom,rotate:delta=>{targetAngle+=delta;},reset,resize,destroy};
}

