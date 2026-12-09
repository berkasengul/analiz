/* ==========================================================
   FRUWY — ortak mağaza arayüzü (anasayfa + mağaza sayfası)
   Sepet (localStorage), ürün kartları, paketler,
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
    home: { c1: '#fff8ec', c2: '#ffe6c4', c3: '#f0862c', ink: INK },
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
  if ($('#ann')) $('#ann').innerHTML = annHTML + annHTML + annHTML + annHTML;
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
`);
  const drawer = $('#drawer'), scrim = $('#scrim');
  function openCart() { renderCart(); drawer.classList.add('is-open'); scrim.classList.add('is-open'); document.body.classList.add('no-scroll'); }
  function closeCart() { drawer.classList.remove('is-open'); scrim.classList.remove('is-open'); document.body.classList.remove('no-scroll'); }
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
      add(ad.dataset.add, q ? +q.textContent : 1, ad.closest('.card') ? $('.card__tile img', ad.closest('.card')) : ad);
      if (ad.classList.contains('card__add')) { ad.classList.add('is-done'); ad.textContent = '✓'; setTimeout(() => { ad.classList.remove('is-done'); ad.textContent = '+'; }, 1400); }
      return;
    }
  });
  addEventListener('keydown', (e) => { if (e.key === 'Escape') closeCart(); });

  /* ---------- Ürün kartları ---------- */
  const card = (p, i) => `
    <article class="card rv" data-cat="${p.cat}" data-key="${p.key}" style="--p1:${p.pal[0]};--p2:${p.pal[1]}">
      <a class="card__tile" href="urunler.html?urun=${p.key}" data-pick="${p.key}" aria-label="${p.name} — 3D incele">
        ${i < 3 ? '<span class="card__badge">Çok satan</span>' : p.key === 'ejder' || p.key === 'hurma' ? '<span class="card__badge">Yeni</span>' : ''}
        <img src="assets/img/thumb/${p.key}-lg.webp" alt="Fruwy ${p.name}" loading="lazy">
        <span class="card__qv">3D incele · 360°</span>
      </a>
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

  observe();
  return { money, PALS, palOf, setVars, observe, add, renderGrid, renderBundles, bindTabs, byKey, reduce };
})();
