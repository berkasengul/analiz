// Ürün kataloğu (SESA Tekstil, 2026 kış). `image`: gerçek çekimden arka planı silinmiş, çocuk modelli dikey
// görsel; `photo` aynı görseli 3D sahnede kaideye koyar (figure3d.js photoFigure).
//
// Stok: depo listesindeki her yaş grubu (1-5, 5-9, 9-13) bir seridir; seri o gruptaki her yaştan eşit adet
// içerir (ör. "1-5 yaş = 4 adet" → 1-2, 2-3, 3-4, 4-5 yaşlarından birer adet). `stock` yaş başına adettir.
// Stok değişince yalnızca `groups` satırını güncelleyin.

export const BRAND = 'SESA KIDS';

// Yaş grupları → katalog görselindeki yaşlar
const GROUP = {
  '1-5': ['1-2', '2-3', '3-4', '4-5'],
  '5-9': ['5-6', '6-7', '7-8', '8-9'],
  '9-13': ['9-10', '10-11', '11-12', '12-13'],
  '10-14': ['10-11', '11-12', '12-13', '13-14'],
};

// Fiyat henüz bildirilmedi: tüm ürünlerde geçici fiyat. Gerçek fiyat gelince her ürünün `price` alanına yazın.
const FIYAT = 449;

// `wall`: stüdyo fonunun boya rengi (logo mavisi, pembesi, turuncusu); takımın renkleriyle üçlü uyum kurar.
const make = (o) => {
  const stock = {};
  for (const [g, n] of Object.entries(o.groups)) {
    const ages = GROUP[g];
    ages.forEach((a) => { stock[a] = (stock[a] || 0) + n / ages.length; });
  }
  return {
    price: FIYAT, line: 'interlok',
    // Etiket noktaları: kesilmiş görselde (baştan ayağa) 0–1 arası x, y
    spots: { yaka: [0.5, 0.19], baski: [0.5, 0.32], desen: [0.42, 0.68], manset: [0.6, 0.93] },
    ...o,
    id: o.code, sku: o.code, code: `${o.gender === 'erkek' ? 'Erkek' : 'Kız'} çocuk · ${o.code}`, image: `assets/urun/${o.code.toLowerCase()}.webp`, photo: `assets/urun/${o.code.toLowerCase()}.webp`,
    stock, allSizes: o.chart, sizes: o.chart.filter((a) => stock[a] > 0),
  };
};

const ALL = ['1-2', '2-3', '3-4', '4-5', '5-6', '6-7', '7-8', '8-9', '9-10', '10-11', '11-12', '12-13'];
const TEEN = ['9-10', '10-11', '11-12', '12-13'];

