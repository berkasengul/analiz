/* ==========================================================
   FRUWY — ortak mağaza arayüzü (anasayfa + mağaza sayfası)
   Sepet (localStorage), ürün kartları, paketler, 3D hızlı bakış,
   header, duyuru bandı, renk paletleri.
   ========================================================== */
window.FRUWY_UI = (() => {
  'use strict';
  const PRODUCTS = window.FRUWY_PRODUCTS, BUNDLES = window.FRUWY_BUNDLES;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const byKey = Object.fromEntries(PRODUCTS.map(p => [p.key, p]));
  const money = (n) => n.toLocaleString('tr-TR', { style: 'currency', currency: 'TRY' });
  const FREE_SHIP = 500;   // ÖRNEK: ücretsiz kargo eşiği
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- Paletler: sayfa bölümleri + ürünler ---------- */
  const INK = '#1b1430';
  const PALS = {
    hero: { c1: '#fff3a3', c2: '#ff8fc0', c3: '#ff7a2f', ink: INK },
    shop: { c1: '#fffaf0', c2: '#ffd98f', c3: '#ff7a2f', ink: INK },
    bundle: { c1: '#e6fff4', c2: '#7fe3c0', c3: '#ff5c8a', ink: INK },
    about: { c1: '#f1e8ff', c2: '#b79cff', c3: '#ffcc12', ink: INK },
    cta: { c1: '#ffd6e6', c2: '#ff5c8a', c3: '#ffcc12', ink: INK },
    store: { c1: '#fff6b8', c2: '#ffb0cf', c3: '#ff7a2f', ink: INK },
  };
  const palOf = (name) => PALS[name] || (byKey[name] ? { c1: byKey[name].pal[0], c2: byKey[name].pal[1], c3: byKey[name].color, ink: INK } : PALS.hero);
  const root = document.documentElement.style;
  let lastVars = {};
  function setVars(v) {
    for (const k of ['c1', 'c2', 'c3', 'ink']) if (lastVars[k] !== v[k]) { root.setProperty('--' + k, v[k]); lastVars[k] = v[k]; }
    const tc = $('#themeColor'); if (tc && tc.content !== v.c1) tc.content = v.c1;
  }
  const page = document.body.dataset.pal;
  if (page) setVars(palOf(page));

  /* ---------- Header, duyuru bandı, bant ---------- */
  const top = $('#top-bar'), nav = $('#nav');
  let lastY = scrollY, pinUntil = 0;
  const onScroll = () => {
    const y = scrollY;
    top.classList.toggle('is-scrolled', y > 30);
    if (y > 400 && y > lastY + 4 && !nav.classList.contains('is-open') && performance.now() > pinUntil) top.classList.add('is-hidden');
    else if (y < lastY - 4 || y <= 400) top.classList.remove('is-hidden');
    lastY = y;
  };
  addEventListener('scroll', onScroll, { passive: true }); onScroll();
  $('#burger').addEventListener('click', () => nav.classList.toggle('is-open'));
  $$('a', nav).forEach(a => a.addEventListener('click', () => nav.classList.remove('is-open')));
  const ann = ['500 ₺ üzeri siparişlerde ücretsiz kargo', 'Katkısız · Şeker ilavesiz · Vegan', 'Tanışma Seti ile 5 çeşidi birden deneyin', 'Sadef Gıda güvencesiyle'];
  const annHTML = ann.map(t => `<span>${t}</span>`).join('');
  $('#ann').innerHTML = annHTML + annHTML + annHTML + annHTML;
  const mqEl = $('#mq');
  if (mqEl) { const b = ['%100 Doğal Meyve', 'Katkısız İçerik', 'Çıtır Çıtır', 'Vegan Dostu', 'Gluten İçermez', 'Sadef Gıda Güvencesi'].map(t => `<span>${t}</span>`).join(''); mqEl.innerHTML = b + b; }

  /* ---------- Belirme ---------- */
  const rvIO = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    const sib = [...e.target.parentElement.children].filter(el => el.classList.contains('rv'));
    e.target.style.transitionDelay = Math.min(sib.indexOf(e.target), 7) * 60 + 'ms';
    e.target.classList.add('is-in'); rvIO.unobserve(e.target);
  }), { threshold: 0.1 });
  const observe = (scope = document) => $$('.rv:not(.is-in)', scope).forEach(el => rvIO.observe(el));

  /* ---------- Sepet ---------- */
  const KEY = 'fruwy-cart';
  let cart = [];
  try { cart = JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { cart = []; }
  const itemOf = (id) => id.startsWith('b:') ? (() => { const b = BUNDLES.find(x => 'b:' + x.id === id); return b && { id, name: b.name, meta: b.keys.length + ' paket', price: b.price, img: `assets/img/thumb/${b.keys[0]}.webp`, pal: b.pal, bundle: true }; })()
    : (() => { const p = byKey[id]; return p && { id, name: p.name, meta: `${p.net} g · Freeze dry`, price: p.price, img: `assets/img/thumb/${p.key}.webp`, pal: p.pal }; })();
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(cart)); } catch (e) {} };
  const count = () => cart.reduce((s, c) => s + c.qty, 0);
  const total = () => cart.reduce((s, c) => { const it = itemOf(c.id); return s + (it ? it.price * c.qty : 0); }, 0);

  // çekmece + toast + hızlı bakış iskeleti
  document.body.insertAdjacentHTML('beforeend', `
    <div class="scrim" id="scrim"></div>
    <aside class="drawer" id="drawer" aria-label="Sepet">
      <div class="drawer__head"><h3>Sepetim <span id="dCount"></span></h3><button class="x" data-close aria-label="Kapat">✕</button></div>
      <div class="drawer__ship" id="dShip"></div>
      <div class="drawer__items" id="dItems"></div>
      <div class="drawer__foot">
        <div class="drawer__sum"><span>Ara toplam</span><span id="dTotal"></span></div>
        <button class="btn btn--block" id="dCheckout">Siparişi tamamla <i>→</i></button>
        <p class="drawer__note" id="dNote">Fiyatlar örnektir. Ödeme adımı, mağaza altyapısına bağlanınca açılacak.</p>
      </div>
    </aside>
    <div class="toast" id="toast" role="status"><img alt=""><span></span><button data-open-cart>Sepete git</button></div>
    <div class="qv" id="qv" aria-hidden="true">
      <div class="scrim is-open" data-close style="position:absolute"></div>
      <div class="qv__box" role="dialog" aria-label="Ürün">
        <div class="qv__stage" id="qvStage"><canvas id="qvCanvas"></canvas><p class="qv__hint">Sürükleyerek 360° çevirin</p></div>
        <div class="qv__info">
          <button class="x" data-close aria-label="Kapat">✕</button>
          <p class="qv__cat" id="qvCat"></p><h3 class="qv__name" id="qvName"></h3><p class="qv__tag" id="qvTag"></p>
          <p class="qv__desc" id="qvDesc"></p><ul class="story__facts" id="qvFacts"></ul>
          <div class="buy"><p class="price" id="qvPrice"></p></div>
          <div class="buy" style="margin-top:16px"><div class="qty"><button data-d="-1" aria-label="Azalt">−</button><output>1</output><button data-d="1" aria-label="Artır">+</button></div><button class="btn" id="qvAdd">Sepete ekle <i>+</i></button></div>
          <a class="link" id="qvLink" target="_blank" rel="noopener" style="margin-top:22px;width:fit-content">Ürün sayfası (fruwy.com)</a>
        </div>
      </div>
    </div>`);
  const drawer = $('#drawer'), scrim = $('#scrim');
  function openCart() { renderCart(); drawer.classList.add('is-open'); scrim.classList.add('is-open'); document.body.classList.add('no-scroll'); }
  function closeCart() { drawer.classList.remove('is-open'); scrim.classList.remove('is-open'); if (!$('#qv').classList.contains('is-open')) document.body.classList.remove('no-scroll'); }
  scrim.addEventListener('click', closeCart);
  $('[data-close]', drawer).addEventListener('click', closeCart);
  $('#dCheckout').addEventListener('click', () => { if (!cart.length) return closeCart(); const n = $('#dNote'); n.textContent = 'Teşekkürler! Bu bir tasarım önizlemesi; ödeme altyapısı (WooCommerce) bağlandığında sipariş buradan tamamlanacak.'; n.style.color = '#1b1430'; });

  function renderCart() {
    $('#cartCount').textContent = count();
    $('#dCount').textContent = count() ? `(${count()})` : '';
    const t = total(), left = FREE_SHIP - t;
    $('#dShip').innerHTML = (left > 0 ? `Ücretsiz kargoya <b>${money(left)}</b> kaldı` : '🎉 Kargo ücretsiz!') + `<div class="drawer__bar"><i style="width:${Math.min(100, t / FREE_SHIP * 100)}%"></i></div>`;
    $('#dTotal').textContent = money(t);
    $('#dItems').innerHTML = cart.length ? cart.map(c => { const it = itemOf(c.id); if (!it) return ''; return `
      <div class="line" data-id="${c.id}">
        <div class="line__img ${it.bundle ? 'line__img--b' : ''}" style="--p1:${it.pal[0]};--p2:${it.pal[1]}"><img src="${it.img}" alt=""></div>
        <div><h4>${it.name}</h4><p>${it.meta} · ${money(it.price)}</p>
          <div class="qty qty--sm"><button data-cq="-1" aria-label="Azalt">−</button><output>${c.qty}</output><button data-cq="1" aria-label="Artır">+</button></div></div>
        <div class="line__right">${money(it.price * c.qty)}<button class="line__rm" data-rm>Kaldır</button></div>
      </div>`; }).join('') : `<div class="drawer__empty"><b>Sepetin boş</b>Çıtır bir şeyler eklemeye ne dersin?</div>`;
  }
  $('#dItems').addEventListener('click', (e) => {
    const line = e.target.closest('.line'); if (!line) return;
    const c = cart.find(x => x.id === line.dataset.id); if (!c) return;
    if (e.target.closest('[data-rm]')) cart = cart.filter(x => x !== c);
    const d = e.target.closest('[data-cq]'); if (d) { c.qty += +d.dataset.cq; if (c.qty <= 0) cart = cart.filter(x => x !== c); }
    save(); renderCart();
  });

  let toastT;
  function add(id, qty = 1, fromEl) {
    const it = itemOf(id); if (!it) return;
    const c = cart.find(x => x.id === id); if (c) c.qty += qty; else cart.push({ id, qty });
    save(); renderCart(); pinUntil = performance.now() + 3000;
    const btn = $('.cartbtn');
    // ürün sepete uçar
    if (fromEl && !reduce && window.gsap) {
      // gizlenmiş üst bar geri gelsin ki sepet görünsün
      const bar = $('#top-bar'), hid = bar && bar.classList.contains('is-hidden'); if (hid) bar.classList.remove('is-hidden');
      const r = fromEl.getBoundingClientRect(), b0 = btn.getBoundingClientRect();
      const b = { left: b0.left, width: b0.width, height: b0.height, top: b0.top + (hid ? bar.offsetHeight : 0) };
      const f = document.createElement('img'); f.src = it.img; f.className = 'fly'; document.body.appendChild(f);
      gsap.fromTo(f, { left: r.left + r.width / 2 - 45, top: r.top + r.height / 2 - 60, scale: 1, rotate: 0, opacity: 1 },
        { left: b.left + b.width / 2 - 45, top: b.top + b.height / 2 - 60, scale: 0.25, rotate: 25, opacity: 0.6, duration: 0.85, ease: 'power3.in', onComplete: () => f.remove() });
      setTimeout(() => { btn.classList.remove('is-bump'); void btn.offsetWidth; btn.classList.add('is-bump'); }, 820);
    } else { $('#top-bar') && $('#top-bar').classList.remove('is-hidden'); btn.classList.remove('is-bump'); void btn.offsetWidth; btn.classList.add('is-bump'); }
    const t = $('#toast'); $('img', t).src = it.img; $('span', t).textContent = `${it.name} sepete eklendi`;
    t.classList.add('is-on'); clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('is-on'), 2600);
  }
  renderCart();

  /* ---------- Ortak tıklamalar ---------- */
  document.addEventListener('click', (e) => {
    const oc = e.target.closest('[data-open-cart]'); if (oc) { e.preventDefault(); $('#toast').classList.remove('is-on'); return openCart(); }
    const qd = e.target.closest('.qty [data-d]');
    if (qd) { const o = $('output', qd.parentElement); o.textContent = Math.max(1, Math.min(20, +o.textContent + +qd.dataset.d)); return; }
    const ad = e.target.closest('[data-add]');
    if (ad) {
      e.preventDefault();
      const q = ad.closest('.buy') && $('.qty output', ad.closest('.buy'));
      add(ad.dataset.add, q ? +q.textContent : 1, ad.closest('.card, .bundle, .story') ? (ad.closest('.card') ? $('.card__tile img', ad.closest('.card')) : ad) : ad);
      if (ad.classList.contains('card__add')) { ad.classList.add('is-done'); ad.textContent = '✓'; setTimeout(() => { ad.classList.remove('is-done'); ad.textContent = '+'; }, 1400); }
      return;
    }
    const qv = e.target.closest('[data-qv]'); if (qv) { e.preventDefault(); return openQV(qv.dataset.qv); }
  });
  addEventListener('keydown', (e) => { if (e.key === 'Escape') { closeCart(); closeQV(); } });

  /* ---------- Ürün kartları ---------- */
  const card = (p, i) => `
    <article class="card rv" data-cat="${p.cat}" data-key="${p.key}" style="--p1:${p.pal[0]};--p2:${p.pal[1]}">
      <div class="card__tile" data-qv="${p.key}">
        ${i < 3 ? '<span class="card__badge">Çok satan</span>' : p.key === 'ejder' || p.key === 'hurma' ? '<span class="card__badge">Yeni</span>' : ''}
        <img src="assets/img/thumb/${p.key}-lg.webp" alt="Fruwy ${p.name}" loading="lazy">
        <span class="card__qv">Hızlı bak · 360°</span>
      </div>
      <div class="card__body">
        <h3 class="card__name">${p.name}</h3>
        <p class="card__meta">${p.net} g · ${p.cat === 'sebze' ? 'Sebze' : 'Meyve'}</p>
        <p class="card__price">${money(p.price)}</p>
        <button class="card__add" data-add="${p.key}" aria-label="${p.name} sepete ekle">+</button>
      </div>
    </article>`;
  function renderGrid(el, list) { el.innerHTML = list.map(card).join(''); observe(el); }
  function bindTabs(gridEl, onChange) {
    $$('#tabs button').forEach(b => b.addEventListener('click', () => {
      $$('#tabs button').forEach(x => x.classList.toggle('is-active', x === b));
      const f = b.dataset.filter;
      $$('.card', gridEl).forEach(c => { c.hidden = !(f === 'all' || c.dataset.cat === f); });
      onChange && onChange();
    }));
  }
  function renderBundles(el) {
    el.innerHTML = BUNDLES.map(b => {
      const show = b.keys.slice(0, 5), n = show.length;
      const imgs = show.map((k, i) => { const off = i - (n - 1) / 2; return `<img src="assets/img/thumb/${k}.webp" alt="" style="left:calc(50% + ${off * 17}% - 66px);--r:${off * 5}deg;transform:rotate(${off * 5}deg);z-index:${10 - Math.abs(Math.round(off))}">`; }).join('');
      const save = Math.round((1 - b.price / b.was) * 100);
      return `<article class="bundle rv" style="--p1:${b.pal[0]};--p2:${b.pal[1]}">
        <span class="bundle__save"><b>%${save}</b>avantaj</span>
        <div class="bundle__packs">${imgs}</div>
        <h3>${b.name}</h3><p>${b.desc}</p>
        <div class="bundle__foot"><p class="bundle__price"><s>${money(b.was)}</s>${money(b.price)}</p><button class="btn btn--sm" data-add="b:${b.id}">Sepete ekle <i>+</i></button></div>
      </article>`;
    }).join('');
    observe(el);
  }

  /* ---------- Hızlı bakış: 3D paket ---------- */
  const qvEl = $('#qv');
  let qv3d = null, qvKey = null;
  function openQV(key) {
    const p = byKey[key]; if (!p) return;
    qvKey = key;
    const box = $('.qv__box', qvEl); box.style.setProperty('--p1', p.pal[0]); box.style.setProperty('--p2', p.pal[1]);
    $('#qvCat').textContent = (p.cat === 'sebze' ? 'Sebze' : 'Meyve') + ' · Freeze-dry';
    $('#qvName').textContent = p.name; $('#qvTag').textContent = p.tag; $('#qvDesc').textContent = p.desc;
    $('#qvFacts').innerHTML = [`Net ${p.net} g`, `%100 ${p.name.toLocaleLowerCase('tr')}`, 'Şeker ilavesiz', 'Vegan', 'Glutensiz'].map(t => `<li>${t}</li>`).join('');
    $('#qvPrice').innerHTML = `${money(p.price)}<small>${p.net} g · Kilitli doypack</small>`;
    $('#qvAdd').dataset.add = p.key; $('output', qvEl).textContent = 1;
    $('#qvLink').href = `https://fruwy.com/urunlerimiz/${p.slug}/`;
    qvEl.classList.add('is-open'); qvEl.setAttribute('aria-hidden', 'false'); document.body.classList.add('no-scroll');
    if (!qv3d) qv3d = createQV3D();
    qv3d && qv3d.show(p);
  }
  function closeQV() { if (!qvEl.classList.contains('is-open')) return; qvEl.classList.remove('is-open'); qvEl.setAttribute('aria-hidden', 'true'); if (!drawer.classList.contains('is-open')) document.body.classList.remove('no-scroll'); qv3d && qv3d.stop(); }
  $$('[data-close]', qvEl).forEach(b => b.addEventListener('click', closeQV));

  const smooth01 = x => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); };
  function createQV3D() {
    const P3 = window.Pouch3D, stage = $('#qvStage'), canvas = $('#qvCanvas');
    let ok = false; try { const c = document.createElement('canvas'); ok = !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) {}
    if (!ok || !window.THREE) {
      canvas.remove(); const img = document.createElement('img'); stage.prepend(img);
      return { show: (p) => { img.src = `assets/img/thumb/${p.key}-lg.webp`; }, stop() {} };
    }
    const renderer = P3.createRenderer(canvas), env = P3.studioEnv(renderer);
    const scene = new THREE.Scene(); P3.addLights(scene);
    const cam = new THREE.PerspectiveCamera(26, 1, 0.1, 100); cam.position.set(0, 0, 15);
    const pouch = P3.createPouch(P3.pouchGeometry(1), env); scene.add(pouch.root);
    const sh = P3.shadowMesh(4.2, 1.2, 0.25); sh.rotation.x = -Math.PI / 2 + 0.25; sh.position.y = -P3.PH / 2 - 0.3; pouch.root.add(sh);
    const kit = P3.pieceKit(env, renderer.capabilities.getMaxAnisotropy());
    const S = [[-2.6, 1.6, -0.6], [2.6, 2.0, -1.0], [-2.8, -1.3, 0.6], [2.7, -1.0, 0.8], [1.7, 3.0, -2]];
    const pieces = S.map((s, i) => { const m = new THREE.Mesh(kit.geo.segment, kit.mat.segment); m.position.set(...s); m.rotation.set(i, i * 2, i); m.userData.ph = i * 1.6; scene.add(m); return m; });
    const ctl = { rot: 0, vel: 0, drag: false, lastX: 0, idle: 0, home: true };
    stage.addEventListener('pointerdown', e => { ctl.drag = true; ctl.home = false; ctl.lastX = e.clientX; ctl.idle = 0; stage.setPointerCapture(e.pointerId); });
    stage.addEventListener('pointermove', e => { if (!ctl.drag) return; const dx = e.clientX - ctl.lastX; ctl.lastX = e.clientX; ctl.vel = dx * 0.012; ctl.rot += ctl.vel; });
    const up = () => { ctl.drag = false; }; stage.addEventListener('pointerup', up); stage.addEventListener('pointercancel', up);
    function resize() { const w = stage.clientWidth, h = stage.clientHeight; if (!w || !h) return; renderer.setSize(w, h, false); cam.aspect = w / h; const tan = Math.tan(THREE.MathUtils.degToRad(13)); cam.position.z = Math.max(4.1 / tan, 3.6 / (tan * cam.aspect)); cam.updateProjectionMatrix(); }
    new ResizeObserver(resize).observe(stage);
    let running = false, raf; const clock = new THREE.Clock();
    function loop() {
      if (!running) return; raf = requestAnimationFrame(loop);
      const dt = Math.min(clock.getDelta(), 0.05), t = clock.elapsedTime; ctl.idle += dt;
      if (!ctl.drag) {
        ctl.vel *= Math.pow(0.03, dt); ctl.rot += ctl.vel * dt * 60;
        // açılışta ve bir süre dokunulmayınca ön yüze yumuşakça döner
        if (ctl.home || ctl.idle > 3) { const F = Math.round(ctl.rot / (Math.PI * 2)) * Math.PI * 2; ctl.rot += (F - ctl.rot) * (1 - Math.pow(0.12, dt)); }
      }
      const sway = smooth01(ctl.idle - (ctl.home ? 1.6 : 3));
      pouch.spinner.rotation.y = ctl.rot + Math.sin(t * 0.6) * 0.3 * sway;
      pouch.root.position.y = Math.sin(t * 1.1) * 0.08;
      pieces.forEach(m => { m.rotation.x += dt * 0.3; m.rotation.y += dt * 0.4; m.position.y += Math.sin(t + m.userData.ph) * 0.002; });
      renderer.render(scene, cam);
    }
    return {
      show(p) {
        resize(); running = true; clock.getDelta(); cancelAnimationFrame(raf); loop();
        ctl.rot = -Math.PI * 0.85; ctl.vel = 0; ctl.idle = 0; ctl.home = true;
        pieces.forEach((m, i) => { const t = p.pieces[i % p.pieces.length]; m.geometry = kit.geo[t]; m.material = kit.mat[t]; m.scale.setScalar(1); });
        pouch.root.visible = false;
        Promise.all([P3.getImage(p.key, 'lg'), P3.logoReady]).then(([img]) => {
          if (qvKey !== p.key) return;
          pouch.setTextures(P3.texFromImage(img, renderer), P3.backTexture(img, p, renderer)); pouch.root.visible = true;
        });
      },
      stop() { running = false; cancelAnimationFrame(raf); },
    };
  }

  /* ---------- Mağaza sayfası ---------- */
  function storePage() {
    const grid = $('#grid');
    let list = PRODUCTS.slice();
    const draw = () => {
      const s = $('#sort').value;
      const l = list.slice();
      if (s === 'asc') l.sort((a, b) => a.price - b.price); else if (s === 'desc') l.sort((a, b) => b.price - a.price); else if (s === 'az') l.sort((a, b) => a.name.localeCompare(b.name, 'tr'));
      renderGrid(grid, l);
      const f = $('#tabs .is-active').dataset.filter;
      $$('.card', grid).forEach(c => { c.hidden = !(f === 'all' || c.dataset.cat === f); });
      $('#count').textContent = $$('.card:not([hidden])', grid).length + ' ürün';
    };
    $('#sort').addEventListener('change', draw);
    bindTabs(grid, () => { $('#count').textContent = $$('.card:not([hidden])', grid).length + ' ürün'; });
    draw(); renderBundles($('#bundles')); observe();
    $$('[data-nav="magaza"]').forEach(a => a.classList.add('is-active'));
    const q = new URLSearchParams(location.search).get('urun'); if (q && byKey[q]) openQV(q);
  }

  observe();
  return { money, PALS, palOf, setVars, observe, openQV, add, renderGrid, renderBundles, bindTabs, storePage, byKey };
})();
