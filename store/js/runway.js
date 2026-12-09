// Podyum: "Pijama dünyası" bölümü. Çocuk modeller dönen 3D bir halkada durur; öndeki net ve büyük,
// arkadakiler küçülüp bulanıklaşır. 5 saniyede bir sıradaki takım öne gelir. Sağdaki panel öndeki
// takımın yaşlarını, stoğunu ve detaylarını gösterir; "Yakından bak" penceresinde numaralı noktalar
// takımın detaylarına bağlanır. Kardeş kombini (ör. erkek + kız yılbaşı) iki takımı birlikte ekler.
import { formatPrice, stockOf, sizeLabel, SPOTS } from './products.js';
import { STORIES, storyPath } from './stories.js';

const TAU = Math.PI * 2;
const K = 95; // yay sertliği
const C = 2 * Math.sqrt(K); // kritik sönüm: taşmadan oturur
const SPEED = 5000; // otomatik geçiş süresi (ms)
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const mod = (a, n) => ((a % n) + n) % n;
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const pad = (i) => String(i + 1).padStart(2, '0');
const genderTxt = (p) => (p.gender === 'erkek' ? 'Erkek çocuk' : 'Kız çocuk');

const ARROW_L = '<svg width="26" height="14" viewBox="0 0 26 14" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M25 7H1M7 1L1 7l6 6"/></svg>';
const ARROW_R = '<svg width="26" height="14" viewBox="0 0 26 14" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M1 7h24M19 1l6 6-6 6"/></svg>';
const PLAY = '<svg class="rw__play" width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 4.5v15l12.5-7.5z"/></svg><svg class="rw__pause" width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6.5 4.5h3.5v15H6.5zM14 4.5h3.5v15H14z"/></svg>';
const CHECK = '<svg class="rw__check" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 12.5l5 5L19.5 7"/></svg>';
const CLOSE = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19"/></svg>';

