// Ana sayfa açılış filmi: kaydırma -> film zamanı. Son karede gerçek teneke fotoğrafı masaya yerleşir.
(function () {
  const film = document.getElementById('film'); if (!film) return;
  const video = document.getElementById('filmVideo');
  const poster = document.getElementById('filmPoster');
  const tin = document.getElementById('filmTin');
  const steps = [...document.querySelectorAll('.film__step')];
  const ticks = [...document.querySelectorAll('#filmTicks button')];
  const prog = document.getElementById('filmProg');
  const load = document.getElementById('filmLoad');
  const scrollHint = document.getElementById('filmScroll');

  const DUR = 18.25;                         // film süresi (kaynak/film.sh)
  const STEP_T = [0, 3.3, 6.6, 9.5, 12.6, 16.3]; // adım başlangıçları (sn)
  const TIN_IN = [16.25, 17.1];              // teneke belirme aralığı
  // son karede teneke yeri (çerçeve oranı, 1920x1080 üzerinden)
  const TIN = { cx: 0.558, base: 0.872, h: 0.42, ratio: 461 / 903 };
  const HOLD = 0.06;                         // sonda filmin durduğu kaydırma payı

  let active = true, ready = false, cur = 0, target = 0, step = -1, raf = 0;

  const small = Math.min(screen.width, screen.height) < 820 || (navigator.connection && navigator.connection.saveData);
  const src = `film/acilis-${small ? 1280 : 1920}.mp4`;

  // Tamamını blob olarak indir: kaydırırken ileri-geri sarma takılmasın.
  (async function loadFilm() {
    try {
      const res = await fetch(src);
      const total = +res.headers.get('content-length') || 0;
      const reader = res.body.getReader(); const chunks = []; let got = 0;
      for (;;) {
        const { done, value } = await reader.read(); if (done) break;
        chunks.push(value); got += value.length;
        if (total) load.textContent = (window.ME_t ? ME_t('load', 'Film yükleniyor') : 'Film yükleniyor') + ' ' + Math.round(got / total * 100) + '%';
      }
      video.src = URL.createObjectURL(new Blob(chunks, { type: 'video/mp4' }));
    } catch (e) { video.src = src; }
    video.addEventListener('loadeddata', () => {
      ready = true; load.dataset.state = 'done'; load.style.opacity = 0;
      video.currentTime = cur; poster.style.opacity = 0; layout();
    }, { once: true });
    video.load();
  })();

  function progress() {
    const r = film.getBoundingClientRect();
    const span = film.offsetHeight - innerHeight;
    return Math.min(1, Math.max(0, -r.top / span));
  }
  function timeFor(p) { return Math.min(DUR - 0.05, (p / (1 - HOLD)) * DUR); }

  function setStep(i) {
    if (i === step) return; step = i;
    steps.forEach((s, k) => s.classList.toggle('is-on', k === i));
    ticks.forEach((b, k) => b.classList.toggle('is-on', k === i));
    if (!ready) poster.src = i >= 4 ? 'film/acilis-son.jpg' : i === 3 ? 'img/sahne/cezve.webp' : 'img/sahne/kavrum.webp';
  }

  // teneke: çerçeve koordinatlarını ekrandaki "cover" kadraja çevir
  let box = null;
  function layout() {
    const W = innerWidth, H = innerHeight;
    const s = Math.max(W / 1920, H / 1080);
    const dw = 1920 * s, dh = 1080 * s;
    const portrait = H > W;
    const posX = portrait ? 0.5 : 0.5;
    const ox = (W - dw) * posX, oy = (H - dh) / 2;
    let cx = TIN.cx;
    if (portrait) { // dikey ekranda yazı altta: teneke üst yarıda, ortada vitrin gibi durur
      const h = H * 0.34, w = h * TIN.ratio;
      box = { left: W * 0.62 - w / 2, top: H * 0.5 - h, w, h };
    } else {
      const h = TIN.h * dh, w = h * TIN.ratio;
      box = { left: ox + cx * dw - w / 2, top: oy + TIN.base * dh - h, w, h };
    }
    tin.classList.toggle('is-float', portrait);
    Object.assign(tin.style, { left: box.left + 'px', top: box.top + 'px', width: box.w + 'px' });
  }
  addEventListener('resize', layout);
  layout();

  function tick() {
    raf = 0;
    if (!active) return;
    const p = progress();
    target = timeFor(p);
    cur += (target - cur) * 0.14;
    if (Math.abs(target - cur) < 0.004) cur = target;
    if (ready && !video.seeking && Math.abs(video.currentTime - cur) > 1 / 60) video.currentTime = cur;

    let i = 0; for (let k = 0; k < STEP_T.length; k++) if (cur >= STEP_T[k] - 0.01) i = k;
    setStep(i);
    prog.style.width = (Math.min(1, p / (1 - HOLD)) * 100) + '%';
    scrollHint.style.opacity = p > 0.9 ? 0 : 1;

    const a = Math.min(1, Math.max(0, (cur - TIN_IN[0]) / (TIN_IN[1] - TIN_IN[0])));
    const e = a * a * (3 - 2 * a);
    tin.style.opacity = e;
    tin.style.transform = `translateY(${(1 - e) * 28}px) scale(${0.96 + 0.04 * e})`;
    tin.classList.toggle('is-final', a >= 1);
    tin.classList.toggle('is-link', a > 0.5);
    if (Math.abs(target - cur) > 0.001) raf = requestAnimationFrame(tick);
  }
  function kick() { if (!raf) raf = requestAnimationFrame(tick); }
  addEventListener('scroll', kick, { passive: true });

  // adım etiketine tıklayınca o ana kaydır
  ticks.forEach(b => b.addEventListener('click', () => {
    const k = +b.dataset.go;
    const t = k === STEP_T.length - 1 ? DUR : STEP_T[k] + 0.4;
    const p = (t / DUR) * (1 - HOLD);
    scrollTo({ top: film.offsetTop + p * (film.offsetHeight - innerHeight) + 2, behavior: 'smooth' });
  }));
  tin.addEventListener('click', () => { location.hash = '#/incele'; });

  document.addEventListener('me:page', e => { active = e.detail === 'home'; if (active) { layout(); kick(); } });
  active = document.body.dataset.page === 'home';
  kick();
})();
