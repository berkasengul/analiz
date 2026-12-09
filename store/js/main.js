import { PRODUCTS, HERO_COUNT, byId, formatPrice, sizeLabel, stockOf } from './products.js';
import { renderModel, modelThumb, loadProductImage } from './garments.js';
import { createStory } from './story.js';
import { createRunway } from './runway.js';
import { createIcons, createFinale, createViewer } from './scenes.js';
import { createBag } from './bag.js';
import { createChat } from './chat.js';
import { paintBackdrop } from './themes.js';
import { placeOrder, normPhone } from './orders.js';
import { SITE } from './config.js';
import { createAccount } from './account.js';
import { createCelebration } from './celebrate.js';
import { renderTale, narrator } from './tale.js';
// Tek dosyalık önizlemede ayrı masal sayfaları yok
if (window.__spinSource) document.querySelectorAll('a[href="masal/"]').forEach((a) => a.remove());

const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const N = PRODUCTS.length;

const store = {
  get(k, d) { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* yok say */ } },
};

let toastTimer;
function toast(msg) {
  const t = $('.toast');
  t.textContent = msg;
  t.classList.add('is-on');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove('is-on'), 2600);
}

const paint = (el, p) => {
  el.style.setProperty('--accent', p.accent);
  el.style.setProperty('--tint', p.tint);
};
const ageRange = (p) => `${p.sizes[0].split('-')[0]}–${p.sizes[p.sizes.length - 1].split('-')[1]} yaş`;

/* ---------- Sinematik hikâye ---------- */
const stage = $('.story');
const story = createStory(stage, PRODUCTS.slice(0, HERO_COUNT), {
  onOpen: (p) => openDetail(p.id),
  // "Masalını oku": ürün sayfası masal kartı açık ve görünür şekilde açılır
  onTale: (p) => {
    openDetail(p.id);
    setTimeout(() => {
      const t = $('.tale');
      if (t.hidden) return;
      t.classList.add('is-open');
      t.querySelector('.tale-more').textContent = 'Kısalt';
      t.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }, 380);
  },
  isBusy: () => !detail.hidden || cartEl.classList.contains('is-open'),
});

