/* ==========================================================
   DRYNEX — tam ekran bölüm motoru (anasayfa ve tüm sayfalar)
   Tekerlek / dokunma / klavye ile bir bölüm ileri-geri. Arka plan şeridi (.fpb, varsa) ve içerik
   şeridi (.fpf) aynı anda kayar. Ekrana sığmayan bölüm önce kendi içinde kayar, kenara gelince
   sonraki bölüme geçilir. Yatay kaydırıcılar (raflar, küçük resimler) dokunmada serbest kalır.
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
  const layer = () => document.querySelector('.mnav:not([hidden]), .search:not([hidden]), .cart:not([hidden]), .zoom:not([hidden]), .filters.is-open');
  const inner = (c) => c.querySelector(':scope > .ch__in');

  chs.forEach((c, k) => { c.style.setProperty('--k', k); c.setAttribute('aria-hidden', k ? 'true' : 'false'); });
  bgs.forEach((c, k) => c.style.setProperty('--k', k));

  function fit() {
    // içeriği ekrana sığmayan bölüm kendi içinde kaydırılabilir olur
    chs.forEach((c) => {
      const inn = inner(c); if (!inn) return;
      const was = inn.classList.contains('can-scroll');
      inn.classList.remove('can-scroll');
      const over = inn.scrollHeight > inn.clientHeight + 4;
      inn.classList.toggle('can-scroll', over);
      if (was && !over) inn.scrollTop = 0;
    });
  }
  let fitT = 0;
  const refit = () => { cancelAnimationFrame(fitT); fitT = requestAnimationFrame(fit); };

  function paint(prev) {
    root.style.setProperty('--i', i);
    fg.style.setProperty('--i', i); if (bg) bg.style.setProperty('--i', i);
    chs.forEach((c, k) => {
      c.classList.toggle('is-cur', k === i);
      c.classList.toggle('is-past', k < i);
      c.setAttribute('aria-hidden', k === i ? 'false' : 'true');
      c.inert = k !== i;
    });
    // yukarıdan gelinen uzun bölüm baştan, aşağıdan gelinen sondan açılır
    const inn = inner(chs[i]);
    if (inn && prev !== undefined && inn.classList.contains('can-scroll')) inn.scrollTop = i > prev ? 0 : inn.scrollHeight;
    bgs.forEach((c, k) => c.dataset.pos = k === i ? 'cur' : k > i ? 'below' : 'above');
    dots.forEach((d, k) => d.classList.toggle('is-on', k === i));
    if (nEl) nEl.textContent = String(i + 1).padStart(2, '0');
    document.body.dataset.theme = chs[i].dataset.theme || 'dark';
    document.body.classList.toggle('fp-end', i === chs.length - 1);
    const name = chs[i].dataset.ch;
    document.body.dataset.ch = name;
    if (prev !== undefined) history.replaceState(history.state, '', i ? '#' + name : location.pathname + location.search);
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

  // hedefin üstünde o yönde daha kayabilen bir kutu var mı (bölümün kendisi dahil)?
  function innerScroll(target, dy) {
    for (let n = target; n && n.nodeType === 1 && n !== fg; n = n.parentElement) {
      if (n.scrollHeight > n.clientHeight + 2) {
        const oy = getComputedStyle(n).overflowY;
        if (oy === 'auto' || oy === 'scroll') {
          if (dy > 0 ? n.scrollTop + n.clientHeight < n.scrollHeight - 2 : n.scrollTop > 2) return true;
        }
      }
      if (n.classList.contains('ch')) break;
    }
    return false;
  }

  addEventListener('wheel', (e) => {
    if (e.ctrlKey || layer()) return;
    if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;            // yatay tekerlek: raflar kendi kayar
    if (innerScroll(e.target, e.deltaY)) { acc = 0; quietT = performance.now() + 260; return; }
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

  let ty = null, tx = null, tt = 0, inScroll = false, axis = '';
  addEventListener('touchstart', (e) => {
    if (layer()) { ty = null; return; }
    ty = e.touches[0].clientY; tx = e.touches[0].clientX; tt = performance.now(); axis = '';
    inScroll = false;
  }, { passive: true });
  addEventListener('touchmove', (e) => {
    if (ty === null) return;
    const dy = ty - e.touches[0].clientY, dx = tx - e.touches[0].clientX;
    if (!axis && Math.abs(dx) + Math.abs(dy) > 6) axis = Math.abs(dx) > Math.abs(dy) ? 'x' : 'y';
    if (axis === 'x' || e.target.closest('.drag, .cart, .mnav')) return;   // yatay kaydırıcılar ve sürüklenen 3D serbest
    if (innerScroll(e.target, dy)) { inScroll = true; return; }
    if (!inScroll) e.preventDefault();
  }, { passive: false });
  addEventListener('touchend', (e) => {
    if (ty === null) return;
    const t = e.changedTouches[0], dy = ty - t.clientY, dx = tx - t.clientX;
    const fast = performance.now() - tt < 600;
    if (!inScroll && axis !== 'x' && Math.abs(dy) > 48 && Math.abs(dy) > Math.abs(dx) * 1.2 && (fast || Math.abs(dy) > 110) && !innerScroll(e.target, dy) && !e.target.closest('.drag')) go(i + Math.sign(dy));
    ty = tx = null;
  }, { passive: true });

  addEventListener('keydown', (e) => {
    if (/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName) || layer() || e.altKey || e.metaKey || e.ctrlKey) return;
    const k = e.key, inn = inner(chs[i]);
    const down = k === 'ArrowDown' || k === 'PageDown' || (k === ' ' && !e.shiftKey);
    const up = k === 'ArrowUp' || k === 'PageUp' || (k === ' ' && e.shiftKey);
    if ((down || up) && inn && innerScroll(inn, down ? 1 : -1)) {
      e.preventDefault();
      inn.scrollBy({ top: (down ? 1 : -1) * (k.startsWith('Arrow') ? 90 : inn.clientHeight * .85), behavior: 'smooth' });
      return;
    }
    if (down) { e.preventDefault(); go(i + 1); }
    else if (up) { e.preventDefault(); go(i - 1); }
    else if (k === 'Home') { e.preventDefault(); go(0); }
    else if (k === 'End') { e.preventDefault(); go(chs.length - 1); }
  });
  // klavyeyle odak başka bölüme geçerse o bölüme git
  document.addEventListener('focusin', (e) => { const c = e.target.closest && e.target.closest('.ch'); if (c) { const k = chs.indexOf(c); if (k !== i && k >= 0) go(k, true); } });
  dots.forEach((d) => d.addEventListener('click', () => go(+d.dataset.fpGo)));
  document.querySelectorAll('[data-fp-next]').forEach((b) => b.addEventListener('click', () => go(i + 1)));
  // sayfa içi bağlantılar (#detay, #liste…) bölüme gider
  document.addEventListener('click', (e) => {
    const a = e.target.closest && e.target.closest('a[href^="#"]'); if (!a) return;
    const h = a.getAttribute('href'); if (h.length < 2) return;
    const k = chs.findIndex((c) => { if ('#' + c.dataset.ch === h) return true; try { return !!c.querySelector('#' + CSS.escape(h.slice(1))); } catch (err) { return false; } });
    if (k >= 0) { e.preventDefault(); go(k); }
  });
  addEventListener('resize', refit);
  if ('ResizeObserver' in window) { const ro = new ResizeObserver(refit); chs.forEach((c) => { const b = c.querySelector('.ch__body') || inner(c); if (b) ro.observe(b); }); }
  addEventListener('load', refit);
  addEventListener('hashchange', () => { const k = chs.findIndex((c) => '#' + c.dataset.ch === location.hash); if (k >= 0) go(k); });

  const start = chs.findIndex((c) => '#' + c.dataset.ch === location.hash);
  i = Math.max(0, start);
  document.body.classList.add('fp-instant');
  paint();
  fit();
  requestAnimationFrame(() => requestAnimationFrame(() => document.body.classList.remove('fp-instant')));
  return { go, get i() { return i; }, chs, fit };
})();
