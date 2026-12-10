/* ==========================================================
   SADEF GIDA — site davranışları
   sepet (localStorage → Shopify ödeme), arama, mağaza filtreleri,
   ürün sayfası (3D / galeri / adet), anasayfa vitrini, kartlarda 3D çevirme
   ========================================================== */
(() => {
  'use strict';
  const D = window.SADEF_DATA || { products: [] };
  const BASE = document.documentElement.dataset.base || '';
  const SHOP = D.shop || 'https://shop.sadefgida.com';
  const FREE = 600;
  const byId = {};
  D.products.forEach((p) => { byId[p.id] = p; });

  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const fmt = (n) => n.toLocaleString('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' ₺';
  const TR = { ç: 'c', ğ: 'g', ı: 'i', ö: 'o', ş: 's', ü: 'u', â: 'a', î: 'i', û: 'u' };
  const norm = (s) => (s || '').replace(/İ/g, 'i').replace(/I/g, 'ı').toLowerCase().replace(/[çğıöşüâîû]/g, (c) => TR[c]);
  const has3d = (p) => p.k !== 'set';
  const thumb = (p) => `${BASE}img/p/${p.id}/${has3d(p) ? 'still' : '0-s'}.webp`;
  const amb = (p) => `background-image:url(${BASE}img/p/${p.id}/bgb.webp)`;
  const url = (p) => `${BASE}urun/${p.id}.html`;
  const svg = (d, s = 18) => `<svg class="i" width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
  const IC = { check: '<path d="m5 12 4.5 4.5L19 7"/>', minus: '<path d="M6 12h12"/>', plus: '<path d="M12 6v12M6 12h12"/>', close: '<path d="M6 6l12 12M18 6 6 18"/>', arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>' };

  /* ---------- katmanlar: menü, arama, sepet ---------- */
  let lastFocus = null, openLayer = null;
  function openL(el, focusSel) {
    if (openLayer) closeL(openLayer, true);
    lastFocus = document.activeElement; openLayer = el;
    el.hidden = false; document.body.style.overflow = 'hidden';
    const f = focusSel ? $(focusSel, el) : $('button, a, input', el);
    if (f) f.focus({ preventScroll: true });
  }
  function closeL(el, silent) {
    el = el || openLayer; if (!el) return;
    el.hidden = true; openLayer = null; document.body.style.overflow = '';
    if (!silent && lastFocus) lastFocus.focus();
  }
  $$('.mnav, .search, .cart').forEach((el) => {
    el.addEventListener('click', (e) => { if (e.target === el || e.target.closest('[data-close]')) closeL(el); });
  });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') { if (openLayer) closeL(); closeFilters(); closeZoom(); } });
  const mnav = $('[data-mnav]'), search = $('[data-search-panel]'), cartEl = $('[data-cart-panel]');
  $$('[data-menu]').forEach((b) => b.addEventListener('click', () => openL(mnav)));
  $$('[data-search]').forEach((b) => b.addEventListener('click', () => openL(search, 'input')));
  $$('[data-cart]').forEach((b) => b.addEventListener('click', () => openL(cartEl)));

  /* header gölgesi */
  const hdr = $('[data-hdr]');
  const onScroll = () => hdr && hdr.classList.toggle('is-stuck', scrollY > 30);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* ---------- bildirim ---------- */
  const toastEl = $('[data-toast]'); let toastT = 0;
  function toast(html) {
    if (!toastEl) return;
    toastEl.innerHTML = svg(IC.check) + '<span>' + html + '</span>';
    toastEl.classList.add('is-on'); clearTimeout(toastT);
    toastT = setTimeout(() => toastEl.classList.remove('is-on'), 2600);
  }

  /* ---------- sepet ---------- */
  const KEY = 'sadef-cart-v1';
  let cart = [];
  const loadCart = () => {
    try { cart = JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { cart = []; }
    cart = cart.filter((l) => byId[l.id] && byId[l.id].av !== false && l.q > 0);
  };
  const saveCart = () => { try { localStorage.setItem(KEY, JSON.stringify(cart)); } catch (e) { /* gizli sekme */ } renderCart(); };
  function addToCart(id, q = 1, open = false) {
    const p = byId[id]; if (!p) return;
    const l = cart.find((x) => x.id === id);
    if (l) l.q = Math.min(99, l.q + q); else cart.push({ id, q });
    saveCart();
    $$('[data-count]').forEach((c) => { c.classList.remove('bump'); void c.offsetWidth; c.classList.add('bump'); });
    if (open) openL(cartEl); else toast(`<b>${esc(p.t)}</b> sepete eklendi`);
  }
  function setQty(id, q) {
    const l = cart.find((x) => x.id === id); if (!l) return;
    l.q = Math.max(0, Math.min(99, q | 0));
    if (!l.q) cart = cart.filter((x) => x !== l);
    saveCart();
  }
  function renderCart() {
    const n = cart.reduce((a, l) => a + l.q, 0);
    const total = cart.reduce((a, l) => a + byId[l.id].p * l.q, 0);
    $$('[data-count]').forEach((c) => { c.textContent = n; c.hidden = !n; });
    if (!cartEl) return;
    $('[data-cart-n]', cartEl).textContent = n ? `(${n} ürün)` : '';
    $('[data-cart-empty]', cartEl).hidden = !!n;
    $('[data-cart-foot]', cartEl).hidden = !n;
    $('[data-ship]', cartEl).hidden = !n;
    $('[data-cart-total]', cartEl).textContent = fmt(total);
    const left = FREE - total, ship = $('[data-ship]', cartEl);
    ship.classList.toggle('is-free', left <= 0);
    $('[data-ship-text]', cartEl).innerHTML = left <= 0 ? '<b>Kargonuz ücretsiz!</b> Siparişiniz ısı korumalı ambalajla gönderilir.'
      : `Ücretsiz kargo için <b>${fmt(left)}</b> daha ekleyin.`;
    $('[data-ship-bar]', cartEl).style.width = Math.min(100, (total / FREE) * 100) + '%';
    $('[data-checkout]', cartEl).href = n ? `${SHOP}/cart/${cart.map((l) => byId[l.id].v + ':' + l.q).join(',')}` : `${SHOP}/cart`;
    $('[data-cart-list]', cartEl).innerHTML = cart.map((l) => {
      const p = byId[l.id];
      return `<li class="citem" data-line="${p.id}">
        <a class="citem__img" href="${url(p)}" style="${amb(p)}"><img src="${thumb(p)}" alt=""${has3d(p) ? '' : ' class="cover"'}></a>
        <div><a class="citem__t" href="${url(p)}">${esc(p.t)}</a><span class="citem__b">${p.b}${p.sub ? ' · ' + esc(p.sub) : ''}</span>
          <div class="citem__row"><div class="qty qty--sm"><button type="button" data-dec aria-label="Azalt">${svg(IC.minus, 15)}</button><input type="number" min="0" max="99" value="${l.q}" aria-label="Adet" data-line-q><button type="button" data-inc aria-label="Arttır">${svg(IC.plus, 15)}</button></div>
          <button class="citem__rm" type="button" data-rm>Kaldır</button></div></div>
        <p class="citem__price">${fmt(p.p * l.q)}${p.c > p.p ? `<s>${fmt(p.c * l.q)}</s>` : ''}</p></li>`;
    }).join('');
  }
  if (cartEl) {
    const list = $('[data-cart-list]', cartEl);
    list.addEventListener('click', (e) => {
      const li = e.target.closest('[data-line]'); if (!li) return;
      const id = li.dataset.line, l = cart.find((x) => x.id === id); if (!l) return;
      if (e.target.closest('[data-inc]')) setQty(id, l.q + 1);
      else if (e.target.closest('[data-dec]')) setQty(id, l.q - 1);
      else if (e.target.closest('[data-rm]')) setQty(id, 0);
    });
    list.addEventListener('change', (e) => { const li = e.target.closest('[data-line]'); if (li && e.target.matches('[data-line-q]')) setQty(li.dataset.line, +e.target.value); });
  }
  addEventListener('storage', (e) => { if (e.key === KEY) { loadCart(); renderCart(); } });
  loadCart(); renderCart();

  document.addEventListener('click', (e) => {
    const b = e.target.closest('[data-add]'); if (!b) return;
    e.preventDefault();
    const qi = b.hasAttribute('data-with-qty') ? $('[data-qty]') : null;
    addToCart(b.dataset.add, qi ? Math.max(1, +qi.value || 1) : 1, !!qi);
    if (b.classList.contains('card__add')) { b.classList.add('is-added'); setTimeout(() => b.classList.remove('is-added'), 1400); }
  });

  /* ---------- canlı arama ---------- */
  const sInput = $('[data-search-input]'), sRes = $('[data-search-res]');
  const index = D.products.map((p) => ({ p, q: norm([p.t, p.sub, p.b, p.fruit].join(' ')) }));
  const find = (q) => { const w = norm(q).split(/\s+/).filter(Boolean); return w.length ? index.filter((x) => w.every((t) => x.q.includes(t))).map((x) => x.p) : []; };
  if (sInput) {
    sInput.addEventListener('input', () => {
      const q = sInput.value.trim();
      if (!q) { sRes.innerHTML = ''; return; }
      const r = find(q);
      sRes.innerHTML = r.length ? r.slice(0, 8).map((p) => `<a href="${url(p)}"><img src="${thumb(p)}" alt="" style="${amb(p)}"><span><b>${esc(p.t)}</b><span>${p.b} · ${fmt(p.p)}</span></span></a>`).join('')
        + `<a class="search__all" href="${BASE}magaza.html?q=${encodeURIComponent(q)}">${r.length} sonucun tümünü gör ${svg(IC.arrow, 16)}</a>`
        : `<p class="search__empty">“${esc(q)}” için ürün bulunamadı.</p>`;
    });
  }

  /* ---------- görünüme girince belirme ---------- */
  const rev = $$('[data-reveal]');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((es) => es.forEach((e) => {
      if (!e.isIntersecting) return;
      const sib = Array.from(e.target.parentElement.children).filter((x) => x.hasAttribute('data-reveal'));
      e.target.style.transitionDelay = Math.min(5, Math.max(0, sib.indexOf(e.target))) * 80 + 'ms';
      e.target.classList.add('in'); io.unobserve(e.target);
    }), { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
    rev.forEach((el) => io.observe(el));
  } else rev.forEach((el) => el.classList.add('in'));

  /* ---------- görsel büyütme ---------- */
  let zoomEl = null;
  function openZoom(src, alt) {
    closeZoom();
    zoomEl = document.createElement('div'); zoomEl.className = 'zoom';
    zoomEl.innerHTML = `<img src="${src}" alt="${esc(alt || '')}">`;
    zoomEl.addEventListener('click', closeZoom); document.body.appendChild(zoomEl);
  }
  function closeZoom() { if (zoomEl) { zoomEl.remove(); zoomEl = null; } }
  $$('.nut').forEach((im) => im.addEventListener('click', () => openZoom(im.src, im.alt)));

  /* ---------- mağaza ---------- */
  const filters = $('[data-filters]'), scrim = $('[data-scrim]');
  function closeFilters() { if (filters && filters.classList.contains('is-open')) { filters.classList.remove('is-open'); scrim.hidden = true; document.body.style.overflow = ''; } }
  const shopEl = $('#shop');
  if (shopEl) {
    const grid = $('[data-grid]'), cards = $$('.card', grid), orig = cards.slice();
    const st = { marka: new Set(), c: new Set(), tag: new Set(), q: '', sort: '' };
    const labels = {};
    $$('input[type=checkbox]', filters).forEach((i) => { labels[i.name + ':' + i.value] = $('span', i.parentElement).textContent; });
    const params = new URLSearchParams(location.search);
    ['marka', 'c', 'tag'].forEach((k) => (params.get(k) || '').split(',').filter(Boolean).forEach((v) => st[k].add(v)));
    st.q = params.get('q') || ''; st.sort = params.get('sort') || '';
    const qIn = $('[data-q]'), sortIn = $('[data-sort]');
    const sync = () => {
      $$('input[type=checkbox]', filters).forEach((i) => { i.checked = st[i.name].has(i.value); });
      qIn.value = st.q; sortIn.value = st.sort;
    };
    const title = $('[data-shop-title]');
    function apply(push = true) {
      const words = norm(st.q).split(/\s+/).filter(Boolean);
      const vis = cards.filter((c) => {
        if (st.marka.size && !st.marka.has(c.dataset.b)) return false;
        if (st.c.size && !c.dataset.col.split(' ').some((x) => st.c.has(x))) return false;
        if (st.tag.size && !c.dataset.tg.split(' ').some((x) => st.tag.has(x))) return false;
        return words.every((w) => c.dataset.q.includes(w));
      });
      const sorters = {
        'price-asc': (a, b) => a.dataset.p - b.dataset.p, 'price-desc': (a, b) => b.dataset.p - a.dataset.p,
        disc: (a, b) => b.dataset.d - a.dataset.d, new: (a, b) => (a.dataset.new < b.dataset.new ? 1 : -1),
        name: (a, b) => $('.card__title', a).textContent.localeCompare($('.card__title', b).textContent, 'tr'),
      };
      const ordered = st.sort && sorters[st.sort] ? vis.slice().sort(sorters[st.sort]) : orig.filter((c) => vis.includes(c));
      const frag = document.createDocumentFragment();
      ordered.forEach((c) => { c.hidden = false; frag.appendChild(c); });
      cards.forEach((c) => { if (!vis.includes(c)) { c.hidden = true; frag.appendChild(c); } });
      grid.appendChild(frag);
      $('[data-shop-count]').textContent = vis.length;
      $('[data-empty]').hidden = !!vis.length;
      // başlık
      const one = (s) => (s.size === 1 ? [...s][0] : null);
      const m = one(st.marka), c = one(st.c), t = one(st.tag);
      let tt = 'Tüm ürünler';
      if (st.q) tt = `“${st.q}” için sonuçlar`;
      else if (c && !st.tag.size) tt = labels['c:' + c] + (m ? ` · ${labels['marka:' + m]}` : '');
      else if (t && !st.c.size) tt = labels['tag:' + t] + (m ? ` · ${labels['marka:' + m]}` : '');
      else if (m && !st.c.size && !st.tag.size) tt = labels['marka:' + m] + ' ürünleri';
      else if (st.marka.size + st.c.size + st.tag.size) tt = 'Filtrelenmiş ürünler';
      title.textContent = tt;
      $$('[data-brand-head]').forEach((h) => { h.hidden = !(m && h.dataset.brandHead === m); });
      // seçili filtreler
      const chips = [];
      ['marka', 'c', 'tag'].forEach((k) => st[k].forEach((v) => chips.push(`<button type="button" class="chip" data-chip="${k}:${v}">${esc(labels[k + ':' + v] || v)} ${svg(IC.close, 14)}</button>`)));
      if (st.q) chips.push(`<button type="button" class="chip" data-chip="q:">“${esc(st.q)}” ${svg(IC.close, 14)}</button>`);
      if (chips.length > 1) chips.push('<button type="button" class="chip chip--clear" data-clear>Tümünü temizle</button>');
      $('[data-chips]').innerHTML = chips.join('');
      if (push) {
        const p = new URLSearchParams();
        ['marka', 'c', 'tag'].forEach((k) => { if (st[k].size) p.set(k, [...st[k]].join(',')); });
        if (st.q) p.set('q', st.q); if (st.sort) p.set('sort', st.sort);
        history.replaceState(null, '', location.pathname + (p.toString() ? '?' + p : ''));
      }
      document.title = (tt === 'Tüm ürünler' ? 'Mağaza' : tt) + ' | Sadef Gıda';
    }
    const clear = () => { st.marka.clear(); st.c.clear(); st.tag.clear(); st.q = ''; sync(); apply(); };
    filters.addEventListener('change', (e) => {
      const i = e.target; if (i.type !== 'checkbox') return;
      st[i.name][i.checked ? 'add' : 'delete'](i.value); apply();
    });
    let qt = 0;
    qIn.addEventListener('input', () => { clearTimeout(qt); qt = setTimeout(() => { st.q = qIn.value.trim(); apply(); }, 160); });
    sortIn.addEventListener('change', () => { st.sort = sortIn.value; apply(); });
    shopEl.addEventListener('click', (e) => {
      const ch = e.target.closest('[data-chip]');
      if (ch) { const [k, v] = ch.dataset.chip.split(':'); if (k === 'q') st.q = ''; else st[k].delete(v); sync(); apply(); }
      if (e.target.closest('[data-clear]')) clear();
    });
    $$('[data-filters-open]').forEach((b) => b.addEventListener('click', () => { filters.classList.add('is-open'); scrim.hidden = false; document.body.style.overflow = 'hidden'; }));
    $$('[data-filters-close]').forEach((b) => b.addEventListener('click', closeFilters));
    scrim.addEventListener('click', closeFilters);
    sync(); apply(false);
  }

  /* ---------- 3D görüntüleyici bağlama ---------- */
  function bindViewer(scope, el) {
    if (!el || !window.SadefViewer) return null;
    const v = window.SadefViewer.single(el, el.dataset.id);
    const btns = $$('[data-face]', scope);
    if (!v) return null;
    btns.forEach((b) => b.addEventListener('click', () => { v[b.dataset.face](); if (b.dataset.face !== 'spin') mark(b.dataset.face); }));
    const mark = (side) => btns.forEach((b) => b.classList.toggle('is-on', b.dataset.face === side));
    new MutationObserver(() => mark(el.dataset.side)).observe(el, { attributes: true, attributeFilter: ['data-side'] });
    const hint = $('[data-hint]', scope);
    if (hint) el.addEventListener('pointerdown', () => { hint.style.opacity = 0; }, { once: true });
    return v;
  }

  /* ---------- ürün sayfası ---------- */
  const pdp = $('#pdp');
  if (pdp) {
    const p = byId[pdp.dataset.pid];
    const stage = $('.pmedia__stage', pdp), photo = $('[data-photo]', pdp);
    $$('.pmedia__thumbs button', pdp).forEach((b) => b.addEventListener('click', () => {
      $$('.pmedia__thumbs button', pdp).forEach((x) => x.classList.toggle('is-on', x === b));
      if (b.dataset.view === '3d') { stage.classList.remove('is-photo'); photo.hidden = true; }
      else { photo.src = b.dataset.src; photo.hidden = false; stage.classList.add('is-photo'); }
    }));
    if (photo) photo.addEventListener('click', () => openZoom(photo.src, photo.alt));
    const qi = $('[data-qty]', pdp), buyNow = $('[data-buynow]', pdp);
    const setQ = (q) => { q = Math.max(1, Math.min(99, q | 0 || 1)); qi.value = q; if (buyNow) buyNow.href = `${SHOP}/cart/${p.v}:${q}`; };
    if (qi) {
      $('[data-qty-dec]', pdp).addEventListener('click', () => setQ(+qi.value - 1));
      $('[data-qty-inc]', pdp).addEventListener('click', () => setQ(+qi.value + 1));
      qi.addEventListener('change', () => setQ(+qi.value));
    }
    const sb = $('[data-stickybuy]'), buy = $('.buy', pdp) || $('.pinfo__price', pdp);
    if (sb && buy && 'IntersectionObserver' in window) {
      sb.hidden = false;
      new IntersectionObserver(([e]) => sb.classList.toggle('is-on', !e.isIntersecting && e.boundingClientRect.top < 0)).observe(buy);
    }
  }

  /* ---------- kart ve kategori: 3D kare şeridiyle fareyle çevirme ---------- */
  const FR = 9, REST = 3;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const canHover = matchMedia('(hover: hover)').matches;
  function scrubber(host, sp, onLoad) {
    let loaded = false, cur = REST, raf = 0;
    const set = (k) => { cur = Math.max(0, Math.min(FR - 1, k)); sp.style.backgroundPosition = (cur / (FR - 1)) * 100 + '% 0'; };
    const load = () => {
      if (loaded) return; loaded = true;
      const im = new Image();
      im.onload = () => { sp.style.backgroundImage = `url(${sp.dataset.spin})`; sp.style.backgroundSize = FR * 100 + '% 100%'; set(cur); host.classList.add('is-spin'); if (onLoad) onLoad(); };
      im.src = sp.dataset.spin;
    };
    const ease = (to) => { cancelAnimationFrame(raf); const step = () => { if (cur === to) return; set(cur + Math.sign(to - cur)); raf = setTimeout(step, 45); }; step(); };
    return { load, set, ease, get loaded() { return loaded; } };
  }
  $$('.card').forEach((c) => {
    const sp = $('.card__spin', c), media = $('.card__media', c); if (!sp || !canHover) return;
    const sc = scrubber(c, sp);
    media.addEventListener('pointerenter', () => {
      const scene = $('.card__scene', c);
      if (scene && scene.dataset.scene) { scene.style.backgroundImage = `url(${scene.dataset.scene})`; delete scene.dataset.scene; }
      sc.load();
    });
    media.addEventListener('pointermove', (e) => { if (!sc.loaded) return; const r = media.getBoundingClientRect(); sc.set(Math.round(((e.clientX - r.left) / r.width) * (FR - 1))); });
    media.addEventListener('pointerleave', () => sc.ease(REST));
  });
  // kategori kutuları: masaüstünde fareyle, dokunmatikte sayfa kaydıkça döner
  const cats = $$('.cat').map((c) => {
    const sp = $('.cat__spin', c); if (!sp) return null;
    const sc = scrubber(c, sp);
    if (canHover) {
      c.addEventListener('pointerenter', sc.load);
      c.addEventListener('pointermove', (e) => { if (!sc.loaded) return; const r = c.getBoundingClientRect(); sc.set(Math.round(((e.clientX - r.left) / r.width) * (FR - 1))); });
      c.addEventListener('pointerleave', () => sc.ease(REST));
    }
    return { c, sc };
  }).filter(Boolean);
  if (!canHover && cats.length && !reduce && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { cats.find((x) => x.c === e.target).sc.load(); io.unobserve(e.target); } }), { rootMargin: '200px' });
    cats.forEach((x) => io.observe(x.c));
    const onS = () => cats.forEach(({ c, sc }) => {
      if (!sc.loaded) return;
      const r = c.getBoundingClientRect(), t = 1 - (r.top + r.height / 2) / innerHeight;
      if (t > -0.2 && t < 1.2) sc.set(Math.round(Math.max(0, Math.min(1, t)) * (FR - 1)));
    });
    addEventListener('scroll', onS, { passive: true });
  }

  /* ---------- anasayfa vitrini: ürün ürün, kendi sahnesiyle ---------- */
  let show = null;
  const showEl = $('[data-show]');
  if (showEl && window.SADEF_SHOW) {
    const list = window.SADEF_SHOW, DUR = 7000;
    const layers = $$('[data-layer]', showEl), picks = $$('[data-pick]', showEl);
    const now = $('[data-now]', showEl), fb = $('[data-fb]', showEl), stageEl = $('.show__stage', showEl);
    let idx = 0, timer = 0, paused = false, inView = true;
    showEl.style.setProperty('--dur', DUR + 'ms');
    const photo = (k) => { const ph = $('.show__photo', layers[k]); if (ph && ph.dataset.bg) { ph.style.backgroundImage = `url(${ph.dataset.bg})`; delete ph.dataset.bg; } };
    const schedule = () => { clearTimeout(timer); if (reduce || paused || !inView) return; timer = setTimeout(() => go(idx + 1), DUR); };
    const restartBar = () => { const p = picks[idx]; p.classList.remove('is-on'); void p.offsetWidth; p.classList.add('is-on'); };
    function go(n) {
      n = (n + list.length) % list.length;
      if (n === idx) { restartBar(); schedule(); return; }
      idx = n; const it = list[n];
      photo(n); photo((n + 1) % list.length);
      layers.forEach((l, k) => l.classList.toggle('is-on', k === n));
      picks.forEach((p, k) => p.classList.toggle('is-on', k === n));
      $('[data-now-t]', now).textContent = it.t; $('[data-now-s]', now).textContent = it.s; $('[data-now-u]', now).href = it.u;
      now.classList.remove('swap'); void now.offsetWidth; now.classList.add('swap');
      $('[data-count-n]', showEl).textContent = String(n + 1).padStart(2, '0');
      if (show.v) show.v.load(it.id, it.rim);
      else if (fb) fb.src = fb.src.replace(/img\/p\/[^/]+\//, `img/p/${it.id}/`);
      schedule();
    }
    picks.forEach((p, k) => p.addEventListener('click', () => go(k)));
    const pause = (on) => { paused = on; showEl.classList.toggle('is-paused', on); if (on) clearTimeout(timer); else restartBar(), schedule(); };
    stageEl.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') pause(true); });
    stageEl.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse') pause(false); });
    stageEl.addEventListener('pointerdown', () => { clearTimeout(timer); showEl.classList.add('is-paused'); });
    stageEl.addEventListener('pointerup', (e) => { if (e.pointerType !== 'mouse') pause(false); });
    if ('IntersectionObserver' in window) new IntersectionObserver(([e]) => { inView = e.isIntersecting; if (inView) { restartBar(); schedule(); } else clearTimeout(timer); }).observe(showEl);
    document.addEventListener('visibilitychange', () => { if (document.hidden) clearTimeout(timer); else if (inView) { restartBar(); schedule(); } });
    show = { v: null, get id() { return list[idx].id; }, get rim() { return list[idx].rim; }, ids: list.map((x) => x.id) };
    photo(1); schedule();
  }

  /* ---------- 3D: defer edilen three.js yüklendikten sonra ---------- */
  function init3d() {
    if (!window.SadefViewer) return;
    const p3 = $('#p3d'); if (p3) bindViewer(pdp, p3);
    const t3 = $('#turn3d'); if (t3) bindViewer(t3.closest('.turn__stage'), t3);
    const s3 = $('#show3d');
    if (s3 && show) {
      const v = window.SadefViewer.single(s3, show.id, { rim: show.rim, pad: 1.3, onReady: () => v && v.preload(show.ids) });
      show.v = v;
    }
  }
  if (document.readyState === 'complete' || document.readyState === 'interactive' && window.SadefViewer) init3d();
  else document.addEventListener('DOMContentLoaded', init3d);
})();
