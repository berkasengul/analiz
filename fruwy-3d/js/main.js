/* ==========================================================
   FRUWY — 3D anasayfa (Three.js + GSAP ScrollTrigger)
   - 3D şişkin doypack paket (gerçek ürün görselinden)
   - Fareyle çevirme / sürükleme, scroll ile ürün değişimi
   - Prosedürel freeze-dry meyve parçaları (fareden kaçar)
   - Freeze-dry sürecinde buz partikülleri
   ========================================================== */
(() => {
  'use strict';
  gsap.registerPlugin(ScrollTrigger);

  const PRODUCTS = [
    { key: 'mandalina', name: 'Mandalina', en: 'mandarin', color: '#4fb5b4', piece: 'segment',
      desc: 'Taze mandalinanın doğal tatlılığı ve ferah aroması, freeze-dry ile hafif, çıtır ve keyifli bir atıştırmalığa dönüşür. Canlı rengi ve besin değeri korunur.' },
    { key: 'cilek', name: 'Çilek', en: 'strawberry', color: '#e0403f', piece: 'strawberry',
      desc: 'İnce dilimlenmiş çilekler; tatlı-ekşi aroması ve kıpkırmızı rengiyle ağızda dağılan çıtır dilimlere dönüşür.' },
    { key: 'incir', name: 'İncir', en: 'fig', color: '#8b93b4', piece: 'fig',
      desc: 'Anadolu incirinin bal gibi tatlılığı ve çekirdeklerinin hoş çıtırlığı, hiçbir katkı eklenmeden hafif bir formda.' },
    { key: 'mango', name: 'Mango', en: 'mango', color: '#f4b326', piece: 'chunk',
      desc: 'Tropik mangonun yoğun aroması, şeker eklenmeden; ısıl işlem görmeden kurutulan çıtır parçalar halinde.' },
    { key: 'muz', name: 'Muz', en: 'banana', color: '#9a45d4', piece: 'banana',
      desc: 'Muzun kremamsı tatlılığı freeze-dry ile hafif ve çıtır dilimlere dönüşür. Çocukların da büyüklerin de favorisi.' },
    { key: 'seftali', name: 'Şeftali', en: 'peach', color: '#f5853c', piece: 'peach',
      desc: 'Yaz bahçelerinden şeftalinin sulu aroması, pişmeden kurutularak renk ve lezzetiyle çıtır parçalara dönüşür.' },
  ];

  const GRID = [
    { name: 'Mandalina', cat: 'meyve', color: '#4fb5b4', img: 'assets/img/pack-mandalina.webp' },
    { name: 'Çilek', cat: 'meyve', color: '#e0403f', img: 'assets/img/pack-cilek.webp' },
    { name: 'Şeftali', cat: 'meyve', color: '#f5853c', img: 'assets/img/pack-seftali.webp' },
    { name: 'İncir', cat: 'meyve', color: '#8b93b4', img: 'assets/img/pack-incir.webp' },
    { name: 'Mango', cat: 'meyve', color: '#f4b326', img: 'assets/img/pack-mango.webp' },
    { name: 'Muz', cat: 'meyve', color: '#9a45d4', img: 'assets/img/pack-muz.webp' },
    { name: 'Ahududu', cat: 'meyve', color: '#d6265e', img: 'assets/img/photo-p-ahududu.webp', photo: true },
    { name: 'Böğürtlen', cat: 'meyve', color: '#5d2a7a', img: 'assets/img/photo-p-bogurtlen.webp', photo: true },
    { name: 'Elma', cat: 'meyve', color: '#4f9a2e', img: 'assets/img/photo-p-elma.webp', photo: true },
    { name: 'Sebze Mix', cat: 'sebze', color: '#7bb33b', img: 'assets/img/photo-p-sebze.webp', photo: true },
  ];

  const isTouch = matchMedia('(hover: none)').matches;
  const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const lerp = (a, b, t) => a + (b - a) * t;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const smooth = (e0, e1, x) => { const t = clamp((x - e0) / (e1 - e0)); return t * t * (3 - 2 * t); };

  document.body.classList.add('is-loading');
  if (!isTouch) document.body.classList.add('has-cursor');

  /* --------------------------------------------------------
     Görselleri yükle
  -------------------------------------------------------- */
  const loadImg = (src) => new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = rej; i.src = src; });
  const loaderBar = $('#loaderBar'), loaderPct = $('#loaderPct');
  let loaded = 0; const total = PRODUCTS.length + 2;
  const tick = () => { loaded++; const p = Math.round(loaded / total * 100); loaderBar.style.width = p + '%'; loaderPct.textContent = p; };

  const fontsReady = (document.fonts && document.fonts.load)
    ? Promise.race([
        Promise.all([document.fonts.load('600 40px Fredoka'), document.fonts.load('700 40px Caveat')]),
        new Promise(r => setTimeout(r, 2500))
      ]).catch(() => {})
    : Promise.resolve();

  Promise.all([
    ...PRODUCTS.map(p => loadImg(window.FRUWY_TEX[p.key]).then(img => { p.img = img; tick(); })),
    loadImg(window.FRUWY_TEX.logoWhite).then(img => { window.__logo = img; tick(); }),
    fontsReady.then(tick),
  ]).then(init).catch(err => { console.error(err); init(); });

  /* --------------------------------------------------------
     INIT
  -------------------------------------------------------- */
  function init() {
    buildGrid();
    buildMarquee();
    buildDots();
    splitWords();
    const three = initThree();
    initScroll(three);
    initCursor(three);
    initUI();

    setTimeout(() => {
      $('#loader').classList.add('is-done');
      document.body.classList.remove('is-loading');
      intro(three);
    }, 350);
  }

  /* --------------------------------------------------------
     THREE.JS SAHNESİ
  -------------------------------------------------------- */
  function initThree() {
    const canvas = $('#scene');
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.NoToneMapping;

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 100);
    camera.position.set(0, 0, 14);

    // Işıklar
    scene.add(new THREE.HemisphereLight(0xffffff, 0x6a5a7a, 1.1));
    const key = new THREE.DirectionalLight(0xffffff, 2.2); key.position.set(4, 6, 8); scene.add(key);
    const rim = new THREE.DirectionalLight(0xfff0dd, 1.6); rim.position.set(-6, 3, -5); scene.add(rim);
    const fill = new THREE.PointLight(0xffffff, 18, 30); fill.position.set(-4, -3, 6); scene.add(fill);

    const maxAniso = renderer.capabilities.getMaxAnisotropy();

    /* ---------- 3D PAKET ---------- */
    const PH = 5, PW = PH * (PRODUCTS[0].img.width / PRODUCTS[0].img.height);
    const pouchGeo = makePouchGeometry(PW, PH);

    PRODUCTS.forEach(p => {
      const t = new THREE.Texture(p.img); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = maxAniso; t.needsUpdate = true;
      p.front = t;
      const b = new THREE.CanvasTexture(makeBackCanvas(p)); b.colorSpace = THREE.SRGBColorSpace; b.anisotropy = maxAniso;
      p.back = b;
    });

    const pouchMat = (tex) => new THREE.MeshPhysicalMaterial({
      map: tex, emissiveMap: tex, emissive: 0xffffff, emissiveIntensity: 0.42,
      color: 0xbdbdbd, roughness: 0.38, metalness: 0.0, clearcoat: 0.9, clearcoatRoughness: 0.28,
      alphaTest: 0.5, transparent: false, side: THREE.FrontSide,
    });
    const frontMat = pouchMat(PRODUCTS[0].front);
    const backMat = pouchMat(PRODUCTS[0].back);

    const pouch = new THREE.Group();          // konum/ölçek
    const spinner = new THREE.Group();        // dönüş
    const front = new THREE.Mesh(pouchGeo, frontMat);
    const back = new THREE.Mesh(pouchGeo, backMat); back.scale.z = -1;
    spinner.add(front, back);
    pouch.add(spinner);
    scene.add(pouch);

    // Yumuşak gölge (paketin altında)
    const shadowTex = new THREE.CanvasTexture(radialCanvas('rgba(0,0,0,0.35)', 'rgba(0,0,0,0)'));
    const shadow = new THREE.Mesh(new THREE.PlaneGeometry(4, 1.1), new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false }));
    shadow.position.set(0, -PH / 2 - 0.45, -0.6);
    shadow.rotation.x = -0.2;
    pouch.add(shadow);

    /* ---------- MEYVE PARÇALARI ---------- */
    const pieceKit = makePieceKit(maxAniso);
    const N = isTouch ? 16 : 26;
    const pieces = new THREE.Group(); scene.add(pieces);
    const pieceList = [];
    const golden = Math.PI * (3 - Math.sqrt(5));
    for (let i = 0; i < N; i++) {
      const a = (i / N) * Math.PI * 2 + Math.random() * 0.4;
      const rx = 2.6 + Math.random() * 2.2, ry = 2.0 + Math.random() * 1.8;
      let z = -3 + Math.random() * 4.6;
      const home = new THREE.Vector3(Math.cos(a) * rx, Math.sin(a) * ry, z);
      if (home.z > 1 && Math.hypot(home.x, home.y) < 2.6) home.z = -1.5;
      // Süreç bölümünde küre şeklinde toplanma
      const y = 1 - (i / (N - 1)) * 2, r = Math.sqrt(1 - y * y), th = golden * i;
      const cluster = new THREE.Vector3(Math.cos(th) * r * 2.3, y * 2.3, Math.sin(th) * r * 2.3);
      const m = new THREE.Mesh(pieceKit.geo.segment, pieceKit.mat.segment);
      const s = 0.75 + Math.random() * 0.55;
      m.userData = {
        home, cluster, baseScale: s, scaleMul: 1, phase: Math.random() * Math.PI * 2,
        spin: new THREE.Vector3((Math.random() - .5) * .6, (Math.random() - .5) * .6, (Math.random() - .5) * .4),
        push: new THREE.Vector3(), depth: 0.4 + Math.random() * 0.9,
      };
      m.rotation.set(Math.random() * 6, Math.random() * 6, Math.random() * 6);
      pieces.add(m); pieceList.push(m);
    }
    function setPieceType(type, animate) {
      pieceList.forEach((m, i) => {
        if (!animate) { m.geometry = pieceKit.geo[type]; m.material = pieceKit.mat[type]; return; }
        gsap.to(m.userData, { scaleMul: 0, duration: 0.35, delay: i * 0.012, ease: 'power2.in', onComplete: () => {
          m.geometry = pieceKit.geo[type]; m.material = pieceKit.mat[type];
          gsap.to(m.userData, { scaleMul: 1, duration: 0.7, ease: 'back.out(2.2)' });
        }});
      });
    }
    setPieceType(PRODUCTS[0].piece, false);
    const TYPES = ['segment', 'strawberry', 'fig', 'chunk', 'banana', 'peach'];
    function setMixed() {
      pieceList.forEach((m, i) => gsap.to(m.userData, { scaleMul: 0, duration: 0.3, delay: i * 0.01, ease: 'power2.in', onComplete: () => {
        const t = TYPES[i % TYPES.length]; m.geometry = pieceKit.geo[t]; m.material = pieceKit.mat[t];
        gsap.to(m.userData, { scaleMul: 1, duration: 0.7, ease: 'back.out(2.2)' });
      }}));
    }

    /* ---------- BUZ PARTİKÜLLERİ ---------- */
    const PC = isTouch ? 350 : 800;
    const pGeo = new THREE.BufferGeometry();
    const pPos = new Float32Array(PC * 3), pSpeed = new Float32Array(PC);
    for (let i = 0; i < PC; i++) {
      pPos[i * 3] = (Math.random() - .5) * 22; pPos[i * 3 + 1] = (Math.random() - .5) * 14; pPos[i * 3 + 2] = -6 + Math.random() * 9;
      pSpeed[i] = 0.4 + Math.random();
    }
    pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
    const snowTex = new THREE.CanvasTexture(radialCanvas('rgba(255,255,255,1)', 'rgba(220,240,255,0)', 64));
    const pMat = new THREE.PointsMaterial({ size: 0.12, map: snowTex, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, color: 0xcfeeff });
    const particles = new THREE.Points(pGeo, pMat); scene.add(particles);

    /* ---------- DURUM ---------- */
    const state = {
      mouse: new THREE.Vector2(0, 0), mouseS: new THREE.Vector2(0, 0),
      mouseWorld: new THREE.Vector3(999, 999, 0),
      heroP: 0, showP: 0, procIn: 0, procP: 0, outP: 0,
      intro: 0, spin: 0, dragRot: 0, dragVel: 0, dragging: false,
      productIndex: 0, swapping: false, freeze: 0, visible: true,
      layout: { pouchX: 2.4, pouchY: 0, scale: 1, clusterX: 2.4, mobile: false },
      pouchHover: false,
    };

    function resize() {
      const w = window.innerWidth, h = window.innerHeight;
      renderer.setSize(w, h, false);
      camera.aspect = w / h; camera.updateProjectionMatrix();
      const halfH = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) * camera.position.z;
      const halfW = halfH * camera.aspect;
      const mobile = w < 900;
      state.layout.mobile = mobile;
      if (mobile) {
        state.layout.scale = Math.min(0.5, (halfW * 0.95) / PW);
        state.layout.pouchX = 0;
        state.layout.pouchY = halfH * 0.5;
        state.layout.clusterX = 0;
      } else {
        state.layout.scale = clamp(halfH / 4.1, 0.8, 1.1);
        state.layout.pouchX = halfW * 0.36;
        state.layout.pouchY = -0.15;
        state.layout.clusterX = halfW * 0.4;
      }
    }
    resize();
    window.addEventListener('resize', resize);

    /* ---------- Ürün değişimi (paket 360° döner, ortada kaplama değişir) ---------- */
    let pendingIndex = null;
    function goToProduct(idx) {
      if (idx === state.productIndex && !state.swapping) return;
      if (state.swapping) { pendingIndex = idx; return; }
      state.swapping = true;
      const p = PRODUCTS[idx];
      const dir = idx > state.productIndex ? 1 : -1;
      let swapped = false;
      const o = { v: 0 };
      gsap.to(o, {
        v: 1, duration: 1.1, ease: 'power3.inOut',
        onUpdate: () => {
          state.spin = o.v * Math.PI * 2 * dir;
          if (!swapped && o.v > 0.25) {
            swapped = true;
            frontMat.map = frontMat.emissiveMap = p.front;
            backMat.map = backMat.emissiveMap = p.back;
            frontMat.needsUpdate = backMat.needsUpdate = true;
          }
        },
        onComplete: () => {
          state.spin = 0; state.productIndex = idx; state.swapping = false;
          if (pendingIndex !== null && pendingIndex !== idx) { const n = pendingIndex; pendingIndex = null; goToProduct(n); }
          else pendingIndex = null;
        }
      });
      setPieceType(p.piece, true);
      state.productIndex = idx;
    }

    /* ---------- Fare ---------- */
    const raycaster = new THREE.Raycaster();
    const plane = new THREE.Plane(new THREE.Vector3(0, 0, 1), 0);
    window.addEventListener('pointermove', (e) => {
      state.mouse.set((e.clientX / window.innerWidth) * 2 - 1, -(e.clientY / window.innerHeight) * 2 + 1);
      if (state.dragging) {
        state.dragVel = e.movementX * 0.012;
        state.dragRot += state.dragVel;
      }
    }, { passive: true });
    window.addEventListener('pointerdown', (e) => {
      if (isTouch || e.button !== 0) return;
      if (e.target.closest('a,button,summary,input,.card,.use')) return;
      if (state.pouchHover) { state.dragging = true; document.body.style.userSelect = 'none'; }
    });
    window.addEventListener('pointerup', () => { state.dragging = false; document.body.style.userSelect = ''; });

    /* ---------- Render döngüsü ---------- */
    const clock = new THREE.Clock();
    const tmp = new THREE.Vector3(), wp = new THREE.Vector3();
    const icy = new THREE.Color('#d9f1ff'), white = new THREE.Color('#ffffff'), emIcy = new THREE.Color('#7cc8ff');

    function render() {
      requestAnimationFrame(render);
      const dt = Math.min(clock.getDelta(), 0.05);
      const t = clock.elapsedTime;
      if (!state.visible) return;

      state.mouseS.lerp(state.mouse, 0.06);
      raycaster.setFromCamera(state.mouse, camera);
      raycaster.ray.intersectPlane(plane, state.mouseWorld);

      const L = state.layout;
      const leave = smooth(0, 0.6, state.procIn);       // paket sahneden çıkar
      const gather = smooth(0.35, 1, state.procIn);     // parçalar toplanır
      const release = smooth(0.0, 1, state.outP);       // süreç bitti, dağıl

      // --- Paket ---
      const introS = state.intro;
      const sc = L.scale * introS * (1 - leave);
      pouch.scale.setScalar(Math.max(sc, 0.0001));
      pouch.visible = sc > 0.001;
      const bob = Math.sin(t * 1.1) * 0.08;
      const heroLift = L.mobile ? 0 : -state.heroP * 0.25;
      pouch.position.x = lerp(L.pouchX, L.pouchX + 1.5, leave) + (L.mobile ? 0 : state.mouseS.x * 0.15);
      pouch.position.y = L.pouchY + bob + heroLift + (1 - introS) * -3 + leave * 2;
      pouch.position.z = leave * -3;

      if (!state.dragging) { state.dragVel *= 0.94; state.dragRot += state.dragVel; state.dragRot *= 0.985; }
      const idle = isTouch ? Math.sin(t * 0.5) * 0.35 : 0;
      const scrollTwist = (state.showP * PRODUCTS.length % 1 - 0.5) * 0.5 * (state.showP > 0 && state.showP < 1 ? 1 : 0);
      const targetY = state.mouseS.x * 0.55 + state.dragRot + idle + scrollTwist + (1 - introS) * -Math.PI * 1.5 + leave * Math.PI;
      const targetX = -state.mouseS.y * 0.22;
      spinner.rotation.y = lerp(spinner.rotation.y, targetY, 0.09) ;
      spinner.rotation.x = lerp(spinner.rotation.x, targetX, 0.08);
      spinner.rotation.z = Math.sin(t * 0.7) * 0.03;
      // swap spin ek olarak
      pouch.rotation.y = state.spin;
      shadow.material.opacity = 1 - Math.min(1, Math.abs(Math.sin(spinner.rotation.y)) * 0.4);

      // paket hover algılama (imleç için)
      if (!isTouch && pouch.visible) {
        const hit = raycaster.intersectObjects([front, back], false);
        state.pouchHover = hit.length > 0;
      } else state.pouchHover = false;

      // --- Parçalar ---
      pieces.position.x = lerp(lerp(L.pouchX, L.clusterX, gather), L.clusterX, 0);
      pieces.position.y = lerp(L.pouchY, L.mobile ? 0.1 : -0.7, gather) - state.heroP * 0.4 * (1 - gather);
      pieces.rotation.y = gather * t * 0.15 * (1 - release);
      const pieceVis = state.intro;
      pieceList.forEach((m) => {
        const u = m.userData;
        tmp.copy(u.home).lerp(u.cluster, gather);
        if (L.mobile) { tmp.x *= lerp(0.55, 0.5, gather); tmp.y *= lerp(0.8, 0.5, gather); }
        if (release > 0) { tmp.multiplyScalar(1 + release * 2.2); tmp.y += release * 6 * u.depth; }
        // yüzme
        tmp.y += Math.sin(t * 0.9 + u.phase) * 0.18 * (1 - gather * 0.6);
        tmp.x += Math.cos(t * 0.7 + u.phase) * 0.1;
        // scroll paralaks
        tmp.y += state.heroP * u.depth * 1.6 * (1 - gather);
        // fare itmesi
        m.getWorldPosition(wp);
        const dx = wp.x - state.mouseWorld.x, dy = wp.y - state.mouseWorld.y;
        const d = Math.hypot(dx, dy), R = 1.9;
        if (d < R && !isTouch) {
          const f = (1 - d / R) * 1.3;
          u.push.x = lerp(u.push.x, (dx / (d || 1)) * f, 0.12);
          u.push.y = lerp(u.push.y, (dy / (d || 1)) * f, 0.12);
          u.push.z = lerp(u.push.z, f * 0.8, 0.12);
        } else u.push.multiplyScalar(0.94);
        tmp.add(u.push);
        // fare paralaksı (derinliğe göre)
        tmp.x += state.mouseS.x * 0.35 * u.depth;
        tmp.y += state.mouseS.y * 0.25 * u.depth;
        m.position.lerp(tmp, 0.12);
        const sp = 1 + u.push.length() * 2.5;
        m.rotation.x += u.spin.x * dt * sp; m.rotation.y += u.spin.y * dt * sp; m.rotation.z += u.spin.z * dt * sp;
        const s = u.baseScale * u.scaleMul * pieceVis * (1 - release * 0.5) * (L.mobile ? lerp(0.6, 0.5, gather) : 1);
        m.scale.setScalar(Math.max(s, 0.0001));
      });

      // --- Dondurma efekti ---
      Object.values(pieceKit.mat).forEach(mt => {
        mt.color.copy(white).lerp(icy, state.freeze);
        mt.emissive.copy(emIcy).multiplyScalar(state.freeze * 0.35);
      });

      // --- Partiküller ---
      const pOp = smooth(0.2, 0.8, state.procIn) * (1 - release);
      pMat.opacity = pOp * 0.9;
      particles.visible = pOp > 0.01;
      if (particles.visible) {
        const step = state.procP;     // 0..1
        const up = step > 0.33 && step < 0.75;  // süblimasyon: buhar yükselir
        const arr = pGeo.attributes.position.array;
        for (let i = 0; i < PC; i++) {
          const sp = pSpeed[i] * dt * (up ? 1.6 : -0.45);
          arr[i * 3 + 1] += sp;
          arr[i * 3] += Math.sin(t + i) * 0.002;
          if (arr[i * 3 + 1] > 7) arr[i * 3 + 1] = -7;
          if (arr[i * 3 + 1] < -7) arr[i * 3 + 1] = 7;
        }
        pGeo.attributes.position.needsUpdate = true;
        pMat.size = up ? 0.16 : 0.11;
      }

      // --- Kamera ---
      camera.position.x = state.mouseS.x * 0.35;
      camera.position.y = state.mouseS.y * 0.25;
      camera.lookAt(0, 0, 0);

      renderer.render(scene, camera);
    }
    render();

    return { state, goToProduct, renderer, canvas, setMixed, restorePieces: () => setPieceType(PRODUCTS[state.productIndex].piece, true) };
  }

  /* ---------- Paket geometrisi: şişkin doypack ---------- */
  function makePouchGeometry(w, h) {
    const g = new THREE.PlaneGeometry(w, h, 70, 100);
    const pos = g.attributes.position, uv = g.attributes.uv;
    const D = 0.46;
    for (let i = 0; i < pos.count; i++) {
      const u = uv.getX(i), v = uv.getY(i);
      const sx = Math.pow(Math.max(0, 1 - Math.pow(Math.abs(2 * u - 1), 2.4)), 0.55);
      const vv = clamp(v / 0.9);                              // üst %10 = kapak/zip (düz)
      let sy = Math.pow(Math.max(0, Math.sin(Math.PI * Math.pow(vv, 0.85))), 0.5);
      sy *= 1 - smooth(0.86, 0.93, v);
      // hafif kırışıklık
      const wr = 0.012 * Math.sin(u * 38 + v * 11) * Math.sin(v * 23) * sx;
      pos.setZ(i, D * sx * sy + wr);
    }
    g.computeVertexNormals();
    return g;
  }

  /* ---------- Paketin arka yüzü (canvas) ---------- */
  function makeBackCanvas(p) {
    const img = p.img, W = img.width, H = img.height;
    const c = document.createElement('canvas'); c.width = W; c.height = H;
    const x = c.getContext('2d');
    // arka yüz ters baktığı için yatay aynala
    x.translate(W, 0); x.scale(-1, 1);
    x.drawImage(img, 0, 0, W, H);
    x.globalCompositeOperation = 'source-atop';
    x.fillStyle = p.color; x.fillRect(0, 0, W, H);
    const g = x.createLinearGradient(0, 0, W, 0);
    g.addColorStop(0, 'rgba(0,0,0,.18)'); g.addColorStop(.25, 'rgba(255,255,255,.10)'); g.addColorStop(.7, 'rgba(255,255,255,0)'); g.addColorStop(1, 'rgba(0,0,0,.2)');
    x.fillStyle = g; x.fillRect(0, 0, W, H);
    // üst zip bandı
    x.fillStyle = 'rgba(0,0,0,.12)'; x.fillRect(0, H * 0.035, W, H * 0.012);
    x.fillStyle = 'rgba(255,255,255,.25)'; x.fillRect(0, H * 0.06, W, 3);
    // tekrar aynalı içerik (okunur olması için)
    x.globalCompositeOperation = 'source-atop';
    x.fillStyle = '#fff'; x.textAlign = 'center';
    const logo = window.__logo;
    if (logo) { const lw = W * 0.42, lh = lw * logo.height / logo.width; x.drawImage(logo, W / 2 - lw / 2, H * 0.11, lw, lh); }
    x.font = `500 ${W * 0.06}px Fredoka, sans-serif`;
    x.fillText('freeze dried', W / 2, H * 0.30);
    x.font = `700 ${W * 0.16}px Caveat, Fredoka, cursive`;
    x.fillText(p.en, W / 2, H * 0.40);
    // bilgi kutusu
    const bx = W * 0.12, by = H * 0.47, bw = W * 0.76, bh = H * 0.3;
    x.fillStyle = 'rgba(255,255,255,.16)';
    roundRect(x, bx, by, bw, bh, 26); x.fill();
    x.fillStyle = '#fff';
    x.font = `600 ${W * 0.048}px Fredoka, sans-serif`;
    x.fillText('Dondurularak Kurutulmuş', W / 2, by + bh * 0.2);
    x.fillText(p.name, W / 2, by + bh * 0.34);
    x.font = `400 ${W * 0.034}px "DM Sans", sans-serif`;
    x.fillText(`İçindekiler: %100 ${p.name.toLocaleLowerCase('tr')}`, W / 2, by + bh * 0.52);
    x.fillText('İlave şeker, koruyucu, renklendirici içermez.', W / 2, by + bh * 0.64);
    x.fillText('Açtıktan sonra kilitli ağzını kapatınız.', W / 2, by + bh * 0.76);
    // rozetler
    const badges = ['vegan', 'gluten free', 'GMO free', 'no sugar'];
    const bwid = W * 0.18;
    badges.forEach((b, i) => {
      const cx = W / 2 + (i - 1.5) * bwid * 1.08, cy = H * 0.85;
      x.beginPath(); x.arc(cx, cy, bwid * 0.42, 0, Math.PI * 2);
      x.strokeStyle = 'rgba(255,255,255,.8)'; x.lineWidth = 3; x.stroke();
      x.font = `600 ${W * 0.026}px Fredoka, sans-serif`; x.fillStyle = '#fff';
      x.fillText(b, cx, cy + W * 0.009);
    });
    x.font = `400 ${W * 0.028}px "DM Sans", sans-serif`;
    x.fillStyle = 'rgba(255,255,255,.85)';
    x.fillText('Sadef Gıda · fruwy.com', W / 2, H * 0.955);
    return c;
  }
  function roundRect(x, X, Y, W, H, r) { x.beginPath(); x.moveTo(X + r, Y); x.arcTo(X + W, Y, X + W, Y + H, r); x.arcTo(X + W, Y + H, X, Y + H, r); x.arcTo(X, Y + H, X, Y, r); x.arcTo(X, Y, X + W, Y, r); x.closePath(); }
  function radialCanvas(c0, c1, size = 256) {
    const c = document.createElement('canvas'); c.width = c.height = size;
    const x = c.getContext('2d'); const g = x.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
    g.addColorStop(0, c0); g.addColorStop(1, c1); x.fillStyle = g; x.fillRect(0, 0, size, size); return c;
  }

  /* ---------- Prosedürel freeze-dry meyve parçaları ---------- */
  function makePieceKit(aniso) {
    const S = 256;
    const mk = (draw) => { const c = document.createElement('canvas'); c.width = c.height = S; const x = c.getContext('2d'); draw(x, S); porous(x, S); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = aniso; return t; };
    function porous(x, s) { // freeze-dry süngerimsi doku
      for (let i = 0; i < 900; i++) {
        const r = Math.random() * 2.4 + .4;
        x.fillStyle = Math.random() > .5 ? 'rgba(255,255,255,.16)' : 'rgba(0,0,0,.08)';
        x.beginPath(); x.arc(Math.random() * s, Math.random() * s, r, 0, Math.PI * 2); x.fill();
      }
    }
    const bump = (() => { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#808080'; x.fillRect(0, 0, 256, 256); for (let i = 0; i < 2600; i++) { const v = Math.random() * 255 | 0; x.fillStyle = `rgb(${v},${v},${v})`; x.beginPath(); x.arc(Math.random() * 256, Math.random() * 256, Math.random() * 3 + .5, 0, 7); x.fill(); } return new THREE.CanvasTexture(c); })();

    const tex = {
      segment: mk((x, s) => { const g = x.createLinearGradient(0, 0, 0, s); g.addColorStop(0, '#ffb347'); g.addColorStop(.5, '#ff8f1f'); g.addColorStop(1, '#f07a10'); x.fillStyle = g; x.fillRect(0, 0, s, s); x.strokeStyle = 'rgba(255,240,210,.28)'; x.lineWidth = 3; for (let i = 0; i < 10; i++) { x.beginPath(); x.moveTo(0, i * 28 + 8); x.bezierCurveTo(s * .3, i * 28 - 10, s * .7, i * 28 + 26, s, i * 28 + 8); x.stroke(); } }),
      strawberry: mk((x, s) => { x.fillStyle = '#c8102e'; x.fillRect(0, 0, s, s); const g = x.createRadialGradient(s / 2, s * .55, 4, s / 2, s * .55, s * .42); g.addColorStop(0, '#fff3ee'); g.addColorStop(.45, '#ff9aa6'); g.addColorStop(.85, '#e0283f'); g.addColorStop(1, 'rgba(200,16,46,0)'); x.fillStyle = g; x.fillRect(0, 0, s, s); x.strokeStyle = 'rgba(255,255,255,.35)'; for (let i = 0; i < 24; i++) { const a = i / 24 * Math.PI * 2; x.beginPath(); x.moveTo(s / 2, s * .55); x.lineTo(s / 2 + Math.cos(a) * s * .35, s * .55 + Math.sin(a) * s * .35); x.stroke(); } x.fillStyle = '#ffe28a'; for (let i = 0; i < 18; i++) { const a = i / 18 * Math.PI * 2; x.beginPath(); x.ellipse(s / 2 + Math.cos(a) * s * .4, s * .55 + Math.sin(a) * s * .4, 2.5, 4, a, 0, 7); x.fill(); } }),
      fig: mk((x, s) => { x.fillStyle = '#5a2a52'; x.fillRect(0, 0, s, s); const g = x.createRadialGradient(s / 2, s / 2, 5, s / 2, s / 2, s * .44); g.addColorStop(0, '#f7d6c4'); g.addColorStop(.3, '#e2566e'); g.addColorStop(.8, '#b8314e'); g.addColorStop(.92, '#f2e3c8'); g.addColorStop(1, '#5a2a52'); x.fillStyle = g; x.fillRect(0, 0, s, s); x.fillStyle = '#ffe9a8'; for (let i = 0; i < 160; i++) { const a = Math.random() * 7, r = Math.random() * s * .3 + s * .06; x.beginPath(); x.arc(s / 2 + Math.cos(a) * r, s / 2 + Math.sin(a) * r, 1.6, 0, 7); x.fill(); } }),
      chunk: mk((x, s) => { const g = x.createLinearGradient(0, 0, s, s); g.addColorStop(0, '#ffd24a'); g.addColorStop(1, '#f2a50c'); x.fillStyle = g; x.fillRect(0, 0, s, s); }),
      banana: mk((x, s) => { const g = x.createRadialGradient(s / 2, s / 2, 4, s / 2, s / 2, s * .5); g.addColorStop(0, '#fff6d8'); g.addColorStop(.7, '#f6e3a6'); g.addColorStop(.95, '#e9cf82'); g.addColorStop(1, '#d9b860'); x.fillStyle = g; x.fillRect(0, 0, s, s); x.fillStyle = 'rgba(160,120,60,.5)'; for (let i = 0; i < 3; i++) { const a = i / 3 * Math.PI * 2; x.beginPath(); x.ellipse(s / 2 + Math.cos(a) * 16, s / 2 + Math.sin(a) * 16, 9, 4, a, 0, 7); x.fill(); } x.strokeStyle = 'rgba(200,160,90,.25)'; x.lineWidth = 2; for (let i = 0; i < 20; i++) { const a = i / 20 * Math.PI * 2; x.beginPath(); x.moveTo(s / 2, s / 2); x.lineTo(s / 2 + Math.cos(a) * s * .45, s / 2 + Math.sin(a) * s * .45); x.stroke(); } }),
      peach: mk((x, s) => { const g = x.createLinearGradient(0, 0, 0, s); g.addColorStop(0, '#ffcf5a'); g.addColorStop(.5, '#ff9a2e'); g.addColorStop(.8, '#f06a2c'); g.addColorStop(1, '#d9402e'); x.fillStyle = g; x.fillRect(0, 0, s, s); x.fillStyle = 'rgba(214,60,60,.35)'; x.beginPath(); x.ellipse(s * .3, s * .8, s * .4, s * .2, .3, 0, 7); x.fill(); }),
    };

    const planarUV = (geo) => {
      geo.computeBoundingBox(); const b = geo.boundingBox; const p = geo.attributes.position; const uv = new Float32Array(p.count * 2);
      for (let i = 0; i < p.count; i++) { uv[i * 2] = (p.getX(i) - b.min.x) / (b.max.x - b.min.x); uv[i * 2 + 1] = (p.getY(i) - b.min.y) / (b.max.y - b.min.y); }
      geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); return geo;
    };
    const jitter = (geo, amt) => { const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const k = 1 + (Math.sin(p.getX(i) * 13.1 + p.getY(i) * 7.3) * Math.cos(p.getZ(i) * 9.7)) * amt; p.setXYZ(i, p.getX(i) * k, p.getY(i) * k, p.getZ(i) * k); } geo.computeVertexNormals(); return geo; };
    const center = (g) => { g.center(); return g; };

    // Mandalina dilimi (hilal)
    const segGeo = (() => {
      const g = new THREE.SphereGeometry(0.3, 40, 24).scale(1.55, 0.72, 0.62);
      const p = g.attributes.position;
      for (let i = 0; i < p.count; i++) {
        const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
        const taper = 1 - Math.pow(Math.abs(x) / 0.47, 2) * 0.22;      // uçlara doğru hafif incelir
        const flat = y < 0 ? 0.45 : 1;                                   // iç kenar düz
        p.setXYZ(i, x, (y * flat) * taper - x * x * 1.5, z * taper);       // hilal bükülmesi
      }
      g.computeVertexNormals(); return center(g);
    })();
    // Çilek dilimi (kalp/damla)
    const sh = new THREE.Shape(); sh.moveTo(0, -0.42); sh.bezierCurveTo(0.42, -0.1, 0.42, 0.34, 0.16, 0.38); sh.bezierCurveTo(0.06, 0.4, 0, 0.34, 0, 0.32); sh.bezierCurveTo(0, 0.34, -0.06, 0.4, -0.16, 0.38); sh.bezierCurveTo(-0.42, 0.34, -0.42, -0.1, 0, -0.42);
    const strGeo = center(planarUV(new THREE.ExtrudeGeometry(sh, { depth: 0.05, bevelEnabled: true, bevelThickness: 0.035, bevelSize: 0.03, bevelSegments: 3, curveSegments: 24 })));
    // İncir dilimi
    const fs = new THREE.Shape(); fs.moveTo(0, 0.46); fs.bezierCurveTo(0.2, 0.42, 0.42, 0.1, 0.4, -0.12); fs.bezierCurveTo(0.38, -0.36, 0.2, -0.44, 0, -0.44); fs.bezierCurveTo(-0.2, -0.44, -0.38, -0.36, -0.4, -0.12); fs.bezierCurveTo(-0.42, 0.1, -0.2, 0.42, 0, 0.46);
    const figGeo = center(planarUV(new THREE.ExtrudeGeometry(fs, { depth: 0.05, bevelEnabled: true, bevelThickness: 0.035, bevelSize: 0.03, bevelSegments: 3, curveSegments: 24 })));
    // Mango küpü (düzensiz)
    const chunkGeo = jitter(new THREE.SphereGeometry(0.32, 28, 18).scale(1.5, 0.75, 1.0), 0.09);
    // Muz dilimi
    const banGeo = new THREE.CylinderGeometry(0.36, 0.38, 0.12, 36, 2).rotateX(Math.PI / 2); jitter(banGeo, 0.04);
    // Şeftali parçası (kama)
    const peachGeo = jitter(new THREE.SphereGeometry(0.34, 28, 18).scale(1.35, 0.95, 0.7), 0.1);

    const mat = (t) => new THREE.MeshStandardMaterial({ map: t, bumpMap: bump, bumpScale: 0.6, roughness: 0.92, metalness: 0, side: THREE.DoubleSide });
    return {
      geo: { segment: segGeo, strawberry: strGeo, fig: figGeo, chunk: chunkGeo, banana: banGeo, peach: peachGeo },
      mat: { segment: mat(tex.segment), strawberry: mat(tex.strawberry), fig: mat(tex.fig), chunk: mat(tex.chunk), banana: mat(tex.banana), peach: mat(tex.peach) },
    };
  }

  /* --------------------------------------------------------
     SCROLL
  -------------------------------------------------------- */
  function initScroll({ state, goToProduct, canvas, setMixed, restorePieces }) {
    const body = document.body;
    const header = $('#header');
    const setBg = (c) => { body.style.backgroundColor = c; $('meta[name=theme-color]').setAttribute('content', c); };
    setBg(PRODUCTS[0].color);

    ScrollTrigger.create({ trigger: '#hero', start: 'top top', end: 'bottom top', onUpdate: s => state.heroP = s.progress });

    // Ürün vitrini
    const scName = $('#scName'), scEn = $('#scEn'), scDesc = $('#scDesc'), scIndex = $('#scIndex'), scProg = $('#scProgress');
    const dots = $$('#scDots li');
    let current = -1;
    function showText(i, dir) {
      const p = PRODUCTS[i];
      const els = [scEn, scName, scDesc];
      gsap.to(els, { y: -30 * dir, opacity: 0, duration: 0.25, stagger: 0.03, ease: 'power2.in', onComplete: () => {
        scName.textContent = p.name; scEn.textContent = p.en; scDesc.textContent = p.desc; scIndex.textContent = String(i + 1).padStart(2, '0');
        gsap.fromTo(els, { y: 40 * dir, opacity: 0 }, { y: 0, opacity: 1, duration: 0.6, stagger: 0.06, ease: 'power3.out' });
      }});
      dots.forEach((d, k) => d.classList.toggle('is-active', k === i));
    }
    scDesc.textContent = PRODUCTS[0].desc; dots[0].classList.add('is-active'); current = 0;

    ScrollTrigger.create({
      trigger: '#showcase', start: 'top top', end: 'bottom bottom',
      onUpdate: (s) => {
        state.showP = s.progress;
        scProg.style.width = (s.progress * 100) + '%';
        const i = Math.min(PRODUCTS.length - 1, Math.floor(s.progress * PRODUCTS.length));
        if (i !== current) {
          const dir = i > current ? 1 : -1;
          current = i; showText(i, dir); goToProduct(i); setBg(PRODUCTS[i].color);
        }
      },
      onLeaveBack: () => { if (current !== 0) { current = 0; showText(0, -1); goToProduct(0); } setBg(PRODUCTS[0].color); },
    });
    dots.forEach((d, i) => d.addEventListener('click', () => {
      const st = ScrollTrigger.getById ? null : null;
      const el = $('#showcase'); const top = el.offsetTop; const h = el.offsetHeight - window.innerHeight;
      window.scrollTo({ top: top + h * ((i + 0.5) / PRODUCTS.length), behavior: 'smooth' });
    }));

    // Süreç
    const steps = $$('.step'), procBig = $('#procBig'), procBar = $('#procBar');
    const bigTexts = ['−40°C', 'Vakum', '%97'];
    let stepIdx = 0;
    ScrollTrigger.create({
      trigger: '#process', start: 'top bottom', end: 'top top',
      onUpdate: s => state.procIn = s.progress,
      onEnter: () => setBg('#0c1a2b'),
      onLeaveBack: () => setBg(PRODUCTS[current].color),
    });
    ScrollTrigger.create({
      trigger: '#process', start: 'top 55%',
      onEnter: () => setMixed(),
      onLeaveBack: () => restorePieces(),
    });
    ScrollTrigger.create({
      trigger: '#process', start: 'top top', end: 'bottom bottom',
      onUpdate: (s) => {
        state.procP = s.progress;
        procBar.style.width = (s.progress * 100) + '%';
        const i = Math.min(2, Math.floor(s.progress * 3));
        if (i !== stepIdx) {
          stepIdx = i; steps.forEach((el, k) => el.classList.toggle('is-active', k === i));
          gsap.fromTo(procBig, { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: .6, ease: 'power3.out' });
          procBig.textContent = bigTexts[i];
        }
        // donma: 1. adımda artar, 2. adımda tam, 3. adımda çözülür (çıtır)
        const p = s.progress;
        state.freeze = p < 0.33 ? smooth(0, 0.25, p) : p < 0.66 ? 1 : 1 - smooth(0.66, 0.85, p);
      },
    });
    ScrollTrigger.create({
      trigger: '#process', start: 'bottom bottom', end: 'bottom 30%',
      onUpdate: s => {
        state.outP = s.progress;
        canvas.style.opacity = String(1 - s.progress);
        state.visible = s.progress < 0.999;
      },
    });

    // Header rengi ve gizleme
    ScrollTrigger.create({ trigger: '#stats', start: 'top 60px', end: 'max', toggleClass: { targets: header, className: 'is-dark' } });
    let lastY = 0;
    ScrollTrigger.create({ start: 0, end: 'max', onUpdate: (s) => {
      const y = s.scroll();
      header.classList.toggle('is-scrolled', y > 40);
      header.classList.toggle('is-hidden', y > lastY && y > 400 && !$('#nav').classList.contains('is-open'));
      lastY = y;
    }});

    // Sayaçlar
    $$('[data-count]').forEach(el => {
      const to = +el.dataset.count, pre = el.dataset.prefix || '';
      ScrollTrigger.create({ trigger: el, start: 'top 85%', once: true, onEnter: () => {
        const o = { v: 0 };
        gsap.to(o, { v: to, duration: 1.8, ease: 'power3.out', onUpdate: () => el.textContent = pre + Math.round(o.v) });
      }});
    });

    // Başlık kelime animasyonları
    $$('.split').forEach(h => {
      gsap.from($$('.w > span', h), { yPercent: 110, duration: 1, ease: 'power4.out', stagger: 0.06, scrollTrigger: { trigger: h, start: 'top 85%' } });
    });
    // Kartlar
    gsap.from('.stat', { y: 60, opacity: 0, duration: 1, stagger: 0.1, ease: 'power3.out', scrollTrigger: { trigger: '.stats', start: 'top 75%' } });
    ScrollTrigger.batch('.card', { start: 'top 90%', once: true, onEnter: (els) => gsap.from(els, { y: 80, opacity: 0, rotate: 3, duration: 1, stagger: 0.08, ease: 'power3.out' }) });

    // Kullanım alanları: yatay kaydırma
    const track = $('#usesTrack');
    gsap.to(track, { x: () => -(track.scrollWidth - window.innerWidth) * 0.6, ease: 'none', scrollTrigger: { trigger: '#uses', start: 'top bottom', end: 'bottom top', scrub: 1, invalidateOnRefresh: true } });

    // Marquee scroll hızına bağlı
    const mq = [$('#mq1'), $('#mq2')];
    const tweens = mq.map((m, i) => gsap.to(m, { xPercent: i ? 0 : -50, duration: 28, ease: 'none', repeat: -1 }));
    gsap.set(mq[1], { xPercent: -50 }); tweens[1].kill();
    const t2 = gsap.to(mq[1], { xPercent: 0, duration: 28, ease: 'none', repeat: -1 });
    ScrollTrigger.create({ start: 0, end: 'max', onUpdate: (s) => {
      const v = clamp(Math.abs(s.getVelocity()) / 600, 0, 4);
      gsap.to([tweens[0], t2], { timeScale: 1 + v, duration: .3, overwrite: true });
    }});

    // Hakkımızda paralaks
    $$('.ab').forEach((el, i) => gsap.to(el, { yPercent: -15 - i * 10, ease: 'none', scrollTrigger: { trigger: '.about', start: 'top bottom', end: 'bottom top', scrub: true } }));
    gsap.from('.about__badge', { scale: 0, rotate: -20, duration: 1, ease: 'back.out(2)', scrollTrigger: { trigger: '.about__visual', start: 'top 70%' } });
    // CTA paketleri
    $$('#ctaPacks img').forEach((el, i) => gsap.from(el, { y: 200, opacity: 0, rotate: i % 2 ? 40 : -40, duration: 1.2, ease: 'power3.out', scrollTrigger: { trigger: '.cta', start: 'top 70%' } }));
  }

  /* --------------------------------------------------------
     İMLEÇ & ARAYÜZ
  -------------------------------------------------------- */
  function initCursor({ state }) {
    if (isTouch) return;
    const c = $('#cursor'), label = $('#cursorLabel');
    let x = innerWidth / 2, y = innerHeight / 2, cx = x, cy = y;
    window.addEventListener('pointermove', e => { x = e.clientX; y = e.clientY; }, { passive: true });
    (function loop() {
      cx = lerp(cx, x, 0.22); cy = lerp(cy, y, 0.22);
      c.style.transform = `translate3d(${cx}px,${cy}px,0)`;
      const overUI = document.elementFromPoint(x, y);
      const isLink = overUI && overUI.closest('a,button,summary,.card');
      c.classList.toggle('is-link', !!isLink && !state.pouchHover);
      c.classList.toggle('is-drag', state.pouchHover && !isLink);
      c.classList.toggle('is-grabbing', state.dragging);
      label.textContent = state.dragging ? 'Çevir' : 'Sürükle';
      requestAnimationFrame(loop);
    })();
  }

  function initUI() {
    // Menü
    const burger = $('#burger'), nav = $('#nav');
    burger.addEventListener('click', () => nav.classList.toggle('is-open'));
    $$('a', nav).forEach(a => a.addEventListener('click', () => nav.classList.remove('is-open')));

    // Filtre
    $$('#filters button').forEach(b => b.addEventListener('click', () => {
      $$('#filters button').forEach(x => x.classList.toggle('is-active', x === b));
      const f = b.dataset.filter;
      $$('.card').forEach(card => {
        const show = f === 'all' || card.dataset.cat === f;
        card.classList.toggle('is-hidden', !show);
        if (show) gsap.fromTo(card, { scale: .9, opacity: 0 }, { scale: 1, opacity: 1, duration: .5, ease: 'back.out(1.6)' });
      });
      ScrollTrigger.refresh();
    }));

    // 3D tilt kartlar
    if (!isTouch) $$('.card').forEach(card => {
      const inner = $('.card__in', card);
      card.addEventListener('pointermove', e => {
        const r = card.getBoundingClientRect();
        const px = (e.clientX - r.left) / r.width, py = (e.clientY - r.top) / r.height;
        inner.style.setProperty('--ry', ((px - .5) * 18) + 'deg');
        inner.style.setProperty('--rx', (-(py - .5) * 14) + 'deg');
        inner.style.setProperty('--mx', (px * 100) + '%');
        inner.style.setProperty('--my', (py * 100) + '%');
      });
      card.addEventListener('pointerleave', () => { inner.style.setProperty('--rx', '0deg'); inner.style.setProperty('--ry', '0deg'); });
    });

    // Fare paralaksı (hakkımızda + CTA)
    if (!isTouch) {
      const par = $$('[data-depth]');
      window.addEventListener('pointermove', e => {
        const mx = e.clientX / innerWidth - .5, my = e.clientY / innerHeight - .5;
        par.forEach(el => { const d = +el.dataset.depth; gsap.to(el, { x: mx * d, y: my * d, duration: 1, ease: 'power3.out', overwrite: 'auto' }); });
      }, { passive: true });
      // Mıknatıs butonlar
      $$('.btn').forEach(b => {
        b.addEventListener('pointermove', e => { const r = b.getBoundingClientRect(); gsap.to(b, { x: (e.clientX - r.left - r.width / 2) * .25, y: (e.clientY - r.top - r.height / 2) * .35, duration: .4 }); });
        b.addEventListener('pointerleave', () => gsap.to(b, { x: 0, y: 0, duration: .6, ease: 'elastic.out(1,.4)' }));
      });
    }

    // SSS: tek açık
    $$('#acc details').forEach(d => d.addEventListener('toggle', () => { if (d.open) $$('#acc details').forEach(o => { if (o !== d) o.open = false; }); }));
  }

  function intro({ state }) {
    const tl = gsap.timeline({ defaults: { ease: 'power4.out' } });
    tl.to(state, { intro: 1, duration: 2, ease: 'power3.out' }, 0)
      .from('.hero__title .line > span', { yPercent: 110, duration: 1.2, stagger: .1 }, 0.15)
      .from('.reveal-up', { y: 30, opacity: 0, duration: 1, stagger: .1 }, 0.5)
      .from('.hero__chips li', { x: 40, opacity: 0, duration: .8, stagger: .08 }, 0.9)
      .from('.hero__hint', { opacity: 0, duration: 1 }, 1.2)
      .from('.hero__bgword', { yPercent: 30, opacity: 0, duration: 1.6 }, 0.3);
    gsap.to('.hero__bgword', { xPercent: -12, ease: 'none', scrollTrigger: { trigger: '#hero', start: 'top top', end: 'bottom top', scrub: true } });
    gsap.to('.hero__inner', { y: -120, opacity: 0, ease: 'none', scrollTrigger: { trigger: '#hero', start: '20% top', end: 'bottom top', scrub: true } });
  }

  /* --------------------------------------------------------
     DOM YAPICILAR
  -------------------------------------------------------- */
  function buildGrid() {
    $('#grid').innerHTML = GRID.map(p => `
      <a class="card" href="#contact" data-cat="${p.cat}" style="--c:${p.color}">
        <div class="card__in">
          <div class="card__img ${p.photo ? 'card__img--photo' : ''}"><img src="${p.img}" alt="Fruwy ${p.name}" loading="lazy"></div>
          <div class="card__info"><div><h3>${p.name}</h3><small>Freeze dried · ${p.cat === 'sebze' ? 'Sebze' : 'Meyve'}</small></div><span class="card__go">→</span></div>
        </div>
      </a>`).join('');
  }
  function buildMarquee() {
    const a = ['%100 Doğal Meyveler', 'Katkısız İçerik', 'Sağlıklı Atıştırmalık', 'Vegan Dostu', 'Gluten İçermez', 'Sadef Gıda Güvencesi'];
    const html = a.map(t => `<span>${t}</span>`).join('');
    $('#mq1').innerHTML = html + html + html + html;
    $('#mq2').innerHTML = (html + html + html + html);
  }
  function buildDots() {
    $('#scDots').innerHTML = PRODUCTS.map(p => `<li><span>${p.name}</span></li>`).join('');
  }
  function splitWords() {
    $$('.split').forEach(el => {
      const walk = (node) => {
        [...node.childNodes].forEach(n => {
          if (n.nodeType === 3) {
            const frag = document.createDocumentFragment();
            n.textContent.split(/(\s+)/).forEach(part => {
              if (!part) return;
              if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(' ')); return; }
              const w = document.createElement('span'); w.className = 'w';
              const i = document.createElement('span'); i.textContent = part; w.appendChild(i); frag.appendChild(w);
            });
            n.replaceWith(frag);
          } else if (n.nodeType === 1 && n.tagName !== 'BR') walk(n);
        });
      };
      walk(el);
    });
  }
})();
