/* ==========================================================
   FRUWY — Anasayfa v6 (sade, kurumsal)
   3D yalnızca hero'da: 5 paket yan yana, ortadaki sürüklenerek çevrilir.
   Diğer bölümler yalnızca belirerek gelir; kaydırma animasyonu yok.
   ========================================================== */
(() => {
  'use strict';
  const UI = window.FRUWY_UI, byKey = UI.byKey;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];

  // hero etiketleri (isim + fiyat)
  $$('.hero__row [data-static]').forEach(s => { const p = byKey[s.dataset.key], t = s.nextElementSibling; if (p && t) t.innerHTML = `${p.name}<b>${UI.money(p.price)}</b>`; });

  // öne çıkan 8 ürün + paketler
  const FEATURED = ['mandalina', 'cilek', 'mango', 'muz', 'seftali', 'ahududu', 'ejder', 'sebze'];
  UI.renderGrid($('#grid'), FEATURED.map(k => byKey[k]));
  UI.renderBundles($('#bundles'));

  // galeri: fotoğrafa tıklayınca ürün sayfasında o ürün açılır
  $('#gallery').innerHTML = window.FRUWY_GALLERY.slice(0, 8).map(([k, n], i) =>
    `<a class="gallery__item g${i} rv" href="urunler.html?urun=${k}"><img src="assets/img/gallery/${k}.webp" alt="Fruwy ${n}" loading="lazy"><span>${n}<i>→</i></span></a>`).join('');
  UI.observe();

  // hero 3D sahnesi
  const hero = $('#hero'), main = $('.hero .slot--main');
  window.FruwyStage(hero, {
    main, statics: $$('.hero__row [data-static]'), key: main.dataset.key,
    spread: 1.05, pieces: 6,
  });
  // sürüklerken bağlantıya gitmesin
  main.addEventListener('click', (e) => { if (main._dragged) e.preventDefault(); });
  main.addEventListener('dragstart', (e) => e.preventDefault());
  $$('.hero__row .slot').forEach(a => a.addEventListener('dragstart', (e) => e.preventDefault()));
})();