const CATALOG = [
  make({
    code: '3020', wall: '#8fcdf7', slug: 'yilbasi-erkek', pair: '4013', gender: 'erkek', name: 'Erkek Yılbaşı Takımı',
    accent: '#d3262e', tint: '#fdeaea', podium: '#f6c4c6',
    colorName: 'Kırmızı / Noel Baba, çam ağacı ve kurabiye desenli', chart: ALL,
    groups: { '1-5': 8, '5-9': 8, '9-13': 8 },
    desc: 'Kırmızı interlok kumaş üzerinde Noel Baba, süslü çam ağaçları, hediye paketleri ve zencefilli kurabiyeler. Ribanalı yaka, bilek ve paçalar.',
  }),
  make({
    code: '4013', wall: '#f6b3dc', slug: 'yilbasi-kiz', pair: '3020', gender: 'kiz', name: 'Kız Yılbaşı Takımı',
    accent: '#d3262e', tint: '#fdeaea', podium: '#f6c4c6',
    colorName: 'Kırmızı / Noel Baba, çam ağacı ve kurabiye desenli', chart: ALL,
    groups: { '1-5': 8, '5-9': 8, '9-13': 8 },
    desc: 'Kırmızı interlok kumaş üzerinde Noel Baba, süslü çam ağaçları, hediye paketleri ve zencefilli kurabiyeler. Ribanalı yaka, bilek ve paçalar.',
  }),
  make({
    code: '3010', wall: '#ffb072', slug: 'oyun-kolu', gender: 'erkek', name: 'Oyun Kolu Takımı',
    accent: '#14958c', tint: '#e2f6f3', podium: '#aee3dc',
    colorName: 'Turkuaz / Oyun kolu desenli', chart: ALL,
    groups: { '1-5': 4, '5-9': 4, '9-13': 4 },
    desc: 'Turkuaz zemin üzerinde rengârenk oyun kolları, "START", "OK", "TRY AGAIN" yazıları. Baştan aşağı desenli üst ve manşetli alt.',
  }),
  make({
    code: '4014', wall: '#7cc0f2', slug: 'yavru-ceylan', gender: 'kiz', name: 'Yavru Ceylan Takımı',
    accent: '#e07aa0', tint: '#fdeef4', podium: '#f7c9da',
    colorName: 'Pembe üst / Ekru desenli alt', chart: ALL,
    groups: { '1-5': 4, '5-9': 4, '9-13': 4 },
    desc: 'Pembe üstte yavru ceylana sarılan kız baskısı; ekru altta ceylan, çiçek ve bulut desenleri. Pembe manşetli paçalar.',
  }),
  make({
    code: '3025', wall: '#ffc08a', slug: 'gol', gender: 'erkek', name: 'Gol Takımı',
    accent: '#1f4fc8', tint: '#e6edfc', podium: '#b9cbf5',
    colorName: 'Saks mavisi / Futbol baskılı', chart: ['5-6', '6-7', '7-8', '8-9', ...TEEN],
    groups: { '5-9': 4, '9-13': 4 },
    desc: 'Saks mavisi üstte "GOAL!" yazılı top ve kale baskısı; altta top, kale, kupa ve saha desenleri.',
  }),
  make({
    code: '4002', wall: '#f39acf', slug: 'renkli-cilekler', gender: 'kiz', name: 'Renkli Çilekler Takımı',
    accent: '#d9455f', tint: '#fdf3ea', podium: '#f5d5c6',
    colorName: 'Krem / Renkli çilekler', chart: ALL,
    groups: { '1-5': 4, '5-9': 4, '9-13': 4 },
    desc: 'Krem zemin üzerinde kırmızı, turuncu ve mor çilekler. Sade, yumuşak interlok; manşetli bilek ve paçalar.',
  }),
  make({
    code: '3024', wall: '#f6b3dc', slug: 'mint-dinozorlar', gender: 'erkek', name: 'Mint Dinozorlar Takımı',
    accent: '#5f9a72', tint: '#ecf4ee', podium: '#c4dccb',
    colorName: 'Mint yeşili / Dinozor desenli', chart: ALL,
    groups: { '5-9': 4, '9-13': 4 },
    desc: 'Mint yeşili zeminde origami tarzı dinozorlar, palmiyeler ve yanardağlar. Üst ve alt baştan aşağı desenli.',
  }),
  make({
    code: '4010', wall: '#8fcdf7', slug: 'kedicikler', gender: 'kiz', name: 'Kedicikler Takımı',
    accent: '#e98a3a', tint: '#fdf4ea', podium: '#f6d8b8',
    colorName: 'Krem / Kedi ve kelebek desenli', chart: ALL,
    groups: { '1-5': 4, '5-9': 4, '9-13': 4 },
    desc: 'Krem zemin üzerinde uyuyan turuncu, pembe ve gri kedicikler ile kelebekler. Manşetli bilek ve paçalar.',
  }),
  make({
    code: 'D-1003', wall: '#7cc0f2', slug: 'kirmizi-ekose-gomlek', gender: 'erkek', name: 'Kırmızı Ekose Gömlek Takım', line: 'klasik', gift: true,
    accent: '#b3202a', tint: '#fbe9ea', podium: '#efc0c3',
    colorName: 'Kırmızı / Siyah ekose', chart: ['5-6', '6-7', '7-8', '8-9', '10-11', '11-12', '12-13', '13-14'],
    groups: { '5-9': 4, '10-14': 4 },
    desc: 'Kırmızı-siyah ekose, yakalı ve düğmeli gömlek üst, göğüs cepli; düz paçalı alt. Uyku göz bandı hediyeli.',
  }),
  make({
    code: '4012', wall: '#ffb072', slug: 'cicek-madalyon', gender: 'kiz', name: 'Çiçek Madalyon Takımı',
    accent: '#e48aa2', tint: '#fdf0f3', podium: '#f6cdd8',
    colorName: 'Açık pembe / Çiçek baskılı, çizgili alt', chart: ALL,
    groups: { '5-9': 4, '9-13': 4 },
    desc: 'Açık pembe üstte madalyon içinde çiçek buketi baskısı; pembe-ekru çizgili altta çiçek madalyonları.',
  }),
  make({
    code: '3022', wall: '#f39acf', slug: 'futbol-desenli', gender: 'erkek', name: 'Futbol Desenli Takım',
    accent: '#1f4fc8', tint: '#e6edfc', podium: '#b9cbf5',
    colorName: 'Saks mavisi / Futbol desenli', chart: ['1-2', '2-3', '3-4', '4-5', '5-6', '6-7', '7-8', '8-9'],
    groups: { '1-5': 4 },
    desc: 'Saks mavisi zeminde futbol topları, kaleler, kupalar, kaleci eldivenleri ve sahalar. Üst ve alt baştan aşağı desenli.',
  }),
  make({
    code: '3015', wall: '#8fcdf7', slug: 'arazi-araci', gender: 'erkek', name: 'Arazi Aracı Takımı',
    accent: '#c08a3e', tint: '#eef0ef', podium: '#cfd5d3',
    colorName: 'Antrasit / Hardal arazi aracı baskılı', chart: TEEN,
    groups: { '9-13': 4 },
    desc: 'Antrasit üstte hardal rengi arazi aracı baskısı; altta arazi araçları ve boya sıçramaları. Manşetli bilek ve paçalar.',
  }),
  make({
    code: '3019', wall: '#ffb072', slug: 'lacivert-dinozorlar', gender: 'erkek', name: 'Lacivert Dinozorlar Takımı',
    accent: '#e07a2c', tint: '#e8eef3', podium: '#bccbd8',
    colorName: 'Lacivert / Dinozor desenli', chart: ['1-2', '2-3', '3-4', '4-5'],
    groups: { '1-5': 4 },
    desc: 'Lacivert zeminde turuncu ve yeşil origami dinozorlar, palmiyeler ve yanardağlar. Üst ve alt baştan aşağı desenli.',
  }),
];