/* ---------- Menü, arama ---------- */
$$('[data-scroll]').forEach((a) => a.addEventListener('click', (e) => {
  e.preventDefault();
  window.scrollTo({ top: a.dataset.scroll === 'top' ? 0 : stage.offsetTop, behavior: 'smooth' });
}));
// Mağaza bölümü: harita yalnızca bölüme yaklaşınca yüklenir (sayfa hızını korur)
{
  const map = $('.visit-map iframe');
  if (SITE.address) $('.visit-addr').textContent = `${SITE.address}, ${SITE.city}`;
  else $('.visit-addr').textContent = SITE.city;
  $('.visit-mail').href = `mailto:${SITE.email}`;
  $('.visit-mail').textContent = SITE.email;
  $('.visit-route').href = SITE.mapLink;
  if (SITE.whatsapp) { const w = $('.visit-wa'); w.hidden = false; w.href = `https://wa.me/${SITE.whatsapp}`; }
  new IntersectionObserver((es, o) => {
    if (es.some((e) => e.isIntersecting)) { map.src = SITE.mapEmbed; o.disconnect(); }
  }, { rootMargin: '400px' }).observe(map);
}
// Footer'daki yardım bağlantıları ilgili soruyu açar
$$('[data-faq]').forEach((a) => a.addEventListener('click', () => { const d = document.getElementById(`sss-${a.dataset.faq}`); if (d) d.open = true; }));
// Ürün sayfalarından gelen bağlantı: #urun=KOD ürünü 3D olarak açar
function openFromHash() {
  const m = location.hash.match(/^#urun=([\w-]+)/);
  if (m && byId(m[1])) { openDetail(m[1]); history.replaceState(null, '', location.pathname); }
}
addEventListener('hashchange', openFromHash);
setTimeout(openFromHash, 400);
$$('[data-soon]').forEach((a) => a.addEventListener('click', (e) => { e.preventDefault(); toast('Bu sayfa yakında eklenecek.'); }));
$('.footer-news').addEventListener('submit', (e) => {
  e.preventDefault();
  e.target.reset();
  toast('Teşekkürler! Kaydınız alındı (demo, henüz bir listeye bağlı değil).');
});

/* ---------- 3D ikonlar, koleksiyon sahnesi, final ---------- */
// Aşağıdaki 3D sahneler, kullanıcı onlara yaklaşınca kurulur: açılışta tarayıcı yalnızca vitrine
// çalışır ve ilk model hemen görünür.
const whenNear = (el, fn) => {
  if (!el) return;
  const io = new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) { io.disconnect(); fn(); } }, { rootMargin: '900px 0px' });
  io.observe(el);
};
let lineup = null;
let gridFilter = 'all';
whenNear($('.why'), () => createIcons($('.icons3d'), $$('.why-card')));
whenNear($('[data-rw]'), () => {
  lineup = createRunway($('[data-rw]'), PRODUCTS, {
    room: (id, size) => cart.room(id, size),
    add: (id, size, quiet) => {
      if (!cart.room(id, size) || !cart.add(id, size)) return false;
      if (!quiet) { bumpBadge(); toast(`${byId(id).name} (${sizeLabel(size)}) sepete eklendi.`); }
      return true;
    },
    done: (msg) => { bumpBadge(); toast(msg); },
    filter: (f) => setFilter(f),
    open: (id) => openDetail(id),
  });
  if (gridFilter !== 'all') setFilter(gridFilter);
});
whenNear($('.finale'), () => createFinale($('.finale3d'), PRODUCTS, { onOpen: (p) => openDetail(p.id), price: formatPrice }));
// Ürün detayı görüntüleyicisi: sayfa sakinleşince (ya da ilk ürün açılınca) kurulur
let viewer = null;
function getViewer() {
  if (viewer === null) viewer = makeViewer() || false;
  return viewer || null;
}
setTimeout(() => (window.requestIdleCallback || ((f) => f()))(getViewer), 5000);
const makeViewer = () => createViewer($('.detail-3d'), {
  onFace: (f) => $$('.face-ctl button').forEach((b) => { const on = (b.dataset.face === '1') === (f > 1); b.classList.toggle('is-active', on); b.setAttribute('aria-pressed', on); }),
  onZoom: (z) => {
    $('.zoom-level').textContent = `${z.toFixed(1).replace('.0', '')}×`;
    $('.zoom-in').disabled = z >= 3.15;
    $('.zoom-out').disabled = z <= 1.01;
    $('.zoom-reset').hidden = z <= 1.01;
    $('.detail').classList.toggle('is-zoomed', z > 1.05);
  },
});
$('.zoom-in').addEventListener('click', () => getViewer()?.zoom(1.5));
$$('.face-ctl button').forEach((b) => b.addEventListener('click', () => getViewer()?.turn(b.dataset.face === '1')));
$('.zoom-out').addEventListener('click', () => getViewer()?.zoom(1 / 1.5));
$('.zoom-reset').addEventListener('click', () => getViewer()?.reset());
$$('[data-action="account"]').forEach((b) => b.addEventListener('click', () => account.open()));

const norm = (s) => s.toLocaleLowerCase('tr').replace(/\s+/g, ' ').trim();
$('#product-list').innerHTML = PRODUCTS.map((p) => `<option value="${p.name}">`).join('');
$('.search').addEventListener('submit', (e) => {
  e.preventDefault();
  const q = norm($('#search').value);
  if (!q) return;
  const words = q.split(' ');
  const hit = PRODUCTS.find((p) => {
    const hay = norm(`${p.code} ${p.name} ${p.colorName} ${p.id} ${p.desc}`);
    return words.every((w) => hay.includes(w));
  });
  if (!hit) { toast('Aramanıza uygun pijama bulunamadı.'); return; }
  $('#search').blur();
  // Büyük vitrinde olmayan ürün doğrudan ürün sayfasında açılır
  if (PRODUCTS.indexOf(hit) < HERO_COUNT) story.setProduct(hit.id); else openDetail(hit.id);
});

