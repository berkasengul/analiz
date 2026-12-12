/* NATUVA — ürün sayfası: canlı 3D görünüm + fotoğraflar */
(() => {
  'use strict';
  const { $, $$ } = window.NAT;
  const pv = $('.pv');
  const cv = $('[data-pv3d]');
  const phs = $$('.pv__ph'), th = $$('[data-ph]');
  let st = null;
  function show(k) {
    th.forEach((b) => b.classList.toggle('is-on', b.dataset.ph === String(k)));
    phs.forEach((p) => p.classList.toggle('is-on', p.dataset.phi === String(k)));
    if (cv) cv.classList.toggle('is-on', k === '3d');
    pv.classList.toggle('ph-mode', k !== '3d');
    if (st) (k === '3d' ? st.start() : st.stop());
  }
  th.forEach((b) => b.addEventListener('click', () => show(b.dataset.ph)));
  if (cv && window.N3D && N3D.ok) {
    st = new N3D.Stage(cv, { pointer: false, fov: 22 });
    const wide = ['jar300', 'jarM', 'box'].includes((window.NATUVA_DATA.p3d[cv.dataset.pv3d] || {}).shape);
    st.add('p', cv.dataset.pv3d, { x: 0, y: -.02, s: wide ? .62 : .8, ry: -.3, auto: .28, o: 1, float: .6, wmax: .9 })
      .then(() => { const s = st.slots.p; s.cur.s *= .8; s.cur.o = 0; })
      .catch((e) => { console.warn(e); show(0); });
    st.draggable('p', cv);
  } else if (cv) {
    cv.remove(); $('.pv3d') && $('.pv3d').remove(); $('.pv__hint') && $('.pv__hint').remove();
    show(0);
  }
})();
