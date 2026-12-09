/* ==========================================================
   FRUWY — Ürünler sayfası
   Üstte 3D vitrin: seçilen ürün paketi bir tur dönerek dönüşür,
   zemin o ürünün rengine geçer, meyve parçaları değişir.
   Altta tüm ürünler (filtre + sıralama) ve paket setleri.
   ========================================================== */
(() => {
  'use strict';
  const UI = window.FRUWY_UI, PRODUCTS = window.FRUWY_PRODUCTS, byKey = UI.byKey;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const reduce = UI.reduce;

  /* ---------- Renk geçişi ---------- */
  const hex = (h) => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const mix = (a, b, t) => '#' + hex(a).map((v, i) => Math.round(v + (hex(b)[i] - v) * t).toString(16).padStart(2, '0')).join('');
  let pal = UI.palOf('mandalina'), palTw = null;
  function toPal(key) {
    const from = { ...pal }, to = UI.palOf(key); pal = to;
    if (palTw) palTw.kill();
    if (reduce) return UI.setVars(to);
    const s = { t: 0 };
    palTw = gsap.to(s, { t: 1, duration: 0.9, ease: 'power2.inOut', onUpdate: () => UI.setVars({ c1: mix(from.c1, to.c1, s.t), c2: mix(from.c2, to.c2, s.t), c3: mix(from.c3, to.c3, s.t), ink: to.ink }) });
  }

  /* ---------- Ürün şeridi ---------- */
  const rail = $('#rail');
  rail.innerHTML = PRODUCTS.map((p, i) => `
    <button class="rail__item" data-k="${p.key}" data-cat="${p.cat}" style="--p1:${p.pal[0]};--p2:${p.pal[1]}" aria-label="${p.name}">
      <span class="rail__img"><img src="assets/img/thumb/${p.key}.webp" alt="" loading="lazy"></span><span class="rail__name">${p.name}</span>
    </button>`).join('');
  $$('#rTabs button').forEach(b => b.addEventListener('click', () => {
    $$('#rTabs button').forEach(x => x.classList.toggle('is-active', x === b));
    const f = b.dataset.filter;
    $$('.rail__item', rail).forEach(it => { it.hidden = !(f === 'all' || it.dataset.cat === f); });
    const first = $$('.rail__item:not([hidden])', rail)[0];
    if (first && !$(`.rail__item.is-active:not([hidden])`, rail)) select(first.dataset.k);
  }));
  rail.addEventListener('click', (e) => { const b = e.target.closest('.rail__item'); if (b) select(b.dataset.k); });

  /* ---------- Vitrin ---------- */
  const slot = $('#sSlot'), copy = $('#sCopy');
  const q = new URLSearchParams(location.search).get('urun');
  let cur = byKey[q] ? q : 'mandalina';
  slot.dataset.key = cur;
  const stage = window.FruwyStage($('#vitrin'), { main: slot, key: cur, spread: 1.0, pieces: 10 });
  stage.preload(PRODUCTS.map(p => p.key).filter(k => k !== cur));

  function fill(p) {
    const i = PRODUCTS.indexOf(p);
    $('#sNum').textContent = String(i + 1).padStart(2, '0');
    $('#sCat').textContent = p.cat === 'sebze' ? 'Sebze' : 'Meyve';
    $('#sName').textContent = p.name;
    $('#sTag').textContent = p.tag;
    $('#sDesc').textContent = p.desc;
    $('#sFacts').innerHTML = [`Net ${p.net} g`, `%100 ${p.name.toLocaleLowerCase('tr')}`, 'Şeker ilavesiz', 'Vegan', 'Glutensiz'].map(t => `<li>${t}</li>`).join('');
    $('#sPrice').innerHTML = `${UI.money(p.price)}<small>${p.net} g · Kilitli doypack</small>`;
    $('#sAdd').dataset.add = p.key;
    $('.qty output', copy).textContent = '1';
    $('#sWord').textContent = p.en;
    document.title = `${p.name} | Fruwy Ürünler`;
    $$('.rail__item', rail).forEach(b => b.classList.toggle('is-active', b.dataset.k === p.key));
    const act = $(`.rail__item[data-k="${p.key}"]`, rail);
    if (act) rail.scrollTo({ left: act.offsetLeft - rail.clientWidth / 2 + act.clientWidth / 2, behavior: reduce ? 'auto' : 'smooth' });
  }

  function select(key, dir) {
    const p = byKey[key]; if (!p || key === cur) return;
    const a = PRODUCTS.findIndex(x => x.key === cur), b = PRODUCTS.indexOf(p);
    dir = dir || (b > a ? 1 : -1);
    cur = key;
    history.replaceState(null, '', `?urun=${key}`);
    stage.show(key, dir);
    toPal(key);
    $('#sFlip').textContent = 'Arkasını gör';
    // yazılar: dışarı kayıp yenisiyle geri gelir
    const parts = $$('.show__copy > *', copy).concat($('#sWord'));
    if (reduce) return fill(p);
    gsap.killTweensOf(parts);
    gsap.to(parts, { opacity: 0, y: -14, duration: 0.25, stagger: 0.02, ease: 'power2.in', onComplete: () => {
      fill(p);
      gsap.fromTo(parts, { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.55, stagger: 0.04, ease: 'power3.out' });
    } });
  }
  const visible = () => $$('.rail__item:not([hidden])', rail).map(b => b.dataset.k);
  const step = (d) => { const l = visible(), i = l.indexOf(cur); select(l[(i + d + l.length) % l.length] || l[0], d); };
  $('#sPrev').addEventListener('click', () => step(-1));
  $('#sNext').addEventListener('click', () => step(1));
  $('#sFlip').addEventListener('click', (e) => { e.currentTarget.textContent = stage.flip() ? 'Önünü gör' : 'Arkasını gör'; });
  addEventListener('keydown', (e) => {
    if (e.target.closest('input, select, textarea') || document.body.classList.contains('no-scroll')) return;
    const r = $('#vitrin').getBoundingClientRect(); if (r.bottom < innerHeight * 0.4) return;
    if (e.key === 'ArrowRight') step(1); else if (e.key === 'ArrowLeft') step(-1);
  });
  // mobilde paketi yana kaydırarak ürün değiştirme
  let sx = null;
  slot.addEventListener('touchstart', (e) => { sx = e.touches[0].clientX; }, { passive: true });
  slot.addEventListener('touchend', (e) => { if (sx === null) return; const dx = e.changedTouches[0].clientX - sx; sx = null; if (Math.abs(dx) > 90 && !matchMedia('(hover: hover)').matches) step(dx < 0 ? 1 : -1); });

  fill(byKey[cur]); UI.setVars(pal = UI.palOf(cur));

  /* ---------- Tüm ürünler ---------- */
  const grid = $('#grid');
  const draw = () => {
    const s = $('#sort').value, l = PRODUCTS.slice();
    if (s === 'asc') l.sort((a, b) => a.price - b.price); else if (s === 'desc') l.sort((a, b) => b.price - a.price); else if (s === 'az') l.sort((a, b) => a.name.localeCompare(b.name, 'tr'));
    UI.renderGrid(grid, l);
    const f = $('#tabs .is-active').dataset.filter;
    $$('.card', grid).forEach(c => { c.hidden = !(f === 'all' || c.dataset.cat === f); });
    $('#count').textContent = $$('.card:not([hidden])', grid).length + ' ürün';
  };
  $('#sort').addEventListener('change', draw);
  UI.bindTabs(grid, () => { $('#count').textContent = $$('.card:not([hidden])', grid).length + ' ürün'; });
  draw();
  // karta tıklayınca: vitrine çık, ürün orada dönerek açılsın
  grid.addEventListener('click', (e) => {
    const t = e.target.closest('[data-pick]'); if (!t) return;
    e.preventDefault();
    window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
    setTimeout(() => select(t.dataset.pick), reduce ? 0 : 450);
  });
  UI.renderBundles($('#bundles'));
  UI.observe();
})();