/* ---------- Koleksiyon ---------- */
function renderGrid(filter = 'all') {
  const list = PRODUCTS.filter((p) => filter === 'all' || p.gender === filter);
  $('.grid').innerHTML = list.map((p) => `
    <button class="card" data-id="${p.id}" style="--accent:${p.accent};--tint:${p.tint}">
      <span class="card-media"><img src="${modelThumb(p, 0.6)}" alt="${p.name} pijama takımı" loading="lazy" width="240" height="504"></span>
      <span class="card-body">
        <small>${p.code}</small>
        <strong>${p.name}</strong>
        <span class="card-foot">
          <span class="price">${formatPrice(p.price)}</span>
          <span class="plus" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></svg></span>
        </span>
      </span>
    </button>`).join('');
}
$('.grid').addEventListener('click', (e) => {
  const c = e.target.closest('.card');
  if (c) openDetail(c.dataset.id);
});
function setFilter(f) {
  $$('.chip').forEach((x) => x.classList.toggle('is-active', x.dataset.filter === f));
  renderGrid(f);
  gridFilter = f;
  const fn = (p) => f === 'all' || p.gender === f;
  fn.key = f;
  lineup?.setFilter(fn);
}
$$('.chip').forEach((c) => c.addEventListener('click', () => setFilter(c.dataset.filter)));
$('[data-goto="all"]').addEventListener('click', () => {
  setFilter('all');
  document.getElementById('koleksiyon').scrollIntoView({ behavior: 'smooth' });
});
renderGrid();

/* ---------- Ürün detayı ---------- */
const detail = $('.detail');
const dCanvas = $('.detail-canvas');
const state = { id: null, view: '3d', size: null, lastFocus: null };

async function drawDetail() {
  const p = byId(state.id);
  const has3d = !!(p.spin || p.model3d || p.views || p.photo);
  const v = getViewer();
  const view = v && has3d ? state.view : 'photo';
  detail.dataset.view = view;
  $('.face-ctl').style.display = p.photo && !p.spin && !p.model3d ? 'none' : ''; // arka görünüş yok
  $('.seg').hidden = true;
  if (view === '3d') { v.show(p); v.start(); return; }
  if (viewer) viewer.stop();
  const img = await loadProductImage(p);
  const src = img || renderModel(p, 'front', 2);
  dCanvas.width = src.width;
  dCanvas.height = src.height;
  dCanvas.getContext('2d').drawImage(src, 0, 0);
  dCanvas.classList.remove('drop');
  void dCanvas.offsetWidth;
  dCanvas.classList.add('drop');
}

function fillDetail() {
  const p = byId(state.id);
  const i = PRODUCTS.indexOf(p);
  paint(detail, p);
  paintBackdrop($('.detail-bg'), p);
  $('.detail-index').textContent = `${i + 1} / ${N}`;
  $('.detail-code').textContent = p.code;
  $('#detail-name').textContent = p.name;
  $('.detail-price').textContent = formatPrice(p.price);
  $('.detail-desc').textContent = p.desc;
  renderTale($('.tale'), p);
  $('.gift-badge').hidden = !p.gift;
  $('.size-note').textContent = state.size ? sizeLabel(state.size) : 'Seçiniz';
  $('.detail-meta').innerHTML = [
    `Renk: ${p.colorName}`,
    `Beden aralığı: ${ageRange(p)}`,
    'Manşetli paçalar, rahat kalıp',
    p.line === 'interlok' ? 'İnterlok kumaş, ribanalı yaka ve paçalar' : 'Yakalı, düğmeli gömlek üst',
    ...(p.gift ? ['Uyku göz bandı hediye'] : []),
  ].map((t) => `<li>${t}</li>`).join('');
  // Katalogdaki tüm yaşlar; stoğu bitenler "Tükendi", az kalanlar "Son n" ile
  $('.sizes').innerHTML = (p.allSizes || p.sizes).map((s) => {
    const n = stockOf(p, s);
    const note = n <= 0 ? '<small>Tükendi</small>' : '';
    return `<button data-size="${s}" class="${s === state.size ? 'is-active' : ''}${n <= 0 ? ' is-out' : ''}" aria-pressed="${s === state.size}"${n <= 0 ? ' disabled aria-disabled="true"' : ''}>${s}${note}</button>`;
  }).join('');
  $$('.seg button').forEach((b) => b.classList.toggle('is-active', b.dataset.view === state.view));
  drawDetail();
}

