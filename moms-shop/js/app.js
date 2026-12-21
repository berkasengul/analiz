/* ==========================================================
   SADEF GIDA — site davranışları
   sepet (localStorage → Shopify ödeme), arama, mağaza filtreleri,
   ürün sayfası (3D / galeri / adet), anasayfa vitrini, kartlarda 3D çevirme
   ========================================================== */
(() => {
  'use strict';
  const D = window.SADEF_DATA || { products: [] };
  const BASE = document.documentElement.dataset.base || '';
  const SHOP = D.shop || ''; // boşsa demo: ödeme adımı henüz bağlı değil
  const FREE = D.freeShip || 0; // marka.FREE_SHIP; 0: ücretsiz kargo eşiği yok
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
  const KEY = D.cartKey || 'site-cart-v1';
  let cart = [];
  const loadCart = () => {
    try { cart = JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { cart = []; }
    cart = cart.filter((l) => byId[l.id] && byId[l.id].av !== false && l.q > 0);
  };
  const saveCart = () => { try { localStorage.setItem(KEY, JSON.stringify(cart)); } catch (e) { /* gizli sekme */ } renderCart(); };
  function addToCart(id, q = 1, open = false) {
    const p = byId[id]; if (!p) return;
    if (!p.av) { toast(`<b>${esc(p.t)}</b> şu an tükendi. Stoğa girince haber almak için: <a href="tel:+902328642200">0232 864 22 00</a>`); return; }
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
    const ship = $('[data-ship]', cartEl);
    if (!FREE) ship.hidden = true;
    const left = FREE - total;
    ship.classList.toggle('is-free', left <= 0);
    $('[data-ship-text]', cartEl).innerHTML = left <= 0 ? '<b>Kargonuz ücretsiz!</b> Siparişiniz özenle paketlenip gönderilir.'
      : `Ücretsiz kargo için <b>${fmt(left)}</b> daha ekleyin.`;
    $('[data-ship-bar]', cartEl).style.width = Math.min(100, (total / FREE) * 100) + '%';
    if (SHOP) $('[data-checkout]', cartEl).href = n ? `${SHOP}/cart/${cart.map((l) => byId[l.id].v + ':' + l.q).join(',')}` : `${SHOP}/cart`;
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

  if (!SHOP) document.addEventListener('click', (e) => {
    const b = e.target.closest('[data-checkout],[data-buynow]'); if (!b) return;
    e.preventDefault();
    const pd = b.matches('[data-buynow]') && b.closest('[data-pid]');
    if (pd) { addToCart(pd.dataset.pid, +($('[data-qty]', pd) || {}).value || 1, true); return; }
    toast('Tasarım önizlemesi: <b>ödeme adımı</b> yayına alınırken bağlanacak.');
  });
  $$('form[data-demo]').forEach((f) => f.addEventListener('submit', (e) => { e.preventDefault(); f.reset(); toast('Teşekkürler! <b>Bülten</b> kaydınız alındı (önizleme).'); }));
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

  /* ---------- mağaza: üstte tek satır kategori düğmeleri, arama, sıralama ---------- */
  function closeFilters() {}
  const shopEl = $('#shop');
  if (shopEl) {
    const grid = $('[data-grid]'), cards = $$('.card', grid), orig = cards.slice();
    const pills = $$('[data-pills] button');
    const labels = {};
    pills.forEach((b) => { labels[b.dataset.f] = $('span', b).textContent; });
    const params = new URLSearchParams(location.search);
    const st = { f: '', q: params.get('q') || '', sort: params.get('sort') || '' };
    ['marka', 'c', 'tag'].forEach((k) => { const v = (params.get(k) || '').split(',')[0]; if (v && !st.f && labels[k + ':' + v] !== undefined) st.f = k + ':' + v; });
    const qIn = $('[data-q]'), sortIn = $('[data-sort]');
    const sync = () => {
      pills.forEach((b) => { const on = b.dataset.f === st.f; b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); });
      qIn.value = st.q; sortIn.value = st.sort;
    };
    const title = $('[data-shop-title]');
    function apply(push = true) {
      const words = norm(st.q).split(/\s+/).filter(Boolean);
      const [fk, fv] = st.f ? st.f.split(':') : ['', ''];
      const vis = cards.filter((c) => {
        if (fk === 'marka' && c.dataset.b !== fv) return false;
        if (fk === 'c' && !c.dataset.col.split(' ').includes(fv)) return false;
        if (fk === 'tag' && !c.dataset.tg.split(' ').includes(fv)) return false;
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
      grid.classList.remove('is-in'); void grid.offsetWidth; grid.classList.add('is-in');
      $('[data-shop-count]').textContent = vis.length;
      $('[data-empty]').hidden = !!vis.length;
      let tt = 'Tüm ürünler';
      if (st.q) tt = `“${st.q}” için sonuçlar`;
      else if (fk === 'marka') tt = labels[st.f] + ' ürünleri';
      else if (st.f) tt = labels[st.f];
      title.textContent = tt;
      const filtered = st.f || words.length;
      window.SADEF_SHOPLIST = filtered ? vis.map((c) => c.dataset.id) : null;
      document.dispatchEvent(new CustomEvent('shop:list', { detail: window.SADEF_SHOPLIST }));
      if (push) {
        const p = new URLSearchParams();
        if (st.f) p.set(fk, fv);
        if (st.q) p.set('q', st.q); if (st.sort) p.set('sort', st.sort);
        history.replaceState(null, '', location.pathname + (p.toString() ? '?' + p : '') + location.hash);
      }
      document.title = (tt === 'Tüm ürünler' ? 'Mağaza' : tt) + ' | ' + (D.site || '');
    }
    pills.forEach((b) => b.addEventListener('click', () => { st.f = b.dataset.f; sync(); apply(); }));
    let qt = 0;
    qIn.addEventListener('input', () => { clearTimeout(qt); qt = setTimeout(() => { st.q = qIn.value.trim(); apply(); }, 160); });
    sortIn.addEventListener('change', () => { st.sort = sortIn.value; apply(); });
    shopEl.addEventListener('click', (e) => { if (e.target.closest('[data-clear]')) { st.f = ''; st.q = ''; sync(); apply(); } });
    sync(); apply(false);
  }

  /* ---------- 3D görüntüleyici bağlama ---------- */
  function bindViewer(scope, el, id) {
    if (!el || !window.SadefViewer) return null;
    const v = window.SadefViewer.single(el, id || el.dataset.id, { pad: 1.18 });
    const btns = $$('[data-face]', scope);
    if (!v) return null;
    btns.forEach((b) => b.addEventListener('click', () => { v[b.dataset.face](); if (b.dataset.face !== 'spin') mark(b.dataset.face); }));
    const mark = (side) => btns.forEach((b) => b.classList.toggle('is-on', b.dataset.face === side));
    new MutationObserver(() => mark(el.dataset.side)).observe(el, { attributes: true, attributeFilter: ['data-side'] });
    const hint = $('[data-hint]', scope);
    if (hint) el.addEventListener('pointerdown', () => { hint.style.opacity = 0; }, { once: true });
    return v;
  }

  /* ---------- ürün sayfası: Genç Anadolu düzeninde sergi ----------
     Oklar, küçük resimler ve kategori düğmeleri sayfayı yenilemeden ürünü değiştirir: paket gidilen
     yöne tam tur döner, arka plan ürünün kendi sahnesine geçer, panel yeniden dolar, adres güncellenir.
     Alttaki açıklama / benzer ürünler bölümü hedef sayfadan çekilip yerine konur. */
  const pdp = $('#pdp');
  let pv = null;                    // 3D görüntüleyici (init3d kurar)
  const PST = window.SADEF_PST;
  if (pdp && PST) {
    const all = PST.items, idx = {};
    all.forEach((x, i) => { idx[x.id] = i; });
    const img = (id, f) => `${BASE}img/p/${id}/${f}.webp`;
    let cur = idx[pdp.dataset.pid] ?? 0, group = 'tum', list = all.map((_, i) => i);
    const L = pdp.dataset.link || '', isShop = 'shop' in pdp.dataset;
    const pad = (n) => String(n).padStart(2, '0');
    const qi = $('[data-qty]', pdp), buyNow = $('[data-buynow]', pdp);
    const setQ = (q) => { q = Math.max(1, Math.min(99, q | 0 || 1)); qi.value = q; if (SHOP) buyNow.href = `${SHOP}/cart/${all[cur].v}:${q}`; };
    $('[data-qty-dec]', pdp).addEventListener('click', () => setQ(+qi.value - 1));
    $('[data-qty-inc]', pdp).addEventListener('click', () => setQ(+qi.value + 1));
    qi.addEventListener('change', () => setQ(+qi.value));
    const thumbs = $$('[data-thumbs] a', pdp), panel = $('[data-panel]', pdp), photo = $('[data-photo]', pdp), gl = $('#p3d', pdp);
    const layers = $$('.pst__bgl', pdp);

    function sideNames() {
      const n = list.length, k = list.indexOf(cur), a = all[list[(k - 1 + n) % n]], b = all[list[(k + 1) % n]];
      const pr = $('[data-prev]', pdp), nx = $('[data-next]', pdp);
      pr.href = `${L}${a.id}.html`; $('b', pr).textContent = a.t; nx.href = `${L}${b.id}.html`; $('b', nx).textContent = b.t;
      $('.pst__side', pdp).hidden = n < 2;
      $('[data-pcount]', pdp).innerHTML = `<b>${pad(k + 1)}</b><span>/ ${pad(n)}</span>`;
      thumbs.forEach((t) => { t.hidden = !list.includes(+t.dataset.i); t.classList.toggle('on', +t.dataset.i === cur); });
      const on = thumbs[cur], box = $('[data-thumbs]', pdp);
      if (on && !on.hidden) box.scrollTo({ top: on.offsetTop - box.clientHeight / 2 + on.offsetHeight / 2, left: on.offsetLeft - box.clientWidth / 2 + on.offsetWidth / 2, behavior: 'smooth' });
    }
    function fill(x) {
      pdp.dataset.pid = x.id;
      pdp.style.setProperty('--c', x.bgl); pdp.style.setProperty('--cd', x.bgc);
      $('[data-eye]', pdp).textContent = x.eye;
      const nm = $('[data-name]', pdp); nm.textContent = x.t; nm.classList.toggle('long', x.t.length > 26);
      $('[data-lead]', pdp).textContent = x.lead;
      $('[data-facts]', pdp).innerHTML = x.facts.map((a) => `<li>${esc(a)}</li>`).join('');
      $('[data-price]', pdp).innerHTML = `<b>${x.p}</b>` + (x.c ? `<s>${x.c}</s><span class="pst__off">%${x.d} indirim</span>` : '');
      if (isShop) $('[data-more]', pdp).href = `${L}${x.id}.html`;
      $$('[data-add]', pdp).forEach((b) => { b.dataset.add = x.id; });
      $('[data-buy]', pdp).hidden = !x.av; $('[data-oos]', pdp).hidden = x.av;
      const cl = $$('.crumbs a', panel), br = cl[cl.length - 1];
      if (br && cl.length > 2) { br.textContent = x.b; br.href = `${BASE}magaza.html?marka=${x.b.toLowerCase().replace(/ /g, '-')}`; }
      setQ(1);
      panel.classList.remove('swap'); void panel.offsetWidth; panel.classList.add('swap');
      if (!isShop) document.title = `${x.t} | ${D.site || ''}`;
    }
    function background(x) {
      const nu = layers.find((l) => !l.classList.contains('is-on')) || layers[0], old = layers.find((l) => l !== nu);
      const im = new Image();
      im.onload = () => { nu.style.backgroundImage = `url(${im.src})`; nu.classList.add('is-on'); if (old) old.classList.remove('is-on'); };
      im.src = img(x.id, 'bg');
    }
    function detail(x) {
      fetch(`${x.id}.html`).then((r) => (r.ok ? r.text() : Promise.reject())).then((html) => {
        if (all[cur].id !== x.id) return;
        // detay birden çok tam ekran bölüme dağılmıştır: her parça kendi yerinde değişir
        const doc = new DOMParser().parseFromString(html, 'text/html');
        $$('[data-detail]', doc).forEach((nd) => {
          const old = $(`[data-detail="${nd.dataset.detail}"]`); if (!old) return;
          const nu = document.importNode(nd, true); old.replaceWith(nu);
          bindCards(nu); bindPin(nu); $$('[data-reveal]', nu).forEach((r) => r.classList.add('in'));
        });
        bindSticky();
      }).catch(() => {});
    }
    function jump(k) {
      const x = all[k]; cur = k; fill(x); background(x); sideNames();
      pdp.classList.toggle('is-photo', !x.d3); photo.hidden = x.d3;
      gl.dataset.id = x.d3 ? x.id : '';
      const fb = $('.v3d__fbimg', gl); if (fb && x.d3) fb.src = img(x.id, 'still');
      if (!x.d3) { photo.src = img(x.id, '0'); photo.alt = x.t; }
    }
    function go(k, dir, push = true) {
      if (k === cur) return;
      const x = all[k], from = all[cur];
      dir = dir || (k > cur ? 1 : -1);
      cur = k; fill(x); background(x); sideNames();
      if (x.d3) {
        pdp.classList.remove('is-photo'); photo.hidden = true;
        if (!pv && window.SadefViewer) pv = bindViewer(pdp, gl, x.id);
        else if (pv) { if (from.d3) pv.flip(x.id, dir, x.bgl); else pv.load(x.id, x.bgl); }
      } else {
        photo.classList.remove('in'); photo.src = img(x.id, '0'); photo.alt = x.t; photo.hidden = false; void photo.offsetWidth; photo.classList.add('in');
        pdp.classList.add('is-photo');
      }
      if (isShop) return;
      if (push) history.pushState({ pid: x.id }, '', `${x.id}.html`);
      detail(x);
    }
    const step = (d) => { const n = list.length, k = list.indexOf(cur); go(list[((k < 0 ? 0 : k) + d + n) % n], d); };
    $('[data-prev]', pdp).addEventListener('click', (e) => { e.preventDefault(); step(-1); });
    $('[data-next]', pdp).addEventListener('click', (e) => { e.preventDefault(); step(1); });
    thumbs.forEach((t) => {
      t.addEventListener('click', (e) => { e.preventDefault(); go(+t.dataset.i); });
      t.addEventListener('pointerenter', () => { const x = all[+t.dataset.i]; if (pv && x.d3) pv.preload([x.id]); new Image().src = img(x.id, 'bg'); });
    });
    $$('[data-dock] button', pdp).forEach((b) => b.addEventListener('click', () => {
      group = b.dataset.g;
      $$('[data-dock] button', pdp).forEach((o) => { o.classList.toggle('on', o === b); o.setAttribute('aria-selected', String(o === b)); });
      list = all.map((_, i) => i).filter((i) => group === 'tum' || all[i].g === group);
      if (list.includes(cur)) sideNames(); else go(list[0], 1);
    }));
    addEventListener('keydown', (e) => {
      if (e.target.closest('input, textarea, select') || e.metaKey || e.ctrlKey || e.altKey) return;
      if (pdp.getBoundingClientRect().bottom < 120) return;
      if (e.key === 'ArrowRight') step(1); else if (e.key === 'ArrowLeft') step(-1);
    });
    if (!isShop) {
      addEventListener('popstate', (e) => {
        const id = (e.state && e.state.pid) || decodeURIComponent(location.pathname.split('/').pop().replace('.html', ''));
        if (id in idx) go(idx[id], 0, false);
      });
      history.replaceState({ pid: all[cur].id }, '', location.href);
    } else {
      // Mağaza: listedeki filtre / arama sergiyi de süzer (Fruwy, Melmond menüleri vb.)
      const fromIds = (ids) => {
        const set = new Set(ids);
        const l = all.map((_, i) => i).filter((i) => set.has(all[i].id));
        return l.length ? l : null;
      };
      const useList = (ids, first) => {
        const l = ids ? fromIds(ids) : null;
        group = 'tum';
        $$('[data-dock] button', pdp).forEach((o) => o.classList.toggle('on', !l && o.dataset.g === 'tum'));
        list = l || all.map((_, i) => i);
        if (list.includes(cur)) { sideNames(); return; }
        if (first) jump(list[0]); else go(list[0], 1);
      };
      document.addEventListener('shop:list', (e) => useList(e.detail, false));
      if (window.SADEF_SHOPLIST) useList(window.SADEF_SHOPLIST, true);
    }
    // dokunmatik: sahnenin boş yerinde yatay kaydırma ürünü değiştirir (paketi sürüklemek kanvasta kalır)
    let sx = null;
    const view = $('.pst__view', pdp);
    view.addEventListener('touchstart', (e) => { sx = e.target.closest('canvas') ? null : e.touches[0].clientX; }, { passive: true });
    view.addEventListener('touchend', (e) => { if (sx === null) return; const dx = e.changedTouches[0].clientX - sx; if (Math.abs(dx) > 50) step(dx < 0 ? 1 : -1); sx = null; });
    photo.addEventListener('click', () => openZoom(photo.src, photo.alt));
    sideNames(); setQ(1);
    pdp.classList.add('filled');
  }
  function bindSticky() {
    const sb = $('[data-stickybuy]'), buy = $('[data-buy]');
    if (sb && buy && 'IntersectionObserver' in window) {
      sb.hidden = false;
      new IntersectionObserver(([e]) => sb.classList.toggle('is-on', !e.isIntersecting && e.boundingClientRect.top < 0)).observe(buy);
    }
  }
  if (pdp) bindSticky();
  /* ürün detayı: paketin içindeki meyvenin videosu yalnızca görünürken yüklenir ve oynar */
  function bindPin(root) {
    const vids = $$('video[data-video]', root || document);
    if (!vids.length || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const io = 'IntersectionObserver' in window ? new IntersectionObserver((es) => es.forEach((e) => {
      const v = e.target;
      if (e.isIntersecting) { if (!v.src) v.src = v.dataset.video; v.play().catch(() => {}); } else v.pause();
    }), { threshold: 0.25 }) : null;
    vids.forEach((v) => { if (io) io.observe(v); else { v.src = v.dataset.video; v.play().catch(() => {}); } });
  }
  bindPin();
  document.addEventListener('click', (e) => { const z = e.target.closest('[data-zoom]'); if (z) openZoom(z.dataset.zoom, $('img', z).alt); });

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
  // masaüstü: fare kartın neresindeyse paket o kadar döner (kenarlarda arka yüz); tek paylaşımlı WebGL tuvali
  const hv = () => (canHover && window.SadefViewer && window.SadefViewer.webgl ? window.SadefViewer.hoverer() : null);
  function turnable(host, area, id, slot, fallback) {
    let h = null;
    area.addEventListener('pointerenter', (e) => {
      if (e.pointerType !== 'mouse') return;
      h = hv();
      if (h) h.attach(host, id, slot); else if (fallback) fallback.load();
    });
    area.addEventListener('pointermove', (e) => {
      if (e.pointerType !== 'mouse') return;
      const r = area.getBoundingClientRect(), fx = ((e.clientX - r.left) / r.width) * 2 - 1;
      if (h) h.move(fx * 1.15);
      else if (fallback && fallback.loaded) fallback.set(Math.round(((fx + 1) / 2) * (FR - 1)));
    });
    area.addEventListener('pointerleave', () => { if (h) h.leave(); else if (fallback) fallback.ease(REST); });
  }
  function bindCards(root) {
    $$('.card', root).forEach((c) => {
    const sp = $('.card__spin', c), media = $('.card__media', c); if (!sp) return;
    media.addEventListener('pointerenter', () => {
      const scene = $('.card__scene', c);
      if (scene && scene.dataset.scene) { scene.style.backgroundImage = `url(${scene.dataset.scene})`; delete scene.dataset.scene; }
    });
    if (canHover) turnable(c, media, c.dataset.id, $('.card__turn', c), scrubber(c, sp));
    });
  }
  bindCards(document);
  // kategori kutuları: masaüstünde fareyle çevrilir, dokunmatikte sayfa kaydıkça döner
  const cats = $$('.cat').map((c) => {
    const sp = $('.cat__spin', c); if (!sp) return null;
    const sc = scrubber(c, sp);
    if (canHover) turnable(c, c, c.dataset.id, $('.cat__turn', c), sc);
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

  /* ---------- anasayfa kaideleri: fotoğraftaki kaidelere oturan 3D paketler (karusel) ---------- */
  const podEl = $('[data-podium]');
  let podium = null;
  function initPodium() {
    if (!podEl || !window.SadefViewer) return;
    const spots = $$('[data-spot]', podEl), lbls = $$('[data-lbl]', podEl);
    const HI = JSON.parse(($('[data-hero-items]') || {}).textContent || '[]');
    const C = +podEl.dataset.center || 2, go = $('[data-hero-go]');
    const root = (document.documentElement.dataset.base || '');
    const items = spots.map((a) => ({ id: a.dataset.id, cx: +a.dataset.cx, by: +a.dataset.by, h: +a.dataset.h }));
    let lblT = 0;
    const paint = (order) => {
      spots.forEach((a, k) => {
        const x = HI[order[k]]; if (!x) return;
        a.href = root + 'urun/' + x.id + '.html';
        a.setAttribute('aria-label', k === C ? x.t + ', ürünü incele' : x.t + ' seç');
      });
      const x = HI[order[C]]; if (go && x) go.href = root + 'urun/' + x.id + '.html';
      if (x) { const n = $('[data-hero-go-n]'), pr = $('[data-hero-go-p]'); if (n) n.textContent = x.t; if (pr) pr.textContent = x.p; }
      podEl.classList.add('is-moving');
      clearTimeout(lblT);
      lblT = setTimeout(() => {
        lbls.forEach((l, k) => { const y = HI[order[k]]; if (y) { l.querySelector('b').textContent = y.t; l.querySelector('span').textContent = y.p; } });
        podEl.classList.remove('is-moving');
      }, 560);
      if (x) document.dispatchEvent(new CustomEvent('nm:pick', { detail: { k: x.k, id: x.id } }));
    };
    podium = window.SadefViewer.podium($('[data-gl]', podEl), items, {
      W: +podEl.dataset.w, H: +podEl.dataset.h, horizon: +podEl.dataset.horizon, center: C, rim: podEl.dataset.rim,
      onReady: () => requestAnimationFrame(() => {
        podEl.classList.add('is-3d');
        // 3D olduğunu belli et: ortadaki paket bir tur döner, yörünge ve ipucu birkaç saniye görünür
        setTimeout(() => { podEl.classList.add('is-hint'); podium.spin(C); }, 900);
        setTimeout(() => podEl.classList.remove('is-hint'), 4600);
      }),
      onMove: paint,
    });
    if (!podium) return;
    window.SADEF_PODIUM = podium;   // tools/poster.js afiş görselini buradan alır
    spots.forEach((a, k) => {
      a.addEventListener('pointermove', (e) => {
        if (e.pointerType !== 'mouse') return;
        const r = a.getBoundingClientRect();
        podium.hover(k, (((e.clientX - r.left) / r.width) * 2 - 1) * 1.15);
      });
      a.addEventListener('pointerleave', () => podium.leave(k));
      // yandaki paket önce ortadaki altın kaideye gelir; ortadaki ürün sayfasını açar
      a.addEventListener('click', (e) => { if (k !== C) { e.preventDefault(); podium.select(podium.itemAt(k)); } });
    });
    $$('[data-hero-step]').forEach((b) => b.addEventListener('click', () => podium.step(+b.dataset.heroStep)));
    lbls.forEach((l, k) => l.addEventListener('click', () => { if (k !== C) podium.select(podium.itemAt(k)); }));
    addEventListener('keydown', (e) => {
      if (window.FP && window.FP.i !== 0) return;
      if (/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) return;
      if (e.key === 'ArrowRight') podium.step(1);
      if (e.key === 'ArrowLeft') podium.step(-1);
    });
    // dokunmatik: yatay kaydırma ile meyve değiştir
    let x0 = null, y0 = 0;
    podEl.addEventListener('touchstart', (e) => { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; }, { passive: true });
    podEl.addEventListener('touchend', (e) => {
      if (x0 === null) return;
      const dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0;
      if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy) * 1.2) podium.step(dx < 0 ? 1 : -1);
      x0 = null;
    }, { passive: true });
  }

  /* ---------- 3D: defer edilen three.js yüklendikten sonra ---------- */
  function init3d() {
    if (!window.SadefViewer) return;
    const p3 = $('#p3d'); if (p3 && p3.dataset.id && !pv) pv = bindViewer(pdp, p3);
    const t3 = $('#turn3d'); if (t3) bindViewer(t3.closest('.turn__stage'), t3);
    initPodium();
  }
  if (document.readyState === 'complete' || document.readyState === 'interactive' && window.SadefViewer) init3d();
  else document.addEventListener('DOMContentLoaded', init3d);
})();