export function createRunway(root, all, hooks) {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fine = matchMedia('(hover: hover) and (pointer: fine)').matches;
  const byId = (id) => all.find((p) => p.id === id);

  root.classList.add('rw', 'rw--js');
  root.innerHTML = `
    <div class="rw__plate">
      <h1 class="rw__h1"><span>Çocuk pijama takımları</span></h1>
      <div class="rw__grid">
        <div class="rw__left">
          <span class="rw__sr" aria-live="polite" aria-atomic="true" data-rw-live></span>
          <div class="rw__stage" data-rw-stage tabindex="0" role="region" aria-roledescription="carousel" aria-label="Takım portreleri: ok tuşları ya da kaydırarak takım değiştirin">
            <div class="rw__floor" aria-hidden="true"></div>
            <div class="rw__actors" data-rw-actors></div>
            <span class="rw__sweep" aria-hidden="true"></span>
            ${fine ? '<span class="rw__cursor" aria-hidden="true"><span class="rw__cursor-in"><span class="rw__cursor-label rw__cursor-drag">Sürükle</span><span class="rw__cursor-label rw__cursor-view">Yakından</span></span></span>' : ''}
          </div>
          <dl class="rw__caption" data-rw-caption></dl>
          <div class="rw__lb" data-rw-lb role="dialog" aria-label="Yakından bak" aria-hidden="true">
            <div class="rw__lb-stage" data-rw-lb-stage></div>
            <div class="rw__lb-top">
              <p class="rw__lb-cap"><span class="rw__lb-kicker" data-rw-lb-kicker></span><span class="rw__lb-name" data-rw-lb-name></span></p>
              <button class="rw__lb-close" type="button" data-rw-lb-close aria-label="Kapat">${CLOSE}</button>
            </div>
            <p class="rw__lb-hint">Numaralara dokunun, takımın detayını görün</p>
          </div>
        </div>
        <aside class="rw__panel" data-rw-panel aria-label="Öndeki takım"></aside>
      </div>
    </div>
    <div class="rw__strip">
      <div class="rw__strip-head">
        <div class="chips" role="group" aria-label="Filtre">
          <button class="chip is-active" type="button" data-filter="all">Tümü</button>
          <button class="chip" type="button" data-filter="kiz">Kız çocuk</button>
          <button class="chip" type="button" data-filter="erkek">Erkek çocuk</button>
        </div>
        <div class="rw__controls">
          <button class="rw__icon" type="button" data-rw-prev aria-label="Önceki takım">${ARROW_L}</button>
          <button class="rw__icon rw__auto" type="button" data-rw-auto aria-pressed="false" aria-label="Otomatik geçiş">${PLAY}</button>
          <button class="rw__icon" type="button" data-rw-next aria-label="Sonraki takım">${ARROW_R}</button>
        </div>
      </div>
      <div class="rw__ticks" data-rw-ticks></div>
    </div>`;

  const $ = (s) => root.querySelector(s);
  const stage = $('[data-rw-stage]');
  const actors = $('[data-rw-actors]');
  const ticksEl = $('[data-rw-ticks]');
  const panel = $('[data-rw-panel]');
  const live = $('[data-rw-live]');
  const caption = $('[data-rw-caption]');
  const lb = $('[data-rw-lb]');
  const lbStage = $('[data-rw-lb-stage]');
  const autoBtn = $('[data-rw-auto]');
  const cursor = $('.rw__cursor');

  let list = [];
  let n = 0;
  let N = 0;
  let bodies = [];
  let index = 0;
  let target = 0;
  let cur = 0;
  let vel = 0;
  let W = 0;
  let H = 0;
  let unit = 200;
  let mobile = false;
  const fs = 1.08; // öndeki model %8 daha büyük
  let raf = 0;
  let last = 0;
  let still = false;
  let visible = false;
  let playing = false;
  let engaged = false;
  let panelHover = false;
  let zoomed = false;
  let timer = 0;
  let dragging = false;
  const sel = {}; // ürün → seçilen yaş

  /* ---------- Gövdeler ---------- */
  function build() {
    n = list.length;
    N = n * Math.ceil(8 / n); // halka en az 8 figürle dolu görünsün: az ürün varsa kopyalanır
    actors.innerHTML = '';
    bodies = [];
    for (let a = 0; a < N; a++) {
      const p = list[a % n];
      const el = document.createElement('div');
      el.className = 'rw__model';
      el.setAttribute('aria-hidden', 'true');
      el.innerHTML = `<span class="rw__shadow"></span><button type="button" class="rw__hit" tabindex="-1" aria-label="${esc(p.name)}"><img src="${p.image}" alt="" draggable="false" decoding="async" loading="${a < n ? 'eager' : 'lazy'}"></button>`;
      const img = el.querySelector('img');
      const s = { el, img, hit: el.querySelector('.rw__hit'), a, w: 0, blur: -1 };
      const ready = () => { img.classList.add('is-decoded'); s.w = el.offsetWidth; kick(); };
      if (img.complete && img.naturalWidth) ready(); else img.addEventListener('load', ready, { once: true });
      actors.appendChild(el);
      bodies.push(s);
    }
    ticksEl.innerHTML = list.map((p, i) => `<button type="button" class="rw__tick" data-rw-tick="${i}" aria-current="false" aria-label="${esc(p.name)}" style="--wall:${p.wall}"><span class="rw__tick-img"><img src="${p.image}" alt="" loading="lazy" decoding="async"></span><span class="rw__tick-label"><b>${pad(i)}</b>${esc(p.name)}</span><span class="rw__tick-bar"></span></button>`).join('');
    measure();
  }

  /* ---------- Ölçü ---------- */
  function measure() {
    const r = stage.getBoundingClientRect();
    W = r.width;
    H = r.height;
    mobile = innerWidth < 750;
    lb.style.top = `${stage.offsetTop}px`;
    lb.style.height = `${H}px`;
    const modelH = Math.max(200, Math.round(((H - 34) * (mobile ? 0.8 : 0.78)) / fs));
    stage.style.setProperty('--rw-model-h', `${modelH}px`);
    unit = Math.max(mobile ? 90 : 120, W * 0.3);
    bodies.forEach((s) => { s.w = s.el.offsetWidth || modelH * 0.3; });
    renderAll();
  }

  /* ---------- Yerleşim ---------- */
  function put(s, x, bottom, scale, op, blur, z) {
    const hw = (s.w * scale) / 2;
    if (x + hw < -4 || x - hw > W + 4) op = 0;
    s.el.style.transform = `translate3d(${x.toFixed(1)}px, ${(-bottom).toFixed(1)}px, 0) translateX(-50%) scale(${scale.toFixed(4)})`;
    s.el.style.opacity = op.toFixed(3);
    s.el.style.zIndex = z;
    s.el.style.visibility = op < 0.01 ? 'hidden' : '';
    s.el.style.pointerEvents = op < 0.5 ? 'none' : '';
    const b = Math.round(blur * 10) / 10;
    if (b !== s.blur) { s.blur = b; s.el.style.filter = b > 0.05 ? `blur(${b}px)` : ''; }
  }
  // Halka: 3D bir çemberin perspektif izdüşümü. Arka taraf ufuk çizgisine doğru küçülür.
  function renderAll() {
    if (!N || !W) return;
    const cx = 0.5 * W;
    const R = (mobile ? 0.72 : 0.62) * W;
    const P = (mobile ? 1.9 : 1.65) * W;
    const floor = H - 34;
    const horizon = 0.36 * H;
    const step = TAU / N;
    for (const s of bodies) {
      let phi = mod((s.a - cur) * step, TAU);
      if (phi > Math.PI) phi -= TAU;
      const z = R * (1 - Math.cos(phi));
      const persp = P / (P + z);
      const sl = Math.abs(phi) / step;
      const scale = persp * (1 + (fs - 1) * clamp(1 - sl, 0, 1));
      const x = cx + R * Math.sin(phi) * persp;
      const feet = horizon + (floor - horizon) * persp;
      const blur = sl <= 1 ? 1.8 * sl : Math.min(1.8 + (sl - 1) * 2, 6.5);
      const op = clamp((Math.cos(phi) + 0.55) / 0.3, 0, 1);
      put(s, x, H - feet, scale, op, blur, Math.round(scale * 1000));
      s.el.classList.toggle('is-front', sl < 0.5);
    }
  }

  /* ---------- Döngü ---------- */
  function frame(t) {
    raf = 0;
    const dt = last ? Math.min(0.034, (t - last) / 1000) : 1 / 60;
    last = t;
    if (reduce || dragging) { if (reduce && !dragging) { cur = target; vel = 0; } }
    if (!reduce && !dragging) {
      const h = dt / 3;
      for (let i = 0; i < 3; i++) { const acc = -K * (cur - target) - C * vel; vel += acc * h; cur += vel * h; }
    } else if (dragging) {
      cur += (target - cur) * (1 - Math.exp(-dt / 0.016));
    }
    const settled = Math.abs(cur - target) <= 0.0005 && Math.abs(vel) <= 0.0005 && !dragging;
    if (settled) { cur = target; vel = 0; }
    renderAll();
    setStill(settled);
    if (!settled && visible && !document.hidden) raf = requestAnimationFrame(frame);
    else last = 0;
  }
  function kick() { if (!raf && visible) { last = 0; raf = requestAnimationFrame(frame); } }
  function setStill(v) { if (v !== still) { still = v; root.classList.toggle('rw--still', v); } }

  /* ---------- Geçişler ---------- */
  function setIndex(i, silent) {
    const changed = i !== index || silent;
    index = i;
    kick();
    const front = mod(Math.round(target), N);
    bodies.forEach((s) => {
      let k = mod(s.a - front, N);
      if (k > N / 2) k -= N;
      const near = k !== 0 && Math.abs(k) <= 2;
      s.hit.tabIndex = near ? 0 : -1;
      s.el.toggleAttribute('aria-hidden', !near);
    });
    if (!changed) return;
    closeLb();
    root.style.setProperty('--rw-progress', ((index + 1) / n).toFixed(3));
    if (!silent && !reduce) { stage.classList.remove('is-sweep'); void stage.offsetWidth; stage.classList.add('is-sweep'); }
    if (!silent) live.textContent = `${pad(index)}: ${list[index].name}`;
    ticksEl.querySelectorAll('.rw__tick').forEach((b, j) => { b.setAttribute('aria-current', String(j === index)); b.classList.toggle('is-past', j < index); });
    const tk = ticksEl.children[index];
    if (tk && ticksEl.scrollWidth > ticksEl.clientWidth) ticksEl.scrollTo({ left: tk.offsetLeft - (ticksEl.clientWidth - tk.offsetWidth) / 2, behavior: reduce || silent ? 'auto' : 'smooth' });
    renderPanel(silent);
    restartBar();
  }
  function moveTo(T) { target = T; setStill(false); setIndex(mod(T, n)); }
  const next = () => moveTo(Math.round(target) + 1);
  const prev = () => moveTo(Math.round(target) - 1);
  function go(i) { let d = mod(i - index, n); if (d > n / 2) d -= n; if (d) moveTo(Math.round(target) + d); }

  /* ---------- Otomatik geçiş ---------- */
  function play(on) {
    playing = on;
    root.classList.toggle('is-playing', on);
    autoBtn.setAttribute('aria-pressed', String(on));
    autoBtn.setAttribute('aria-label', on ? 'Otomatik geçişi durdur' : 'Otomatik geçişi başlat');
    restartBar();
  }
  function restartBar() {
    clearTimeout(timer);
    const ticks = ticksEl.querySelectorAll('.rw__tick');
    ticks.forEach((t) => t.classList.remove('is-run'));
    if (!playing) return;
    void ticksEl.offsetWidth;
    ticks[index]?.classList.add('is-run');
    timer = setTimeout(() => {
      if (playing && visible && !dragging && !document.hidden && !panelHover && !zoomed && !engaged) next();
      else restartBar();
    }, SPEED);
  }
  function engage() { if (!engaged) { engaged = true; play(false); } }

  /* ---------- Panel ---------- */
  const sizeBtns = (p, attr = '') => (p.allSizes || p.sizes).map((s) => {
    const k = stockOf(p, s);
    const on = sel[p.id] === s;
    return `<button type="button" class="rw__pill${on ? ' is-on' : ''}${k <= 0 ? ' is-out' : ''}" data-rw-size="${s}" data-p="${p.id}"${attr} aria-pressed="${on}"${k <= 0 ? ' disabled' : ''}>${s}${k <= 0 ? '<small>Tükendi</small>' : ''}</button>`;
  }).join('');
  const noteOf = (p) => { const s = sel[p.id]; if (!s) return 'Yaş seçin'; const k = stockOf(p, s); return `${sizeLabel(s)} · ${k <= 2 ? `son ${k} adet` : 'stokta'}`; };

  const ages = (p) => { const a = p.allSizes || p.sizes; return `${a[0].split('-')[0]}–${a[a.length - 1].split('-')[1]} yaş`; };
  function renderPanel(silent) {
    const p = list[index];
    const pair = p.pair && byId(p.pair);
    root.style.setProperty('--rw-acc', p.accent);
    root.style.setProperty('--rw-tint', p.tint);
    root.style.setProperty('--rw-wall', p.wall || p.tint);
    // Bütün sayfa (başlık, mağaza bölümü) öndeki takımın fon rengini giyer
    document.documentElement.style.setProperty('--wall', p.wall || p.tint);
    document.querySelector('meta[name="theme-color"]')?.setAttribute('content', p.wall || p.tint);
    caption.innerHTML = [
      ['Takım', genderTxt(p)], ['Renk', p.colorName], ['Kod', p.sku || p.id], ['Yaş', ages(p)], ['Kumaş', p.line === 'klasik' ? 'Klasik gömlek' : 'İnterlok'],
    ].map(([k, v]) => `<div><dt>${k}</dt><dd>${esc(v)}</dd></div>`).join('');
    panel.innerHTML = `
      <div class="rw__p${silent ? '' : ' is-in'}">
        <p class="rw__p-no">${pad(index)} <span>/ ${pad(n - 1)}</span></p>
        <h2 class="rw__p-name">${esc(p.name)}</h2>
        <p class="rw__p-color">${esc(p.colorName)}</p>
        <p class="rw__p-price">${formatPrice(p.price)}${p.gift ? '<span class="rw__gift">Göz bandı hediyeli</span>' : ''}</p>
        <div class="rw__sizes">
          <div class="rw__sizes-head"><span>Yaş</span><span class="rw__sizes-note" data-rw-note>${noteOf(p)}</span></div>
          <div class="rw__pills" role="group" aria-label="Yaş seçimi">${sizeBtns(p)}</div>
        </div>
        <button type="button" class="rw__cta" data-rw-add><span class="rw__cta-add">Sepete ekle</span><span class="rw__cta-done">${CHECK}Sepete eklendi</span></button>
        <p class="rw__msg" data-rw-msg role="status" aria-live="polite"></p>
        <ul class="rw__details" role="list" aria-label="Takımın detayları">${SPOTS.map((s, i) => `<li class="rw__item" data-rw-card="${i + 1}" title="${esc(s.text)}"><span class="rw__num">${i + 1}</span>${esc(s.label)}</li>`).join('')}</ul>
        ${pair ? `
        <div class="rw__pair" data-rw-pair>
          <p class="rw__pair-note"><b>Kardeş kombini.</b> ${esc(pair.name)} aynı desende; ikisini birlikte ekleyin.</p>
          <div class="rw__pair-row">
            ${[p, pair].map((x) => `<label class="rw__pair-item"><img src="${x.image}" alt="" loading="lazy"><span><b>${esc(x.name)}</b><select data-rw-pair-size="${x.id}" aria-label="${esc(x.name)} için yaş"><option value="">Yaş seç</option>${x.sizes.map((s) => `<option value="${s}"${sel[x.id] === s ? ' selected' : ''}${stockOf(x, s) <= 0 ? ' disabled' : ''}>${s} yaş</option>`).join('')}</select></span></label>`).join('')}
          </div>
          <button type="button" class="rw__cta rw__cta--ghost" data-rw-pair-add>İkisini birlikte ekle · ${formatPrice(p.price + pair.price)}</button>
        </div>` : ''}
        <p class="rw__links"><button type="button" class="rw__more" data-rw-open>Ürün sayfası, 3D</button><a class="rw__more" href="${storyPath(p)}">Uyku masalı: ${esc((STORIES[p.id] || {}).title || 'Oku')}</a></p>
      </div>`;
  }

  function addOne(btn) {
    const p = list[index];
    const msg = panel.querySelector('[data-rw-msg]');
    msg.textContent = '';
    const s = sel[p.id];
    if (!s) {
      const pills = panel.querySelector('.rw__pills');
      pills.classList.remove('shake'); void pills.offsetWidth; pills.classList.add('shake');
      msg.textContent = 'Önce yaş seçin.';
      return;
    }
    if (hooks.add(p.id, s)) {
      btn.classList.add('is-added');
      if (navigator.vibrate && !reduce) navigator.vibrate(12);
      setTimeout(() => btn.classList.remove('is-added'), 1800);
    }
  }
  function addPair() {
    const p = list[index];
    const ids = [p.id, p.pair];
    const msg = panel.querySelector('[data-rw-msg]');
    const miss = ids.filter((id) => !panel.querySelector(`[data-rw-pair-size="${id}"]`).value);
    if (miss.length) { msg.textContent = `Yaş seçin: ${miss.map((id) => byId(id).name).join(', ')}`; return; }
    const ok = ids.every((id) => hooks.room(id, panel.querySelector(`[data-rw-pair-size="${id}"]`).value));
    if (!ok) return;
    ids.forEach((id) => hooks.add(id, panel.querySelector(`[data-rw-pair-size="${id}"]`).value, true));
    hooks.done('Kardeş kombini sepete eklendi.');
    const b = panel.querySelector('[data-rw-pair-add]');
    b.classList.add('is-added');
    b.textContent = 'İkisi de sepette';
  }

  // Panel satırı ↔ yakından bak noktası
  function hot(k, reveal) {
    root.querySelectorAll('.is-hot').forEach((x) => x.classList.remove('is-hot'));
    if (!k) return;
    lb.querySelector(`[data-rw-pin="${k}"]`)?.classList.add('is-hot');
    const row = panel.querySelector(`[data-rw-card="${k}"]`);
    row?.classList.add('is-hot');
    if (reveal && row && mobile) {
      const r = row.getBoundingClientRect();
      if (r.top < 0 || r.bottom > innerHeight - 100) scrollBy({ top: r.top - innerHeight * 0.4, behavior: reduce ? 'auto' : 'smooth' });
    }
  }

  /* ---------- Yakından bak ---------- */
  let lbTimer = 0;
  function openLb() {
    const p = list[index];
    const front = bodies.find((s) => s.el.classList.contains('is-front'));
    engage();
    hot(0);
    clearTimeout(lbTimer);
    lbStage.innerHTML = `<div class="rw__lb-model"><span class="rw__shadow"></span><span class="rw__lb-fig"><img src="${p.image}" alt="${esc(p.name)}" draggable="false">${SPOTS.map((s, i) => {
      const [x, y] = p.spots[s.key];
      return `<button type="button" class="rw__pin" data-rw-pin="${i + 1}" data-tip="${esc(s.label)}" style="left:${x * 100}%;top:${y * 100}%;--pi:${i + 1}" aria-label="${i + 1}: ${esc(s.label)}"><span class="rw__pin-dot">${i + 1}</span></button>`;
    }).join('')}</span></div>`;
    lb.querySelector('[data-rw-lb-kicker]').textContent = `${pad(index)} · ${genderTxt(p)}`;
    lb.querySelector('[data-rw-lb-name]').textContent = p.name;
    const model = lbStage.querySelector('.rw__lb-model');
    const sr = lbStage.getBoundingClientRect();
    model.style.setProperty('--rw-model-h', `${Math.max(160, Math.round(sr.height))}px`);
    zoomed = true;
    root.classList.add('rw--zoom');
    lb.setAttribute('aria-hidden', 'false');
    // FLIP: podyumdaki yerinden büyüyerek gelir
    if (!reduce && front) {
      const a = front.img.getBoundingClientRect();
      const b = model.querySelector('img').getBoundingClientRect();
      if (a.height && b.height) {
        model.style.transition = 'none';
        model.style.transformOrigin = '0 100%';
        model.style.transform = `translate3d(${a.left - b.left}px, ${a.bottom - b.bottom}px, 0) scale(${a.height / b.height})`;
        void model.offsetWidth;
        model.style.transition = '';
        model.style.transform = '';
      }
    }
    lb.querySelector('[data-rw-lb-close]').focus({ preventScroll: true });
  }
  function closeLb() {
    if (!zoomed) return;
    zoomed = false;
    const hadFocus = lb.contains(document.activeElement);
    root.classList.remove('rw--zoom');
    lb.setAttribute('aria-hidden', 'true');
    hot(0);
    lbTimer = setTimeout(() => { lbStage.innerHTML = ''; }, 900);
    if (hadFocus) stage.focus({ preventScroll: true });
    restartBar();
  }

  /* ---------- Tıklamalar ---------- */
  let suppress = 0;
  root.addEventListener('click', (e) => {
    if (performance.now() < suppress) { e.preventDefault(); e.stopPropagation(); return; }
    const t = e.target;
    const q = (s) => t.closest(s);
    if (q('[data-rw-lb-close]')) { closeLb(); return; }
    if (zoomed && (t === lbStage || t === lb || t.classList.contains('rw__lb-model'))) { closeLb(); return; }
    let b;
    if ((b = q('[data-rw-pin]'))) { engage(); hot(+b.dataset.rwPin, true); return; }
    if (q('[data-rw-next]')) { next(); return; }
    if (q('[data-rw-prev]')) { prev(); return; }
    if ((b = q('[data-rw-tick]'))) { go(+b.dataset.rwTick); return; }
    if (q('[data-rw-auto]')) { if (!playing) engaged = false; play(!playing); return; }
    if ((b = q('.rw__hit'))) {
      const s = bodies.find((x) => x.hit === b);
      const front = mod(Math.round(target), N);
      let k = mod(s.a - front, N);
      if (k > N / 2) k -= N;
      if (k === 0) openLb(); else moveTo(Math.round(target) + k);
      return;
    }
    if ((b = q('[data-rw-size]'))) {
      engage();
      const p = byId(b.dataset.p);
      sel[p.id] = b.dataset.rwSize;
      panel.querySelectorAll('[data-rw-size]').forEach((x) => { const on = x === b; x.classList.toggle('is-on', on); x.setAttribute('aria-pressed', String(on)); });
      panel.querySelector('[data-rw-note]').textContent = noteOf(p);
      panel.querySelector('[data-rw-msg]').textContent = '';
      const ps = panel.querySelector(`[data-rw-pair-size="${p.id}"]`);
      if (ps) ps.value = sel[p.id];
      return;
    }
    if ((b = q('[data-rw-add]'))) { engage(); addOne(b); return; }
    if (q('[data-rw-pair-add]')) { engage(); addPair(); return; }
    if (q('[data-rw-open]')) { engage(); hooks.open(list[index].id); }
  }, true);
  panel.addEventListener('change', (e) => {
    const s = e.target.closest('[data-rw-pair-size]');
    if (!s) return;
    engage();
    const id = s.dataset.rwPairSize;
    if (s.value) sel[id] = s.value;
    if (id === list[index].id) {
      panel.querySelectorAll('[data-rw-size]').forEach((x) => { const on = x.dataset.rwSize === s.value; x.classList.toggle('is-on', on); x.setAttribute('aria-pressed', String(on)); });
      panel.querySelector('[data-rw-note]').textContent = noteOf(list[index]);
    }
  });
  panel.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') panelHover = true; });
  panel.addEventListener('pointerleave', () => { panelHover = false; restartBar(); });
  panel.addEventListener('pointerover', (e) => { const r = e.pointerType === 'mouse' && e.target.closest('[data-rw-card]'); if (r) hot(+r.dataset.rwCard); });
  panel.addEventListener('pointerout', (e) => { const r = e.target.closest('[data-rw-card]'); if (r && !r.contains(e.relatedTarget)) hot(0); });

  /* ---------- Sürükleme ---------- */
  let ds = null;
  stage.addEventListener('pointerdown', (e) => {
    if (zoomed || (e.pointerType === 'mouse' && e.button !== 0)) return;
    ds = { x: e.clientX, y: e.clientY, t: target, id: e.pointerId, on: false, samples: [{ x: e.clientX, time: e.timeStamp }] };
  });
  stage.addEventListener('pointermove', (e) => {
    moveCursor(e);
    if (!ds || e.pointerId !== ds.id) return;
    if (e.pointerType === 'mouse' && !(e.buttons & 1)) { end(e); return; }
    const dx = e.clientX - ds.x;
    const dy = e.clientY - ds.y;
    if (!ds.on) {
      if (Math.abs(dy) > 10 && Math.abs(dy) > Math.abs(dx)) { ds = null; return; }
      if (Math.abs(dx) > 8 && Math.abs(dx) > 1.2 * Math.abs(dy)) {
        ds.on = true;
        dragging = true;
        root.classList.add('is-dragging');
        try { stage.setPointerCapture(e.pointerId); } catch { /* yok */ }
      } else return;
    }
    ds.samples.push({ x: e.clientX, time: e.timeStamp });
    if (ds.samples.length > 6) ds.samples.shift();
    target = ds.t - dx / unit;
    setStill(false);
    kick();
  });
  function end(e) {
    if (!ds) return;
    const d = ds;
    ds = null;
    if (!d.on) return;
    dragging = false;
    root.classList.remove('is-dragging');
    suppress = performance.now() + 60;
    const f = d.samples[0];
    const l = d.samples[d.samples.length - 1];
    const vx = l.time > f.time ? (l.x - f.x) / (l.time - f.time) : 0;
    const dx = (e.clientX ?? l.x) - d.x;
    const from = Math.round(d.t);
    if (mobile) {
      moveTo(Math.abs(dx) > 30 || Math.abs(vx) > 0.3 ? from - Math.sign(dx || -vx) : from);
      return;
    }
    let i = Math.round(target - (vx * 160) / unit);
    if (i === from && Math.abs(vx) > 0.3) i = from - Math.sign(vx);
    moveTo(clamp(i, from - 2, from + 2));
  }
  stage.addEventListener('pointerup', end);
  stage.addEventListener('pointercancel', end);

  // Dokunmatik yüzeyde yatay kaydırma
  let wAcc = 0;
  let wLock = 0;
  stage.addEventListener('wheel', (e) => {
    if (Math.abs(e.deltaX) <= Math.abs(e.deltaY)) return;
    e.preventDefault();
    if (performance.now() < wLock) return;
    wAcc += e.deltaX;
    if (Math.abs(wAcc) > 45) { if (wAcc > 0) next(); else prev(); wAcc = 0; wLock = performance.now() + 520; }
  }, { passive: false });
  stage.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowRight') { e.preventDefault(); next(); }
    if (e.key === 'ArrowLeft') { e.preventDefault(); prev(); }
  });
  root.addEventListener('keydown', (e) => { if (e.key === 'Escape' && zoomed) { e.stopPropagation(); closeLb(); } });

  /* ---------- İmleç ---------- */
  let cx = 0;
  let cy = 0;
  let tx = 0;
  let ty = 0;
  let craf = 0;
  function moveCursor(e) {
    if (!cursor || e.pointerType !== 'mouse') return;
    const r = stage.getBoundingClientRect();
    tx = e.clientX - r.left;
    ty = e.clientY - r.top;
    if (!cursor.classList.contains('is-on')) { cx = tx; cy = ty; cursor.classList.add('is-on'); }
    const hit = e.target.closest('.rw__hit');
    const front = hit && hit.parentElement.classList.contains('is-front');
    cursor.classList.toggle('is-view', !!front && !dragging);
    cursor.classList.toggle('is-link', !!hit && !front && !dragging);
    if (!craf) craf = requestAnimationFrame(cursorFrame);
  }
  function cursorFrame() {
    craf = 0;
    const k = reduce ? 1 : 0.18;
    cx += (tx - cx) * k;
    cy += (ty - cy) * k;
    cursor.style.transform = `translate3d(${cx.toFixed(1)}px, ${cy.toFixed(1)}px, 0)`;
    if (Math.hypot(tx - cx, ty - cy) > 0.2) craf = requestAnimationFrame(cursorFrame);
  }
  if (cursor) {
    root.classList.add('rw--cursor');
    stage.addEventListener('pointerleave', () => cursor.classList.remove('is-on', 'is-view', 'is-link'));
  }

  /* ---------- Görünürlük ---------- */
  const io = new IntersectionObserver((es) => {
    visible = es.some((x) => x.isIntersecting);
    if (visible) { kick(); restartBar(); } else clearTimeout(timer);
  }, { threshold: 0 });
  io.observe(stage);
  const reveal = new IntersectionObserver((es) => {
    if (!es.some((x) => x.isIntersecting)) return;
    reveal.disconnect();
    if (!reduce) cur = target - 1.15; // halka içeri dönerek gelir
    requestAnimationFrame(() => requestAnimationFrame(() => { root.classList.add('is-revealed'); kick(); }));
  }, { rootMargin: '0px 0px -22% 0px' });
  if (reduce) root.classList.add('is-revealed'); else reveal.observe(root);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) { kick(); restartBar(); } });
  let rt = 0;
  addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(measure, 120); });
  new ResizeObserver(() => measure()).observe(stage);

  /* ---------- Başlat ---------- */
  function setList(next) {
    list = next.length ? next : all;
    index = 0;
    target = 0;
    cur = reduce ? 0 : -1.15;
    vel = 0;
    build();
    setIndex(0, true);
    kick();
  }
  setList(all);
  play(!reduce);

  return {
    setFilter(fn) {
      root.querySelectorAll('.chip').forEach((c) => c.classList.toggle('is-active', fn.key === c.dataset.filter));
      closeLb();
      setList(all.filter(fn));
    },
    show(id) { const i = list.findIndex((p) => p.id === id); if (i >= 0) go(i); return i >= 0; },
  };
}