function openDetail(id) {
  if (detail.hidden) state.lastFocus = document.activeElement;
  Object.assign(state, { id, view: '3d', size: null });
  bag.reset();
  bag.setProduct(byId(state.id));
  fillDetail();
  detail.hidden = false;
  document.body.style.overflow = 'hidden';
  document.documentElement.dataset.modal = '1';
  requestAnimationFrame(() => detail.classList.add('is-open'));
  $('.detail-close').focus({ preventScroll: true });
}
function closeDetail() {
  detail.classList.remove('is-open');
  document.body.style.overflow = '';
  delete document.documentElement.dataset.modal;
  if (viewer) viewer.stop();
  narrator.stop();
  setTimeout(() => { detail.hidden = true; }, 300);
  state.lastFocus?.focus?.({ preventScroll: true });
}
function step(d) {
  const i = PRODUCTS.findIndex((p) => p.id === state.id);
  Object.assign(state, { id: PRODUCTS[(i + d + N) % N].id, size: null });
  bag.reset();
  bag.setProduct(byId(state.id));
  fillDetail();
}

$('.detail-close').addEventListener('click', closeDetail);
$('.detail .prev').addEventListener('click', () => step(-1));
$('.detail .next').addEventListener('click', () => step(1));
$$('.seg button').forEach((b) => b.addEventListener('click', () => {
  state.view = b.dataset.view;
  $$('.seg button').forEach((x) => x.classList.toggle('is-active', x === b));
  drawDetail();
}));
$('.sizes').addEventListener('click', (e) => {
  const b = e.target.closest('button');
  if (!b || b.disabled) return;
  state.size = b.dataset.size;
  { const n = stockOf(byId(state.id), state.size); $('.size-note').textContent = `${sizeLabel(state.size)} · ${n <= 2 ? `son ${n} adet` : 'stokta'}`; }
  $$('.sizes button').forEach((x) => {
    x.classList.toggle('is-active', x === b);
    x.setAttribute('aria-pressed', x === b);
  });
});
function needSize() {
  const s = $('.sizes');
  s.classList.remove('shake');
  void s.offsetWidth;
  s.classList.add('shake');
  toast('Önce yaş / beden seçin.');
}
function bumpBadge() {
  const b = $('.badge');
  b.classList.remove('bump');
  void b.offsetWidth;
  b.classList.add('bump');
}
// "Çantaya at": tutamacı aşağı kaydırınca model çantaya düşer ve ürün sepete eklenir
const bag = createBag($('.detail-media'), $('.detail-3d'), {
  canStart: () => !!state.size && cart.room(state.id, state.size),
  onNeedSize: needSize,
  onComplete: () => {
    const p = byId(state.id);
    cart.add(state.id, state.size);
    bumpBadge();
    // Satışa yönlendirme: sepet özeti ve aynı gruptan iki öneri
    const pool = PRODUCTS.filter((x) => x.id !== p.id && x.gender === p.gender);
    const at = PRODUCTS.indexOf(p);
    const picks = pool.sort((a, b) => ((PRODUCTS.indexOf(a) - at + N) % N) - ((PRODUCTS.indexOf(b) - at + N) % N)).slice(0, 2)
      .map((x) => ({ id: x.id, name: x.name, price: formatPrice(x.price), img: x.image }));
    return { text: `${p.name} · ${sizeLabel(state.size)} · ${formatPrice(p.price)}`, count: cart.count(), total: formatPrice(cart.grand()), picks };
  },
  onPick: (id) => openDetail(id),
  onCheckout: () => { closeDetail(); startCheckout(); },
});
$('.add').addEventListener('click', () => {
  if (!state.size) { needSize(); return; }
  if (!cart.room(state.id, state.size)) return;
  if (detail.dataset.view === '3d') { bag.play(); return; }
  cart.add(state.id, state.size);
  flyToCart(dCanvas, byId(state.id));
  toast(`${byId(state.id).name} (${sizeLabel(state.size)}) sepete eklendi.`);
});

addEventListener('keydown', (e) => {
  if (!detail.hidden) {
    if (e.key === 'Escape') closeDetail();
    if (e.key === 'ArrowRight') step(1);
    if (e.key === 'ArrowLeft') step(-1);
  } else if (cartEl.classList.contains('is-open')) {
    if (e.key === 'Escape') toggleCart(false);
  } else if (e.target === document.body && (e.key === 'ArrowRight' || e.key === 'ArrowLeft')) {
    story.next(e.key === 'ArrowRight' ? 1 : -1);
  }
});

