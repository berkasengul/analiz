/* ==========================================================
   DRYNEX — tam ekran bölüm motoru (Natuva motorundan)
   Tekerlek / dokunma / klavye ile bir bölüm ileri-geri. Arka plan şeridi (.fpb) ve içerik
   şeridi (.fpf) aynı anda kayar; arka plan görselleri ters yönde kayarak derinlik verir.
   Olay: document 'fp:change' {detail: {i, prev, dir, name}}
   ========================================================== */
window.FP = (() => {
  'use strict';
  const fg = document.querySelector('[data-fp-fg]');
  if (!fg) return null;
  const bg = document.querySelector('[data-fp-bg]');
  const chs = [...fg.querySelectorAll(':scope > .ch')];
  const bgs = bg ? [...bg.children] : [];
  const dots = [...document.querySelectorAll('[data-fp-go]')];
  const nEl = document.querySelector('[data-fp-n]');
  const root = document.documentElement;
  const DUR = matchMedia('(prefers-reduced-motion: reduce)').matches ? 10 : 1150;
  let i = 0, busy = false, quietT = 0, lastWheel = 0, acc = 0;
  const layer = () => document.querySelector('.mnav:not([hidden]), .search:not([hidden]), .cart:not([hidden])');

  chs.forEach((c, k) => { c.style.setProperty('--k', k); c.setAttribute('aria-hidden', k ? 'true' : 'false'); });
  bgs.forEach((c, k) => c.style.setProperty('--k', k));

  function fit() {
    // içeriği ekrana sığmayan bölüm kendi içinde kaydırılabilir olur
    chs.forEach((c) => { const inn = c.querySelector('.ch__in'); if (inn) { inn.classList.remove('can-scroll'); if (inn.scrollHeight > inn.clientHeight + 4) inn.classList.add('can-scroll'); } });
  }

  function paint(prev) {
    root.style.setProperty('--i', i);
    fg.style.setProperty('--i', i); if (bg) bg.style.setProperty('--i', i);
    chs.forEach((c, k) => {
      c.classList.toggle('is-cur', k === i);
      c.setAttribute('aria-hidden', k === i ? 'false' : 'true');
      c.inert = k !== i;
    });
    bgs.forEach((c, k) => c.dataset.pos = k === i ? 'cur' : k > i ? 'below' : 'above');
    dots.forEach((d, k) => d.classList.toggle('is-on', k === i));
    if (nEl) nEl.textContent = String(i + 1).padStart(2, '0');
    document.body.dataset.theme = chs[i].dataset.theme || 'dark';
    document.body.classList.toggle('fp-end', i === chs.length - 1);
    const name = chs[i].dataset.ch;
    if (prev !== undefined) history.replaceState(null, '', i ? '#' + name : location.pathname + location.search);
    document.dispatchEvent(new CustomEvent('fp:change', { detail: { i, prev, dir: prev === undefined ? 0 : Math.sign(i - prev), name } }));
  }

  function go(n, instant) {
    n = Math.max(0, Math.min(chs.length - 1, n));
    if (n === i) return;
    if (busy && !instant) return;
    const prev = i;
    i = n;
    busy = true;
    if (instant) document.body.classList.add('fp-instant');
    paint(prev);
    if (instant) requestAnimationFrame(() => requestAnimationFrame(() => document.body.classList.remove('fp-instant')));
    setTimeout(() => { busy = false; }, instant ? 30 : DUR * .82);
  }

  // iç kaydırma: bölüm içi kaydırılabiliyorsa ve kenarda değilsek bölüm değişmez
  function innerScroll(target, dy) {
    const inn = target.closest && target.closest('.can-scroll');
    if (!inn) return false;
    if (dy > 0) return inn.scrollTop + inn.clientHeight < inn.scrollHeight - 2;
    return inn.scrollTop > 2;
  }

  addEventListener('wheel', (e) => {
    if (e.ctrlKey || layer()) return;
    if (innerScroll(e.target, e.deltaY)) return;
    e.preventDefault();
    const now = performance.now();
    // dokunmatik yüzey ataleti: olaylar arasında sessizlik olmadan yeni geçiş yok
    if (now - lastWheel > 220) acc = 0;
    lastWheel = now;
    acc += e.deltaY;
    if (busy || quietT > now) return;
    if (Math.abs(acc) > 34) {
      go(i + Math.sign(acc));
      acc = 0;
      quietT = now + DUR * .82;
    }
  }, { passive: false });

  let ty = null, tx = null, tt = 0;
  addEventListener('touchstart', (e) => { if (layer()) { ty = null; return; } ty = e.touches[0].clientY; tx = e.touches[0].clientX; tt = performance.now(); }, { passive: true });
  addEventListener('touchmove', (e) => {
    if (ty === null) return;
    const dy = ty - e.touches[0].clientY;
    if (!innerScroll(e.target, dy) && !e.target.closest('.drag, .sets__track, .mz__tabs, .cart, .mnav')) e.preventDefault();
  }, { passive: false });
  addEventListener('touchend', (e) => {
    if (ty === null) return;
    const t = e.changedTouches[0], dy = ty - t.clientY, dx = tx - t.clientX;
    const fast = performance.now() - tt < 600;
    if (Math.abs(dy) > 48 && Math.abs(dy) > Math.abs(dx) * 1.2 && (fast || Math.abs(dy) > 110) && !innerScroll(e.target, dy) && !e.target.closest('.drag')) go(i + Math.sign(dy));
    ty = tx = null;
  }, { passive: true });

  addEventListener('keydown', (e) => {
    if (/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName) || layer()) return;
    const k = e.key;
    if (k === 'ArrowDown' || k === 'PageDown' || (k === ' ' && !e.shiftKey)) { e.preventDefault(); go(i + 1); }
    else if (k === 'ArrowUp' || k === 'PageUp' || (k === ' ' && e.shiftKey)) { e.preventDefault(); go(i - 1); }
    else if (k === 'Home') { e.preventDefault(); go(0); }
    else if (k === 'End') { e.preventDefault(); go(chs.length - 1); }
  });
  // klavyeyle odak başka bölüme geçerse o bölüme git
  document.addEventListener('focusin', (e) => { const c = e.target.closest && e.target.closest('.ch'); if (c) { const k = chs.indexOf(c); if (k !== i && k >= 0) go(k, true); } });
  dots.forEach((d) => d.addEventListener('click', () => go(+d.dataset.fpGo)));
  document.querySelectorAll('[data-fp-next]').forEach((b) => b.addEventListener('click', () => go(i + 1)));
  addEventListener('resize', fit);
  addEventListener('hashchange', () => { const k = chs.findIndex((c) => '#' + c.dataset.ch === location.hash); if (k >= 0) go(k); });

  const start = chs.findIndex((c) => '#' + c.dataset.ch === location.hash);
  i = Math.max(0, start);
  document.body.classList.add('fp-instant');
  paint();
  fit();
  requestAnimationFrame(() => requestAnimationFrame(() => document.body.classList.remove('fp-instant')));
  return { go, get i() { return i; }, chs };
})();
