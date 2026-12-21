/* Evereat page script: index jumps and the fruit box (signature move). */
(function () {
  'use strict';
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var FP = window.FP;
  var chs = FP ? FP.chs : [];
  function slideOf(el) { var c = el && el.closest('.ch'); return c ? chs.indexOf(c) : -1; }

  /* ------------------------------------------------------- jumping -- */
  // Go to the slide that holds the target; a product card is also scrolled into
  // the middle of its horizontal rail.
  function jumpTo(id, focus) {
    var el = document.getElementById(id) || document.querySelector('[data-ch="' + id + '"]');
    if (!el || !FP) return;
    var k = slideOf(el);
    if (k >= 0) FP.go(k);
    var rail = el.closest('[data-rail]');
    if (rail) {
      var left = el.offsetLeft - (rail.clientWidth - el.offsetWidth) / 2;
      rail.scrollTo({ left: left, behavior: 'auto' });
    }
    if (focus) {
      var b = el.querySelector('.card__add') || (chs[k] && chs[k].querySelector('h2, h1'));
      if (b) setTimeout(function () { b.focus({ preventScroll: true }); }, reduce ? 0 : 900);
    }
  }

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
    if (a) { ev.preventDefault(); ev.stopPropagation(); setIdx(false); jumpTo(a.getAttribute('data-jump'), true); return; }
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
      var p = document.createElement('span'); p.textContent = fmt(it.price) + ' ₺'; p.className = 'nums';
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

  /* ------------------------------------------- hero: forest scene -- */
  // The scene keeps the photo's aspect (1672 x 941) and covers the screen. Products
  // are placed in image coordinates, so they stay on their platforms at any size.
  // The selected platform is slid toward the centre (a carousel on phones).
  var hero = document.querySelector('[data-hero]');
  var scene = document.querySelector('[data-scene]');
  var spots = Array.prototype.slice.call(document.querySelectorAll('[data-ped]'));
  var pillAdd = document.querySelector('.pill__add');
  var AR = 1672 / 941;
  var cur = 2;
  function layout() {
    var W = hero.clientWidth, H = hero.clientHeight;
    var sw = Math.max(W, H * AR), sh = sw / AR;
    scene.style.setProperty('--sw', sw + 'px');
    scene.style.setProperty('--sh', sh + 'px');
    var over = (sw - W) / 2;
    var cx = +spots[cur].getAttribute('data-cx');
    var sx = Math.max(-over, Math.min(over, (0.5 - cx) * sw));
    scene.style.setProperty('--sx', sx.toFixed(1) + 'px');
  }
  function pick(i) {
    cur = (i + spots.length) % spots.length;
    spots.forEach(function (p, k) { p.classList.toggle('is-on', k === cur); p.setAttribute('aria-pressed', String(k === cur)); });
    var src = document.querySelector('[data-add="' + spots[cur].getAttribute('data-ped') + '"].card__add');
    if (src) {
      ['data-add', 'data-name', 'data-line', 'data-g', 'data-price', 'data-fruit', 'aria-label'].forEach(function (k) {
        pillAdd.setAttribute(k, src.getAttribute(k));
      });
      $('[data-pill-name]').textContent = src.getAttribute('data-name');
      $('[data-pill-meta]').textContent = (src.getAttribute('data-line') === 'daily' ? 'Daily' : 'Premium') + ' · ' + src.getAttribute('data-g') + ' g';
      $('[data-pill-price]').textContent = src.getAttribute('data-price') + ',00';
    }
    layout();
    render();
  }
  spots.forEach(function (p, k) {
    // the light mask follows each product's own silhouette
    var img = p.querySelector('img');
    p.querySelector('.spot__body').style.setProperty('--m', 'url("' + img.getAttribute('src') + '")');
    p.addEventListener('click', function () { pick(k); });
  });
  Array.prototype.forEach.call(document.querySelectorAll('[data-ped-step]'), function (b) {
    b.addEventListener('click', function () { pick(cur + (+b.getAttribute('data-ped-step'))); });
  });
  // mouse: a small 3D lean of the products and a parallax of the scene and foreground fruit
  if (!reduce && matchMedia('(hover: hover)').matches) {
    var mt = 0, tx = 0, ty = 0;
    hero.addEventListener('pointermove', function (ev) {
      tx = (ev.clientX / innerWidth - 0.5) * 2; ty = (ev.clientY / innerHeight - 0.5) * 2;
      if (!mt) mt = requestAnimationFrame(function () {
        mt = 0;
        hero.style.setProperty('--mx', tx.toFixed(3));
        hero.style.setProperty('--my', ty.toFixed(3));
      });
    });
    hero.addEventListener('pointerleave', function () { hero.style.setProperty('--mx', 0); hero.style.setProperty('--my', 0); });
  }
  // phones: a horizontal swipe on the scene changes product
  var sx0 = null, sy0 = 0;
  hero.addEventListener('touchstart', function (ev) { sx0 = ev.touches[0].clientX; sy0 = ev.touches[0].clientY; }, { passive: true });
  hero.addEventListener('touchend', function (ev) {
    if (sx0 === null) return;
    var t = ev.changedTouches[0], dx = t.clientX - sx0, dy = t.clientY - sy0;
    if (Math.abs(dx) > 44 && Math.abs(dx) > Math.abs(dy) * 1.3 && !ev.target.closest('.pill')) pick(cur + (dx < 0 ? 1 : -1));
    sx0 = null;
  }, { passive: true });
  pick(2);

  /* ------------------------------------------- rails: drag + arrows -- */
  Array.prototype.forEach.call(document.querySelectorAll('[data-rail]'), function (rail) {
    Array.prototype.forEach.call(rail.children, function (c, n) { c.style.setProperty('--n', Math.min(n, 6)); });
    var sec = rail.closest('.ch');
    var arrows = sec.querySelectorAll('[data-rail-step]');
    function step() { var c = rail.firstElementChild; return c ? (c.offsetWidth + 22) * Math.max(1, Math.floor(rail.clientWidth / (c.offsetWidth + 22)) - 1) : 300; }
    function state() {
      var max = rail.scrollWidth - rail.clientWidth - 2;
      if (arrows[0]) arrows[0].disabled = rail.scrollLeft <= 2;
      if (arrows[1]) arrows[1].disabled = rail.scrollLeft >= max;
    }
    Array.prototype.forEach.call(arrows, function (b) {
      b.addEventListener('click', function () { rail.scrollBy({ left: step() * (+b.getAttribute('data-rail-step')), behavior: reduce ? 'auto' : 'smooth' }); });
    });
    rail.addEventListener('scroll', state, { passive: true });
    addEventListener('resize', state);
    state();
    // mouse drag (touch scrolls natively)
    var down = false, moved = false, x0 = 0, l0 = 0;
    rail.addEventListener('pointerdown', function (ev) {
      if (ev.pointerType !== 'mouse' || ev.button !== 0 || ev.target.closest('button')) return;
      down = true; moved = false; x0 = ev.clientX; l0 = rail.scrollLeft;
    });
    addEventListener('pointermove', function (ev) {
      if (!down) return;
      var dx = ev.clientX - x0;
      if (!moved && Math.abs(dx) > 5) { moved = true; rail.classList.add('is-drag'); }
      if (moved) rail.scrollLeft = l0 - dx;
    });
    addEventListener('pointerup', function () {
      if (!down) return;
      down = false;
      if (moved) {
        rail.classList.remove('is-drag');
        var c = rail.firstElementChild, w = c.offsetWidth + 22;
        rail.scrollTo({ left: Math.round(rail.scrollLeft / w) * w, behavior: reduce ? 'auto' : 'smooth' });
      }
    });
  });

  /* -------------------------------------- freeze dry: step sequence -- */
  var peak = document.querySelector('[data-peak]');
  var stepT = 0;
  function setStep(k, run) {
    clearTimeout(stepT);
    peak.setAttribute('data-step', String(k));
    peak.classList.remove('is-run'); void peak.offsetWidth;
    if (run && !reduce) {
      peak.classList.add('is-run');
      if (k < 2) stepT = setTimeout(function () { setStep(k + 1, true); }, 3200);
    }
  }
  Array.prototype.forEach.call(document.querySelectorAll('[data-step-go]'), function (b) {
    b.addEventListener('click', function () { setStep(+b.getAttribute('data-step-go'), false); });
  });

  /* ------------------------------------------------------ count-up -- */
  function countUp(el) {
    var to = +el.getAttribute('data-count');
    if (reduce) { el.textContent = to; return; }
    var t0 = 0;
    (function tick(t) {
      if (!t0) t0 = t;
      var p = Math.min((t - t0) / 1400, 1), e = 1 - Math.pow(1 - p, 3);
      el.textContent = Math.round(to * e);
      if (p < 1) requestAnimationFrame(tick);
    })(performance.now());
  }

  /* ------------------------------------------ header, nav, on change -- */
  var hdr = document.querySelector('.hdr');
  var navLinks = Array.prototype.slice.call(document.querySelectorAll('[data-nav]'));
  function onSlide(i) {
    var name = chs[i] ? chs[i].getAttribute('data-ch') : '';
    hdr.classList.toggle('is-stuck', i > 0);
    navLinks.forEach(function (a) { a.classList.toggle('is-on', a.getAttribute('data-nav') === name); });
    if (name === 'freeze-dry') { setStep(0, false); stepT = setTimeout(function () { setStep(0, true); }, reduce ? 0 : 900); }
    else clearTimeout(stepT);
    if (name === 'besin') Array.prototype.forEach.call(chs[i].querySelectorAll('[data-count]'), function (el) { setTimeout(function () { countUp(el); }, reduce ? 0 : 650); });
  }
  document.addEventListener('fp:change', function (ev) { onSlide(ev.detail.i); });
  addEventListener('resize', function () { layout(); if (FP) FP.fit(); });
  onSlide(FP ? FP.i : 0);
})();