function flyToCart(fromEl, p) {
  const target = $('.cart-btn').getBoundingClientRect();
  const r = fromEl.getBoundingClientRect();
  const img = document.createElement('img');
  img.src = modelThumb(p, 0.4);
  img.className = 'fly';
  const w = r.width * 0.55;
  const h = r.height * 0.55;
  const x0 = r.left + (r.width - w) / 2;
  const y0 = r.top + (r.height - h) / 2;
  Object.assign(img.style, { left: `${x0}px`, top: `${y0}px`, width: `${w}px`, height: `${h}px` });
  document.body.append(img);
  const dx = target.left + target.width / 2 - (x0 + w / 2);
  const dy = target.top + target.height / 2 - (y0 + h / 2);
  const anim = img.animate([
    { transform: 'translate(0,0) scale(1) rotate(0)', opacity: 1 },
    { transform: `translate(${dx * 0.5}px, ${dy * 0.3 - 90}px) scale(.45) rotate(-10deg)`, offset: 0.55 },
    { transform: `translate(${dx}px, ${dy}px) scale(.05) rotate(10deg)`, opacity: 0.5 },
  ], { duration: 900, easing: 'cubic-bezier(.5,0,.3,1)' });
  anim.onfinish = () => {
    img.remove();
    const b = $('.badge');
    b.classList.remove('bump');
    void b.offsetWidth;
    b.classList.add('bump');
  };
}

// Siparişi tamamla: sepet panelinde teslimat formunu açar (asistan yalnızca kullanıcı isterse açılır)
function startCheckout() {
  toggleCart(true);
  if (cart.count()) setCartStep('form');
}

const celebration = createCelebration({ formatPrice });
/* ---------- Üyelik ---------- */
// eslint-disable-next-line prefer-const
let account = null;
/* ---------- Sepet ---------- */
const cartEl = $('.cart');
const scrim = $('.scrim');

const cart = {
  items: store.get('sesa-cart', []).filter((it) => byId(it.id) && stockOf(byId(it.id), it.size) > 0),
  save() { store.set('sesa-cart', this.items); this.render(); },
  // Stoktan fazlası sepete girmez
  room(id, size) {
    const max = stockOf(byId(id), size);
    const f = this.items.find((x) => x.id === id && x.size === size);
    if ((f ? f.qty : 0) < max) return true;
    toast(max ? `Bu yaşta stokta ${max} adet var, hepsi sepetinizde.` : 'Bu yaş tükendi.');
    return false;
  },
  add(id, size) {
    const max = stockOf(byId(id), size);
    const f = this.items.find((x) => x.id === id && x.size === size);
    if ((f ? f.qty : 0) >= max) { toast(max ? `Bu yaşta stokta ${max} adet var.` : 'Bu yaş tükendi.'); return false; }
    if (f) f.qty += 1; else this.items.push({ id, size, qty: 1 });
    this.save();
    return true;
  },
  setQty(i, q) {
    const x = this.items[i];
    const max = stockOf(byId(x.id), x.size);
    if (q > max) toast(`Bu yaşta stokta ${max} adet var.`);
    if (q <= 0) this.items.splice(i, 1); else x.qty = Math.min(q, max);
    this.save();
  },
  clear() { this.items = []; this.save(); },
  count() { return this.items.reduce((n, x) => n + x.qty, 0); },
  // Üye indirimi ve ödenecek toplam
  discount() { return account ? account.discount(this.total()) : 0; },
  grand() { return this.total() - this.discount(); },
  total() { return this.items.reduce((n, x) => n + x.qty * byId(x.id).price, 0); },
  render() {
    const n = this.count();
    const badge = $('.badge');
    badge.hidden = n === 0;
    badge.textContent = n;
    $('.cart-count').textContent = n;
    $('.cart-sub').textContent = formatPrice(this.total());
    const disc = this.discount();
    $('.cart-disc').hidden = !disc;
    $('.cart-grand').hidden = !disc;
    $('.cart-disc-v').textContent = `−${formatPrice(disc)}`;
    $('.cart-grand-v').textContent = formatPrice(this.grand());
    // Üyelik teşviki: üye değilse indirimi göster, üyeyse eşiğe kalan tutarı söyle
    const perk = $('.cart-perk');
    const md = SITE.memberDiscount;
    const member = account?.user;
    if (n && !member) { perk.hidden = false; perk.innerHTML = this.total() >= md.min ? `<b>Üye olun, ${formatPrice(md.amount)} hemen düşsün</b> →` : `Üyelere ${formatPrice(md.min)} ve üzeri alışverişte <b>${formatPrice(md.amount)} indirim</b> →`; }
    else if (n && member && !disc) { perk.hidden = false; perk.innerHTML = `${formatPrice(md.min - this.total())} daha ekleyin, <b>${formatPrice(md.amount)} üye indirimi</b> açılsın`; }
    else perk.hidden = true;
    $('.checkout').disabled = n === 0;
    $('.cart-items').innerHTML = this.items.length
      ? this.items.map((x, i) => {
        const p = byId(x.id);
        return `<div class="line" style="--tint:${p.tint}">
          <img src="${modelThumb(p, 0.4)}" alt="">
          <div>
            <h3>${p.name}</h3>
            <p>${p.code} · ${sizeLabel(x.size)}</p>
            <span class="qty"><button data-i="${i}" data-d="-1" aria-label="Azalt">−</button><span>${x.qty}</span><button data-i="${i}" data-d="1" aria-label="Arttır">+</button></span>
            <button class="remove" data-i="${i}" aria-label="Kaldır"><svg viewBox="0 0 24 24"><path d="M5 7h14M10 7V5h4v2M7 7l1 12h8l1-12"/></svg></button>
          </div>
          <span class="total">${formatPrice(p.price * x.qty)}</span>
        </div>`;
      }).join('')
      : '<p class="cart-empty">Sepetiniz şimdilik boş.<br>Vitrinden bir pijama seçin.</p>';
  },
};

