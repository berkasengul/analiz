// Yönlendirme (#/...), dil, ürün listeleri, menü ve küçük etkileşimler.
(function () {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const URUN = window.ME_URUNLER || [];
  const EN = window.ME_EN || {};
  const KAT = ['turk', 'filtre', 'espresso', 'cekirdek', 'aksesuar', 'kitap'];
  const KAT_TR = { all: 'Tümü', turk: 'Türk Kahvesi', filtre: 'Filtre Kahve', espresso: 'Espresso', cekirdek: 'Çekirdek Kahve', aksesuar: 'Aksesuar', kitap: 'Kitap' };
  const STORE = 'https://online.mehmetefendi.com/';

  /* ---------- dil ---------- */
  let lang = localStorage.getItem('me-lang') || 'tr';
  const trText = new Map();
  $$('[data-i18n]').forEach(el => trText.set(el, el.innerHTML));
  const t = (k, tr) => (lang === 'en' && EN[k]) ? EN[k] : tr;
  function applyLang() {
    document.documentElement.lang = lang;
    $$('[data-i18n]').forEach(el => {
      if (!trText.has(el)) trText.set(el, el.innerHTML);
      const k = el.dataset.i18n;
      el.innerHTML = (lang === 'en' && EN[k]) ? EN[k] : trText.get(el);
    });
    $$('.lang button').forEach(b => b.classList.toggle('is-on', b.dataset.lang === lang));
    const ld = $('#filmLoad'); if (ld && ld.dataset.state !== 'done') ld.textContent = t('load', 'Film yükleniyor');
    renderAll();
    document.dispatchEvent(new CustomEvent('me:lang', { detail: lang }));
  }
  $$('.lang button').forEach(b => b.addEventListener('click', () => { lang = b.dataset.lang; localStorage.setItem('me-lang', lang); applyLang(); }));
  window.ME_t = t;

  /* ---------- ürünler ---------- */
  const fmt = n => n.toLocaleString('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' TL';
  const katAd = k => t('k.' + k, KAT_TR[k]);
  const ok = '<svg viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.3"><path d="M3 11 11 3M5 3h6v6"/></svg>';
  const cube = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.2"><path d="M8 1.5 14 5v6l-6 3.5L2 11V5z"/><path d="M2 5l6 3.5L14 5M8 8.5V14.5"/></svg>';
  function card(u) {
    const free = u.fiyat >= 500 ? `<span class="card__tag">${t('tag.free', 'Ücretsiz kargo')}</span>` : '';
    return `<article class="card">
      <div class="card__img"><a class="card__pic" href="${u.url}" target="_blank" rel="noopener">${free}<img src="${u.img}" alt="${u.ad}" loading="lazy"></a>
      <a class="card__3d" href="#/incele?u=${u.id}" aria-label="${u.ad}: 3D">${cube}<span>${t('c.3d', '3D')}</span></a></div>
      <div class="card__body"><div class="card__cat">${katAd(u.kat)}</div><h3 class="card__name">${u.ad}</h3>
      <div class="card__foot"><span class="card__price">${fmt(u.fiyat)}</span><a class="card__buy" href="${u.url}" target="_blank" rel="noopener">${t('view', 'Satın al')} ${ok}</a></div></div></article>`;
  }
  window.ME_katAd = k => katAd(k);
  let filtre = 'all';
  function renderGrid() {
    const fl = $('#filters'); if (!fl) return;
    const counts = { all: URUN.length }; KAT.forEach(k => counts[k] = URUN.filter(u => u.kat === k).length);
    fl.innerHTML = ['all', ...KAT].map(k => `<button data-k="${k}" class="${k === filtre ? 'is-on' : ''}">${k === 'all' ? t('k.all', KAT_TR.all) : katAd(k)}<span>${counts[k]}</span></button>`).join('');
    $$('button', fl).forEach(b => b.addEventListener('click', () => { location.hash = '#/urunler' + (b.dataset.k === 'all' ? '' : '?k=' + b.dataset.k); }));
    const list = filtre === 'all' ? URUN : URUN.filter(u => u.kat === filtre);
    $('#grid').innerHTML = list.map(card).join('');
    const ids = list.map(u => u.id);
    if (String(ids) !== String(window.ME_LIST)) { window.ME_LIST = ids; document.dispatchEvent(new CustomEvent('me:list', { detail: ids })); }
  }
  function renderRails() {
    const turk = URUN.filter(u => u.kat === 'turk');
    ['#railTurk', '#railTurk2'].forEach(s => { const el = $(s); if (el) el.innerHTML = turk.map(card).join(''); });
    const sz = $('#sizes');
    if (sz) {
      const pick = ['turk-kahvesi-12x6g', 'turk-kahvesi-5x100g', 'turk-kahvesi-250g', 'turk-kahvesi-500g', 'kafeinsiz-turk-kahvesi-50g', 'turk-kahvesi-120x6g'];
      sz.innerHTML = pick.map(id => URUN.find(u => u.id === id)).filter(Boolean)
        .map(u => `<a href="${u.url}" target="_blank" rel="noopener"><b>${u.ad.replace('Türk Kahvesi ', '').replace(' Türk Kahvesi', '')}</b><span>${fmt(u.fiyat)}</span></a>`).join('');
    }
  }
  function renderAll() { renderGrid(); renderRails(); observeReveal(); }

  /* ---------- görünürken beliren öğeler ---------- */
  const io = 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' }) : null;
  function observeReveal() { $$('.reveal:not(.is-in)').forEach(el => io ? io.observe(el) : el.classList.add('is-in')); }

  /* ---------- kart fotoğraflarında hafif 3D eğim ---------- */
  if (matchMedia('(hover:hover)').matches) {
    document.addEventListener('pointermove', e => {
      const im = e.target.closest && e.target.closest('.card__img');
      if (!im) return;
      const r = im.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5;
      im.style.setProperty('--rx', (-y * 9).toFixed(2) + 'deg'); im.style.setProperty('--ry', (x * 11).toFixed(2) + 'deg');
      im.style.setProperty('--gx', ((x + 0.5) * 100).toFixed(1) + '%'); im.style.setProperty('--gy', ((y + 0.5) * 100).toFixed(1) + '%');
    }, { passive: true });
    document.addEventListener('pointerout', e => {
      const im = e.target.closest && e.target.closest('.card__img');
      if (im && !im.contains(e.relatedTarget)) { im.style.setProperty('--rx', '0deg'); im.style.setProperty('--ry', '0deg'); }
    });
  }

  /* ---------- yönlendirme ---------- */
  const PAGES = $$('.page').map(p => p.dataset.page);
  let current = null;
  function route() {
    const raw = location.hash.replace(/^#\/?/, '');
    const [path, qs] = raw.split('?');
    const page = PAGES.includes(path) ? path : 'home';
    const q = new URLSearchParams(qs || '');
    if (page === 'urunler') { filtre = KAT.includes(q.get('k')) ? q.get('k') : 'all'; renderGrid(); }
    if (page !== current) {
      $$('.page').forEach(p => p.classList.toggle('is-on', p.dataset.page === page));
      window.scrollTo(0, 0);
      current = page;
      document.body.dataset.page = page;
      document.dispatchEvent(new CustomEvent('me:page', { detail: page }));
    }
    $$('.nav__links a').forEach(a => a.classList.toggle('is-on', a.getAttribute('href') === '#/' + path.split('?')[0] && path !== ''));
    document.body.classList.remove('menu-open');
    observeReveal(); onScroll();
  }
  window.addEventListener('hashchange', route);

  /* ---------- menü ---------- */
  const nav = $('#nav');
  function onScroll() {
    let solid = true;
    if (current === 'incele') solid = false;
    else if (current === 'home') solid = window.scrollY > ($('#film').offsetHeight - window.innerHeight - 2);
    else solid = window.scrollY > 40;
    nav.classList.toggle('is-solid', solid);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  $('#burger').addEventListener('click', () => document.body.classList.toggle('menu-open'));
  $$('#drawer a').forEach(a => a.addEventListener('click', () => document.body.classList.remove('menu-open')));

  /* ---------- form ---------- */
  const form = $('#form');
  form && form.addEventListener('submit', e => { e.preventDefault(); $('#formOk').style.display = 'block'; form.querySelector('button').disabled = true; });

  applyLang();
  route();
  // dış bağlantılar için mağaza ana adresi
  window.ME_STORE = STORE;
})();
