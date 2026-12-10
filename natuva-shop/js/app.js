/* NATUVA — ortak: sepet, menü, bildirim, formlar */
window.NAT = (() => {
  'use strict';
  const D = window.NATUVA_DATA;
  const BASE = document.documentElement.dataset.base || '';
  const BY = Object.fromEntries(D.items.map((i) => [i.id, i]));
  const KEY = 'natuva-cart-v1';
  const FREE = 2500;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const tl = (v) => v.toLocaleString('tr-TR', { minimumFractionDigits: v % 1 ? 2 : 0, maximumFractionDigits: 2 }) + ' TL';

  let cart = [];
  try { cart = JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { cart = []; }
  cart = cart.filter((c) => BY[c.id]);
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(cart)); } catch (e) { /* gizli mod */ } };

  const drawer = $('[data-cart]');
  function render() {
    const n = cart.reduce((a, c) => a + c.q, 0);
    const total = cart.reduce((a, c) => a + c.q * BY[c.id].price, 0);
    $$('[data-cart-count]').forEach((b) => { b.textContent = n; b.classList.toggle('has', n > 0); });
    if (!drawer) return;
    $('[data-cart-total]', drawer).textContent = tl(total);
    const left = FREE - total;
    $('[data-ship]', drawer).innerHTML = (left > 0 ? `Ücretsiz kargoya <b>${tl(left)}</b> kaldı` : '<b>Kargo ücretsiz!</b>') + `<i><b style="width:${Math.min(100, total / FREE * 100)}%"></b></i>`;
    const list = $('[data-cart-list]', drawer);
    list.innerHTML = cart.length ? cart.map((c) => {
      const p = BY[c.id];
      const img = p.still || p.photos[0].s;
      return `<div class="ci"><img src="${BASE}${img}" alt=""><div><h4>${p.name}</h4><div class="qty"><button data-cq="${c.id}" data-d="-1" aria-label="Azalt">−</button><span>${c.q}</span><button data-cq="${c.id}" data-d="1" aria-label="Arttır">+</button></div></div><b>${tl(p.price * c.q)}</b></div>`;
    }).join('') : '<p class="cart__empty">Sepetiniz şimdilik boş.<br>Kokulu üzümle doldurmaya ne dersiniz?</p>';
  }
  function add(id, q = 1) {
    const p = BY[id]; if (!p) return;
    const c = cart.find((x) => x.id === id);
    if (c) c.q += q; else cart.push({ id, q });
    save(); render();
    toast(`${p.name} sepete eklendi`);
    $$('.hdr__cart').forEach((b) => { b.classList.remove('bump'); void b.offsetWidth; b.classList.add('bump'); });
  }
  function open(v = true) {
    if (!drawer) return;
    drawer.classList.toggle('is-open', v);
    drawer.setAttribute('aria-hidden', v ? 'false' : 'true');
    if (v) $('.cart__top button', drawer).focus();
  }
  let tT = 0;
  function toast(msg) {
    const t = $('[data-toast]'); if (!t) return;
    t.textContent = msg; t.classList.add('is-on');
    clearTimeout(tT); tT = setTimeout(() => t.classList.remove('is-on'), 2600);
  }

  document.addEventListener('click', (e) => {
    const a = e.target.closest('[data-add]');
    if (a) {
      e.preventDefault();
      let q = 1;
      if (a.hasAttribute('data-add-qty')) { const inp = $('[data-qty] input'); q = Math.max(1, parseInt(inp && inp.value, 10) || 1); }
      add(a.dataset.add, q);
      return;
    }
    const cq = e.target.closest('[data-cq]');
    if (cq) {
      const c = cart.find((x) => x.id === cq.dataset.cq);
      if (c) { c.q += +cq.dataset.d; if (c.q <= 0) cart = cart.filter((x) => x !== c); save(); render(); }
      return;
    }
    if (e.target.closest('[data-cart-open]')) { open(true); return; }
    if (e.target.closest('[data-cart-close]')) { open(false); return; }
    if (e.target.closest('[data-checkout]')) {
      if (!cart.length) { toast('Sepetiniz boş'); return; }
      toast('Bu bir tasarım önizlemesi — ödeme adımı canlı sitede bağlanacak.');
      return;
    }
    if (e.target.closest('[data-menu]')) { document.body.classList.toggle('menu-open'); return; }
    const q = e.target.closest('[data-qty] button');
    if (q) { const inp = q.parentNode.querySelector('input'); inp.value = Math.max(1, (parseInt(inp.value, 10) || 1) + +q.dataset.q); }
  });
  addEventListener('keydown', (e) => { if (e.key === 'Escape') { open(false); document.body.classList.remove('menu-open'); } });
  $$('[data-news]').forEach((f) => f.addEventListener('submit', (e) => { e.preventDefault(); f.reset(); toast('Teşekkürler! İndirim kodunuz e-postanıza gönderilecek.'); }));
  $$('[data-contact]').forEach((f) => f.addEventListener('submit', (e) => { e.preventDefault(); f.reset(); toast('Mesajınız alındı — önizlemede gönderim yapılmaz.'); }));
  render();
  return { D, BY, BASE, tl, add, toast, $, $$ };
})();