function toggleCart(open) {
  cartEl.classList.toggle('is-open', open);
  cartEl.setAttribute('aria-hidden', String(!open));
  if (open) document.documentElement.dataset.modal = '1';
  else if (detail.hidden) delete document.documentElement.dataset.modal;
  if (open) {
    scrim.hidden = false;
    requestAnimationFrame(() => scrim.classList.add('is-open'));
    $('.cart-close').focus({ preventScroll: true });
  } else {
    scrim.classList.remove('is-open');
    setTimeout(() => { scrim.hidden = true; if (cartStep !== 'form') setCartStep('list'); }, 300);
  }
}
$('.cart-btn').addEventListener('click', () => toggleCart(true));
$('.cart-close').addEventListener('click', () => toggleCart(false));
scrim.addEventListener('click', () => toggleCart(false));
$('.cart-items').addEventListener('click', (e) => {
  const b = e.target.closest('button');
  if (!b) return;
  const i = Number(b.dataset.i);
  if (b.classList.contains('remove')) cart.setQty(i, 0);
  else cart.setQty(i, cart.items[i].qty + Number(b.dataset.d));
});
// Sohbet asistanı: yalnızca kullanıcı sağ alttaki düğmeye bastığında açılır
createChat({ products: PRODUCTS, cart, openDetail, formatPrice, sizeLabel, current: () => (detail.hidden ? null : byId(state.id)) });

