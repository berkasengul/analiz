/* Evereat page script: index jumps and the fruit box (signature move). */
(function () {
  'use strict';
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  // Under reduced motion the rails become ordinary horizontal scrollers, so the
  // vertical runway they own would be dead scroll. Shrink it before mounting.
  if (reduce) {
    Array.prototype.forEach.call(document.querySelectorAll('[data-sc-act="pan"], .hero[data-sc-act]'), function (a) {
      a.setAttribute('data-sc-span', '0.02');
    });
    Array.prototype.forEach.call(document.querySelectorAll('.hero [data-sc-cue]'), function (c) { c.removeAttribute('data-sc-cue'); });
  }
  if (window.ScrollCraft) ScrollCraft.mount(document.body);

  /* ------------------------------------------------------- jumping -- */
  // An object inside a pan rail has no scroll position of its own: the rail is
  // translated by the act's progress. Solve for the progress that centres it.
  function railTarget(item) {
    var act = item.closest('[data-sc-act="pan"]');
    var rail = item.closest('[data-sc-pan]');
    if (!act || !rail) return null;
    var vw = innerWidth, vh = innerHeight;
    var over = rail.scrollWidth - vw;
    var top = act.getBoundingClientRect().top + scrollY;
    var travel = Math.max(act.offsetHeight - vh, 1);
    if (over <= 0) return top;
    var centre = item.offsetLeft + item.offsetWidth / 2 - vw / 2;
    var p = Math.min(Math.max(centre / over, 0), 1);
    return top + p * travel;
  }
  function jumpTo(id, focus) {
    var el = document.getElementById(id);
    if (!el) return;
    var y = el.hasAttribute('data-rail-item') ? railTarget(el) : null;
    if (y === null) y = el.getBoundingClientRect().top + scrollY;
    if (!el.hasAttribute('data-sc-act') && !el.hasAttribute('data-rail-item')) y -= 20;
    if (el.id === 'premium' || el.id === 'daily' || el.id === 'kesit') y += 2;
    scrollTo({ top: y, behavior: reduce ? 'auto' : 'smooth' });
    if (reduce && el.hasAttribute('data-rail-item')) {
      setTimeout(function () { el.scrollIntoView({ block: 'nearest', inline: 'center' }); }, 30);
    }
    if (focus) {
      var b = el.querySelector('.card__add, h2, h1');
      if (b) setTimeout(function () { b.focus({ preventScroll: true }); }, reduce ? 0 : 650);
    }
  }
  // Keyboard focus inside a rail brings that object into view.
  document.addEventListener('focusin', function (ev) {
    var item = ev.target.closest && ev.target.closest('[data-rail-item]');
    if (!item || reduce) return;
    var y = railTarget(item);
    if (y !== null && Math.abs(y - scrollY) > 4) scrollTo({ top: y, behavior: 'auto' });
  });

  /* ---------------------------------------------------------- index -- */
  var idxBtn = document.querySelector('.hdr__idx');
  var idx = document.getElementById('dizin');
  function setIdx(open) {
    idx.hidden = !open;
    idxBtn.setAttribute('aria-expanded', String(open));
    if (open) { var a = idx.querySelector('a'); if (a) a.focus(); }
  }
  idxBtn.addEventListener('click', function () { setIdx(idx.hidden); });
  idx.addEventListener('click', function (ev) {
    var a = ev.target.closest('[data-jump]');
    if (a) { ev.preventDefault(); setIdx(false); jumpTo(a.getAttribute('data-jump'), true); return; }
    if (ev.target === idx || ev.target.closest('[data-idx-close]')) { setIdx(false); idxBtn.focus(); }
  });
  document.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape' && !idx.hidden) { setIdx(false); idxBtn.focus(); }
  });

  /* ------------------------------------------------------ fruit box -- */
  var KEY = 'evereat-kutu-v1';
  var FREE = 500; // evereat.com: 500 TL ve üzeri ücretsiz kargo
  var box = [];
  try { box = JSON.parse(localStorage.getItem(KEY) || '[]') || []; } catch (e) { box = []; }

  var tin = document.querySelector('.tin');
  var heap = document.querySelector('[data-box-heap]');
  var $ = function (s) { return document.querySelector(s); };
  var fmt = function (n) { return n.toLocaleString('tr-TR'); };

  // Deterministic scatter so the heap looks the same after a reload.
  function spot(i) {
    var r = Math.sin((i + 1) * 12.9898) * 43758.5453; r = r - Math.floor(r);
    var r2 = Math.sin((i + 1) * 78.233) * 12543.123; r2 = r2 - Math.floor(r2);
    var row = Math.floor(i / 3), col = i % 3;
    return {
      x: col * 13 + (r - 0.5) * 8 - 4,
      y: -(row * 9) + 4 - r2 * 3,
      rot: (r2 - 0.5) * 70
    };
  }
  function addPiece(fruit, i, animate) {
    var img = new Image();
    img.src = 'assets/fruit/' + fruit + '.webp';
    img.alt = '';
    img.className = 'piece';
    var s = spot(i), k = (heap.clientWidth || 50) / 50;
    s.x *= k; s.y *= k;
    var end = 'translate(' + s.x + 'px,' + s.y + 'px) rotate(' + s.rot + 'deg)';
    img.style.transform = end;
    heap.appendChild(img);
    if (animate && !reduce && img.animate) {
      img.animate([{ transform: 'translate(' + s.x + 'px,-60px) rotate(' + (s.rot - 40) + 'deg)', opacity: 0 },
                   { transform: end, opacity: 1 }], { duration: 360, easing: 'cubic-bezier(.23,1,.32,1)' });
    }
  }
  function redrawHeap() {
    heap.textContent = '';
    box.forEach(function (it, i) { addPiece(it.fruit, i, false); });
  }

  function total() { return box.reduce(function (s, it) { return s + it.price; }, 0); }
  function render() {
    var t = total();
    $('[data-box-count]').textContent = box.length;
    $('[data-box-tl]').textContent = fmt(t);
    $('[data-box-total]').textContent = fmt(t);
    var r = 'scaleX(' + Math.min(t / FREE, 1) + ')';
    $('[data-box-fill]').style.transform = r; $('[data-box-bar]').style.transform = r;
    $('[data-box-ship]').textContent = t === 0 ? '500 ₺ ve üzeri siparişte kargo ücretsiz.'
      : (t >= FREE ? 'Kargo ücretsiz.' : 'Ücretsiz kargoya ' + fmt(FREE - t) + ' ₺ kaldı.');
    $('[data-box-meta]').textContent = box.length ? box.length + ' ürün' : 'Henüz boş';
    $('[data-box-empty]').hidden = box.length > 0;
    var list = $('[data-box-list]');
    list.textContent = '';
    box.forEach(function (it, i) {
      var li = document.createElement('li');
      var im = new Image(); im.src = 'assets/fruit/' + it.fruit + '.webp'; im.alt = '';
      var n = document.createElement('span');
      n.textContent = it.name;
      var sm = document.createElement('small'); sm.textContent = (it.line === 'daily' ? 'Daily · poşet' : 'Premium · teneke') + ' · ' + it.g + ' g';
      n.appendChild(sm);
      var p = document.createElement('span'); p.textContent = fmt(it.price) + ' ₺'; p.className = 'sc-nums';
      var x = document.createElement('button'); x.type = 'button'; x.textContent = 'çıkar';
      x.setAttribute('aria-label', it.name + ' kutudan çıkar');
      x.addEventListener('click', function () { box.splice(i, 1); save(); redrawHeap(); render(); });
      li.append(im, n, p, x);
      list.appendChild(li);
    });
    // mark labels whose object is already in the box
    Array.prototype.forEach.call(document.querySelectorAll('[data-add]'), function (b) {
      var c = box.filter(function (it) { return it.id === b.getAttribute('data-add'); }).length;
      b.classList.toggle('is-in', c > 0);
      var sp = b.querySelector('span'); if (sp) sp.textContent = c ? 'Kutuda (' + c + ')' : 'Kutuya ekle';
    });
  }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(box)); } catch (e) {} }

  function throwFruit(btn, fruit, done) {
    var win = document.querySelector('.tin__win');
    if (reduce || !document.body.animate) { done(); return; }
    var a = btn.getBoundingClientRect(), b = win.getBoundingClientRect();
    var img = new Image(); img.src = 'assets/fruit/' + fruit + '.webp'; img.alt = ''; img.className = 'fly';
    document.body.appendChild(img);
    var x0 = a.left + a.width / 2 - 36, y0 = a.top - 40;
    var x1 = b.left + b.width / 2 - 36, y1 = b.top + b.height / 2 - 30;
    var mx = (x0 + x1) / 2, my = Math.min(y0, y1) - 120;
    var anim = img.animate([
      { transform: 'translate(' + x0 + 'px,' + y0 + 'px) scale(1) rotate(0deg)', opacity: 1 },
      { transform: 'translate(' + mx + 'px,' + my + 'px) scale(.8) rotate(160deg)', opacity: 1, offset: .5 },
      { transform: 'translate(' + x1 + 'px,' + y1 + 'px) scale(.36) rotate(320deg)', opacity: .9 }
    ], { duration: 720, easing: 'cubic-bezier(.45,.05,.4,1)' });
    anim.onfinish = function () { img.remove(); done(); };
  }

  document.addEventListener('click', function (ev) {
    var b = ev.target.closest('[data-add]');
    if (!b) return;
    var it = {
      id: b.getAttribute('data-add'), name: b.getAttribute('data-name'), line: b.getAttribute('data-line'),
      g: +b.getAttribute('data-g'), price: +b.getAttribute('data-price'), fruit: b.getAttribute('data-fruit')
    };
    throwFruit(b, it.fruit, function () {
      box.push(it); save();
      addPiece(it.fruit, box.length - 1, true);
      render();
      tin.classList.remove('is-bump'); void tin.offsetWidth; tin.classList.add('is-bump');
    });
  });
  document.querySelector('[data-box-open]').addEventListener('click', function () { jumpTo('kutu', true); });

  redrawHeap();
  render();

  /* ------------------------------------------------- hero pedestals -- */
  var peds = Array.prototype.slice.call(document.querySelectorAll('[data-ped]'));
  var pillAdd = document.querySelector('.pill__add');
  var cur = 2;
  function pick(i) {
    var vis = peds.filter(function (p) { return p.offsetParent !== null; });
    if (!vis.length) return;
    if (peds[i].offsetParent === null) i = peds.indexOf(vis[Math.floor(vis.length / 2)]);
    cur = i;
    peds.forEach(function (p, k) { p.classList.toggle('is-on', k === i); p.setAttribute('aria-pressed', String(k === i)); });
    var src = document.querySelector('[data-add="' + peds[i].getAttribute('data-ped') + '"].card__add');
    if (!src) return;
    ['data-add', 'data-name', 'data-line', 'data-g', 'data-price', 'data-fruit', 'aria-label'].forEach(function (k) {
      pillAdd.setAttribute(k, src.getAttribute(k));
    });
    $('[data-pill-name]').textContent = src.getAttribute('data-name');
    $('[data-pill-meta]').textContent = (src.getAttribute('data-line') === 'daily' ? 'Daily' : 'Premium') + ' · ' + src.getAttribute('data-g') + ' g';
    $('[data-pill-price]').textContent = src.getAttribute('data-price') + ',00';
    render();
  }
  peds.forEach(function (p, k) { p.addEventListener('click', function () { pick(k); }); });
  Array.prototype.forEach.call(document.querySelectorAll('[data-ped-step]'), function (b) {
    b.addEventListener('click', function () {
      var vis = peds.filter(function (p) { return p.offsetParent !== null; });
      var j = vis.indexOf(peds[cur]);
      j = (j + (+b.getAttribute('data-ped-step')) + vis.length) % vis.length;
      pick(peds.indexOf(vis[j]));
    });
  });
  pick(2);

  /* ------------------------------------- header, nav, peak steps -- */
  var hdr = document.querySelector('.hdr');
  var navLinks = Array.prototype.slice.call(document.querySelectorAll('.hdr__nav a'));
  var secs = navLinks.map(function (a) { return document.getElementById(a.getAttribute('data-jump')); });
  var peak = document.getElementById('kesit');
  var steps = Array.prototype.slice.call(document.querySelectorAll('[data-steps] li'));
  var ticking = false;
  function onScroll() {
    ticking = false;
    var y = scrollY, vh = innerHeight;
    hdr.classList.toggle('is-stuck', y > vh * 0.6);
    var on = -1;
    secs.forEach(function (s, i) { if (s && s.getBoundingClientRect().top <= vh * 0.4) on = i; });
    navLinks.forEach(function (a, i) { a.classList.toggle('is-on', i === on); });
    var p = parseFloat(getComputedStyle(peak).getPropertyValue('--sc-p')) || 0;
    var r = peak.getBoundingClientRect();
    var live = r.top < vh && r.bottom > 0;
    var k = !live ? -1 : (p < 0.38 ? 0 : (p < 0.66 ? 1 : 2));
    steps.forEach(function (s, i) { s.classList.toggle('is-on', i === k); });
  }
  addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  addEventListener('resize', function () { pick(cur); onScroll(); });
  onScroll();
})();
