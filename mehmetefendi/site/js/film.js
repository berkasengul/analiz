// Ana sayfa açılış filmi: kaydırma -> film zamanı. Kavurma buhara karışır, buhar dağılınca gerçek teneke masada.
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

  const DUR = 15.4;                          // film süresi (kaynak/film.py)
  const STEP_T = [0, 3.0, 6.2, 10.5, 13.4];  // adım başlangıçları (sn)
  const TIN_ON = 13.5;                       // tenekeye tıklanabilir olduğu an
  // son karede tenekenin yeri (çerçeve oranı)
  const TIN = { x0: 0.506, x1: 0.6735, y0: 0.267, y1: 0.839 };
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
    if (!ready) poster.src = i >= 3 ? 'film/acilis-son.jpg' : 'img/sahne/kavrum.webp';
  }

  // teneke: çerçeve koordinatlarını ekrandaki "cover" kadraja çevir.
  // Dikey ekranda kadraj tenekeye doğru kayar (object-position).
  function layout() {
    const W = innerWidth, H = innerHeight;
    const s = Math.max(W / 1920, H / 1080);
    const dw = 1920 * s, dh = 1080 * s;
    const posX = H > W ? 0.6 : 0.5;
    [video, poster].forEach(el => el.style.objectPosition = (posX * 100) + '% 50%');
    const ox = (W - dw) * posX, oy = (H - dh) / 2;
    Object.assign(tin.style, {
      left: ox + TIN.x0 * dw + 'px', top: oy + TIN.y0 * dh + 'px',
      width: (TIN.x1 - TIN.x0) * dw + 'px', height: (TIN.y1 - TIN.y0) * dh + 'px'
    });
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

    tin.classList.toggle('is-link', cur >= TIN_ON);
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

  document.addEventListener('me:page', e => { active = e.detail === 'home'; if (active) { layout(); kick(); } });
  active = document.body.dataset.page === 'home';
  kick();
})();