/* ---------- Sepette sipariş: sepet → teslimat formu → onay ---------- */
const co = $('.co');
const coDone = $('.co-done');
let cartStep = 'list';
function setCartStep(step) {
  cartStep = step;
  $('.cart-items').hidden = step !== 'list';
  co.hidden = step !== 'form';
  coDone.hidden = step !== 'done';
  $('.cart-foot').hidden = step === 'done';
  const btn = $('.checkout');
  btn.textContent = step === 'form' ? 'Siparişi Onayla' : 'Siparişi Tamamla';
  const over = cart.total() >= SITE.freeShippingOver;
  $('.cart-ship').textContent = step === 'form'
    ? (over ? 'Kargo ücretsiz.' : `${formatPrice(SITE.freeShippingOver - cart.total())} daha ekleyin, kargo ücretsiz olsun.`)
    : 'Kargo ödeme adımında hesaplanır.';
  if (step === 'form') {
    // Sipariş özeti: küçük görseller, adet ve toplam
    const items = cart.items.map((x) => ({ x, p: byId(x.id) }));
    $('.co-sum').innerHTML = `<div class="co-thumbs">${items.slice(0, 4).map(({ x, p }) => `<span style="--t:${p.tint}"><img src="${p.image}" alt=""><b>${x.qty}</b></span>`).join('')}${items.length > 4 ? `<span class="more">+${items.length - 4}</span>` : ''}</div>
      <div class="co-sum-t"><small>${cart.count()} ürün${cart.discount() ? ` · <s>${formatPrice(cart.total())}</s>` : ''}</small><b>${formatPrice(cart.grand())}</b>${cart.discount() ? `<em>Üye indirimi −${formatPrice(cart.discount())}</em>` : ''}</div>`;
    // Üyenin bilgileriyle formu doldur (boş alanlara)
    const u = account?.user;
    if (u) for (const k of ['name', 'phone', 'city', 'address']) if (u[k] && !co.elements[k].value) co.elements[k].value = u[k];
    $('.co-ship-b').textContent = over ? 'Kargo ücretsiz' : `${formatPrice(SITE.freeShippingOver)}+ ücretsiz kargo`;
    $('.co-err').textContent = '';
    setTimeout(() => co.elements.name.focus({ preventScroll: true }), 350);
  }
}
$('.co-back').addEventListener('click', () => setCartStep('list'));
$('.co-close').addEventListener('click', () => { setCartStep('list'); toggleCart(false); });
async function submitOrder() {
  const f = co.elements;
  const c = { name: f.name.value.trim(), phone: normPhone(f.phone.value), city: f.city.value.trim(), address: f.address.value.trim(), payment: co.querySelector('[name=pay]:checked')?.value || '', note: f.note.value.trim() };
  const bad = (el, msg) => { $('.co-err').textContent = msg; el.focus(); el.setAttribute('aria-invalid', 'true'); return false; };
  [...co.querySelectorAll('[aria-invalid]')].forEach((el) => el.removeAttribute('aria-invalid'));
  if (c.name.split(/\s+/).length < 2) return bad(f.name, 'Lütfen ad ve soyadınızı yazın.');
  if (!c.phone) return bad(f.phone, 'Telefon numarası 05 ile başlayan 11 hane olmalı.');
  if (c.city.length < 3) return bad(f.city, 'İl ve ilçe yazın.');
  if (c.address.length < 10) return bad(f.address, 'Kargonun ulaşabilmesi için adresi ayrıntılı yazın.');
  const btn = $('.checkout');
  btn.disabled = true;
  const lines = cart.items.map((x) => { const p = byId(x.id); return { id: p.id, name: p.name, size: x.size, qty: x.qty, price: p.price }; });
  if (account?.user) c.email = account.user.email;
  const boys = lines.filter((x) => byId(x.id).gender === 'erkek').reduce((n, x) => n + x.qty, 0);
  const gender = boys * 2 > lines.reduce((n, x) => n + x.qty, 0) ? 'erkek' : 'kiz';
  const thumbs = lines.map((x) => byId(x.id).image);
  btn.textContent = 'Gönderiliyor…';
  const { order, sent, configured, preview } = await placeOrder(c, lines, formatPrice, cart.discount());
  btn.disabled = false;
  btn.textContent = 'Siparişi Onayla';
  if (configured && !sent) {
    // Bağlantı sorunu: sepet ve form korunur, müşteri tekrar dener
    $('.co-err').textContent = 'Sipariş gönderilemedi. İnternet bağlantınızı kontrol edip tekrar deneyin.';
    return;
  }
  cart.clear();
  co.reset();
  setCartStep('list');
  // Kutlama: sepet kapanır, el çantayı kameraya uzatır
  toggleCart(false);
  setTimeout(() => celebration.show({ order, phone: c.phone, name: c.name, gender, thumbs }), 250);
  if (preview) setTimeout(() => toast('Önizleme modu: bu deneme siparişi tabloya iletilmedi. Yayındaki sitede siparişler doğrudan düşer.'), 4000);
}
$('.checkout').addEventListener('click', () => { if (cartStep === 'form') submitOrder(); else if (cart.count()) setCartStep('form'); });
co.addEventListener('submit', (e) => { e.preventDefault(); submitOrder(); });
account = createAccount({ formatPrice, toast, normPhone, onChange: (u) => {
  cart.render();
  if (cartStep === 'form') setCartStep('form');
  $$('[data-action="account"]').forEach((b) => { b.classList.toggle('is-member', !!u); b.setAttribute('aria-label', u ? `Hesabım (${u.name})` : 'Giriş yap / Üye ol'); });
} });
$('.cart-perk').addEventListener('click', () => account.open(account.user ? 'me' : 'register'));
if (account.user) $$('[data-action="account"]').forEach((b) => b.classList.add('is-member'));
cart.render();

$('.year').textContent = new Date().getFullYear();
