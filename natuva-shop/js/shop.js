/* NATUVA — mağaza: kategori, arama, sıralama (URL ile eşleşir) */
(() => {
  'use strict';
  const { $, $$ } = window.NAT;
  const grid = $('[data-grid]'), cards = $$('[data-card]'), pills = $$('[data-c]'), q = $('[data-q]'), sort = $('[data-sort]');
  const n = $('[data-n]'), empty = $('[data-empty]');
  const order = cards.slice();
  const norm = (s) => s.toLocaleLowerCase('tr-TR');
  const P = new URLSearchParams(location.search);
  let c = P.get('c') || '';
  q.value = P.get('q') || '';
  sort.value = P.get('s') || '';
  function apply(push) {
    const term = norm(q.value.trim());
    let shown = 0;
    cards.forEach((el) => {
      const ok = (!c || el.dataset.cat === c) && (!term || el.dataset.name.includes(term));
      el.hidden = !ok; if (ok) shown++;
    });
    const list = order.slice();
    if (sort.value) list.sort((a, b) => (sort.value === 'asc' ? 1 : -1) * (a.dataset.price - b.dataset.price));
    list.forEach((el) => grid.appendChild(el));
    pills.forEach((p) => p.classList.toggle('is-on', p.dataset.c === c));
    n.textContent = `${shown} ürün`;
    empty.hidden = shown > 0;
    if (push) {
      const u = new URLSearchParams();
      if (c) u.set('c', c); if (q.value.trim()) u.set('q', q.value.trim()); if (sort.value) u.set('s', sort.value);
      history.replaceState(null, '', location.pathname + (u.toString() ? '?' + u : ''));
    }
  }
  pills.forEach((p) => p.addEventListener('click', () => { c = p.dataset.c; apply(true); }));
  q.addEventListener('input', () => apply(true));
  sort.addEventListener('change', () => apply(true));
  apply(false);
})();
