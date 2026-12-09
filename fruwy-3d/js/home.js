/* ==========================================================
   FRUWY — Anasayfa v8
   Hero bir film: kaydırdıkça mandalina paketi podyumdan kalkar,
   ağzı açılır ve dilimleri aşağıdaki kâseye döker.
   Film, kare dizisi (assets/film/000–120.webp) olarak canvas'a çizilir;
   kaydırma çubuğu filmin zaman çizelgesidir (yukarı kaydırınca geri sarar).
   Sayfadaki tek kaydırma hareketi budur; diğer bölümler sadece belirir.
   ========================================================== */
(() => {
  'use strict';
  const UI = window.FRUWY_UI, byKey = UI.byKey;
  const $ = (s, r = document) => r.querySelector(s);
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
  const reduce = UI.reduce;

  /* ---------- İçerik ---------- */
  $('#featPrice').innerHTML = `${UI.money(byKey.mandalina.price)}<small>15 g · Kilitli doypack</small>`;
  const FEATURED = ['mandalina', 'cilek', 'mango', 'muz', 'seftali', 'ahududu', 'ejder', 'sebze'];
  UI.renderGrid($('#grid'), FEATURED.map(k => byKey[k]));
  UI.renderBundles($('#bundles'));
  $('#gallery').innerHTML = window.FRUWY_GALLERY.slice(0, 8).map(([k, n], i) =>
    `<a class="gallery__item g${i} rv" href="urunler.html?urun=${k}"><img src="assets/img/gallery/${k}.webp" alt="Fruwy ${n}" loading="lazy"><span>${n}<i>→</i></span></a>`).join('');
  UI.observe();

  /* ==========================================================
     FİLM
     ========================================================== */
  const N = 121, SRC = (i) => `assets/film/${String(i).padStart(3, '0')}.webp`;
  const film = $('.film'), cv = $('#filmCv'), ctx = cv.getContext('2d');
  const A = $('#filmA'), B = $('#filmB'), hint = $('#filmScroll');
  const frames = new Array(N);
  let drawn = -1, cur = 0, need = true;

  // Önce ilk/son kare ve her 8. kare (kaba ama hemen kaydırılabilir), sonra aradakiler.
  const order = [0, N - 1];
  for (const step of [8, 4, 2, 1]) for (let i = 0; i < N; i += step) if (!order.includes(i)) order.push(i);
  let qi = 0, pending = 0;
  function pump() {
    while (qi < order.length && pending < 6) {
      const i = order[qi++], im = new Image();
      pending++;
      im.decoding = 'async';
      im.onload = () => { pending--; frames[i] = im; need = true; pump(); };
      im.onerror = () => { pending--; pump(); };
      im.src = SRC(i);
    }
  }
  pump();

  // yüklenmiş en yakın kare
  function nearest(i) {
    for (let d = 0; d < N; d++) {
      if (frames[i - d]) return i - d;
      if (frames[i + d]) return i + d;
    }
    return -1;
  }

  // canvas boyutu ve "cover" yerleşimi (odak noktası ürünlerin üstünde)
  let W = 0, H = 0;
  function size() {
    const r = cv.getBoundingClientRect(), dpr = Math.min(devicePixelRatio || 1, 2);
    W = Math.round(r.width * dpr); H = Math.round(r.height * dpr);
    if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
    need = true;
  }
  new ResizeObserver(size).observe(cv); size();

  function draw(i) {
    const im = frames[i]; if (!im || !W || !H) return;
    const iw = im.naturalWidth, ih = im.naturalHeight;
    const s = Math.max(W / iw, H / ih), dw = iw * s, dh = ih * s;
    const narrow = innerWidth < 900;
    // masaüstünde sahne sağa yaslanır (sol taraf boş duvar: yazılar orada), mobilde paketler ortalanır
    const fx = narrow ? 0.64 : 0.36, fy = narrow ? 0.6 : 0.5;
    const x = clamp(W / 2 - dw * fx, W - dw, 0), y = clamp(H / 2 - dh * fy, H - dh, 0);
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(im, x, y, dw, dh);
    drawn = i;
    cv.classList.add('is-on');
  }

  // kaydırma ilerlemesi (0: hero, 1: film bitti, "öne çıkan" görünür)
  function progress() {
    const r = film.getBoundingClientRect();
    return clamp(-r.top / Math.max(1, r.height - innerHeight));
  }

  let visible = true;
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; }, { rootMargin: '200px' }).observe(film);

  let last = performance.now();
  (function loop(now) {
    requestAnimationFrame(loop);
    const dt = Math.min(0.05, (now - last) / 1000 || 0.016); last = now;
    if (!visible || document.hidden) return;
    const p = progress();

    // film ilerlemenin %4–%86 arasında oynar; kalan kısımda son karede bekler
    const target = (reduce ? (p > 0.5 ? 1 : 0) : clamp((p - 0.04) / 0.82)) * (N - 1);
    cur = reduce ? target : cur + (target - cur) * (1 - Math.pow(0.0004, dt));   // yumuşak takip
    const idx = nearest(Math.round(cur));
    if (idx >= 0 && (idx !== drawn || need)) { draw(idx); need = false; }

    // yazılar: hero yazısı kaybolur, film bitince "öne çıkan" belirir
    const a = reduce ? (p < 0.5 ? 1 : 0) : 1 - smooth(0.03, 0.16, p);
    const b = reduce ? (p >= 0.5 ? 1 : 0) : smooth(0.84, 0.95, p);
    A.style.opacity = a; A.style.transform = `translateY(${(1 - a) * -40}px)`;
    A.style.visibility = a < 0.01 ? 'hidden' : '';
    B.style.opacity = b; B.style.transform = `translateY(${(1 - b) * 40}px)`;
    B.style.visibility = b < 0.01 ? 'hidden' : 'visible';
    hint.style.opacity = 1 - smooth(0, 0.05, p);
  })(last);
})();
