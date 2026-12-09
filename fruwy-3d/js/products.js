/* Fruwy ürün verileri — açıklamalar fruwy.com ürün sayfalarından alınmıştır.
   bg: [açık renk 1, açık renk 2, leke 1, leke 2]  — her ürünün kendine ait arka planı
   pieces: 3D sahnede paketin etrafında duran freeze-dry parça tipleri */
window.FRUWY_PRODUCTS = [
  { key: 'mandalina', name: 'Mandalina', en: 'mandarin', cat: 'meyve', net: 15, slug: 'mandalina', color: '#4fb5b4',
    bg: ['#e4f6f3', '#fff1de', '#ffb066', '#7fd6cf'], pieces: ['segment'],
    desc: 'Taze mandalinanın doğal tatlılığı ve ferah aroması, ileri freeze-dry teknolojisiyle işlenerek hafif, çıtır ve keyifli bir atıştırmalığa dönüşür. Kendine özgü aroması, canlı rengi ve besin değerleri büyük ölçüde korunur.' },
  { key: 'cilek', name: 'Çilek', en: 'strawberry', cat: 'meyve', net: 15, slug: 'cilek', color: '#e0403f',
    bg: ['#ffe8e8', '#fff6ec', '#ff7d7d', '#ffc1b8'], pieces: ['strawberry'],
    desc: 'Mevsiminde özenle hasat edilen seçkin çilekler, ince dilimler halinde hazırlanarak freeze-dry teknolojisiyle işlenir. Doğal aroması, rengi ve besin değerleri korunurken hafif ve keyifli bir çıtırlık kazanır.' },
  { key: 'seftali', name: 'Şeftali', en: 'peach', cat: 'meyve', net: 20, slug: 'seftali', color: '#f5853c',
    bg: ['#fff0df', '#ffe6dc', '#ffa66b', '#ffd59a'], pieces: ['peach'],
    desc: 'Mevsiminde özenle hasat edilen şeftaliler, freeze-dry teknolojisi sayesinde doğal aroması korunarak hafif ve çıtır bir yapıya dönüştürülür. Ferahlatıcı tadını ve besin değerlerini ilk günkü doğallığıyla sunar.' },
  { key: 'incir', name: 'İncir', en: 'fig', cat: 'meyve', net: 30, slug: 'incir', color: '#8b93b4',
    bg: ['#eef0fb', '#fbeef3', '#b3b9e6', '#ec9fbd'], pieces: ['fig'],
    desc: 'Taze incirin doğal tatlılığı ve yumuşak dokusu, freeze-dry teknolojisiyle hafif, çıtır ve keyifli bir atıştırmalığa dönüşür. Zengin aroması, doğal rengi ve besin değerleri büyük ölçüde korunur.' },
  { key: 'mango', name: 'Mango', en: 'mango', cat: 'meyve', net: 20, slug: 'mango', color: '#f4b326',
    bg: ['#fff7d6', '#ffeacb', '#ffd04f', '#ffad5c'], pieces: ['chunk'],
    desc: 'Mevsiminde özenle seçilen mangolar, yoğun tropikal aroması ve doğal tatlılığını koruyacak şekilde freeze-dry teknolojisiyle işlenir. Zengin aroması ve canlı rengi korunurken hafif bir çıtırlık kazanır.' },
  { key: 'muz', name: 'Muz', en: 'banana', cat: 'meyve', net: 30, slug: 'muz', color: '#9a45d4',
    bg: ['#f3eaff', '#fff8dc', '#c99cf2', '#ffe27a'], pieces: ['banana'],
    desc: 'Mevsiminde özenle seçilen muzlar, doğal lezzetini ve besin değerlerini koruyacak şekilde freeze-dry teknolojisiyle kurutulur. Kendine özgü tatlı aroması korunurken hafif ve keyifli bir çıtırlık kazanır.' },
  { key: 'ahududu', name: 'Ahududu', en: 'raspberry', cat: 'meyve', net: 20, slug: 'ahududu', color: '#e8457a',
    bg: ['#ffe7ef', '#fff4ef', '#ff7aa6', '#ffc6d6'], pieces: ['raspberry'],
    desc: 'Mevsiminde özenle hasat edilen ahududular, yoğun aroması ve hassas yapısı korunacak şekilde freeze-dry teknolojisiyle işlenir. Kendine özgü ekşi-tatlı dengesi korunurken hafif ve keyifli bir çıtırlık kazanır.' },
  { key: 'bogurtlen', name: 'Böğürtlen', en: 'blackberry', cat: 'meyve', net: 20, slug: 'bogurtlen', color: '#5e4a72',
    bg: ['#efe8f8', '#fbeff6', '#a283cc', '#e3a9d9'], pieces: ['blackberry'],
    desc: 'Mevsiminde özenle hasat edilen böğürtlenler, hafif ekşi-tatlı dengesi korunacak şekilde freeze-dry teknolojisiyle işlenir. Canlı rengi ve zengin aroması korunurken hafif ve keyifli bir çıtırlık kazanır.' },
  { key: 'elma', name: 'Elma', en: 'apple', cat: 'meyve', net: 20, slug: 'elma', color: '#8fb34d',
    bg: ['#eef8e2', '#fffbe9', '#acd877', '#ff9e8c'], pieces: ['apple'],
    desc: 'Özenle seçilen taze elmalar, freeze-dry teknolojisiyle kurutularak hafif, çıtır ve yoğun aromalı bir atıştırmalığa dönüşür. Elmanın doğal lezzeti ve besin değerleri büyük ölçüde korunur.' },
  { key: 'kayisi', name: 'Kayısı', en: 'apricot', cat: 'meyve', net: 20, slug: 'kayisi', color: '#9cbf4f',
    bg: ['#f1f8e4', '#fff0dc', '#bcdb8b', '#ffb872'], pieces: ['peach'],
    desc: 'Mevsiminde özenle hasat edilen kayısılar, dengeli tatlı-ekşi aroması korunacak şekilde freeze-dry teknolojisiyle işlenir. Canlı rengi ve zengin aroması korunurken hafif ve keyifli bir çıtırlık kazanır.' },
  { key: 'portakal', name: 'Portakal', en: 'orange', cat: 'meyve', net: 20, slug: 'portakal', color: '#f27aa3',
    bg: ['#ffeef4', '#fff3e0', '#ffa3c3', '#ffb54d'], pieces: ['segment'],
    desc: 'Mevsiminde özenle seçilen portakallar, ferah aroması ve doğal tatlılığını koruyacak şekilde freeze-dry teknolojisiyle işlenir. Canlı aroması ve rengi korunurken hafif ve keyifli bir çıtırlık kazanır.' },
  { key: 'ananas', name: 'Ananas', en: 'pineapple', cat: 'meyve', net: 20, slug: 'ananas', color: '#4f9a4a',
    bg: ['#e9f6e6', '#fff8d6', '#93d18c', '#ffe066'], pieces: ['pineapple'],
    desc: 'Mevsiminde özenle seçilen ananaslar, tropikal aroması ve dengeli tatlı-ekşi yapısını koruyacak şekilde freeze-dry teknolojisiyle işlenir. Canlı aroması ve rengi korunurken hafif bir çıtırlık kazanır.' },
  { key: 'ejder', name: 'Ejder Meyvesi', en: 'dragon fruit', cat: 'meyve', net: 20, slug: 'ejder-meyvesi', color: '#7fb3d0',
    bg: ['#e6f3fb', '#fdebf4', '#9fd2f0', '#f38bc0'], pieces: ['dragon'],
    desc: 'Mevsiminde özenle seçilen mor ejder meyveleri, egzotik aroması ve hafif tatlı yapısını koruyacak şekilde freeze-dry teknolojisiyle işlenir. Canlı rengi ve ferah aroması korunurken hafif bir çıtırlık kazanır.' },
  { key: 'hurma', name: 'Cennet Hurması', en: 'persimmon', cat: 'meyve', net: 20, slug: 'cennet-hurmasi', color: '#6b84c2',
    bg: ['#eaedfb', '#fff1e2', '#a3aee8', '#ffae63'], pieces: ['persimmon'],
    desc: 'Mevsiminde özenle hasat edilen cennet hurmaları, doğal tatlılığı ve yoğun aroması korunacak şekilde freeze-dry teknolojisiyle işlenir. Yumuşak lezzet karakteri korunurken hafif ve keyifli bir çıtırlık kazanır.' },
  { key: 'muzcilek', name: 'Muz & Çilek', en: 'banana & strawberry', cat: 'meyve', net: 20, slug: 'muz-cilek', color: '#c63fc0',
    bg: ['#f7e8ff', '#ffeef0', '#d18af2', '#ff8fa0'], pieces: ['banana', 'strawberry'],
    desc: 'Özenle seçilen muz ve çilekler, doğal tatlılıkları ve aromaları korunacak şekilde freeze-dry teknolojisiyle işlenir. Muzun yumuşak tatlılığı ile çileğin ferah aroması dengeli bir uyum yakalar.' },
  { key: 'sebze', name: 'Sebze Mix', en: 'vegetable mix', cat: 'sebze', net: 20, slug: 'sebze-mix', color: '#8aa84a',
    bg: ['#f3faeb', '#fff8e6', '#a3d672', '#ffc54d'], pieces: ['pea', 'corn', 'carrot'],
    desc: 'Özenle seçilen mısır, havuç ve bezelye; doğal renkleri, aromaları ve besin değerleri korunacak şekilde freeze-dry teknolojisiyle işlenir. Sebzelerin kendine özgü tatları canlılığını korurken hafif bir çıtırlık kazanır.' },
];