// Ana sayfadaki büyük vitrin ilk HERO_COUNT ürünü gösterir (sezon: yılbaşı önde), tümü aşağıdaki bölümlerde.
export const PRODUCTS = CATALOG;
export const HERO_COUNT = 5;

// Detay noktaları (fotoğraf içinde 0–1 arası x, y)
export const SPOTS = [
  { key: 'yaka', label: 'Yumuşak yaka', text: 'Boyunu sarmayan, rahat ribanalı yaka.' },
  { key: 'baski', label: 'Ön baskı', text: 'Takımın hikâyesini anlatan baskı.' },
  { key: 'desen', label: 'Desenli alt', text: 'Üstle uyumlu, baştan aşağı desenli alt.' },
  { key: 'manset', label: 'Manşetli paça', text: 'Uykuda yukarı kaymayan manşetli paçalar.' },
];

export const byId = (id) => PRODUCTS.find((p) => p.id === id);
export const stockOf = (p, size) => (p.stock && p.stock[size]) || 0;
export const totalStock = (p) => Object.values(p.stock || {}).reduce((a, b) => a + b, 0);

const fmt = new Intl.NumberFormat('tr-TR', { style: 'currency', currency: 'TRY', maximumFractionDigits: 0 });
export const formatPrice = (n) => fmt.format(n);
export const sizeLabel = (s) => `${s} Yaş`;