/* Anasayfa galerisi (fruwy.com'daki ürün fotoğrafları) */
window.FRUWY_GALLERY = [
  ['mandalina', 'Mandalina'], ['incir', 'İncir'], ['seftali', 'Şeftali'],
  ['ahududu', 'Ahududu'], ['bogurtlen', 'Böğürtlen'], ['elma', 'Elma'],
  ['mango', 'Mango'], ['muz', 'Muz'], ['ananas', 'Ananas'],
];

/* ---------- v5: mağaza verileri ----------
   price: ÖRNEK fiyatlardır. fruwy.com'da şu an tüm ürünler ₺0,00 görünüyor; gerçek fiyatlar gelince burada güncellenir.
   pal:   [açık, canlı] — paketin rengiyle ZIT, cıvıl cıvıl arka plan (paket öne çıksın diye)
   tag:   kısa tanıtım cümlesi */
(() => {
  const PRICE = { 15: 89.90, 20: 99.90, 30: 129.90 };
  const PAL = {
    mandalina: ['#ffe28c', '#ff8a2a'], cilek: ['#d4ffe9', '#3fd39b'], seftali: ['#ece0ff', '#a283ff'],
    incir: ['#ffe0ec', '#ff7fb0'], mango: ['#dbe7ff', '#5b8cff'], muz: ['#fff6b0', '#ffcc12'],
    ahududu: ['#f3ffc2', '#a6e22e'], bogurtlen: ['#ffe6cc', '#ffa457'], elma: ['#ffe0d8', '#ff6f5e'],
    kayisi: ['#ffe9b3', '#ffad2e'], portakal: ['#ffe7b0', '#ff9416'], ananas: ['#ffe0f3', '#ff6fc8'],
    ejder: ['#ffe0f1', '#ff3fa0'], hurma: ['#ffe2c4', '#ff8836'], muzcilek: ['#fbffc4', '#cdea2e'], sebze: ['#ffe1d6', '#ff7a55'],
  };
  const TAG = {
    mandalina: 'Güneş gibi ferah, kıtır kıtır.', cilek: 'Yazın en tatlı hali, her mevsim.', seftali: 'Yumuşacık aroma, çıtır doku.',
    incir: 'Bal tadında doğal bir mola.', mango: 'Tropik bir mola, cebinde.', muz: 'Hafif, tatlı ve enerjik.',
    ahududu: 'Ekşi-tatlı, minik ve güçlü.', bogurtlen: 'Koyu renk, derin lezzet.', elma: 'Klasik lezzet, yeni çıtırlık.',
    kayisi: 'Malatya güneşi her lokmada.', portakal: 'Narenciye ferahlığı, çıtır halde.', ananas: 'Tatlı-ekşi tropik çıtırlık.',
    ejder: 'Egzotik renk, çıtır doku.', hurma: 'Sonbaharın tatlı hazinesi.', muzcilek: 'İki favori, tek pakette.', sebze: 'Bahçeden çıtır bir avuç.',
  };
  window.FRUWY_PRODUCTS.forEach(p => { p.price = PRICE[p.net]; p.pal = PAL[p.key]; p.tag = TAG[p.key]; });
  window.FRUWY_BUNDLES = [
    { id: 'tanisma', name: 'Tanışma Seti', desc: '5 farklı çeşit, 5 paket. Fruwy ile tanışmanın en lezzetli yolu.', keys: ['mandalina', 'cilek', 'mango', 'muz', 'seftali'], price: 449.90, pal: ['#fff0a8', '#ff9a3c'] },
    { id: 'tropik', name: 'Tropik Kutu', desc: 'Mango, ananas, ejder meyvesi ve muz. Yaz her an.', keys: ['mango', 'ananas', 'ejder', 'muz'], price: 389.90, pal: ['#d9fff0', '#2fd1a5'] },
    { id: 'aile', name: 'Aile Kutusu', desc: '10 çeşit, 10 paket. Evdeki herkesin favorisi içinde.', keys: ['mandalina', 'cilek', 'seftali', 'incir', 'mango', 'muz', 'ahududu', 'elma', 'kayisi', 'sebze'], price: 899.90, pal: ['#f1e3ff', '#b27dff'] },
  ];
  const sum = (b) => b.keys.reduce((s, k) => s + window.FRUWY_PRODUCTS.find(p => p.key === k).price, 0);
  window.FRUWY_BUNDLES.forEach(b => { b.was = Math.round(sum(b) * 100) / 100; });
})();
