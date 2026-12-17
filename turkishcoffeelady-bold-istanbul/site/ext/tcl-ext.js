// Turkish Coffee Lady · site extensions: in-site shop (product groups, product pages, bag),
// home showcase under the opening film, holiday edit, 10th-anniversary strip, Turkish Bazaar and Hasan Kale pages.
import * as THREE from "three";
import { RGBELoader } from "three/addons/loaders/RGBELoader.js";

const BASE = new URL("../", import.meta.url).href;
const U = (p) => new URL(p, BASE).href;
// On the Shopify theme the store is this same site (cart permalink → checkout); elsewhere it is the live store.
const SHOP = window.TCL_SHOP || null;
// The theme can also be installed on a store that does not sell this catalogue (a development or test
// store). Then the live data says nothing about our products: nothing is dropped and checkout goes to the
// live Turkish Coffee Lady store. Recognised by the four coffee bags, the book bundle and the gift card.
const ANCHORS = [44245124677872, 44245126054128, 44245128511728, 44245151645936, 51180079972592, 47223229645040];
const FOREIGN = !!(SHOP && SHOP.v && !ANCHORS.some((id) => SHOP.v[id]));
const STORE = SHOP && !FOREIGN ? String(SHOP.root || "/").replace(/\/$/, "") : "https://turkishcoffeelady.com";
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

/* ------------------------------------------------------------------ copy */
const T = {
  en: {
    nav: { products: "Products", bazaar: "Turkish Bazaar", art: "Hasan Kale", all: "All products", holiday: "Holiday gifts", shop: "Shop", menuShop: "Shop all" },
    groups: {
      iced: ["Iced Turkish Coffee", "Five cities in a can"],
      coffee: ["Turkish Coffee", "Ground for the cezve"],
      book: ["The Book & Gifts", "Brew Your Dream, gift cards"],
      bazaar: ["Turkish Bazaar", "Ceramics, the evil eye, coffee sets"],
      art: ["Hasan Kale", "Original works"],
      holiday: ["Holiday Gift Guide", "Wrapped for the season"],
    },
    iced: {
      title: "Iced Turkish coffee",
      lead: "The world's first, in a can. Five cities of Türkiye, cold and with zero sugar.",
      size: "8.5 fl oz · 250 ml · zero sugar",
      live: "Available now in the Holiday Bundle",
      soon: "Coming soon",
      badge: "Coming soon",
      fresh: "New",
      pre: "Pre-order",
      view: "Explore",
      notify: "Get notified",
      hint: "Drag to turn the can",
      open: "Open",
    },
    cats: { title: "Shop the house", lead: "Everything the Turkish Coffee Lady pours, gifts and hangs on the wall, in one place." },
    holiday: {
      title: ["A gift with", "a story inside"],
      lead: "The Brew Your Dream Holiday Bundle: the founder's book and a can of Bold Istanbul, ready to pre-order for the season.",
      price: "$29.95",
      note: "Pre-order · delivery after December 23, 2026",
      cta: "Pre-order the bundle",
      guide: "Holiday gift guide",
      decade: "Ten years of the Turkish Coffee Lady",
    },
    decade: {
      title: ["A decade", "of courage"],
      lead: "One cezve, a hand-drawn food truck and a sentence she refused to believe: nobody in America drinks Turkish coffee.",
      cta: "Read the story",
    },
    page: {
      home: "Home", shop: "Shop", add: "Add to bag", added: "Added to your bag", preorder: "Pre-order", buy: "Buy now", qty: "Quantity",
      details: "Details", related: "You may also like", soon: "Coming soon", amount: "Amount", from: "from", view: "View", items: (n) => `${n} ${n === 1 ? "piece" : "pieces"}`,
      zoom: "Drag to turn · click a photo to enlarge", close: "Close",
    },
    bag: {
      title: "Your bag", empty: "Your bag is empty.", browse: "Browse the shop", subtotal: "Subtotal", checkout: "Secure checkout",
      note: "Payment is completed on the Turkish Coffee Lady secure checkout. Shipping and taxes are calculated there.",
      remove: "Remove", open: (n) => `Open bag, ${n} ${n === 1 ? "item" : "items"}`,
    },
    pages: {
      all: ["All products", "Coffee for the cezve and the fridge, the founder's book, and the table around the cup."],
      iced: ["Iced Turkish Coffee", "The world's first iced Turkish coffee in a can. Bold Istanbul is here; four more cities follow."],
      coffee: ["Turkish Coffee", "Premium ground coffee from 100% Arabica beans, ground fine for the slow cezve brew. 8.8 oz · 250 g each."],
      book: ["The Book & Gifts", "Brew Your Dream, the story behind the brand, and gift cards for the coffee lovers on your list."],
      bazaar: ["Turkish Bazaar", "The table around the cup: hand-painted ceramics, the evil eye and coffee sets chosen in Türkiye."],
      art: ["Hasan Kale", "Original works by the micro-artist whose Istanbul is painted on every Bold Istanbul can. Each comes with a certificate of authenticity."],
      holiday: ["Holiday Gift Guide", "Gifts for every name on the list, from a $10 e-gift card to an original by Hasan Kale."],
    },
    guide: { under50: "Under $50", story: "A gift with a story", table: "For the table", collector: "For the collector" },
    brew: { title: "Brewing in a cezve", steps: ["One heaped teaspoon of coffee per cup of cold water.", "Sugar, if you like it, goes in now. Stir once.", "Warm slowly over low heat until the foam rises.", "Pour the foam first, then the coffee. Let it settle."] },
  },
  tr: {
    nav: { products: "Ürünler", bazaar: "Turkish Bazaar", art: "Hasan Kale", all: "Tüm ürünler", holiday: "Yılbaşı hediyeleri", shop: "Mağaza", menuShop: "Tüm ürünler" },
    groups: {
      iced: ["Buzlu Türk Kahvesi", "Kutuda beş şehir"],
      coffee: ["Türk Kahvesi", "Cezve için öğütülmüş"],
      book: ["Kitap ve Hediyeler", "Hayalini Demle, hediye kartları"],
      bazaar: ["Turkish Bazaar", "Seramik, nazar boncuğu, kahve takımları"],
      art: ["Hasan Kale", "Orijinal eserler"],
      holiday: ["Yılbaşı Hediye Rehberi", "Sezona hazır hediyeler"],
    },
    iced: {
      title: "Buzlu Türk kahvesi",
      lead: "Dünyanın ilki, kutuda. Türkiye'den beş şehir; soğuk ve sıfır şeker.",
      size: "250 ml · sıfır şeker",
      live: "Şimdi yılbaşı paketinde",
      soon: "Yakında",
      badge: "Yakında",
      fresh: "Yeni",
      pre: "Ön sipariş",
      view: "İncele",
      notify: "Haber ver",
      hint: "Kutuyu çevirmek için sürükle",
      open: "Aç",
    },
    cats: { title: "Mağazayı keşfet", lead: "Turkish Coffee Lady'nin demlediği, hediye ettiği ve duvara astığı her şey tek yerde." },
    holiday: {
      title: ["İçinde hikâye", "olan bir hediye"],
      lead: "Hayalini Demle Yılbaşı Paketi: kurucunun kitabı ve bir kutu Bold Istanbul. Sezon için ön siparişte.",
      price: "$29.95",
      note: "Ön sipariş · 23 Aralık 2026 sonrası teslimat",
      cta: "Paketi ön sipariş et",
      guide: "Yılbaşı hediye rehberi",
      decade: "Turkish Coffee Lady'nin on yılı",
    },
    decade: {
      title: ["Cesaretle", "geçen on yıl"],
      lead: "Bir cezve, elle çizilmiş bir kahve kamyonu ve inanmadığı bir cümle: Amerika'da kimse Türk kahvesi içmez.",
      cta: "Hikâyeyi oku",
    },
    page: {
      home: "Ana sayfa", shop: "Mağaza", add: "Sepete ekle", added: "Sepetine eklendi", preorder: "Ön sipariş", buy: "Hemen al", qty: "Adet",
      details: "Detaylar", related: "Bunları da sevebilirsin", soon: "Yakında", amount: "Tutar", from: "", view: "İncele", items: (n) => `${n} parça`,
      zoom: "Çevirmek için sürükle · büyütmek için fotoğrafa tıkla", close: "Kapat",
    },
    bag: {
      title: "Sepetin", empty: "Sepetin boş.", browse: "Mağazaya göz at", subtotal: "Ara toplam", checkout: "Güvenli ödeme",
      note: "Ödeme, Turkish Coffee Lady'nin güvenli ödeme sayfasında tamamlanır. Kargo ve vergiler orada hesaplanır.",
      remove: "Kaldır", open: (n) => `Sepeti aç, ${n} ürün`,
    },
    pages: {
      all: ["Tüm ürünler", "Cezve ve buzdolabı için kahve, kurucunun kitabı ve fincanın etrafındaki sofra."],
      iced: ["Buzlu Türk Kahvesi", "Dünyanın ilk kutu buzlu Türk kahvesi. Bold Istanbul burada; dört şehir daha geliyor."],
      coffee: ["Türk Kahvesi", "%100 Arabica çekirdekten premium öğütülmüş kahve; ağır cezve demlemesi için ince öğütülmüş. Her biri 250 g."],
      book: ["Kitap ve Hediyeler", "Markanın hikâyesi Hayalini Demle ve listendeki kahve severler için hediye kartları."],
      bazaar: ["Turkish Bazaar", "Fincanın etrafındaki sofra: el boyaması seramikler, nazar boncukları ve Türkiye'de seçilmiş kahve takımları."],
      art: ["Hasan Kale", "İstanbul'u her Bold Istanbul kutusunun üzerinde olan mikro sanatçının orijinal eserleri. Her biri orijinallik sertifikasıyla gelir."],
      holiday: ["Yılbaşı Hediye Rehberi", "Listedeki her isim için: 10 dolarlık e-hediye kartından Hasan Kale orijinaline."],
    },
    guide: { under50: "50 doların altında", story: "Hikâyesi olan hediye", table: "Sofra için", collector: "Koleksiyoncu için" },
    brew: { title: "Cezvede demleme", steps: ["Her fincan soğuk suya bir tepeleme tatlı kaşığı kahve.", "Şeker istersen şimdi ekle, bir kez karıştır.", "Kısık ateşte köpük yükselene kadar ısıt.", "Önce köpüğü, sonra kahveyi dök. Biraz dinlendir."] },
  },
};

const DECADE = [
  { img: "film/img/truck.webp", k: { en: "The truck", tr: "Kamyon" }, d: { en: "Washington, DC · April 2012", tr: "Washington DC · Nisan 2012" } },
  { img: "film/img/record.webp", k: { en: "On the record", tr: "Kayda geçti" }, d: { en: "U.S. Congressional Record", tr: "ABD Kongre Kayıtları" } },
  { img: "film/img/nato.webp", k: { en: "Across the ocean", tr: "Okyanusun öte yakası" }, d: { en: "Amsterdam · May 2013", tr: "Amsterdam · Mayıs 2013" } },
  { img: "film/img/embassy.webp", k: { en: "Among friends", tr: "Dostlar arasında" }, d: { en: "Embassy of Türkiye", tr: "Türkiye Büyükelçiliği" } },
  { img: "film/img/times.webp", k: { en: "Times Square", tr: "Times Meydanı" }, d: { en: "World Turkish Coffee Day", tr: "Dünya Türk Kahvesi Günü" } },
  { img: "film/img/house.webp", k: { en: "A house of its own", tr: "Kendi evi" }, d: { en: "The Turkish Coffee Lady café", tr: "Turkish Coffee Lady kafe" } },
  { img: "film/img/togg.webp", k: { en: "Home again", tr: "Yeniden evde" }, d: { en: "Türkiye", tr: "Türkiye" } },
];

const ICED = [
  { id: "bold-istanbul", bg: ["#0c3a96", "#3f8dff"], name: "Bold Istanbul", note: { en: "Dark & rich", tr: "Koyu ve yoğun" }, city: { en: "Galata, the Maiden's Tower and the Bosphorus", tr: "Galata, Kız Kulesi ve Boğaz" }, wall: "fon/bold-istanbul-duvar.webp", c1: "#14285a", c2: "#2f6cc0", live: true },
  { id: "silky-mardin", bg: ["#06707f", "#2fd0cf"], name: "Silky Mardin", note: { en: "Milky & creamy", tr: "Sütlü ve kremsi" }, city: { en: "The stone arches of Mardin", tr: "Mardin'in taş kemerleri" }, wall: "fon/silky-mardin-duvar.webp", c1: "#0f4a63", c2: "#2f95bd" },
  { id: "piney-aegean", bg: ["#9c1d58", "#ff6aa6"], name: "Piney Aegean", note: { en: "Mastic gum & Aegean herbs", tr: "Damla sakızı ve Ege otları" }, city: { en: "İzmir's Clock Tower", tr: "İzmir Saat Kulesi" }, wall: "fon/piney-aegean-duvar.webp", c1: "#6a1f40", c2: "#d0628c" },
  { id: "minty-cappadocia", bg: ["#8a5a00", "#f5bd2e"], name: "Minty Cappadocia", note: { en: "Mint & cardamom", tr: "Nane ve kakule" }, city: { en: "The fairy chimneys of Cappadocia", tr: "Kapadokya peribacaları" }, wall: "fon/minty-cappadocia-duvar.webp", c1: "#5a430c", c2: "#d2a32e" },
  { id: "pistachio-zeugma", bg: ["#386812", "#9fd148"], name: "Pistachio Zeugma", note: { en: "Mild pistachio", tr: "Hafif fıstık" }, city: { en: "The mosaics of Zeugma", tr: "Zeugma mozaikleri" }, wall: "fon/pistachio-zeugma-duvar.webp", c1: "#33461a", c2: "#86a83c" },
];

/* ------------------------------------------------------------------ products added in Shopify
   On the Shopify theme, a product tagged "site" appears on the site by itself, in the collection
   its metafields, type or tags point to. With a 3D shape (can / pouch / frame) and a label image
   in its metafields it is shown in 3D like the house's own pieces; otherwise as a photograph. */
const TONES = { iced: ["#14285a", "#2f6cc0", "#dbe8ff"], coffee: ["#5a0f14", "#b8323a", "#ffd9c9"], book: ["#3a0c0f", "#8a2424", "#ffe2d6"], bazaar: ["#0b4f52", "#1c8a86", "#d8f3ee"], art: ["#141217", "#3a3346", "#efe6ff"] };
const SHAPES = { can: "can", kutu: "can", pouch: "pouch", paket: "pouch", bag: "pouch", frame: "frame", tablo: "frame", "çerçeve": "frame", cerceve: "frame" };
const GROUP_WORDS = { iced: "iced", buzlu: "iced", coffee: "coffee", kahve: "coffee", "turk-kahvesi": "coffee", book: "book", kitap: "book", bazaar: "bazaar", carsi: "bazaar", "çarşı": "bazaar", art: "art", sanat: "art", "hasan-kale": "art" };
function shopGroup(x, shape) {
  const g = GROUP_WORDS[String(x.group || "").trim().toLowerCase()];
  if (g) return g;
  if (shape === "can") return "iced";
  if (shape === "pouch") return "coffee";
  if (shape === "frame") return "art";
  const s = [x.type, ...(x.cols || []), ...(x.tags || [])].join(" ").toLowerCase();
  if (/iced|buzlu|\bcan\b|rtd/.test(s)) return "iced";
  if (/hasan|\bart\b|painting|tablo|sanat/.test(s)) return "art";
  if (/book|kitap/.test(s)) return "book";
  if (/coffee|kahve/.test(s)) return "coffee";
  return "bazaar";
}
function mixHex(hex, t) {
  const m = String(hex || "").match(/^#?([0-9a-f]{6})$/i);
  if (!m) return null;
  const n = parseInt(m[1], 16), c = [n >> 16, (n >> 8) & 255, n & 255].map((v) => Math.round(t < 0 ? v * (1 + t) : v + (255 - v) * t));
  return "#" + c.map((v) => v.toString(16).padStart(2, "0")).join("");
}
function shopExtra(known) {
  if (!SHOP || !Array.isArray(SHOP.x)) return [];
  const have = new Set(known.flatMap((p) => (p.opts ? p.opts.map((o) => o[1]) : [p.vid])).filter(Boolean).map(String));
  const slugs = new Set(known.map((p) => p.slug));
  return SHOP.x.filter(Boolean).map((x) => {
    const vs = (x.v || []).filter((v) => v && v[0]);
    if (!vs.length || vs.some((v) => have.has(String(v[0])))) return null;
    const buy = vs.filter((v) => v[2]), use = buy.length ? buy : vs;
    const shape = SHAPES[String(x.shape || "").trim().toLowerCase()];
    const group = shopGroup(x, shape);
    const tone = x.color && mixHex(x.color, 0) ? [mixHex(x.color, -0.6), mixHex(x.color, 0), mixHex(x.color, 0.85)] : TONES[group];
    const lab = x.label && x.label.u ? x.label : null, back = x.back && x.back.u ? x.back : lab;
    const ar = (f) => (f && f.w && f.h ? f.w / f.h : null);
    let view = null;
    if (shape === "can" && lab) view = { kind: "can", id: x.h, wrap: lab.u };
    else if (shape === "pouch" && lab) view = { kind: "pouch", id: x.h, front: lab.u, back: back.u, ar: ar(lab) };
    else if (shape === "frame" && (lab || x.img)) view = { kind: "frame", id: x.h, art: (lab ? lab.u : x.img), ar: lab ? ar(lab) : x.iw && x.ih ? x.iw / x.ih : 1 };
    const dec = (t) => { const el = document.createElement("textarea"); el.innerHTML = t; return el.value; };
    const paras = String(x.d || "").split(/\[\[br\]\]|\n+/).map((t) => dec(t).replace(/\s+/g, " ").trim()).filter(Boolean);
    const sub = String(x.sub || x.type || "").trim();
    const slug = slugs.has(x.h) ? `s-${x.h}` : x.h;
    slugs.add(slug);
    const p = {
      slug, handle: x.h, group, extra: true, out: !buy.length,
      name: { en: x.t, tr: x.t }, sub: { en: sub, tr: sub },
      img: x.img || (lab && lab.u) || "brand/icon-512.png", theme: tone, view,
      desc: { en: paras.length ? paras : [x.t], tr: paras.length ? paras : [x.t] },
    };
    if (use.length > 1) { p.opts = use.map((v) => [v[1], v[0], v[3]]); p.price = Math.min(...use.map((v) => v[1])); }
    else { p.vid = use[0][0]; p.price = use[0][1]; }
    return p;
  }).filter(Boolean);
}

/* ------------------------------------------------------------------ catalogue
   Prices and variant ids come from the live Turkish Coffee Lady store, so the bag hands
   over to the store's own secure checkout at the last step. */
// On the Shopify theme the store's live data is applied here: live prices, the product's Shopify
// handle, and products that were removed from the store drop off the site (their checkout link
// would fail with "Link no longer exists").
const CORE = new Set(["brew-your-dream", "e-gift-card"]);
const P = (o) => {
  if (!SHOP || !SHOP.v || FOREIGN) return o;
  const ids = o.opts ? o.opts.map((x) => x[1]) : o.vid ? [o.vid] : [];
  if (!ids.length) return o;
  const live = ids.map((id) => SHOP.v[id]).filter(Boolean);
  // removed from the store: drop it, except the products whole sections are built around (shown as sold out)
  if (!live.length) { if (CORE.has(o.slug)) o.out = true; else o.gone = true; return o; }
  o.handle = live[0][2];
  if (!live.some((x) => x[1])) o.out = true;
  if (o.opts) {
    o.opts = o.opts.filter((x) => SHOP.v[x[1]]).map((x) => [SHOP.v[x[1]][0] > 0 ? SHOP.v[x[1]][0] : x[0], x[1]]);
    o.price = o.opts[0][0];
  } else if (live[0][0] > 0) o.price = live[0][0];
  return o;
};
// Bold Istanbul on its own. The store does not list the single can yet; once it does, put its
// variant id and price here and every "single can" button on the site adds it to the bag.
// On the Shopify theme the single can is picked in Theme settings (Bold Istanbul tek kutu).
const CAN1 = SHOP && SHOP.can && SHOP.can.vid && SHOP.can.available !== false ? { vid: SHOP.can.vid, price: SHOP.can.price } : { vid: null, price: null };
const CATALOG = [
  P({
    slug: "bold-istanbul-can", group: "iced", vid: CAN1.vid, price: CAN1.price, soon: !CAN1.vid, short: "Bold Istanbul",
    name: { en: "Bold Istanbul Iced Turkish Coffee", tr: "Bold Istanbul Buzlu Türk Kahvesi" },
    sub: { en: "Single can · 8.5 fl oz", tr: "Tek kutu · 250 ml" },
    view: { kind: "can", id: "bold-istanbul" }, img: "cut/bold-istanbul.webp",
    theme: ["#14285a", "#2f6cc0", "#dbe8ff"],
    desc: {
      en: ["The dark, rich character of Turkish coffee, reimagined cold. 100% natural, zero sugar, low calories.", "Hasan Kale's Istanbul wraps the can: Galata, the Maiden's Tower and the Bosphorus. Shake well, drink cold."],
      tr: ["Türk kahvesinin koyu ve yoğun karakteri, soğuk bir yorumla. %100 doğal, sıfır şeker, düşük kalori.", "Kutunun üstünde Hasan Kale'nin İstanbul'u var: Galata, Kız Kulesi ve Boğaz. Çalkala, soğuk iç."],
    },
    facts: { en: [["Volume", "8.5 fl oz · 250 ml"], ["Sugar", "Zero"], ["Serve", "Cold"], ["Artwork", "Hasan Kale"]], tr: [["Hacim", "250 ml"], ["Şeker", "Sıfır"], ["Servis", "Soğuk"], ["Çizim", "Hasan Kale"]] },
  }),
  P({
    slug: "brew-your-dream", group: "book", vid: 51180079972592, price: 29.95, pre: true,
    name: { en: "Brew Your Dream Holiday Bundle", tr: "Hayalini Demle Yılbaşı Paketi" },
    sub: { en: "The book + a can of Bold Istanbul", tr: "Kitap + bir kutu Bold Istanbul" },
    view: { kind: "bundle" }, img: "ext/img/book-bundle.webp",
    theme: ["#3a0c0f", "#8a2424", "#f2c9a0"],
    desc: {
      en: ["Discover how a single cup of courage inspired founder Gizem Şalcıgil White to create the Turkish Coffee Lady brand.", "Her book, Brew Your Dream, comes with Bold Istanbul, the world's first iced Turkish coffee can. Sip it cold while you read the 17-year story behind the award-winning cultural wellness brand.", "A portion of the sales benefits the She Brews Business program, which supports women entrepreneurs."],
      tr: ["Tek bir fincan cesaretin kurucu Gizem Şalcıgil White'a Turkish Coffee Lady markasını nasıl kurdurduğunu keşfet.", "Kitabı Hayalini Demle, dünyanın ilk kutu buzlu Türk kahvesi Bold Istanbul ile birlikte geliyor. Ödüllü kültürel wellness markasının 17 yıllık hikâyesini okurken soğuk soğuk yudumla.", "Satışların bir kısmı kadın girişimcileri destekleyen She Brews Business programına bağışlanır."],
    },
    facts: { en: [["In the box", "Brew Your Dream + 1 can Bold Istanbul, 8.5 fl oz"], ["Editions", "English and Turkish"], ["Delivery", "Estimated after December 23, 2026"]], tr: [["Kutuda", "Hayalini Demle + 1 kutu Bold Istanbul, 250 ml"], ["Baskılar", "İngilizce ve Türkçe"], ["Teslimat", "Tahmini 23 Aralık 2026 sonrası"]] },
    quote: { en: "It all started with a cup of courage.", tr: "Her şey bir fincan cesaretle başladı." },
  }),
  P({
    slug: "e-gift-card", group: "book", price: 10, opts: [[10, 47223229645040], [25, 47223229677808], [50, 47223229710576], [100, 47223229743344], [200, 47223229776112]],
    name: { en: "Turkish Coffee Lady E-Gift Card", tr: "Turkish Coffee Lady E-Hediye Kartı" },
    sub: { en: "Delivered by email", tr: "E-postayla gönderilir" },
    view: { kind: "card" }, img: "ext/img/turkish-coffee-lady-e-gift-card.webp",
    theme: ["#173a63", "#4f8fc9", "#d9ecfb"],
    desc: {
      en: ["Treat someone special to the Turkish Coffee Lady experience. Redeemable online for our Turkish coffee and other cultural treats.", "This is a digital gift card; no physical card is mailed."],
      tr: ["Sevdiğin birine Turkish Coffee Lady deneyimini hediye et. Türk kahvemiz ve diğer kültürel lezzetler için online kullanılabilir.", "Bu dijital bir hediye kartıdır; fiziksel kart gönderilmez."],
    },
    facts: { en: [["Amounts", "$10 to $200"], ["Delivery", "Instant, by email"]], tr: [["Tutarlar", "$10 ile $200 arası"], ["Teslimat", "Anında, e-postayla"]] },
  }),
  ...[
    ["bold-istanbul", 44245124677872, "Bold Istanbul", { en: "Dark & rich", tr: "Koyu ve yoğun" }, ["#5a0f14", "#b8323a", "#ffd9c9"],
      { en: ["The rich, aromatic flavour of an ancient blend. Made from finely handpicked coffee beans, it takes you through the vibrant streets of Türkiye's busiest city."], tr: ["Kadim bir harmanın zengin, aromatik lezzeti. Özenle elde toplanmış çekirdeklerden yapılır ve seni Türkiye'nin en hareketli şehrinin sokaklarında dolaştırır."] }, null],
    ["silky-mardin", 44245126054128, "Silky Mardin", { en: "Milky & creamy", tr: "Sütlü ve kremsi" }, ["#6b2a0c", "#df7a2c", "#ffe2c4"],
      { en: ["A refined, velvety blend that carries you to the landscapes of Mardin. Crafted for the most discerning coffee lovers."], tr: ["Seni Mardin'in manzaralarına götüren rafine, kadifemsi bir harman. En seçici kahve severler için hazırlandı."] },
      { en: [["Allergens", "Contains milk"], ["Ingredients", "Coffee whitener (with milk protein), roasted ground coffee (28%), terebinth, cocoa, carob powder, cardamom, flavourings (salep, mastic, vanilla)"]], tr: [["Alerjen", "Süt içerir"], ["İçindekiler", "Kahve kreması (süt proteinli), kavrulmuş öğütülmüş kahve (%28), menengiç, kakao, keçiboynuzu tozu, kakule, aroma (salep, damla sakızı, vanilya)"]] }],
    ["piney-aegean", 44245128511728, "Piney Aegean", { en: "Mastic gum · slightly sweet", tr: "Damla sakızı · hafif tatlı" }, ["#0f2a63", "#3a62b8", "#dbe6ff"],
      { en: ["The mastic gum flavour of the Aegean's turquoise coast. A delicate balance of sweetness and exotic spice, made for Turkish desserts and pastries."], tr: ["Ege'nin turkuaz kıyılarından damla sakızı lezzeti. Tatlılık ve egzotik baharatın narin dengesi; Türk tatlıları ve hamur işleriyle tam uyum."] }, null],
    ["pistachio-zeugma", 44245151645936, "Pistachio Zeugma", { en: "Pistachio · decaf", tr: "Fıstıklı · kafeinsiz" }, ["#1f4318", "#5a9a3a", "#e3f3d2"],
      { en: ["A journey through Mediterranean heritage. The centuries-old tradition of pistachio, in a decaffeinated cup."], tr: ["Akdeniz mirasında bir yolculuk. Asırlık fıstık geleneği, kafeinsiz bir fincanda."] }, null],
  ].map(([slug, vid, name, sub, theme, desc, extra]) => P({
    slug, group: "coffee", vid, price: 21.99, name: { en: `${name} Turkish Coffee`, tr: `${name} Türk Kahvesi` }, short: name, sub,
    view: { kind: "pouch", id: slug }, img: slug === "bold-istanbul" || slug === "silky-mardin" ? `ext/img/pouch2-${slug}.webp` : `ext/img/pouch-${slug === "piney-aegean" ? "sweet-aegean" : slug}.webp`,
    theme, desc,
    facts: {
      en: [["Beans", "100% Arabica"], ["Grind", "Extra fine, for the cezve"], ["Net weight", "8.8 oz · 250 g"], ...(extra ? extra.en : [])],
      tr: [["Çekirdek", "%100 Arabica"], ["Öğütme", "Ekstra ince, cezve için"], ["Net ağırlık", "250 g"], ...(extra ? extra.tr : [])],
    },
    brew: true,
  })),
  P({
    slug: "duo-gift-set", group: "coffee", vid: 51259729248496, price: 39, short: "Duo Gift Set",
    name: { en: "Duo Gift Set: Bold Istanbul & Silky Mardin", tr: "İkili Hediye Seti: Bold Istanbul ve Silky Mardin" },
    sub: { en: "Two blends, one gift", tr: "İki harman, tek hediye" },
    view: { kind: "duo" }, img: "ext/img/duo-gift-set.webp",
    theme: ["#142a5c", "#3d8fd6", "#dcecff"],
    desc: {
      en: ["Two distinct Turkish coffee experiences in one gift set, from a bold, deep classic to a smooth, creamy indulgence.", "Bold Istanbul (8.8 oz / 250 g): dark and rich, 100% Arabica. Silky Mardin (8.8 oz / 250 g): milky and creamy, an authentic dibek-style Turkish coffee with notes of pistachio, cacao, vanilla, cardamom and mastic gum."],
      tr: ["Tek hediye setinde iki ayrı Türk kahvesi deneyimi: sert ve derin bir klasikten yumuşak, kremsi bir keyfe.", "Bold Istanbul (250 g): koyu ve yoğun, %100 Arabica. Silky Mardin (250 g): sütlü ve kremsi, fıstık, kakao, vanilya, kakule ve damla sakızı notalarıyla otantik dibek usulü Türk kahvesi."],
    },
    facts: { en: [["In the set", "Bold Istanbul 250 g + Silky Mardin 250 g"], ["Perfect for", "Coffee lovers, hostess and housewarming gifts, holidays"]], tr: [["Sette", "Bold Istanbul 250 g + Silky Mardin 250 g"], ["Kimler için", "Kahve severler, ev ziyareti hediyeleri, yılbaşı"]] },
    brew: true,
  }),
  P({ slug: "turkish-coffee-set", view: { kind: "coffeeset" }, group: "bazaar", vid: 43670175940848, price: 120, img: "ext/img/authentic-turkish-coffee-set-with-colorful-tray.webp", name: { en: "Turkish Coffee Set with Colorful Tray", tr: "Renkli Tepsili Türk Kahvesi Takımı" }, sub: { en: "Authentic, chosen in Türkiye", tr: "Otantik, Türkiye'de seçildi" }, theme: ["#0b4f52", "#1c8a86", "#d8f3ee"], desc: { en: ["An authentic Turkish coffee set, served on a colourful tray. The way coffee is offered to a guest in Türkiye."], tr: ["Renkli bir tepside sunulan otantik Türk kahvesi takımı. Türkiye'de misafire kahvenin ikram edildiği gibi."] } }),
  P({ slug: "yellow-handmade-bowl", view: { kind: "bowl" }, group: "bazaar", vid: 43678623727856, price: 45, img: "ext/img/yellow-handmade-bowl.webp", name: { en: "Yellow Handmade Bowl", tr: "Sarı El Yapımı Kase" }, sub: { en: "Hand-painted in Cappadocia", tr: "Kapadokya'da el boyaması" }, theme: ["#6a4a06", "#d2a32e", "#fff1c9"], desc: { en: ["A handmade bowl, hand-painted in Cappadocia, Türkiye."], tr: ["Kapadokya'da elde boyanmış, el yapımı bir kase."] } }),
  P({ slug: "evil-eye-decor", view: { kind: "eye" }, group: "bazaar", vid: 43712980779248, price: 65, img: "ext/img/evil-eye-decor.webp", name: { en: "Evil Eye Decor", tr: "Nazar Boncuğu Süsü" }, sub: { en: "For good fortune", tr: "Bereket ve şans için" }, theme: ["#0d2f6e", "#2f6cc0", "#dbe8ff"], desc: { en: ["The nazar, Türkiye's blue eye, hung at the door to keep the good fortune in. The same eye that sits on every Turkish Coffee Lady can."], tr: ["Türkiye'nin mavi gözü nazar; bereket içeride kalsın diye kapıya asılır. Her Turkish Coffee Lady kutusundaki göz."] } }),
  P({
    slug: "galata-dreams", view: { kind: "frame", id: "galata" }, group: "art", vid: 48273277681904, price: 650, img: "ext/img/galata-dreams-miniature-framed-artwork-by-hasan-kale.webp",
    name: { en: "Galata Dreams", tr: "Galata Düşleri" }, sub: { en: "Hasan Kale · signed miniature, framed", tr: "Hasan Kale · imzalı minyatür, çerçeveli" }, theme: ["#2a0d0a", "#8a2d1c", "#ffd8b8"],
    desc: { en: ["Istanbul's skyline through the eyes of Hasan Kale, the micro-artist who turns the smallest surfaces into grand works. The Galata Tower, mosques and Bosphorus boats in the glow of a crimson sunset, every detail painted by hand.", "Limited edition; only a few pieces available."], tr: ["İstanbul siluetine en küçük yüzeyleri büyük eserlere dönüştüren mikro sanatçı Hasan Kale'nin gözünden bakış. Kızıl bir gün batımında Galata Kulesi, camiler ve Boğaz tekneleri; her ayrıntı elde boyandı.", "Sınırlı sayıda; yalnızca birkaç parça mevcut."] },
    facts: { en: [["Medium", "Hand-painted miniature on natural material"], ["Frame", "6 × 8 in · 15 × 20 cm"], ["Includes", "Certificate of authenticity"]], tr: [["Teknik", "Doğal malzeme üzerine elde boyanmış minyatür"], ["Çerçeve", "15 × 20 cm"], ["Dahil", "Orijinallik sertifikası"]] },
  }),
  P({
    slug: "the-silent-harmony", view: { kind: "frame", id: "silent" }, group: "art", vid: 48273271324912, price: 1750, img: "ext/img/the-silent-harmony-original-oil-painting-by-hasan-kale.webp",
    name: { en: "The Silent Harmony", tr: "Sessiz Ahenk" }, sub: { en: "Hasan Kale · original oil on canvas", tr: "Hasan Kale · tuval üzerine orijinal yağlı boya" }, theme: ["#0e0d12", "#3a3346", "#efe6ff"],
    desc: { en: ["A porcelain vase on a marble pedestal, surrounded by grapes and pomegranates, symbols of abundance and wisdom. The deep black ground lets every colour and texture speak.", "Only one original, worldwide."], tr: ["Mermer bir kaide üzerinde, bereket ve bilgeliğin simgesi üzüm ve narlarla çevrili porselen bir vazo. Derin siyah zemin her rengi ve dokuyu konuşturuyor.", "Dünyada tek orijinal."] },
    facts: { en: [["Medium", "Oil on canvas"], ["Size", "100 × 70 cm · 39 × 27 in"], ["Year", "2024"], ["Ships", "Museum-grade art crate, with certificate"]], tr: [["Teknik", "Tuval üzerine yağlı boya"], ["Ölçü", "100 × 70 cm"], ["Yıl", "2024"], ["Gönderim", "Müze standardında sandık, sertifikalı"]] },
  }),
  P({
    slug: "still-life-of-time", view: { kind: "frame", id: "still" }, group: "art", vid: 48273202184432, price: 2750, img: "ext/img/hand-painted-turkish-coffee-cup-istanbul-nights-by-hasan-kale.webp",
    name: { en: "Still Life of Time", tr: "Zamanın Natürmortu" }, sub: { en: "Hasan Kale · original oil on canvas", tr: "Hasan Kale · tuval üzerine orijinal yağlı boya" }, theme: ["#1a1208", "#6b4a1c", "#ffe9c4"],
    desc: { en: ["Ottoman motifs, pomegranates and ancient armour meet handcrafted porcelain in a poetic still life about heritage, knowledge and the passage of time.", "Only one original."], tr: ["Osmanlı motifleri, narlar ve kadim zırh, el yapımı porselenle buluşuyor: miras, bilgi ve zamanın akışı üzerine şiirsel bir natürmort.", "Tek orijinal."] },
    facts: { en: [["Medium", "Oil on canvas"], ["Size", "120 × 120 cm · 47 × 47 in"], ["Year", "2024"], ["Ships", "Custom protective art crate, with certificate"]], tr: [["Teknik", "Tuval üzerine yağlı boya"], ["Ölçü", "120 × 120 cm"], ["Yıl", "2024"], ["Gönderim", "Özel koruyucu sandık, sertifikalı"]] },
  }),
].filter((p) => !p.gone);
CATALOG.push(...shopExtra(CATALOG));
const BY = Object.fromEntries(CATALOG.map((p) => [p.slug, p]));

const GROUPS = [
  { id: "iced", route: "#/magaza/buzlu", img: "cut/bold-istanbul.webp", tone: "#14285a" },
  { id: "coffee", route: "#/magaza/turk-kahvesi", img: "ext/img/pouch2-bold-istanbul.webp", tone: "#5a0f14" },
  { id: "book", route: "#/magaza/kitap", img: "ext/img/book-bundle.webp", tone: "#4e1013" },
  { id: "bazaar", route: "#/carsi", img: "ext/img/authentic-turkish-coffee-set-with-colorful-tray.webp", tone: "#0b4f52" },
  { id: "art", route: "#/hasan-kale", img: "ext/img/galata-dreams-miniature-framed-artwork-by-hasan-kale.webp", tone: "#1c1a20" },
  { id: "holiday", route: "#/yilbasi", img: "ext/img/turkish-coffee-lady-e-gift-card.webp", tone: "#123a2c" },
];

/* ------------------------------------------------------------------ helpers */
const lang = () => (document.documentElement.lang === "tr" ? "tr" : "en");
const h = (tag, attrs = {}, ...kids) => {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k === "class") el.className = v;
    else if (k === "html") el.innerHTML = v;
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v);
  }
  for (const c of kids.flat(Infinity)) if (c != null && c !== false) el.append(c.nodeType ? c : document.createTextNode(c));
  return el;
};
const arrow = () => h("span", { class: "x-arrow", "aria-hidden": "true", html: '<svg viewBox="0 0 24 24"><path d="M5 12h13M13 6l6 6-6 6"/></svg>' });
const isHome = () => !!document.querySelector("main > section#acilis");
const money = (n) => (n == null ? "" : "$" + (Number.isInteger(n) ? n.toLocaleString("en-US") : n.toFixed(2)));
const nm = (p, l = lang()) => (p ? p.name[l] : "");
// one page per product: the single can lives on #/urun, everything else on #/p/<slug>
const CANON = { "bold-istanbul-can": "#/urun" };
const prodHref = (p) => CANON[p.slug] || `#/p/${p.slug}`;

/* ------------------------------------------------------------------ bag (saved on this device) */
const Bag = (() => {
  const KEY = "tcl-x-bag";
  let lines = [];
  try { lines = JSON.parse(localStorage.getItem(KEY) || "[]").filter((x) => BY[x.slug]); } catch { lines = []; }
  const subs = new Set();
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(lines)); } catch {} subs.forEach((f) => f()); };
  const key = (slug, vid) => `${slug}:${vid}`;
  return {
    lines: () => lines,
    count: () => lines.reduce((a, x) => a + x.qty, 0),
    total: () => lines.reduce((a, x) => a + x.price * x.qty, 0),
    add(slug, vid, price, qty = 1) {
      const k = key(slug, vid), have = lines.find((x) => key(x.slug, x.vid) === k);
      if (have) have.qty = Math.min(20, have.qty + qty);
      else lines.push({ slug, vid, price, qty });
      save();
    },
    set(i, qty) { if (qty <= 0) lines.splice(i, 1); else lines[i].qty = Math.min(20, qty); save(); },
    url: () => `${STORE}/cart/${lines.map((x) => `${x.vid}:${x.qty}`).join(",")}`,
    on: (f) => subs.add(f),
  };
})();

/* ------------------------------------------------------------------ zoom into a product, then route */
// the site's smooth scroller keeps easing toward its old target after a page change, which would
// carry the new page down to its bottom; a middle-button pointerdown makes it drop that target.
function toTop() {
  try { window.dispatchEvent(new PointerEvent("pointerdown", { button: 1 })); } catch {}
  scrollTo({ top: 0, behavior: "auto" });
}
function zoomTo(from, href) {
  // straight to the page: no in-between animation
  if (location.hash === href) return;
  toTop();
  location.hash = href;
  toTop();
}

/* product change effects, after the reference: light rays sweep behind the turning piece,
   a soft flash covers the hand-over, and coffee beans scatter out and fade */
function swapFx(stage) {
  if (stage._fx) return;
  stage._fx = true;
  const rays = h("div", { class: "x-fx-rays", "aria-hidden": "true" });
  const flare = h("div", { class: "x-fx-flare", "aria-hidden": "true" });
  stage.append(rays, flare);
  stage.addEventListener("x-swap", (e) => {
    if (reduce) return;
    if (e.detail.phase === "start") {
      const d = e.detail.dur * 1000;
      rays.animate([{ opacity: 0, transform: "scale(.75) rotate(0deg)" }, { opacity: 1, offset: 0.6, transform: "scale(1.04) rotate(32deg)" }, { opacity: 0, transform: "scale(1.12) rotate(52deg)" }], { duration: d + 600, easing: "cubic-bezier(.3,.6,.3,1)" });
      beans(stage, d);
    } else {
      flare.animate([{ opacity: 0 }, { opacity: 0.9, offset: 0.3 }, { opacity: 0 }], { duration: 560, easing: "ease-out" });
    }
  });
}
function beans(stage, d) {
  const r = stage.getBoundingClientRect(), m = Math.min(r.width, r.height), n = r.width < 500 ? 7 : 10;
  for (let i = 0; i < n; i++) {
    const b = h("i", { class: "x-bean", "aria-hidden": "true" });
    stage.append(b);
    const a = (i / n) * Math.PI * 2 + Math.random() * 0.45, dist = (0.3 + Math.random() * 0.22) * m;
    const x = Math.cos(a) * dist, y = Math.sin(a) * dist * 0.78, rot = (Math.random() - 0.5) * 540, s = 0.55 + Math.random() * 0.65;
    const an = b.animate([
      { transform: `translate(-50%,-50%) rotate(0deg) scale(${s * 0.2})`, opacity: 0 },
      { opacity: 1, offset: 0.18 },
      { opacity: 0.9, offset: 0.65 },
      { transform: `translate(calc(-50% + ${x.toFixed(1)}px), calc(-50% + ${y.toFixed(1)}px)) rotate(${rot.toFixed(0)}deg) scale(${s.toFixed(2)})`, opacity: 0 },
    ], { duration: d * 0.9 + Math.random() * 700, delay: d * 0.35 + Math.random() * 180, easing: "cubic-bezier(.12,.75,.3,1)", fill: "both" });
    an.onfinish = () => b.remove();
  }
}
/* ------------------------------------------------------------------ 3D stage */
const Stage = (() => {
  let renderer, canvas, env, loader, running = false, views = [], bufW = 0, bufH = 0;
  const clock = new THREE.Clock();
  const texCache = new Map();
  const tex = (p) => {
    if (!texCache.has(p)) {
      let done;
      const ready = new Promise((r) => (done = r));
      const url = U(p);
      const t = loader.load(url.includes("?") ? url : url + "?v=8", () => done(), undefined, () => done());
      t.userData.ready = ready;
      t.colorSpace = THREE.SRGBColorSpace;
      t.anisotropy = renderer.capabilities.getMaxAnisotropy();
      texCache.set(p, t);
    }
    return texCache.get(p);
  };
  let profiles = null;
  // resolves once every picture on a piece has arrived, so nothing is ever shown black
  function whenReady(obj) {
    const ps = [];
    obj.traverse((o) => {
      const ms = o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : [];
      ms.forEach((m) => m.map && m.map.userData.ready && ps.push(m.map.userData.ready));
    });
    return Promise.race([Promise.all(ps), new Promise((r) => setTimeout(r, 6000))]);
  }

  function init() {
    if (renderer) return;
    // one renderer draws off-screen; every view copies its picture into its own canvas,
    // so the products travel with the page instead of chasing it
    canvas = document.createElement("canvas");
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(2, devicePixelRatio || 1));
    renderer.autoClear = true;
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.0;
    renderer.setClearColor(0x000000, 0);
    loader = new THREE.TextureLoader();
    const pm = new THREE.PMREMGenerator(renderer);
    new RGBELoader().load(U("assets/potsdamer_platz_0.256k-Nbnl77fg.hdr"), (hdr) => {
      hdr.mapping = THREE.EquirectangularReflectionMapping;
      env = pm.fromEquirectangular(hdr).texture;
      hdr.dispose();
      views.forEach((v) => (v.scene.environment = env));
    });
    fetch(U("ext/can-profiles.json")).then((r) => r.json()).then((j) => {
      profiles = j;
      views.forEach((v) => v.pending && v.pending());
    });
    loop();
  }
  function ensure(w, h) {
    if (w <= bufW && h <= bufH) return;
    bufW = Math.max(bufW, Math.ceil(w), 64); bufH = Math.max(bufH, Math.ceil(h), 64);
    renderer.setSize(bufW, bufH, false);
  }
  // a dark lacquer plinth with a gold lip: the stand the packs and cans are shown on
  const PLINTH_KINDS = new Set(["can"]);
  const PLINTH_H = 0.09;
  let stoneTex = null;
  function travertine() {
    if (stoneTex) return stoneTex;
    const c = document.createElement("canvas"); c.width = 1024; c.height = 256;
    const g = c.getContext("2d");
    g.fillStyle = "#ece2d0"; g.fillRect(0, 0, 1024, 256);
    let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(${150 + rnd() * 60},${120 + rnd() * 50},${90 + rnd() * 40},${0.05 + rnd() * 0.08})`; g.fillRect(rnd() * 1024, rnd() * 256, 2 + rnd() * 30, 1 + rnd() * 2); }
    for (let i = 0; i < 9; i++) { g.strokeStyle = `rgba(170,140,100,${0.12 + rnd() * 0.12})`; g.lineWidth = 0.6 + rnd() * 1.4; g.beginPath(); let y = rnd() * 256; g.moveTo(0, y); for (let x = 0; x <= 1024; x += 32) { y += (rnd() - 0.5) * 10; g.lineTo(x, y); } g.stroke(); }
    stoneTex = new THREE.CanvasTexture(c); stoneTex.colorSpace = THREE.SRGBColorSpace; stoneTex.wrapS = THREE.RepeatWrapping;
    return stoneTex;
  }
  // the stand: a turned pedestal of dark Nero marble, a bevelled top that catches the light,
  // a brushed-gold inlay under the lip and a recessed gold foot
  let marbleTex = null;
  // Marmara marble (the white stone of Istanbul's palaces and fountains): warm ivory, soft grey-blue veins
  function marble() {
    if (marbleTex) return marbleTex;
    const mk = (W, H, radial) => {
      const c = document.createElement("canvas"); c.width = W; c.height = H;
      const g = c.getContext("2d");
      const bg = g.createLinearGradient(0, 0, W, H); bg.addColorStop(0, "#efe9df"); bg.addColorStop(0.5, "#f6f2ea"); bg.addColorStop(1, "#e8e1d5");
      g.fillStyle = bg; g.fillRect(0, 0, W, H);
      let seed = radial ? 31 : 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
      // cloudy depth in the stone
      for (let i = 0; i < 26; i++) {
        const x = rnd() * W, y = rnd() * H, r = (radial ? 120 : 90) + rnd() * 220;
        const cg = g.createRadialGradient(x, y, 0, x, y, r); const o = 0.05 + rnd() * 0.06;
        cg.addColorStop(0, `rgba(176,170,160,${o})`); cg.addColorStop(1, "rgba(176,170,160,0)");
        g.fillStyle = cg; g.fillRect(x - r, y - r, r * 2, r * 2);
      }
      // veins: a few long grey-blue threads with a soft halo, many faint hairlines
      for (let i = 0; i < 24; i++) {
        let x = rnd() * W, y = rnd() * H, a = (radial ? rnd() * Math.PI : -0.25 + rnd() * 0.5);
        const main = i < 6, w = main ? 1.6 + rnd() * 1.4 : 0.5 + rnd() * 0.7, o = main ? 0.62 : 0.28;
        g.beginPath(); g.moveTo(x, y);
        for (let s = 0; s < 70; s++) { a += (rnd() - 0.5) * 0.42; x += Math.cos(a) * 16; y += Math.sin(a) * (radial ? 16 : 5); g.lineTo(x, y); }
        g.strokeStyle = `rgba(110,118,132,${o * 0.25})`; g.lineWidth = w * 6; g.stroke();
        g.strokeStyle = `rgba(92,100,114,${o})`; g.lineWidth = w; g.stroke();
      }
      const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; t.anisotropy = 8;
      return t;
    };
    marbleTex = { side: mk(2048, 256, false), top: mk(1024, 1024, true) };
    return marbleTex;
  }
  // a two-step marble pedestal: a polished drum on a wider plinth step, a fine gold line between them
  function makePlinth() {
    const g = new THREE.Group(), m = marble();
    const side = new THREE.MeshPhysicalMaterial({ map: m.side, color: 0xf4f0ea, roughness: 0.28, metalness: 0, clearcoat: 0.9, clearcoatRoughness: 0.12, envMapIntensity: 0.9 });
    const topM = new THREE.MeshPhysicalMaterial({ map: m.top, color: 0xf6f2ec, roughness: 0.24, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.08, envMapIntensity: 0.8 });
    const gold = new THREE.MeshStandardMaterial({ color: 0xd6a85e, metalness: 0.85, roughness: 0.32, envMapIntensity: 1.2, emissive: 0x7a5420, emissiveIntensity: 0.55 });
    const R = 0.3, R2 = R + 0.03, lv = PLINTH_H;
    // upper drum: softly rounded top edge, straight wall
    const drum = [[R - 0.014, 0], [R - 0.005, -0.0012], [R - 0.001, -0.005], [R, -0.01], [R, -0.058], [R - 0.004, -0.062]];
    g.add(new THREE.Mesh(new THREE.LatheGeometry(drum.slice().reverse().map(([a, b]) => new THREE.Vector2(a, b)), 160), side));
    const top = new THREE.Mesh(new THREE.CircleGeometry(R - 0.014, 160), topM);
    top.rotation.x = -Math.PI / 2; g.add(top);
    // the fine gold line where drum meets step
    const line = new THREE.Mesh(new THREE.TorusGeometry(R + 0.002, 0.0034, 12, 220), gold);
    line.rotation.x = Math.PI / 2; line.position.y = -0.0645; g.add(line);
    // and a hairline gold ring inlaid in the top, framing whatever stands on it
    const ring = new THREE.Mesh(new THREE.RingGeometry(R - 0.034, R - 0.03, 200), gold);
    ring.rotation.x = -Math.PI / 2; ring.position.y = 0.0006; g.add(ring);
    // lower step: wider, with its own small bevel, closed underneath
    const step = [[R + 0.004, -0.067], [R2 - 0.006, -0.067], [R2 - 0.001, -0.0695], [R2, -0.073], [R2, -lv + 0.003], [R2 - 0.003, -lv], [0, -lv]];
    g.add(new THREE.Mesh(new THREE.LatheGeometry(step.slice().reverse().map(([a, b]) => new THREE.Vector2(a, b)), 160), side));
    const sh = shadowPlane(1.1, 0.5); sh.position.y = -lv + 0.002; g.add(sh);
    return g;
  }
  // a slab of natural travertine: a low, slightly oval stone with a hand-cut, chipped edge
  let slabTex = null;
  function slabTexture() {
    if (slabTex) return slabTex;
    const N = 1024, c = document.createElement("canvas"), b = document.createElement("canvas");
    c.width = c.height = b.width = b.height = N;
    const g = c.getContext("2d"), k = b.getContext("2d");
    let seed = 19; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    g.fillStyle = "#e6d6b8"; g.fillRect(0, 0, N, N);
    k.fillStyle = "#808080"; k.fillRect(0, 0, N, N);
    // soft warm banding of the stone
    for (let i = 0; i < 46; i++) {
      const y = rnd() * N, hgt = 8 + rnd() * 60, o = 0.012 + rnd() * 0.025, warm = rnd() < 0.5;
      g.fillStyle = warm ? `rgba(190,150,100,${o})` : `rgba(250,244,230,${o * 1.4})`;
      g.beginPath(); g.moveTo(0, y);
      for (let x = 0; x <= N; x += 32) g.lineTo(x, y + Math.sin(x * 0.006 + i) * 10 + (rnd() - 0.5) * 4);
      g.lineTo(N, y + hgt); g.lineTo(0, y + hgt); g.closePath(); g.fill();
    }
    // pores: small elongated pits, darker in colour and lower in the bump map
    for (let i = 0; i < 2400; i++) {
      const x = rnd() * N, y = rnd() * N, w = 1.5 + rnd() * (rnd() < 0.1 ? 18 : 6), hh = 1.2 + rnd() * 2.6;
      g.fillStyle = `rgba(${105 + rnd() * 40},${80 + rnd() * 30},${52 + rnd() * 24},${0.32 + rnd() * 0.36})`;
      g.beginPath(); g.ellipse(x, y, w, hh, (rnd() - 0.5) * 0.3, 0, Math.PI * 2); g.fill();
      k.fillStyle = `rgba(20,20,20,${0.5 + rnd() * 0.4})`;
      k.beginPath(); k.ellipse(x, y, w, hh, 0, 0, Math.PI * 2); k.fill();
    }
    for (let i = 0; i < 9000; i++) { const v = 100 + rnd() * 70; k.fillStyle = `rgba(${v},${v},${v},0.35)`; k.fillRect(rnd() * N, rnd() * N, 2, 2); }
    const mk = (cv, srgb) => { const t = new THREE.CanvasTexture(cv); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; };
    slabTex = { map: mk(c, true), bump: mk(b, false) };
    return slabTex;
  }
  function makeStone() {
    // a round travertine disc, the kind a launch shot stands a can on: flat honed top, eased
    // edge, the pores of the stone running around the wall
    const g = new THREE.Group(), t = slabTexture();
    const R = 0.25, H = PLINTH_H, e = 0.016, pts = [];
    pts.push(new THREE.Vector2(0, 0));
    for (let i = 0; i <= 6; i++) { const a = (i / 6) * (Math.PI / 2); pts.push(new THREE.Vector2(R - e + Math.sin(a) * e, -e + Math.cos(a) * e)); }
    for (let i = 1; i < 6; i++) pts.push(new THREE.Vector2(R, -e - ((H - 2 * e) * i) / 6));
    for (let i = 0; i <= 6; i++) { const a = (i / 6) * (Math.PI / 2); pts.push(new THREE.Vector2(R - e + Math.cos(a) * e, -H + e - Math.sin(a) * e)); }
    pts.push(new THREE.Vector2(0, -H));
    pts.reverse(); // lathe faces point outward when the profile runs from the base up
    const geo = new THREE.LatheGeometry(pts, 160);
    const p = geo.attributes.position, uv = geo.attributes.uv;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i), r = Math.hypot(x, z), a = Math.atan2(z, x);
      if (y > -0.0005 && r < R - e * 0.5) uv.setXY(i, x * 1.1 + 0.5, z * 1.1 + 0.5);
      else uv.setXY(i, (a / (Math.PI * 2)) * 5, y * 5);
    }
    geo.computeVertexNormals();
    const mat = new THREE.MeshStandardMaterial({ map: t.map, bumpMap: t.bump, bumpScale: 2, color: 0xe2d5bf, roughness: 0.72, metalness: 0, envMapIntensity: 0.45 });
    g.add(new THREE.Mesh(geo, mat));
    const sh = shadowPlane(0.76, 0.8); sh.position.y = -H + 0.002; g.add(sh);
    const ao = shadowPlane(0.6, 1); ao.position.y = -H + 0.003; ao.material.color.setRGB(0.25, 0.25, 0.25); g.add(ao);
    return g;
  }
  // a roasted coffee bean: an oval with a flat face and the S-shaped crease down it
  function makeBean() {
    const geo = new THREE.SphereGeometry(1, 40, 28);
    const p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) {
      let x = p.getX(i), y = p.getY(i), z = p.getZ(i);
      if (y > 0) y *= 0.45;                       // the flat face
      const cx = Math.sin(z * 2.4) * 0.16;         // the crease wanders like an S
      const d = Math.exp(-Math.pow((x - cx) / 0.11, 2));
      if (y > 0) y -= d * 0.32 * (1 - Math.abs(z) * 0.6);
      p.setXYZ(i, x * 0.66, y * 0.5, z);
    }
    geo.computeVertexNormals();
    const m = new THREE.Mesh(geo, new THREE.MeshPhysicalMaterial({ color: 0x3e1f0d, roughness: 0.4, clearcoat: 0.6, clearcoatRoughness: 0.35, emissive: 0x1c0c04, emissiveIntensity: 0.5 }));
    const b = new THREE.Group();
    m.scale.setScalar(0.068);
    m.position.y = 0.016;
    b.add(m);
    const sh = shadowPlane(0.2, 0.95); sh.position.y = 0.001; b.add(sh);
    return b;
  }
  // cold-can condensation: beads of water as a height map, glossier than the print around them
  let dewTex = null;
  function dewTexture() {
    if (dewTex) return dewTex;
    const N = 1024, h = document.createElement("canvas"), r = document.createElement("canvas");
    h.width = h.height = r.width = r.height = N;
    const x = h.getContext("2d"), y = r.getContext("2d");
    x.fillStyle = "#000"; x.fillRect(0, 0, N, N);
    y.fillStyle = "#4d4d4d"; y.fillRect(0, 0, N, N);
    let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    const drop = (cx, cy, rad, sy = 1) => {
      const gr = x.createRadialGradient(cx - rad * 0.25, cy - rad * 0.3, 0, cx, cy, rad);
      gr.addColorStop(0, "#fff"); gr.addColorStop(0.7, "#bbb"); gr.addColorStop(1, "rgba(0,0,0,0)");
      x.fillStyle = gr; x.beginPath(); x.ellipse(cx, cy, rad, rad * sy, 0, 0, Math.PI * 2); x.fill();
      y.fillStyle = "#151515"; y.beginPath(); y.ellipse(cx, cy, rad * 0.9, rad * sy * 0.9, 0, 0, Math.PI * 2); y.fill();
    };
    for (let i = 0; i < 900; i++) drop(rnd() * N, rnd() * N, 1 + rnd() * 2);
    for (let i = 0; i < 170; i++) drop(rnd() * N, rnd() * N, 3 + rnd() * 4, 1.1 + rnd() * 0.3);
    for (let i = 0; i < 12; i++) {
      // a few beads that have run: a trail and a heavier drop at its foot
      const cx = rnd() * N, cy = rnd() * N * 0.8, len = 30 + rnd() * 90;
      x.strokeStyle = "rgba(200,200,200,.8)"; x.lineWidth = 3; x.beginPath(); x.moveTo(cx, cy); x.lineTo(cx + (rnd() - 0.5) * 6, cy + len); x.stroke();
      y.strokeStyle = "#1a1a1a"; y.lineWidth = 4; y.beginPath(); y.moveTo(cx, cy); y.lineTo(cx, cy + len); y.stroke();
      drop(cx, cy + len, 6 + rnd() * 3, 1.25);
    }
    const mk = (c) => { const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1.4, 1.8); t.anisotropy = 8; return t; };
    dewTex = { bump: mk(h), rough: mk(r) };
    return dewTex;
  }
  function shadowPlane(w = 1.2, o = 0.42) {
    const c = document.createElement("canvas");
    c.width = c.height = 128;
    const g = c.getContext("2d");
    const grd = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    grd.addColorStop(0, `rgba(40,28,16,${o})`);
    grd.addColorStop(0.55, `rgba(40,28,16,${o * 0.35})`);
    grd.addColorStop(1, "rgba(40,28,16,0)");
    g.fillStyle = grd;
    g.fillRect(0, 0, 128, 128);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, w * 0.45), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false }));
    m.rotation.x = -Math.PI / 2;
    m.position.y = 0.002;
    return m;
  }
  // a real can end: a printed neck that narrows, a rolled double seam, the lid sunk
  // inside it with its score line, a rivet and a pull tab
  let lidTex = null;
  function lidTexture() {
    if (lidTex) return lidTex;
    const N = 512, c = document.createElement("canvas"); c.width = c.height = N;
    const b = document.createElement("canvas"); b.width = b.height = N;
    const x = c.getContext("2d"), y = b.getContext("2d"), m = N / 2;
    // spun aluminium: fine concentric turning lines
    x.fillStyle = "#c3c7cd"; x.fillRect(0, 0, N, N);
    y.fillStyle = "#808080"; y.fillRect(0, 0, N, N);
    let seed = 11; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    for (let r = 2; r < m; r += 1.4) {
      const l = 175 + rnd() * 40;
      x.strokeStyle = `rgba(${l},${l + 3},${l + 8},0.5)`; x.lineWidth = 1;
      x.beginPath(); x.arc(m, m, r, 0, Math.PI * 2); x.stroke();
    }
    const groove = (draw, w, lo, hi) => {
      // a pressed line: dark on one side, a highlight beside it
      x.save(); y.save();
      x.lineJoin = y.lineJoin = "round";
      x.strokeStyle = lo; x.lineWidth = w; draw(x); x.stroke();
      x.translate(0, w * 0.7); x.strokeStyle = hi; x.lineWidth = w * 0.6; draw(x); x.stroke();
      y.strokeStyle = "#3a3a3a"; y.lineWidth = w; draw(y); y.stroke();
      x.restore(); y.restore();
    };
    // the raised panel ring near the edge and a second one closer in
    groove((g) => { g.beginPath(); g.arc(m, m, m * 0.93, 0, Math.PI * 2); }, 5, "rgba(70,74,82,0.55)", "rgba(255,255,255,0.7)");
    groove((g) => { g.beginPath(); g.arc(m, m, m * 0.62, Math.PI * 0.62, Math.PI * 0.38 + Math.PI * 2 - Math.PI * 0.0); }, 3, "rgba(70,74,82,0.35)", "rgba(255,255,255,0.55)");
    // the opening: a rounded tongue from the rivet toward the back edge
    const open = (g) => {
      g.beginPath();
      g.moveTo(m - 46, m - 70);
      g.bezierCurveTo(m - 92, m - 120, m - 96, m - 200, m - 40, m - 214);
      g.quadraticCurveTo(m, m - 222, m + 40, m - 214);
      g.bezierCurveTo(m + 96, m - 200, m + 92, m - 120, m + 46, m - 70);
      g.quadraticCurveTo(m, m - 58, m - 46, m - 70);
    };
    x.save(); open(x); x.fillStyle = "rgba(150,156,166,0.35)"; x.fill(); x.restore();
    groove(open, 4, "rgba(52,56,64,0.75)", "rgba(255,255,255,0.75)");
    // the rivet bump
    const rg = x.createRadialGradient(m - 6, m - 6, 2, m, m, 26);
    rg.addColorStop(0, "#f4f6f8"); rg.addColorStop(0.6, "#b9bec6"); rg.addColorStop(1, "rgba(120,126,136,0)");
    x.fillStyle = rg; x.beginPath(); x.arc(m, m, 26, 0, Math.PI * 2); x.fill();
    const yb = y.createRadialGradient(m, m, 0, m, m, 26); yb.addColorStop(0, "#e0e0e0"); yb.addColorStop(1, "#808080");
    y.fillStyle = yb; y.beginPath(); y.arc(m, m, 26, 0, Math.PI * 2); y.fill();
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
    const bt = new THREE.CanvasTexture(b);
    lidTex = { map: t, bump: bt };
    return lidTex;
  }
  function makeCanEnd(R, y) {
    const g = new THREE.Group();
    const alu = new THREE.MeshStandardMaterial({ color: 0xd3d6db, metalness: 1, roughness: 0.26, envMapIntensity: 1.15, side: THREE.DoubleSide });
    // profile from the printed neck up over the seam and down into the lid well (in body radii)
    const P = [[1.0, 0], [0.99, 0.025], [0.955, 0.06], [0.92, 0.1], [0.906, 0.13], [0.912, 0.15], [0.922, 0.17], [0.924, 0.19], [0.916, 0.21], [0.9, 0.222], [0.882, 0.216], [0.873, 0.2], [0.869, 0.17], [0.862, 0.14], [0.85, 0.122], [0.838, 0.128], [0.826, 0.134]];
    // a real 250 ml slim can: the double seam stands barely proud of the print (about 1.4% of the height in
    // the product photo) and is nearly as wide as the body, so squash the drawn profile to those proportions
    const SY = 0.4, SR = 0.55;
    const Q = P.map(([a, b]) => [1 - (1 - a) * SR, b * SY]);
    const LR = Q[Q.length - 1][0], LY = Q[Q.length - 1][1];
    const seam = new THREE.Mesh(new THREE.LatheGeometry(Q.map(([a, b]) => new THREE.Vector2(a * R, y + b * R)), 96), alu);
    g.add(seam);
    const lt = lidTexture();
    const lid = new THREE.Mesh(new THREE.CircleGeometry(LR * R, 96), new THREE.MeshStandardMaterial({ map: lt.map, bumpMap: lt.bump, bumpScale: 1.2, color: 0xe6e8ec, metalness: 0.92, roughness: 0.34, envMapIntensity: 1.1 }));
    lid.rotation.x = -Math.PI / 2; lid.position.y = y + LY * R; g.add(lid);
    // pull tab: a stamped plate with a finger hole, riveted at the centre, ring toward the viewer
    const s = new THREE.Shape(), w0 = 0.12 * R, w1 = 0.17 * R, n = -0.34 * R, rc = 0.3 * R;
    s.moveTo(-w0, n + 0.06 * R);
    s.quadraticCurveTo(-w0, n, 0, n);
    s.quadraticCurveTo(w0, n, w0, n + 0.06 * R);
    s.lineTo(w1, rc);
    s.absarc(0, rc, w1, 0, Math.PI, false);
    s.lineTo(-w0, n + 0.06 * R);
    const hole = new THREE.Path(); hole.absellipse(0, rc + 0.01 * R, 0.11 * R, 0.1 * R, 0, Math.PI * 2, true);
    s.holes.push(hole);
    const slot = new THREE.Path(); slot.absellipse(0, 0.07 * R, 0.05 * R, 0.018 * R, 0, Math.PI * 2, true);
    s.holes.push(slot);
    const tabGeo = new THREE.ExtrudeGeometry(s, { depth: 0.012 * R, bevelEnabled: true, bevelThickness: 0.008 * R, bevelSize: 0.012 * R, bevelSegments: 3, curveSegments: 28 });
    const tabM = new THREE.MeshStandardMaterial({ color: 0xb9bec6, metalness: 1, roughness: 0.2, envMapIntensity: 1.4 });
    const tab = new THREE.Mesh(tabGeo, tabM);
    tab.rotation.x = Math.PI / 2; // shape +y points toward the viewer (+z)
    tab.position.y = y + LY * R + 0.034 * R;
    tab.rotation.z = 0;
    const tg = new THREE.Group(); tg.add(tab); tg.rotation.y = Math.PI; g.add(tg);
    const hs = shadowPlane(0.3 * R, 0.5); hs.scale.set(1, 1, 2); hs.position.set(0, y + LY * R + 0.002, 0.3 * R); g.add(hs);
    const rivet = new THREE.Mesh(new THREE.SphereGeometry(0.045 * R, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), tabM);
    rivet.scale.y = 0.5; rivet.position.y = y + LY * R + 0.034 * R; g.add(rivet);
    return g;
  }
  // o.wrap: one flat wrap-around label (products added in Shopify); its middle faces the front
  function makeCan(id, o = {}) {
    const g = new THREE.Group();
    // every flavour shares the Bold Istanbul can: same slim profile, same print layout
    const front = profiles["bold-istanbul"], back = profiles["bold-istanbul-arka"];
    const H = 1, k = H / (front.rows[front.rows.length - 1][0] - front.rows[0][0]);
    const y0 = front.rows[0][0];
    const seg = 64;
    // the photographed rim is left off the print; the metal end is built for real above it
    const rows = front.rows.filter((r) => r[0] >= 20);
    const ref = rows[3], R = ((ref[2] - ref[1]) / 2) * k;
        for (const isBack of [false, true]) {
      const P = isBack ? back : front;
      const pos = [], uv = [], idx = [];
      rows.forEach(([y, a, b], j) => {
        const r = y < 60 ? R : ((b - a) / 2) * k;
        const tr = P.rows.find((q) => q[0] === y) || P.rows[Math.min(j, P.rows.length - 1)];
        const tcx = (tr[1] + tr[2]) / 2, trr = (tr[2] - tr[1]) / 2;
        for (let i = 0; i <= seg; i++) {
          const th = -Math.PI / 2 + (i / seg) * Math.PI;
          const s = Math.sin(th), c = Math.cos(th);
          const X = s * r * (isBack ? -1 : 1), Z = c * r * (isBack ? -1 : 1);
          pos.push(X, H - (y - y0) * k, Z);
          if (o.wrap) uv.push(0.5 + (th + (isBack ? Math.PI : 0)) / (Math.PI * 2), 1 - (y - rows[0][0]) / (rows[rows.length - 1][0] - rows[0][0]));
          else uv.push((tcx + s * trr * 0.94) / P.W, 1 - y / P.H);
        }
      });
      for (let j = 0; j < rows.length - 1; j++)
        for (let i = 0; i < seg; i++) {
          const a = j * (seg + 1) + i, b = a + 1, c = a + seg + 1, d = c + 1;
          idx.push(a, c, b, b, c, d);
        }
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
      geo.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
      geo.setIndex(idx);
      geo.computeVertexNormals();
      const map = o.wrap ? wrap(tex(o.wrap)) : tex(`ext/img/can-${id}${isBack ? "-back" : ""}.webp`);
      const dew = o.dew === false ? null : dewTexture();
      const m = new THREE.MeshStandardMaterial({ map, roughness: dew ? 1 : 0.3, metalness: 0.22, envMapIntensity: dew ? 1.05 : 0.9, emissiveMap: map, emissive: 0xffffff, emissiveIntensity: 0.16,
        ...(dew ? { bumpMap: dew.bump, bumpScale: 0.7, roughnessMap: dew.rough } : {}) });
      g.add(new THREE.Mesh(geo, m));
    }
    const yTop = H - (rows[0][0] - y0) * k;
    g.add(makeCanEnd(R, yTop - 0.0005));
    g.userData.size = { w: 0.42, h: 1 };
    return g;
  }

  // stand-up pouches: crisp front and a printed back, with the bag's real proportions
  const POUCH = { "bold-istanbul": 0.5714, "silky-mardin": 0.5714, "piney-aegean": 0.408, "pistachio-zeugma": 0.415 };
  const wrap = (t, rx = 1) => { t.wrapS = THREE.RepeatWrapping; t.repeat.x = rx; return t; };
  // o.front / o.back / o.ar: a pouch added in Shopify, from its own front and back pictures
  function makePouch(id, o = {}) {
    const ar = o.ar || POUCH[id] || 0.57, h = 1.05, w = h * ar, d = 0.075 + 0.11 * ar;
    const g = new THREE.Group();
    const sx = 48, sy = 72;
    for (const isBack of [false, true]) {
      const map = o.front ? tex(isBack ? o.back || o.front : o.front) : tex(`ext/img/3d/pouch-${id}${isBack ? "-back" : ""}.webp`);
      const geo = new THREE.PlaneGeometry(w, h, sx, sy);
      const p = geo.attributes.position;
      for (let i = 0; i < p.count; i++) {
        const u = p.getX(i) / w + 0.5, v = p.getY(i) / h + 0.5;
        const top = v > 0.95 ? 0 : 1; // flat heat-seal at the top
        const cl = (x) => Math.min(1, Math.max(0, x));
        // a stand-up pouch: full at the gusseted base, easing to the flat seal at the top
        const vv = cl(v / 0.95);
        const bulge = Math.pow(Math.sin(Math.PI * cl(u)), 0.36) * (0.62 * Math.sqrt(1 - vv) + 0.42 * Math.pow(Math.sin(Math.PI * vv), 0.45)) * top / 1.0;
        p.setZ(i, d * bulge);
        p.setX(i, p.getX(i) * (1 - 0.03 * bulge));
      }
      geo.computeVertexNormals();
      const m = new THREE.MeshPhysicalMaterial({ map, roughness: 0.46, metalness: 0, clearcoat: 0.55, clearcoatRoughness: 0.32, emissiveMap: map, emissive: 0xffffff, emissiveIntensity: 0.17 });
      const mesh = new THREE.Mesh(geo, m);
      if (isBack) mesh.rotation.y = Math.PI;
      mesh.position.y = h / 2;
      g.add(mesh);
    }
    // the gusset: an oval base that closes the bag between front and back
    {
      const n = 48, pts = [];
      for (let i = 0; i <= n; i++) { const u = i / n; pts.push(new THREE.Vector2((u - 0.5) * w * (1 - 0.03 * 0.62), d * 0.62 * Math.pow(Math.sin(Math.PI * u), 0.36))); }
      for (let i = n; i >= 0; i--) { const u = i / n; pts.push(new THREE.Vector2((u - 0.5) * w * (1 - 0.03 * 0.62), -d * 0.62 * Math.pow(Math.sin(Math.PI * u), 0.36))); }
      const geo = new THREE.ShapeGeometry(new THREE.Shape(pts), 1);
      const uv = geo.attributes.uv, gp = geo.attributes.position;
      for (let i = 0; i < gp.count; i++) uv.setXY(i, gp.getX(i) / w + 0.5, 0.012);
      const map = o.front ? tex(o.front) : tex(`ext/img/3d/pouch-${id}.webp`);
      const base = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map, roughness: 0.6, emissiveMap: map, emissive: 0xffffff, emissiveIntensity: 0.12, side: THREE.DoubleSide }));
      base.rotation.x = Math.PI / 2; base.position.y = 0.001;
      g.add(base);
    }
    g.userData.size = { w, h };
    return g;
  }
  function makeDuo() {
    const g = new THREE.Group();
    const a = makePouch("bold-istanbul"); a.position.set(-0.33, 0, -0.02); a.rotation.y = 0.16; g.add(a);
    const b = makePouch("silky-mardin"); b.position.set(0.33, 0, 0.02); b.rotation.y = -0.16; g.add(b);
    g.userData.size = { w: 1.32, h: 1.05 };
    return g;
  }

  // Turkish Bazaar pieces, modelled on their product photographs
  const metal = (o = {}) => new THREE.MeshStandardMaterial({ color: 0x6b5a48, metalness: 0.85, roughness: 0.36, ...o });
  const lathe = (pts, mat, seg = 72, ps = 0, pl = Math.PI * 2) => new THREE.Mesh(new THREE.LatheGeometry(pts.map(([x, y]) => new THREE.Vector2(x, y)), seg, ps, pl), mat);
  function makeLamp() {
    const g = new THREE.Group();
    const base = lathe([[0, 0], [0.2, 0], [0.215, 0.018], [0.2, 0.04], [0.16, 0.06], [0.12, 0.085], [0.075, 0.105], [0.06, 0.125], [0, 0.125]], metal({ map: wrap(tex("ext/img/3d/lamp-base.webp"), 3), color: 0xffffff, metalness: 0.7, roughness: 0.42 }));
    g.add(base);
    const sock = new THREE.Mesh(new THREE.CylinderGeometry(0.048, 0.058, 0.3, 40, 1, true), metal({ map: wrap(tex("ext/img/3d/lamp-socket.webp"), 3), color: 0xffffff, metalness: 0.7, roughness: 0.4 }));
    sock.position.y = 0.125 + 0.15; g.add(sock);
    const cap = lathe([[0, 0], [0.05, 0], [0.04, 0.03], [0.012, 0.05], [0, 0.05]], metal()); cap.position.y = 0.425; g.add(cap);
    const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.011, 0.011, 0.3, 16), metal()); stem.position.set(0, 0.6, 0); stem.rotation.z = 0.06; g.add(stem);
    // the mosaic shade: a rounded tube lying left to right, the photographed face on the front
    const L = 0.66, ry = 0.15, rz = 0.13, nx = 24, nt = 96;
    const pos = [], uv = [], idx = [];
    for (let j = 0; j <= nx; j++) {
      const x = -L / 2 + (j / nx) * L;
      for (let i = 0; i <= nt; i++) {
        const th = -Math.PI + (i / nt) * Math.PI * 2;
        const c = Math.cos(th), s = Math.sin(th);
        const y = ry * Math.sign(s) * Math.pow(Math.abs(s), 0.62), z = rz * Math.sign(c) * Math.pow(Math.abs(c), 0.62);
        pos.push(x, y, z);
        const vv = (Math.abs(th) <= Math.PI / 2 ? th : Math.sign(th) * Math.PI - th) / Math.PI + 0.5; // front half, mirrored on the back
        uv.push(j / nx, vv);
      }
    }
    for (let j = 0; j < nx; j++) for (let i = 0; i < nt; i++) { const a = j * (nt + 1) + i, b = a + 1, c = a + nt + 1, d = c + 1; idx.push(a, b, c, b, d, c); }
    const sg = new THREE.BufferGeometry();
    sg.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); sg.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); sg.setIndex(idx); sg.computeVertexNormals();
    const shadeMap = tex("ext/img/3d/lamp-shade.webp");
    const shade = new THREE.Mesh(sg, new THREE.MeshPhysicalMaterial({ map: shadeMap, roughness: 0.18, clearcoat: 1, clearcoatRoughness: 0.12, emissiveMap: shadeMap, emissive: 0xffffff, emissiveIntensity: 0.38, side: THREE.DoubleSide }));
    shade.position.y = 0.88; g.add(shade);
    for (const sx of [-1, 1]) {
      const capE = new THREE.Mesh(new THREE.CylinderGeometry(0.028, 0.028, 0.05, 20), metal()); capE.rotation.z = Math.PI / 2; capE.position.set(sx * (L / 2 + 0.025), 0.88, 0); g.add(capE);
      const knob = new THREE.Mesh(new THREE.SphereGeometry(0.022, 16, 12), metal()); knob.position.set(sx * (L / 2 + 0.06), 0.88, 0); g.add(knob);
    }
    g.userData.size = { w: 0.82, h: 1.04 };
    return g;
  }
  function makeBowl() {
    const g = new THREE.Group(), b = new THREE.Group();
    const glaze = new THREE.MeshPhysicalMaterial({ color: 0xd9962a, roughness: 0.28, clearcoat: 1, clearcoatRoughness: 0.1 });
    const outer = lathe([[0, 0.012], [0.16, 0.012], [0.17, 0], [0.19, 0], [0.2, 0.02], [0.3, 0.07], [0.4, 0.14], [0.465, 0.21], [0.5, 0.27]], glaze, 96);
    b.add(outer);
    const R = 0.49;
    const inner = new THREE.LatheGeometry([[0, 0.045], [0.14, 0.05], [0.26, 0.085], [0.36, 0.14], [0.44, 0.205], [R, 0.27]].map(([x, y]) => new THREE.Vector2(x, y)), 96);
    const ip = inner.attributes.position, iu = inner.attributes.uv;
    for (let i = 0; i < ip.count; i++) iu.setXY(i, ip.getX(i) / (2 * R) + 0.5, 0.5 - ip.getZ(i) / (2 * R));
    const inMap = tex("ext/img/3d/bowl-in.webp");
    b.add(new THREE.Mesh(inner, new THREE.MeshPhysicalMaterial({ map: inMap, roughness: 0.22, clearcoat: 1, clearcoatRoughness: 0.08, emissiveMap: inMap, emissive: 0xffffff, emissiveIntensity: 0.22, side: THREE.BackSide })));
    const rim = new THREE.Mesh(new THREE.TorusGeometry(0.495, 0.009, 10, 96), new THREE.MeshPhysicalMaterial({ color: 0x3a1f08, roughness: 0.3, clearcoat: 1 }));
    rim.rotation.x = Math.PI / 2; rim.position.y = 0.27; b.add(rim);
    b.rotation.x = 0.62; b.position.set(0, 0.2, -0.08);
    g.add(b);
    g.userData.size = { w: 1.02, h: 0.62 };
    return g;
  }
  function makeCoffeeSet() {
    const g = new THREE.Group();
    const velvetMap = wrap(tex("ext/img/3d/pouf.webp"), 4);
    const pouf = new THREE.LatheGeometry([[0, 0], [0.3, 0], [0.4, 0.025], [0.455, 0.08], [0.47, 0.14], [0.455, 0.2], [0.41, 0.25], [0.34, 0.28], [0.22, 0.29], [0, 0.29]].map(([x, y]) => new THREE.Vector2(x, y)), 144);
    const pp = pouf.attributes.position;
    for (let i = 0; i < pp.count; i++) {
      const x = pp.getX(i), z = pp.getZ(i), r = Math.hypot(x, z);
      if (r < 0.2) continue;
      const k = 1 + 0.03 * Math.cos(Math.atan2(z, x) * 26) * Math.min(1, (r - 0.2) / 0.15);
      pp.setX(i, x * k); pp.setZ(i, z * k);
    }
    pouf.computeVertexNormals();
    g.add(new THREE.Mesh(pouf, new THREE.MeshPhysicalMaterial({ map: velvetMap, color: 0xffffff, roughness: 0.82, sheen: 1, sheenColor: new THREE.Color(0xff7fc0), sheenRoughness: 0.35 })));
    const silver = new THREE.MeshStandardMaterial({ color: 0xeeeef2, metalness: 0.9, roughness: 0.3, side: THREE.DoubleSide, envMapIntensity: 1.4, emissive: 0x6a6a70, emissiveIntensity: 0.45 });
    const tray = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.014, 72), metal({ color: 0xc9c9cc, roughness: 0.22, metalness: 1 })); tray.position.y = 0.297; g.add(tray);
    // the open dome: the back half of an onion dome, so the cup shows inside
    const dome = lathe([[0.27, 0], [0.28, 0.05], [0.272, 0.15], [0.235, 0.27], [0.17, 0.37], [0.09, 0.44], [0.035, 0.49], [0.012, 0.53], [0, 0.54]], silver, 72, Math.PI / 2 + 0.25, Math.PI - 0.5);
    dome.position.y = 0.304; g.add(dome);
    const cupMap = tex("ext/img/3d/cup.webp");
    const cup = lathe([[0, 0], [0.055, 0], [0.065, 0.02], [0.07, 0.13], [0.074, 0.15], [0.07, 0.17], [0.05, 0.2], [0.025, 0.215], [0.012, 0.235], [0, 0.24]], new THREE.MeshStandardMaterial({ map: cupMap, metalness: 0.55, roughness: 0.28, emissiveMap: cupMap, emissive: 0xffffff, emissiveIntensity: 0.4 }), 48);
    cup.scale.setScalar(1.25); cup.position.set(0, 0.304, 0.04); g.add(cup);
    const fin = tex("ext/img/3d/finial.webp");
    const fm = new THREE.MeshStandardMaterial({ map: fin, transparent: true, alphaTest: 0.35, side: THREE.DoubleSide, metalness: 0.5, roughness: 0.35, emissiveMap: fin, emissive: 0xffffff, emissiveIntensity: 0.3 });
    for (const r of [0, Math.PI / 2]) { const f = new THREE.Mesh(new THREE.PlaneGeometry(0.12, 0.22), fm); f.position.y = 0.84 + 0.11; f.rotation.y = r; g.add(f); }
    g.userData.size = { w: 0.96, h: 1.06 };
    return g;
  }
  function makeEye() {
    const g = new THREE.Group();
    const map = tex("ext/img/3d/eye.webp");
    const w = 0.74, h = w * 960 / 700;
    const geo = new THREE.PlaneGeometry(w, h, 24, 2);
    const p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) p.setZ(i, -0.05 * Math.pow(p.getX(i) / (w / 2), 2));
    geo.computeVertexNormals();
    const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map, transparent: true, alphaTest: 0.4, side: THREE.DoubleSide, roughness: 0.5, emissiveMap: map, emissive: 0xffffff, emissiveIntensity: 0.25 }));
    m.position.y = h / 2; g.add(m);
    const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, w * 0.78, 16), new THREE.MeshStandardMaterial({ color: 0xc8a978, roughness: 0.6 }));
    rod.rotation.z = Math.PI / 2; rod.position.set(0, h * 0.79, 0.005); g.add(rod);
    g.userData.size = { w, h };
    return g;
  }
  const FRAMES = {
    galata: { t: "ext/img/3d/art-galata.webp", w: 1, h: 0.79, d: 0.07, edge: 0xe6ddd0 },
    silent: { t: "ext/img/3d/art-silent.webp", w: 0.76, h: 1, d: 0.04, edge: 0x141414 },
    still: { t: "ext/img/3d/art-still.webp", w: 1, h: 1, d: 0.045, edge: 0x5d5d86 },
  };
  // o.art / o.ar: a framed piece added in Shopify, sized to its picture
  function makeFrame(id, o = {}) {
    const ar = o.ar || 1;
    const f = o.art ? { t: o.art, w: ar >= 1 ? 1 : ar, h: ar >= 1 ? 1 / ar : 1, d: 0.045, edge: 0x2a2420 } : FRAMES[id] || FRAMES.galata, map = tex(f.t);
    const front = new THREE.MeshStandardMaterial({ map, roughness: 0.55, emissiveMap: map, emissive: 0xffffff, emissiveIntensity: 0.2 });
    const edge = new THREE.MeshStandardMaterial({ color: f.edge, roughness: 0.7 });
    const back = new THREE.MeshStandardMaterial({ color: 0x8b6b4a, roughness: 0.9 });
    const m = new THREE.Mesh(new THREE.BoxGeometry(f.w, f.h, f.d), [edge, edge, edge, edge, front, back]);
    m.position.y = f.h / 2;
    const g = new THREE.Group(); g.add(m); g.userData.size = { w: f.w, h: f.h };
    return g;
  }

  function makeBook(w = 0.68, hh = 0.95, d = 0.085) {
    const cover = tex("ext/img/book-cover.webp");
    const pc = document.createElement("canvas");
    pc.width = 8; pc.height = 256;
    const pg = pc.getContext("2d");
    for (let y = 0; y < 256; y++) { pg.fillStyle = y % 3 ? "#f3ead8" : "#e2d6bf"; pg.fillRect(0, y, 8, 1); }
    const pagesV = new THREE.CanvasTexture(pc);
    const pagesH = pagesV.clone(); pagesH.rotation = Math.PI / 2; pagesH.center.set(0.5, 0.5); pagesH.needsUpdate = true;
    const coverM = new THREE.MeshStandardMaterial({ map: cover, roughness: 0.55, emissiveMap: cover, emissive: 0xffffff, emissiveIntensity: 0.15 });
    const backM = new THREE.MeshStandardMaterial({ color: 0xefe6d6, roughness: 0.6 });
    const spineM = new THREE.MeshStandardMaterial({ color: 0x9c2a22, roughness: 0.5 });
    const pageM = new THREE.MeshStandardMaterial({ map: pagesH, roughness: 0.9 });
    const mats = [pageM, spineM, pageM, pageM, coverM, backM]; // +x,-x,+y,-y,+z,-z
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, hh, d), mats);
    m.position.y = hh / 2;
    const g = new THREE.Group();
    g.add(m);
    g.userData.size = { w, h: hh };
    return g;
  }

  function makeCard() {
    const c = document.createElement("canvas");
    c.width = 640; c.height = 400;
    const x = c.getContext("2d");
    const grd = x.createLinearGradient(0, 0, 640, 400);
    grd.addColorStop(0, "#9fd0ef"); grd.addColorStop(1, "#5b9bd0");
    x.fillStyle = grd; x.fillRect(0, 0, 640, 400);
    x.fillStyle = "#fff";
    x.font = "italic 64px 'Bodoni Moda', Georgia, serif";
    x.textAlign = "center";
    x.fillText("A gift for you", 320, 215);
    x.font = "500 22px Montserrat, Arial, sans-serif";
    x.fillText("TURKISH COFFEE LADY", 320, 110);
    x.strokeStyle = "rgba(255,255,255,.7)"; x.lineWidth = 2; x.strokeRect(24, 24, 592, 352);
    x.font = "500 20px Montserrat, Arial"; x.fillText("E-GIFT CARD", 320, 320);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    const geo = new THREE.BoxGeometry(0.86, 0.54, 0.012);
    const front = new THREE.MeshStandardMaterial({ map: t, roughness: 0.3, metalness: 0.1, emissiveMap: t, emissive: 0xffffff, emissiveIntensity: 0.2 });
    const edge = new THREE.MeshStandardMaterial({ color: 0xdfe9f2, roughness: 0.3 });
    const m = new THREE.Mesh(geo, [edge, edge, edge, edge, front, edge]);
    m.position.y = 0.42;
    m.rotation.z = -0.08;
    const g = new THREE.Group(); g.add(m); g.userData.size = { w: 0.9, h: 0.75 };
    return g;
  }

  function build(kind, opt) {
    if (kind === "can") return makeCan(opt.id, opt);
    if (kind === "pouch") return makePouch(opt.id, opt);
    if (kind === "duo") return makeDuo();
    if (kind === "lamp") return makeLamp();
    if (kind === "bowl") return makeBowl();
    if (kind === "coffeeset") return makeCoffeeSet();
    if (kind === "eye") return makeEye();
    if (kind === "frame") return makeFrame(opt.id, opt);
    if (kind === "book") return makeBook();
    if (kind === "card") return makeCard();
    if (kind === "none") { const g = new THREE.Group(); g.userData.size = { w: 0.42, h: 1 }; return g; }
    if (kind === "bundle") {
      const g = new THREE.Group();
      // the pair is set so its visual middle sits on the group's centre line (and so under the spotlight)
      const b = makeBook(); b.position.x = -0.18; b.rotation.y = 0.18; g.add(b);
      const c = makeCan("bold-istanbul"); c.scale.setScalar(0.72); c.position.set(0.34, 0, 0.12); c.rotation.y = -0.3; g.add(c);
      g.userData.size = { w: 1.05, h: 0.95 };
      return g;
    }
  }

  // every product fills the same box, so nothing grows or shrinks between products
  const BOX = { w: 0.84, h: 1 };
  function norm(obj) {
    const { w, h } = obj.userData.size, k = Math.min(BOX.h / h, BOX.w / w);
    obj.scale.setScalar(k);
    obj.userData.size = { w: w * k, h: h * k };
    return obj;
  }
  function add(el, kind, opt = {}) {
    init();
    const prev = views.find((v) => v.el === el);
    if (prev) return prev;
    const scene = new THREE.Scene();
    if (env) scene.environment = env;
    if (opt.cine) {
      // a film set: a soft warm key from high front-left, two rims carving the edges
      // out of the dark, a weak top light for the lid and the stand, very little fill
      scene.add(new THREE.HemisphereLight(0xfff1e2, 0x141c30, 0.3));
      const key = new THREE.DirectionalLight(0xfff0dc, 2.7); key.position.set(-3.4, 3.2, 2.2); scene.add(key);
      const fill = new THREE.DirectionalLight(0xdfe8ff, 0.12); fill.position.set(3, 0.6, 3); scene.add(fill);
      const rimR = new THREE.DirectionalLight(0xc6dcff, 2.6); rimR.position.set(3.2, 1.6, -2.6); scene.add(rimR);
      const rimL = new THREE.DirectionalLight(0xffd6a0, 1.5); rimL.position.set(-3.2, 1.2, -2.2); scene.add(rimL);
      const top = new THREE.DirectionalLight(0xfff6ea, 0.9); top.position.set(0, 5, 0.6); scene.add(top);
    } else {
      scene.add(new THREE.HemisphereLight(0xfff6e8, 0xb8a58a, 1.1));
      const key = new THREE.DirectionalLight(0xffffff, 1.6);
      key.position.set(-2, 3, 4);
      scene.add(key);
      const rim = new THREE.DirectionalLight(0xffe2b8, 1.2);
      rim.position.set(3, 2, -3);
      scene.add(rim);
    }
    const camera = new THREE.PerspectiveCamera(opt.fov || 24, 1, 0.1, 50);
    const pivot = new THREE.Group();
    scene.add(pivot);
    const cv = h("canvas", { class: "x-vc", "aria-hidden": "true" });
    if (getComputedStyle(el).position === "static") el.style.position = "relative";
    el.prepend(cv);
    const view = { el, cv, ctx: cv.getContext("2d"), scene, camera, pivot, kind, opt, spin: opt.spin ?? false, yaw: opt.yaw || 0, drag: 0, vel: 0, hover: 0, t0: Math.random() * 10, base: 0 };
    if (opt.plinth) { view.plinth = cine(opt.stone ? makeStone() : makePlinth(), opt.cine); if (opt.plinthR) view.plinth.scale.set(opt.plinthR, 1, opt.plinthR); view.plinth.visible = false; scene.add(view.plinth); }
    if (opt.beans) {
      // beans spilled at the foot of the slab and one resting on its edge; they stay put while the can changes
      const k = opt.plinthR || 1, gy = -PLINTH_H;
      view.beans = new THREE.Group();
      opt.beans.forEach(([x, z, ry, onTop, tilt]) => { const b = makeBean(); b.position.set(x * k, onTop ? 0 : gy, z * k); b.rotation.set(tilt || 0, ry, 0); view.beans.add(b); });
      scene.add(view.beans);
    }
    const ready = () => {
      const obj = cine(build(kind, opt), opt.cine);
      if (opt.norm) norm(obj);
      const { w, h: hh } = obj.userData.size;
      pivot.add(obj);
      pivot.visible = false;
      whenReady(obj).then(() => { pivot.visible = true; view.intro = { t: 0 }; });
      setPlinth(view, kind);
      view.shadow = shadowPlane(opt.plinth ? 0.7 : opt.norm ? 1.1 : Math.max(w, 0.5) * 1.5, opt.plinth ? 0.55 : 0.42);
      scene.add(view.shadow);
      view.box = opt.norm ? { ...BOX, fit: opt.fit || 1.2 } : { w: Math.max(w, 0.42), h: hh, fit: opt.fit || (kind === "can" ? 1.42 : 1.2) };
      view.objH = hh;
      camera.position.set(0, hh * 0.62, 3);
      view.dist = 3;
      view.pending = null;
    };
    if (kind === "can" || kind === "bundle") profiles ? ready() : (view.pending = ready);
    else ready();
    // interaction
    let down = null;
    el.addEventListener("pointerdown", (e) => { down = { x: e.clientX, y: e.clientY, t: performance.now(), yaw: view.drag, f: view.focus ?? 0.55 }; el.setPointerCapture(e.pointerId); el.classList.add("is-drag"); });
    el.addEventListener("pointermove", (e) => {
      if (!down) return;
      // moved in close, an up-down drag travels along the piece
      if ((view.zoom || 1) > 1.05) view.focus = Math.min(0.95, Math.max(0.08, down.f + (e.clientY - down.y) * 0.0024));
      let nd = down.yaw + (e.clientX - down.x) * 0.012;
      // a limited turn (opt.yawLim, radians): the piece leans left and right on a soft stop, never shows its back
      if (opt.yawLim) nd = opt.yawLim * Math.tanh(nd / opt.yawLim);
      view.vel = nd - view.drag;
      view.drag = nd;
    });
    const up = (e) => {
      if (down && (Math.abs(e.clientX - down.x) > 6 || Math.abs(e.clientY - down.y) > 6)) el._dragAt = performance.now();
      if (down && opt.onClick && e.type === "pointerup" && Math.abs(e.clientX - down.x) < 6 && Math.abs(e.clientY - down.y) < 6 && performance.now() - down.t < 450) opt.onClick(e);
      down = null; el.classList.remove("is-drag");
    };
    el.addEventListener("pointerup", up);
    el.addEventListener("pointercancel", up);
    const card = el.closest("[data-hover]") || el;
    card.addEventListener("pointerenter", () => (view.hoverOn = true));
    card.addEventListener("pointerleave", () => (view.hoverOn = false));
    views.push(view);
    return view;
  }

  // under film light the prints carry less self-glow, so the shading reads as real
  function cine(obj, on) {
    if (!on) return obj;
    obj.traverse((o) => {
      const ms = o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : [];
      ms.forEach((m) => { if (m.userData.cine) return; m.userData.cine = 1; if (m.emissiveIntensity && m.emissiveMap) m.emissiveIntensity *= 0.3; if (m.envMapIntensity != null) m.envMapIntensity *= 0.75; });
    });
    return obj;
  }
  function setPlinth(view, kind) {
    const on = !!view.plinth && (view.opt.plinthAny || PLINTH_KINDS.has(kind));
    if (view.plinth) view.plinth.visible = on;
    view.base = on ? PLINTH_H : 0;
  }
  function remove(container) {
    views = views.filter((v) => {
      if (container.contains(v.el)) {
        v.scene.traverse((o) => { o.geometry && o.geometry.dispose(); });
        v.cv.remove();
        return false;
      }
      return true;
    });
  }

  const _p = new THREE.Vector3();
  const ease = (p) => (p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2);
  // quintic ease-in-out: a slow start and a long, soft landing
  const ease5 = (p) => (p < 0.5 ? 16 * p ** 5 : 1 - Math.pow(-2 * p + 2, 5) / 2);
  function loop() {
    requestAnimationFrame(loop);
    const dt = Math.min(0.05, clock.getDelta());
    const t = clock.elapsedTime;
    if (document.hidden || !views.length) return;
    const W = innerWidth, H = innerHeight;
    const menuOpen = document.querySelector(".menu.is-open, .drawer.is-open");
    if (menuOpen) return;
    const hd = document.querySelector(".header, .site-header, header");
    const headerH = hd ? Math.min(110, hd.getBoundingClientRect().height || 78) : 78;
    const pr = renderer.getPixelRatio();
    renderer.setScissorTest(true);
    for (const v of views) {
      const r = v.el.getBoundingClientRect();
      if (r.bottom < 0 || r.top > H || r.right < 0 || r.left > W || r.width < 2 || r.height < 2 || !v.el.offsetParent) continue;
      const w = v.el.clientWidth || r.width, hh = v.el.clientHeight || r.height;
      // animation
      v.hover += ((v.hoverOn ? 1 : 0) - v.hover) * Math.min(1, dt * 5);
      if (!v.el.classList.contains("is-drag")) {
        v.drag += v.vel;
        v.vel *= 0.92;
        if (v.opt.yawLim) { const L = v.opt.yawLim; if (Math.abs(v.drag) > L) { v.drag = Math.sign(v.drag) * L; v.vel = 0; } }
        if (!v.spin) v.drag *= 0.97;
      }
      // a chosen view (front, side, back) holds the piece still and turns it there
      if (v.yawT != null) { v.yaw += (v.yawT - v.yaw) * Math.min(1, dt * 4.5); }
      v.holdS = (v.holdS || 0) + ((v.hold ? 1 : 0) - (v.holdS || 0)) * Math.min(1, dt * 3);
      let base;
      if (v.spin) {
        // turntable: turns on its own, slows while hovered, and when a view is chosen it comes round
        // to the nearest full turn instead of jumping back
        const T = Math.PI * 2;
        v.spinA = ((v.spinA || 0) % T + T) % T;
        if (v.hold || v.el.classList.contains("is-drag")) v.spinA += ((v.spinA > Math.PI ? T : 0) - v.spinA) * Math.min(1, dt * 3);
        else v.spinA += dt * (v.opt.spinSpeed ?? 0.42) * (1 - v.hover * 0.6);
        base = v.spinA;
      } else base = (Math.sin((t + v.t0) * 0.55) * (v.opt.sway ?? 0.5) + v.hover * 0.3) * (1 - v.holdS);
      v.pivot.rotation.y = v.yaw + base + v.drag;
      v.pivot.rotation.z = 0;
      let sc = 1, lift = Math.sin((t + v.t0) * 1.2) * 0.006;
      if (v.intro) {
        v.intro.t += dt;
        const p = Math.min(1, v.intro.t / 0.7), e = 1 - Math.pow(1 - p, 3);
        sc *= 0.9 + 0.1 * e; lift += (1 - e) * 0.05;
        if (p >= 1) v.intro = null;
      }
      if (v.sw && v.opt.swap === "fly") {
        // flavour change, after the cooler reference: the can lifts and leans out to one side,
        // shrinking into depth; the next one sweeps in from the other side and settles with a
        // small overshoot. The hand-over happens out at the edge, where the eye is on the colour
        const k = v.sw, D = 1.3, cut = 0.4, dir = k.dir || 1;
        if (k.t === 0) v.el.dispatchEvent(new CustomEvent("x-swap", { detail: { phase: "start", dur: D } }));
        k.t += dt;
        const p = Math.min(1, k.t / D);
        let u;
        if (p < cut) { const q = p / cut; u = -(q * q * q); }
        else {
          if (!k.done) { k.go(); k.done = true; v.el.dispatchEvent(new CustomEvent("x-swap", { detail: { phase: "mid" } })); }
          const q = (p - cut) / (1 - cut), c1 = 1.15, c3 = c1 + 1, b = 1 + c3 * Math.pow(q - 1, 3) + c1 * Math.pow(q - 1, 2);
          u = 1 - b;
        }
        const a = Math.abs(u);
        v.pivot.position.x = u * 1.35 * dir;
        v.pivot.rotation.z = -u * 0.55 * dir;
        v.pivot.rotation.y += u * 2.2 * dir;
        sc *= 1 - 0.38 * Math.min(1, a);
        lift = Math.min(1, a) * 0.32;
        if (p >= 1) { v.sw = null; v.pivot.position.x = 0; v.pivot.rotation.z = 0; }
      } else if (v.sw) {
        // product change: one unhurried turn, always at full size and on the same spot; the
        // next piece takes over while the old one is edge-on, so the change itself is never seen
        const k = v.sw, D = 1.5;
        if (k.t === 0) { v.el.dispatchEvent(new CustomEvent("x-swap", { detail: { phase: "start", dur: D } })); k.y0 = v.drag; }
        k.t += dt;
        const p = Math.min(1, k.t / D), e = ease5(p);
        v.pivot.rotation.y += e * Math.PI * 2;
        lift = 0;
        if (!k.done && e >= 0.75) { k.go(); k.done = true; v.el.dispatchEvent(new CustomEvent("x-swap", { detail: { phase: "mid" } })); }
        if (p >= 1) v.sw = null;
      }
      v.pivot.scale.setScalar(sc);
      v.pivot.position.y = lift;
      if (v.shadow) v.shadow.scale.setScalar(Math.max(0.05, 0.75 + 0.25 * sc - lift * 2));
      // views under the fixed header frame the piece below it, with a constant inset, so
      // scrolling moves the piece with the page instead of squeezing it
      if (v.ins === undefined && v.opt.clipTop) { if (r.top > -2) v.ins = Math.max(0, Math.min(headerH, headerH - r.top)); }
      const ins = v.opt.clipTop ? v.ins || 0 : 0, vh = hh - ins;
      if (vh < 40) continue;
      if (v.box) {
        const tn = 2 * Math.tan((v.camera.fov * Math.PI) / 360), asp = w / vh;
        // a raised camera looks down on the piece, the way a product is shot for a launch;
        // the stand's near rim then reaches lower on screen, so the frame makes room for it
        const el = ((v.opt.elev || 0) * Math.PI) / 180;
        const pe = v.base ? Math.sin(el) * 0.36 * (v.opt.plinthR || 1) : 0;
        const top = v.opt.center && v.objH ? v.objH : v.box.h, bh = top + v.base + pe;
        const d = Math.max((bh * v.box.fit) / tn, (Math.max(v.box.w, v.base ? 0.8 * (v.opt.plinthR || 1) : 0) * v.box.fit * (v.opt.wpad || 1.25)) / (tn * asp));
        const cy = (top - v.base - pe) * 0.5;
        // zoom: the camera moves in along its line and settles on the part asked for
        v.zoomS = (v.zoomS || 1) + ((v.zoom || 1) - (v.zoomS || 1)) * Math.min(1, dt * 4);
        const zk = v.zoomS, zf = Math.min(1, Math.max(0, (zk - 1) / 1.4)), dd = d / zk;
        const fy = v.focus != null ? v.focus * (v.objH || 1) : cy;
        const ly = cy - Math.sin(el) * bh * 0.08 + (v.opt.ly || 0) * bh;
        const py = cy + bh * 0.06 + Math.sin(el) * d, sh = (fy - ly) * zf;
        v.camera.position.set(0, ly + (py - ly) * (dd / d) + sh, Math.cos(el) * dd + (v.opt.dz || 0));
        v.camera.lookAt(0, ly + sh, 0);
      }
      v.camera.aspect = w / vh;
      v.camera.updateProjectionMatrix();
      ensure(w + 4, vh + 4);
      renderer.setScissor(0, 0, w + 4, vh + 4);
      renderer.clear();
      renderer.setViewport(0, 0, w, vh);
      renderer.setScissor(0, 0, w, vh);
      renderer.render(v.scene, v.camera);
      const cw = Math.round(w * pr), ch = Math.round(hh * pr);
      if (v.cv.width !== cw || v.cv.height !== ch) { v.cv.width = cw; v.cv.height = ch; }
      const sw = Math.min(cw, Math.floor(w * pr)), sh = Math.min(ch, Math.floor(vh * pr));
      v.ctx.clearRect(0, 0, cw, ch);
      v.ctx.drawImage(canvas, 0, canvas.height - sh, sw, sh, 0, Math.round(ins * pr), sw, sh);
      if (v.onFrame) v.onFrame((x, y, z) => { _p.set(x, y, z).project(v.camera); return { x: ((_p.x + 1) / 2) * w, y: ((1 - _p.y) / 2) * vh + ins }; }, v);
    }
  }
  function swap(view, kind, opt) {
    const go = () => {
      const obj = cine(build(kind, opt), view.opt.cine);
      if (view.opt.norm) norm(obj);
      const run = () => {
        view.pivot.clear();
        view.objH = obj.userData.size.h;
        view.pivot.add(obj);
        view.pivot.visible = true;
        setPlinth(view, kind);
        if (!view.opt.norm && view.box) { const { w, h: hh } = obj.userData.size; view.box = { w: Math.max(w, 0.42), h: hh, fit: opt.fit || view.box.fit }; }
      };
      const tok = (view.tok = {});
      whenReady(obj).then(() => {
        if (view.tok !== tok) return;
        if (reduce) return run();
        if (view.sw && !view.sw.done) view.sw.go = run;
        else view.sw = { t: 0, done: false, go: run, dir: opt.dir || 1 };
      });
    };
    profiles || (kind !== "can" && kind !== "bundle") ? go() : (view.pending = go);
  }
  // fetch the pictures of the pieces a view may switch to, so a change never waits
  function preload(list) {
    if (!renderer) init();
    const run = () => list.forEach(({ kind, id, wrap: w, front, back, art }) => {
      if (kind === "can") { if (w) tex(w); else { tex(`ext/img/can-${id}.webp`); tex(`ext/img/can-${id}-back.webp`); } }
      if (kind === "pouch") { if (front) { tex(front); if (back) tex(back); } else { tex(`ext/img/3d/pouch-${id}.webp`); tex(`ext/img/3d/pouch-${id}-back.webp`); } }
      if (kind === "frame" && art) tex(art);
    });
    "requestIdleCallback" in window ? requestIdleCallback(run, { timeout: 2500 }) : setTimeout(run, 800);
  }
  // product-page controls: turn to a named side, move in, hold still
  function look(view, o = {}) {
    if (!view) return;
    if (o.yaw != null) { const cur = view.yaw + view.drag; view.drag = 0; view.yaw = cur; const k = Math.round((cur - o.yaw) / (Math.PI * 2)); view.yawT = o.yaw + k * Math.PI * 2; }
    if (o.zoom != null) view.zoom = o.zoom;
    if (o.focus !== undefined) view.focus = o.focus;
    if (o.hold != null) view.hold = o.hold;
  }
  return { add, remove, swap, preload, look };
})();

/* ------------------------------------------------------------------ home sections */
function letters(text) {
  let i = 0;
  return text.split(" ").map((w, k, all) => [h("span", { class: "x-w" },
    [...w].map((c) => h("span", { class: "x-l", style: `--i:${i++}` }, c))),
    k < all.length - 1 ? " " : []]);
}

/* a flavour name set as two voices: the character in spaced capitals, the city in a large italic */
function flavorName(name, cls) {
  const [adj, ...rest] = name.split(" ");
  return h("span", { class: `x-fn ${cls || ""}` },
    h("span", { class: "x-fn__adj" }, adj),
    h("span", { class: "x-fn__city" }, ...letters(rest.join(" ")).flat()));
}
/* the seal on the stage: gold "new" for the can on sale, an open ring for the ones to come */
function stageSeal(live, s) {
  const l = lang();
  return live
    ? h("span", { class: "x-seal x-seal--new", role: "img", "aria-label": s.fresh, style: `background-image:url("${U(`ext/img/stamp-${l === "tr" ? "yeni" : "new"}.svg`)}")` })
    : h("span", { class: "x-seal x-seal--soon", role: "img", "aria-label": s.badge, html: `<svg viewBox="0 0 120 120" aria-hidden="true"><defs><path id="x-seal-arc" d="M60 60m-43 0a43 43 0 1 1 86 0a43 43 0 1 1-86 0"/></defs><circle cx="60" cy="60" r="57" fill="none" stroke="currentColor" stroke-width="1.2"/><circle cx="60" cy="60" r="35" fill="none" stroke="currentColor" stroke-width=".8" stroke-dasharray="2 4"/><text font-size="8.4" fill="currentColor" font-family="Montserrat, sans-serif" textLength="266" lengthAdjust="spacing"><textPath href="#x-seal-arc" textLength="266" lengthAdjust="spacing">TURKISH COFFEE LADY · TURKISH COFFEE LADY ·</textPath></text></svg><b>${s.badge}</b>` });
}

function secIced(L) {
  const s = L.iced, l = lang(), tr = l === "tr";
  const t = tr
    ? { eyebrow: "Buzlu Türk kahvesi", spec: "250 ml · Sıfır şeker", view: "Ürünü incele", pre: "Ön sipariş", soon: "Yakında", notify: "Haber ver" }
    : { eyebrow: "Iced Turkish coffee", spec: "8.5 fl oz · Zero sugar", view: "View the product", pre: "Pre-order", soon: "Coming soon", notify: "Get notified" };
  const stage = h("div", { class: "x-iq__stage", title: s.hint });
  const seal = h("div", { class: "x-iq__seal", "aria-hidden": "true" });
  stage.append(seal);
  const city = h("div", { class: "x-iq__city", "aria-hidden": "true" });
  const name = h("h2", { class: "x-iq__name" });
  const note = h("p", { class: "x-iq__note" });
  const spec = h("p", { class: "x-iq__spec" }, t.spec);
  const act = h("div", { class: "x-iq__act" });
  const tabs = h("ul", { class: "x-iq__tabs", role: "list" });
  const sec = h("section", { class: "x-sec x-show x-iq", id: "x-shop" },
    city, h("div", { class: "x-iq__light", "aria-hidden": "true" }),
    h("div", { class: "x-iq__main" },
      h("div", { class: "x-iq__copy" },
        h("p", { class: "x-iq__eyebrow" }, t.eyebrow),
        h("div", { class: "x-iq__flavor", "aria-live": "polite" }, name, note, spec),
        act),
      stage),
    h("nav", { class: "x-iq__nav", "aria-label": s.title }, tabs));
  let cur = -1, view = null, ing = null, shown = false;
  // each flavour stands in its own colour; its city shows through faintly
  const tone = (p) => `--b1:${p.bg[0]};--b2:${p.bg[1]};--plate:url("${plate(p)}")`;
  const plate = (p) => U(`fon/iced-${p.id}${innerWidth < 700 ? "-m" : ""}.webp`);
  ICED.forEach((p) => { const im = new Image(); im.decoding = "async"; im.src = plate(p); });
  // the next flavour's city opens out from the can in a widening circle, then becomes the room
  function wipe(p, done) {
    const r = stage.getBoundingClientRect(), R = sec.getBoundingClientRect();
    if (reduce || !r.width) return done();
    const cx = r.left - R.left + r.width / 2, cy = r.top - R.top + r.height * 0.5;
    const w = h("div", { class: "x-iq__city x-iq__wipe", "aria-hidden": "true", style: tone(p) });
    sec.insertBefore(w, city.nextSibling);
    const far = Math.hypot(Math.max(cx, R.width - cx), Math.max(cy, R.height - cy));
    w.animate([{ clipPath: `circle(0px at ${cx}px ${cy}px)` }, { clipPath: `circle(${far}px at ${cx}px ${cy}px)` }], { duration: 1000, easing: "cubic-bezier(.65,0,.25,1)", fill: "forwards" })
      .onfinish = () => { done(); requestAnimationFrame(() => w.remove()); };
  }
  const openBold = () => zoomTo(stage, "#/urun", ICED[0].c1, "cut/bold-istanbul.webp");
  function pick(i) {
    if (i === cur) return;
    const p = ICED[i], prev = cur, dir = prev < 0 || i > prev ? 1 : -1;
    cur = i;
    const room = () => {
      sec.style.setProperty("--c1", p.c1);
      sec.style.setProperty("--c2", p.c2);
      city.style.cssText = tone(p);
    };
    if (prev < 0 || !shown) room(); else wipe(p, room);
    const [adj, ...rest] = p.name.split(" ");
    name.replaceChildren(h("span", {}, adj), h("span", {}, rest.join(" ")));
    note.textContent = p.note[l];
    act.replaceChildren(...(p.live
      ? [h("a", { class: "x-iq__btn", href: "#/urun", onclick: (e) => { e.preventDefault(); openBold(); } }, t.view, arrow()),
        h("a", { class: "x-iq__link", href: "#/p/brew-your-dream" }, t.pre)]
      : [h("span", { class: "x-iq__soon" }, t.soon), h("a", { class: "x-iq__link", href: "#/iletisim" }, t.notify)]));
    tabs.querySelectorAll("button").forEach((b, j) => b.setAttribute("aria-pressed", j === i));
    seal.replaceChildren(stageSeal(!!p.live, { fresh: tr ? "Yeni" : "New", badge: t.soon }));
    sec.classList.remove("is-swap"); void sec.offsetWidth; sec.classList.add("is-swap");
    if (view) Stage.swap(view, "can", { id: p.id, dir });
  }
  ICED.forEach((p, i) => {
    const [adj, ...rest] = p.name.split(" ");
    tabs.append(h("li", {},
      h("button", { type: "button", class: "x-iq__tab", "aria-label": `${p.name}${p.live ? "" : `, ${t.soon}`}`, onclick: () => (i === 0 && cur === 0 ? openBold() : pick(i)) },
        h("span", { class: "x-iq__thumb", "aria-hidden": "true" }, h("img", { src: U(`ext/img/thumb/can-${p.id}.webp`), alt: "", loading: "lazy", decoding: "async" })),
        h("span", { class: "x-iq__tt" }, h("span", { class: "x-iq__cityname" }, p.name),
          h("span", { class: `x-iq__tag${p.live ? " is-new" : ""}` }, p.live ? (tr ? "Yeni" : "New") : t.soon)))));
  });
  pick(0);
  sec._3d = () => {
    Stage.preload(ICED.map((p) => ({ kind: "can", id: p.id })));
    shown = true;
    view = Stage.add(stage, "can", { id: ICED[cur].id, swap: "fly", plinth: true, stone: true, plinthR: 1.6,
      beans: [[-0.32, 0.05, 0.6, false, 0], [-0.12, 0.16, 2.1, true, 0], [0.31, 0.08, -0.5, false, 0.12]], cine: true, fit: 1.06, wpad: 0.62, elev: 9, sway: 0, yawLim: 0.5, ly: 0.02, fov: 18,
      onClick: () => { if (ICED[cur].live) openBold(); } });
  };
  return sec;
}

/* hanging nazar beads: the season's ornament, in the brand's own symbol */
function ornaments(n = 7) {
  const wrap = h("div", { class: "x-orn", "aria-hidden": "true" });
  for (let i = 0; i < n; i++) {
    const len = 40 + ((i * 37) % 90);
    const size = 30 + ((i * 13) % 22);
    wrap.append(h("span", { class: "x-orn__b", style: `--x:${6 + i * (88 / (n - 1))}%;--len:${len}px;--s:${size}px;--d:${(i % 4) * -1.3}s;--dur:${5 + (i % 3)}s`,
      html: `<i></i><svg viewBox="0 0 40 40"><circle cx="20" cy="20" r="19" fill="#1d3f9a"/><circle cx="20" cy="20" r="13" fill="#f6f2ea"/><circle cx="20" cy="20" r="8.5" fill="#6fb3e6"/><circle cx="20" cy="20" r="4.5" fill="#0d1020"/><circle cx="14" cy="13" r="3.2" fill="#fff" opacity=".55"/></svg>` }));
  }
  return wrap;
}

function snow(host) {
  if (reduce) return;
  const c = h("canvas", { class: "x-snow", "aria-hidden": "true" });
  host.prepend(c);
  const g = c.getContext("2d");
  let W = 0, H = 0, on = false, flakes = [];
  const size = () => {
    const r = host.getBoundingClientRect(), dpr = Math.min(2, devicePixelRatio || 1);
    W = r.width; H = r.height; c.width = W * dpr; c.height = H * dpr; g.setTransform(dpr, 0, 0, dpr, 0, 0);
    flakes = Array.from({ length: Math.round(W / 14) }, () => ({ x: Math.random() * W, y: Math.random() * H, r: 0.6 + Math.random() * 2.2, v: 0.25 + Math.random() * 0.7, p: Math.random() * 6 }));
  };
  const tick = () => {
    if (!on || !c.isConnected) return;
    g.clearRect(0, 0, W, H);
    for (const f of flakes) {
      f.y += f.v; f.p += 0.01; f.x += Math.sin(f.p) * 0.3;
      if (f.y > H + 4) { f.y = -4; f.x = Math.random() * W; }
      g.globalAlpha = 0.35 + f.r / 5;
      g.beginPath(); g.arc(f.x, f.y, f.r, 0, 7); g.fillStyle = "#fff"; g.fill();
    }
    requestAnimationFrame(tick);
  };
  new IntersectionObserver(([e]) => { const was = on; on = e.isIntersecting; if (on && !was) { if (!W) size(); tick(); } }).observe(host);
  addEventListener("resize", () => c.isConnected && size());
}

function secHoliday(L) {
  const x = L.holiday;
  const stage = h("div", { class: "x-hol__stage", "data-hover": "" });
  const sec = h("section", { class: "x-sec x-hol", id: "x-holiday" },
    h("div", { class: "x-hol__bg", "aria-hidden": "true" }),
    h("div", { class: "x-hol__bokeh", "aria-hidden": "true" }),
    h("div", { class: "x-hol__spot", "aria-hidden": "true" }),
    h("div", { class: "x-hol__table", "aria-hidden": "true" }),
    ornaments(4),
    h("div", { class: "x-hol__inner" },
      stage,
      h("div", { class: "x-hol__copy" },
        h("h2", { class: "x-hol__title" }, x.title[0], h("br"), h("em", {}, x.title[1])),
        h("p", { class: "x-hol__lead" }, x.lead),
        h("div", { class: "x-hol__buy" },
          h("strong", { class: "x-hol__price" }, x.price, h("small", {}, x.note)),
          h("a", { class: "x-btn x-btn--gold", href: "#/p/brew-your-dream" }, x.cta, arrow())),
        h("a", { class: "x-link", href: "#/yilbasi" }, x.guide, arrow()))));
  snow(sec);
  // the light falls exactly where the book and can stand, whatever the layout does
  const aim = () => {
    const a = sec.getBoundingClientRect(), b = stage.getBoundingClientRect();
    if (!a.width || !b.width) return;
    sec.style.setProperty("--spot-x", (((b.left + b.width / 2 - a.left) / a.width) * 100).toFixed(2) + "%");
  };
  if (window.ResizeObserver) new ResizeObserver(aim).observe(sec);
  requestAnimationFrame(aim);
  // bigger, and it only leans: a small sway and a drag that stops before the backs come round
  sec._3d = () => Stage.add(stage, "bundle", { fov: 20, fit: 0.86, elev: 7, cine: true, sway: 0.16, yawLim: 0.42, onClick: () => zoomTo(stage, "#/p/brew-your-dream", "#3a0c0f", "ext/img/book-bundle.webp") });
  return sec;
}

function secDecade(L) {
  const d = L.decade, l = lang();
  // a strip of film: every still keeps its own cinema frame (2.39:1), the strip runs on its own
  const frames = () => DECADE.map((it, i) => h("figure", { class: "x-reel__frame" },
    h("span", { class: "x-reel__edge", "aria-hidden": "true" }, `TCL ${String(i + 1).padStart(2, "0")}`),
    h("div", { class: "x-reel__pic", style: `--bg:url("${U(it.img)}")` }, h("img", { src: U(it.img), alt: `${it.k[l]}, ${it.d[l]}`, loading: "lazy", decoding: "async" })),
    h("figcaption", {}, h("strong", {}, it.k[l]), h("span", {}, it.d[l]))));
  const a = h("div", { class: "x-reel__set" }, frames());
  const b = h("div", { class: "x-reel__set", "aria-hidden": "true" }, frames());
  return h("section", { class: "x-sec x-decade", id: "x-ten" },
    h("header", { class: "x-decade__head" },
      h("p", { class: "x-decade__ten", "aria-hidden": "true" }, "10"),
      h("h2", { class: "x-decade__title" }, d.title[0], " ", h("em", {}, d.title[1])),
      h("p", { class: "x-decade__lead" }, d.lead),
      h("div", { class: "x-decade__ctas" },
        h("a", { class: "x-btn x-btn--ghost", href: "#/hikaye" }, d.cta, arrow()),
        h("a", { class: "x-btn x-btn--gold", href: "#/film" }, l === "tr" ? "Filmi izle" : "Watch the film", arrow()))),
    h("div", { class: "x-reel" }, h("div", { class: "x-reel__track" }, a, b)));
}

function secGround() {
  const l = lang(), g = l === "tr"
    ? { t: "Cezve için öğütülmüş", p: "%100 Arabica, ağır demleme için un gibi ince öğütülmüş. Her biri 250 g.", all: "Tüm Türk kahveleri" }
    : { t: "Ground for the cezve", p: "100% Arabica, ground fine as flour for the slow brew. 8.8 oz each.", all: "All Turkish coffee" };
  const sec = h("section", { class: "x-sec x-ground", id: "x-ground" },
    h("header", { class: "x-ground__head" }, h("h2", {}, g.t), h("div", {}, h("p", {}, g.p), h("a", { class: "x-link", href: "#/magaza/turk-kahvesi" }, g.all, arrow()))),
    panels(CATALOG.filter((p) => p.group === "coffee" && p.slug !== "duo-gift-set").map(itemOf)));
  sec._3d = () => sec.querySelectorAll(".x-panel").forEach((p) => p._3d && p._3d());
  return sec;
}

function secBazaar() {
  const L = T[lang()], l = lang();
  // every piece stands in 3D on its own colour, fitted inside its tile
  const tile = (p, cls) => {
    const st = h("div", { class: "x-tile__stage", role: "img", "aria-label": nm(p) });
    const el = h("a", { class: `x-tile x-tile--3d ${cls || ""}`, href: prodHref(p), "data-hover": "", style: `--a:${p.theme[0]};--b:${p.theme[1]}`,
      onclick: (e) => { e.preventDefault(); if (performance.now() - (st._dragAt || 0) < 400) return; zoomTo(st, prodHref(p)); } },
      h("div", { class: "x-tile__img" }, st),
      h("div", { class: "x-tile__info" }, h("h3", {}, nm(p), cls === "x-tile--art" ? h("small", {}, p.sub[l]) : null), h("span", { class: "x-tile__price" }, money(p.price))));
    el._3d = () => Stage.add(st, p.view.kind, { ...p.view, norm: true, center: true, fit: cls === "x-tile--hero" ? 1.02 : 1.16, fov: 22 });
    return el;
  };
  const [bt, bl] = L.pages.bazaar, [at, al] = L.pages.art;
  const sec = h("section", { class: "x-sec x-bazaar", id: "x-bazaar" },
    h("header", { class: "x-bazaar__head" }, h("h2", { lang: "en" }, bt), h("div", {}, h("p", {}, bl), h("a", { class: "x-link", href: "#/carsi" }, L.page.view, arrow()))),
    h("div", { class: "x-bazaar__grid" }, CATALOG.filter((p) => p.group === "bazaar").map((p, i) => tile(p, i === 0 ? "x-tile--hero" : ""))),
    h("div", { class: "x-art" },
      h("header", { class: "x-art__head" }, h("h2", {}, at), h("div", {}, h("p", {}, al), h("a", { class: "x-link", href: "#/hasan-kale" }, L.page.view, arrow()))),
      h("div", { class: "x-art__grid" }, CATALOG.filter((p) => p.group === "art").map((p) => tile(p, "x-tile--art")))));
  sec._3d = () => sec.querySelectorAll(".x-tile").forEach((t) => t._3d && t._3d());
  return sec;
}

/* ------------------------------------------------------------------ shared UI: one language for every page
   full-bleed colour panels, a scroll-driven 3D showcase, and a large-type footer */
const X = {
  en: {
    prev: "Previous product", next: "Next product", fresh: "New", of: "/", soon: "Coming soon", view: "Explore", add: "Add to bag", pre: "Pre-order", shop: "Shop the collection",
    cta: ["The Holiday Bundle", "The founder's book and a can of Bold Istanbul. Pre-order now; delivery after December 23, 2026."],
    cols: { shop: "Shop", house: "The house", gifts: "Gifts" }, word: ["Good coffee.", "Good fortune."],
    more: "More from the house",
  },
  tr: {
    prev: "Önceki ürün", next: "Sonraki ürün", fresh: "Yeni", of: "/", soon: "Yakında", view: "İncele", add: "Sepete ekle", pre: "Ön sipariş", shop: "Koleksiyona git",
    cta: ["Yılbaşı Paketi", "Kurucunun kitabı ve bir kutu Bold Istanbul. Şimdi ön sipariş; teslimat 23 Aralık 2026 sonrası."],
    cols: { shop: "Mağaza", house: "Ev", gifts: "Hediyeler" }, word: ["İyi kahve.", "İyi talih."],
    more: "Evden diğerleri",
  },
};
const FIT = { can: 1.24, pouch: 1.14, bundle: 1.16, card: 1.3, book: 1.2, none: 1.2 };

/* a product as a showcase / panel item */
const CITY_WALL = new Set(["bold-istanbul", "silky-mardin", "piney-aegean", "minty-cappadocia", "pistachio-zeugma"]);
function itemOf(p) {
  const l = lang(), x = X[l], vid = p.view && p.view.id;
  return {
    city: vid && CITY_WALL.has(vid) ? `fon/${vid}-duvar.webp` : null,
    key: p.slug, name: p.short || nm(p), note: p.sub[l], price: p.price == null ? null : (p.opts ? (l === "en" ? "from " : "") : "") + money(p.price), pre: p.pre,
    a: p.theme[0], b: p.theme[1], ink: p.theme[2], img: p.img, view: p.view ? { ...p.view } : null,
    href: prodHref(p), cta: x.view, soon: !!p.soon,
    add: p.soon || p.out ? null : () => { Bag.add(p.slug, p.vid || p.opts[0][1], p.opts ? p.opts[0][0] : p.price); openBag(); },
  };
}
function itemOfCan(c) {
  const l = lang(), x = X[l];
  return {
    key: c.id, name: c.name, note: c.note[l], line: c.city[l], a: c.c1, b: c.c2, ink: "#fff", img: `ext/img/thumb/can-${c.id}.webp`, view: { kind: "can", id: c.id },
    href: c.live ? "#/urun" : null, soon: !c.live, cta: c.live ? x.view : null, fresh: !!c.live, split: true,
  };
}

/* full-bleed colour panels (the ground-coffee row on the home page, everywhere) */
function panel(it, o = {}) {
  const x = X[lang()];
  const stage = h("div", { class: "x-panel__stage" });
  const go = (e) => { if (!it.href) return; e && e.preventDefault(); zoomTo(stage, it.href, it.a, it.img); };
  const el = h("article", { class: `x-panel${it.view ? "" : " x-panel--photo"}${it.soon ? " is-soon" : ""}`, style: `--c:${it.a};--c2:${it.b};--ink:${it.ink || "#fff"}`, "data-hover": "" },
    it.city ? h("div", { class: "x-panel__city", style: `--city:url("${U(it.city)}")`, "aria-hidden": "true" }) : null,
    it.href ? h("a", { class: "x-panel__hit", href: it.href, "aria-label": it.name, onclick: go }) : null,
    stage,
    h("div", { class: "x-panel__info" },
      h("h3", {}, it.name),
      h("p", {}, it.note),
      h("div", { class: "x-panel__row" },
        it.price ? h("span", { class: "x-panel__price" }, it.price) : null,
        it.soon ? h("span", { class: "x-badge" }, x.soon) : null,
        it.add ? h("button", { class: "x-btn x-btn--light x-btn--sm", type: "button", onclick: it.add }, it.pre ? x.pre : x.add, arrow())
          : it.href && !it.soon ? h("a", { class: "x-btn x-btn--light x-btn--sm", href: it.href, onclick: go }, it.cta || x.view, arrow()) : null)));
  if (it.view) el._3d = () => Stage.add(stage, it.view.kind, { ...it.view, norm: true, fit: 1.08 * (o.fit || 1), fov: 22, onClick: it.href ? () => go() : null });
  else stage.append(h("img", { src: U(it.img), alt: "", loading: "lazy", decoding: "async" }));
  return el;
}
function panels(items, o = {}) {
  return h("div", { class: `x-panels ${o.cls || ""}`, style: o.h ? `--ph:${o.h}` : null }, items.map((it) => panel(it, o)));
}

/* 3D showcase: one screen; the products sit on the right as small pictures, and arrows or a
   tap turn to the next one. Scrolling simply carries on down the page. */
function showcase(items, o = {}) {
  // every product of a section was removed from the store: say so instead of an empty stage
  if (!items.length) {
    const tr = lang() === "tr";
    return h("section", { class: "x-sc x-sc--empty", style: "min-height:60vh;display:grid;place-items:center;text-align:center;padding:120px 24px" },
      h("div", {}, o.head || null, h("p", { style: "opacity:.75;margin:18px 0 28px" }, tr ? "Bu bölümde şu an ürün yok." : "Nothing in this section right now."),
        h("a", { class: "x-btn x-btn--light", href: "#/magaza" }, T[lang()].nav.all, arrow())));
  }
  const x = X[lang()], n = items.length;
  const wipe = h("div", { class: "x-sc__wipe", "aria-hidden": "true" });
  const stage = h("div", { class: "x-sc__stage", "data-hover": "" });
  const seal = h("div", { class: "x-sc__seal" });
  const photos = h("div", { class: "x-sc__photos" }, items.map((it) => it.view ? null : h("img", { src: U(it.img), alt: "", "data-k": it.key, loading: "lazy", decoding: "async" })));
  const name = h("h2", { class: "x-sc__name" });
  const note = h("p", { class: "x-sc__note" });
  const line = h("p", { class: "x-sc__line" });
  const price = h("p", { class: "x-sc__price" });
  const act = h("div", { class: "x-sc__act" });
  const count = h("p", { class: "x-sc__count", "aria-live": "polite" });
  const arrowBtn = (dir) => h("button", { type: "button", class: `x-sc__arw x-sc__arw--${dir}`, "aria-label": dir === "prev" ? x.prev : x.next, onclick: () => apply((cur + (dir === "prev" ? n - 1 : 1)) % n),
    html: `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${dir === "prev" ? "M19 12H6M11 6l-6 6 6 6" : "M5 12h13M13 6l6 6-6 6"}"/></svg>` });
  const nav = h("div", { class: "x-sc__nav" }, arrowBtn("prev"), count, arrowBtn("next"));
  const list = h("ol", { class: "x-sc__list" }, items.map((it, i) => h("li", {}, h("button", { type: "button", onclick: () => apply(i), "aria-label": it.name + (it.price ? `, ${it.price}` : "") + (it.soon ? `, ${x.soon}` : "") },
    h("span", { class: "x-sc__thumb", style: `--sw:${it.b};--sw1:${it.a}`, "aria-hidden": "true" }, h("img", { src: U(it.img), alt: "", loading: "lazy", decoding: "async" })),
    h("span", { class: "x-sc__bt" }, h("span", { class: "x-sc__bn" }, it.name), it.price ? h("span", { class: "x-sc__bp" }, it.price) : null),
    it.fresh ? h("span", { class: "x-tag x-tag--new" }, x.fresh) : it.soon ? h("span", { class: "x-tag x-tag--soon" }, x.soon) : null))));
  const sec = h("section", { class: "x-sc", style: `--n:${n}`, tabindex: "-1" },
    h("div", { class: "x-sc__pin" },
      wipe, h("div", { class: "x-city", "aria-hidden": "true" }), photos, stage, seal,
      h("div", { class: "x-sc__copy" },
        o.head || null,
        h("div", { class: "x-sc__flavor", "aria-live": "polite" }, name, note, line),
        price, act),
      nav,
      h("div", { class: "x-sc__side" }, list)));
  let cur = -1, view = null, wipeT = 0;
  function apply(i) {
    if (i === cur) return;
    const it = items[i], first = cur < 0;
    cur = i;
    if (!first && !reduce) {
      wipe.style.background = `radial-gradient(90% 80% at 50% 45%, ${it.b}, ${it.a} 75%)`;
      wipe.classList.remove("is-run"); void wipe.offsetWidth; wipe.classList.add("is-run");
      clearTimeout(wipeT);
      wipeT = setTimeout(() => { sec.style.setProperty("--a", it.a); sec.style.setProperty("--b", it.b); }, 600);
    } else { sec.style.setProperty("--a", it.a); sec.style.setProperty("--b", it.b); }
    sec.style.setProperty("--ink", it.ink || "#fff");
    count.textContent = `${String(i + 1).padStart(2, "0")} ${x.of} ${String(n).padStart(2, "0")}`;
    name.replaceChildren(it.split ? flavorName(it.name) : h("span", {}, ...letters(it.name).flat()));
    note.textContent = it.note || "";
    line.replaceChildren(...[it.icon ? h("img", { src: U(it.icon), alt: "" }) : null, it.line || ""].filter(Boolean));
    price.textContent = it.price || "";
    const go = (e) => { e.preventDefault(); zoomTo(it.view ? stage : photos, it.href, it.a, it.img); };
    act.replaceChildren(...[
      it.href && !it.soon ? h("a", { class: "x-btn x-btn--light", href: it.href, onclick: go }, it.cta || x.view, arrow()) : null,
      it.add ? h("button", { class: "x-btn x-btn--ghost", type: "button", onclick: it.add }, it.pre ? x.pre : x.add) : null,
      it.soon ? h("span", { class: "x-soon" }, x.soon) : null,
      it.extra ? it.extra() : null,
    ].filter(Boolean));
    seal.replaceChildren(...(it.fresh || it.soon ? [stageSeal(!!it.fresh, { fresh: x.fresh, badge: x.soon })] : []));
    list.querySelectorAll("button").forEach((b, j) => b.setAttribute("aria-current", j === i ? "true" : "false"));
    const on = list.children[i];
    if (!first && on && list.scrollWidth > list.clientWidth + 4) list.scrollTo({ left: on.offsetLeft - (list.clientWidth - on.offsetWidth) / 2, behavior: reduce ? "auto" : "smooth" });
    photos.querySelectorAll("img").forEach((im) => im.classList.toggle("is-on", im.dataset.k === it.key));
    sec.classList.toggle("is-photo", !it.view);
    sec.classList.toggle("is-long", it.name.length > 18);
    sec.classList.toggle("is-split", !!it.split);
    sec.classList.remove("is-swap"); void sec.offsetWidth; sec.classList.add("is-swap");
    if (view) Stage.swap(view, it.view ? it.view.kind : "none", { ...(it.view || {}) });
  }
  sec.addEventListener("keydown", (e) => {
    if (e.target.closest("input, textarea, select")) return;
    if (e.key === "ArrowRight") { e.preventDefault(); apply((cur + 1) % n); }
    if (e.key === "ArrowLeft") { e.preventDefault(); apply((cur + n - 1) % n); }
  });
  // a sideways swipe across the picture turns to the next product (the 3D piece keeps its own drag)
  let sx = null;
  sec.addEventListener("touchstart", (e) => { sx = e.target.closest(".x-sc__stage, .x-sc__side, .x-sc__nav") ? null : [e.touches[0].clientX, e.touches[0].clientY]; }, { passive: true });
  sec.addEventListener("touchend", (e) => {
    if (!sx) return;
    const dx = e.changedTouches[0].clientX - sx[0], dy = e.changedTouches[0].clientY - sx[1];
    sx = null;
    if (Math.abs(dx) > 60 && Math.abs(dx) > Math.abs(dy) * 1.6) apply((cur + (dx < 0 ? 1 : n - 1)) % n);
  }, { passive: true });
  apply(0);
  sec._3d = () => {
    const it = items[cur];
    Stage.preload(items.filter((c) => c.view).map((c) => c.view));
    swapFx(stage);
    view = Stage.add(stage, it.view ? it.view.kind : "none", { ...(it.view || {}), norm: true, center: true, clipTop: true, plinth: true, cine: true, fit: 1.06, elev: 11, fov: 22, onClick: () => { const c = items[cur]; if (c.href && !c.soon) zoomTo(stage, c.href, c.a, c.img); } });
  };
  return sec;
}

/* large-type footer with a call to buy; sits above the original footer line on every page */
function xFoot() {
  const L = T[lang()], x = X[lang()], l = lang();
  const col = (t, links) => h("nav", { class: "x-foot__col", "aria-label": t }, h("h3", {}, t), links.map(([href, s, lg]) => h("a", { href, lang: lg || null }, s)));
  return h("section", { class: "x-foot", id: "x-foot" },
    h("div", { class: "x-foot__cta" },
      h("img", { class: "x-foot__icon", src: U("ext/icons/gift-box.webp"), alt: "", loading: "lazy" }),
      h("div", {}, h("h2", {}, x.cta[0]), h("p", {}, x.cta[1])),
      h("a", { class: "x-btn x-btn--gold", href: "#/p/brew-your-dream" }, x.pre + " · $29.95", arrow())),
    h("div", { class: "x-foot__cols" },
      col(x.cols.shop, [["#/magaza/buzlu", L.groups.iced[0]], ["#/magaza/turk-kahvesi", L.groups.coffee[0]], ["#/magaza/kitap", L.groups.book[0]], ["#/carsi", L.groups.bazaar[0], "en"], ["#/hasan-kale", L.groups.art[0]]]),
      col(x.cols.house, [["#/urun", "Bold Istanbul"], ["#/hikaye", l === "tr" ? "Hikâye" : "Story"], ["#/film", l === "tr" ? "Belgesel" : "Film"], ["#/iletisim", l === "tr" ? "İletişim" : "Contact"]]),
      col(x.cols.gifts, [["#/yilbasi", L.groups.holiday[0]], ["#/p/brew-your-dream", nm(BY["brew-your-dream"])], ["#/p/e-gift-card", nm(BY["e-gift-card"])]])),
    h("p", { class: "x-foot__word", "aria-hidden": "true" }, x.word[0], " ", h("em", {}, x.word[1])));
}

/* ------------------------------------------------------------------ in-site pages */
const GROUP_ROUTE = { all: "#/magaza", iced: "#/magaza/buzlu", coffee: "#/magaza/turk-kahvesi", book: "#/magaza/kitap", bazaar: "#/carsi", art: "#/hasan-kale", holiday: "#/yilbasi" };

function subnav(active) {
  const L = T[lang()];
  const items = [["all", L.nav.all], ...["iced", "coffee", "book", "bazaar", "art", "holiday"].map((g) => [g, L.groups[g][0]])];
  return h("nav", { class: "x-sub", "aria-label": L.nav.products },
    items.map(([g, t]) => h("a", { href: GROUP_ROUTE[g], class: g === "holiday" ? "is-hol" : null, "aria-current": g === active ? "page" : null }, t)));
}

function crumbs(...parts) {
  const L = T[lang()];
  return h("p", { class: "x-crumbs" }, h("a", { href: "#/" }, L.page.home), parts.map(([t, href]) => [h("span", { "aria-hidden": "true" }, "/"), href ? h("a", { href }, t) : h("span", {}, t)]));
}

function groupItem(id) {
  const L = T[lang()], [t, sub] = L.groups[id], x = X[lang()];
  const g = GROUPS.find((q) => q.id === id);
  const view = { iced: { kind: "can", id: "bold-istanbul" }, coffee: { kind: "pouch", id: "bold-istanbul" }, book: { kind: "bundle" }, bazaar: { kind: "coffeeset" }, art: { kind: "frame", id: "galata" }, holiday: { kind: "card" } }[id] || null;
  const th = { iced: ["#14285a", "#2f6cc0"], coffee: ["#5a0f14", "#b8323a"], book: ["#3a0c0f", "#8a2424"], bazaar: ["#0b4f52", "#1c8a86"], art: ["#141217", "#3a3346"], holiday: ["#0f2a22", "#2a6a52"] }[id];
  return { key: id, name: t, note: sub, a: th[0], b: th[1], ink: id === "holiday" ? "#e2bd7f" : "#fff", img: g.img, view, href: g.route, cta: x.shop };
}

function scHead(key) {
  const L = T[lang()], [t, lead] = L.pages[key];
  return h("div", { class: "x-sc__head" },
    crumbs([L.page.shop, key === "all" ? null : "#/magaza"], ...(key === "all" ? [] : [[t]])),
    h("h1", { class: "x-sc__title" }, t),
    h("p", { class: "x-sc__lead" }, lead));
}

function more(except) {
  const x = X[lang()];
  const ids = ["iced", "coffee", "book", "bazaar", "art", "holiday"].filter((g) => g !== except).slice(0, 4);
  return h("section", { class: "x-more" }, h("header", { class: "x-more__head" }, h("h2", {}, x.more)), panels(ids.map(groupItem), { cls: "x-panels--short" }));
}

function pageGroup(key) {
  let items;
  if (key === "all") items = ["iced", "coffee", "book", "bazaar", "art", "holiday"].map(groupItem);
  else if (key === "iced") items = ICED.map(itemOfCan).concat(CATALOG.filter((p) => p.group === "iced" && p.extra).map(itemOf));
  else items = CATALOG.filter((p) => p.group === key).map(itemOf);
  const pg = h("div", { class: `x-pg x-pg--${key}` },
    showcase(items, { head: scHead(key) }),
    h("div", { class: "x-subbar" }, subnav(key)),
    key === "all"
      ? h("section", { class: "x-more" }, h("header", { class: "x-more__head" }, h("h2", {}, T[lang()].nav.all)), panels(CATALOG.filter((p) => p.group !== "art").map(itemOf), { cls: "x-panels--wrap" }))
      : more(key));
  return pg;
}

function pageHoliday() {
  const L = T[lang()], G = L.guide;
  const pick = (slug, label, icon) => (BY[slug] ? { ...itemOf(BY[slug]), line: label, icon } : null);
  const items = [
    pick("brew-your-dream", G.story, "ext/icons/gift-box.webp"),
    pick("e-gift-card", G.under50, "ext/icons/ribbon.webp"),
    pick("bold-istanbul", G.under50, "ext/icons/ribbon.webp"),
    pick("yellow-handmade-bowl", G.under50, "ext/icons/ribbon.webp"),
    pick("turkish-coffee-set", G.table, "ext/icons/tea-cup.webp"),
    pick("duo-gift-set", G.under50, "ext/icons/ribbon.webp"),
    pick("evil-eye-decor", G.table, "ext/icons/tea-cup.webp"),
    pick("galata-dreams", G.collector, "ext/icons/crown.webp"),
    pick("the-silent-harmony", G.collector, "ext/icons/crown.webp"),
  ].filter(Boolean);
  const sc = showcase(items, { head: scHead("holiday") });
  sc.querySelector(".x-sc__pin").prepend(ornaments(9));
  snow(sc.querySelector(".x-sc__pin"));
  sc.classList.add("x-sc--holiday");
  return h("div", { class: "x-pg x-pg--holiday" }, sc, h("div", { class: "x-subbar" }, subnav("holiday")), more("holiday"));
}

/* product page: one template, each product dressed in its own colours, with its own story block */
function pageProduct(p) {
  const L = T[lang()], l = lang(), P2 = L.page;
  let opt = p.opts ? 0 : -1, qty = 1;
  const price = h("strong", { class: "x-pp__price" }, p.soon ? (l === "tr" ? "Çok yakında" : "Coming soon") : money(p.opts ? p.opts[0][0] : p.price));
  const qn = h("output", { class: "x-qty__n" }, "1");
  const setQ = (n) => { qty = Math.max(1, Math.min(20, n)); qn.textContent = qty; };
  const vis = h("div", { class: "x-pp__vis", style: `--a:${p.theme[0]};--b:${p.theme[1]}` }, h("div", { class: "x-city", "aria-hidden": "true" }));
  if (p.view) {
    vis.dataset.hover = "";
    vis.classList.add("is-3d");
    vis._3d = () => Stage.add(vis, p.view.kind, { ...p.view, norm: true, center: true, clipTop: true, plinth: true, fit: 1.16, fov: 20 });
  } else {
    const img = h("img", { src: U(p.img), alt: nm(p), decoding: "async" });
    vis.append(h("button", { class: "x-pp__zoom", type: "button", "aria-label": nm(p), onclick: () => lightbox(p.img, nm(p)) }, img));
  }
  const add = (go) => {
    const [pr, vid] = p.opts ? p.opts[opt] : [p.price, p.vid];
    Bag.add(p.slug, vid, pr, qty);
    openBag();
  };
  const facts = p.facts ? p.facts[l] : [];
  const related = CATALOG.filter((x) => x.group === p.group && x !== p).concat(CATALOG.filter((x) => x.group !== p.group && x.group !== "art")).slice(0, 4);
  const story = p.quote
    ? h("section", { class: "x-pp__story" }, h("blockquote", {}, "“", p.quote[l], "”"), h("p", {}, "Gizem Şalcıgil White"), h("a", { class: "x-link", href: "#/hikaye" }, L.decade.cta, arrow()))
    : p.brew
      ? h("section", { class: "x-pp__story x-brew" }, h("h2", {}, L.brew.title), h("ol", {}, L.brew.steps.map((s, i) => h("li", {}, h("span", {}, String(i + 1).padStart(2, "0")), s))))
      : p.group === "art"
        ? h("section", { class: "x-pp__story" }, h("blockquote", {}, l === "tr" ? "Her Bold Istanbul kutusundaki İstanbul, Hasan Kale'nin fırçasından." : "The Istanbul on every Bold Istanbul can is by Hasan Kale's hand."), h("a", { class: "x-link", href: "#/hasan-kale" }, T[l].groups.art[0], arrow()))
        : null;
  const pg = h("div", { class: `x-pg x-pp x-pp--${p.group}`, style: `--a:${p.theme[0]};--b:${p.theme[1]};--ink:${p.theme[2]}` },
    h("div", { class: "x-pp__top" },
      vis,
      h("div", { class: "x-pp__info" },
        crumbs([P2.shop, "#/magaza"], [L.groups[p.group][0], GROUP_ROUTE[p.group]]),
        p.pre ? h("span", { class: "x-badge x-badge--gold" }, P2.preorder) : null,
        h("h1", { class: "x-pp__name" }, nm(p)),
        p.sub[l] ? h("p", { class: "x-pp__sub" }, p.sub[l]) : null,
        price,
        p.opts ? h("div", { class: "x-pp__opts", role: "radiogroup", "aria-label": P2.amount }, p.opts.map(([v, , label], i) => h("button", { type: "button", role: "radio", "aria-checked": i === 0, onclick: (e) => {
          opt = i; price.textContent = money(v);
          e.currentTarget.parentNode.querySelectorAll("button").forEach((b, j) => b.setAttribute("aria-checked", j === i));
        } }, label || money(v)))) : null,
        p.out ? h("div", { class: "x-pp__buy" }, h("button", { class: "x-btn x-btn--light x-pp__add", type: "button", disabled: "" }, l === "tr" ? "Tükendi" : "Sold out")) :
        p.soon ? h("div", { class: "x-pp__buy x-pp__buy--soon" },
          h("p", { class: "x-pp__soon" }, l === "tr" ? "Tek kutu satışı çok yakında. Şimdilik Bold Istanbul, kurucunun kitabıyla birlikte Yılbaşı Paketi'nde." : "The single can is coming soon. For now Bold Istanbul comes in the Holiday Bundle with the founder's book."),
          h("a", { class: "x-btn x-btn--gold", href: "#/p/brew-your-dream" }, (l === "tr" ? "Kitapla birlikte al · " : "Buy with the book · ") + money(BY["brew-your-dream"].price), arrow()),
          h("a", { class: "x-btn x-btn--ghost", href: "#/iletisim" }, l === "tr" ? "Tek kutu için haber ver" : "Notify me for the single can")) :
        h("div", { class: "x-pp__buy" },
          h("div", { class: "x-qty", role: "group", "aria-label": P2.qty },
            h("button", { type: "button", "aria-label": "−", onclick: () => setQ(qty - 1) }, "−"), qn,
            h("button", { type: "button", "aria-label": "+", onclick: () => setQ(qty + 1) }, "+")),
          h("button", { class: "x-btn x-btn--light x-pp__add", type: "button", onclick: () => add() }, p.pre ? P2.preorder : P2.add, arrow())),
        h("div", { class: "x-pp__desc" }, p.desc[l].map((t) => h("p", {}, t))),
        facts.length ? h("dl", { class: "x-pp__facts" }, facts.map(([k, v]) => h("div", {}, h("dt", {}, k), h("dd", {}, v)))) : null,
        p.view ? h("p", { class: "x-pp__hint" }, P2.zoom.split(" · ")[0]) : null)),
    story,
    h("section", { class: "x-pp__rel" }, h("header", { class: "x-more__head" }, h("h2", {}, P2.related)), panels(related.map(itemOf), { cls: "x-panels--short" })));
  pg._3d = vis._3d;
  return pg;
}

function lightbox(src, alt) {
  const L = T[lang()];
  const box = h("div", { class: "x-lb", role: "dialog", "aria-modal": "true", "aria-label": alt, onclick: () => close() },
    h("img", { src: U(src), alt }),
    h("button", { class: "x-lb__x", type: "button", "aria-label": L.page.close }, "×"));
  const close = () => { box.classList.remove("is-on"); setTimeout(() => box.remove(), 400); removeEventListener("keydown", esc); };
  const esc = (e) => e.key === "Escape" && close();
  addEventListener("keydown", esc);
  document.body.append(box);
  requestAnimationFrame(() => box.classList.add("is-on"));
  box.querySelector("button").focus();
}

/* ------------------------------------------------------------------ bag drawer */
let bagEl = null;
let bagFrom = null;
function openBag() { bagFrom = document.activeElement; renderBag(); bagEl.inert = false; requestAnimationFrame(() => { bagEl.classList.add("is-open"); requestAnimationFrame(() => bagEl.querySelector(".x-bag__x").focus()); }); }
function closeBag() {
  if (!bagEl || !bagEl.classList.contains("is-open")) return;
  bagEl.classList.remove("is-open"); bagEl.setAttribute("aria-hidden", "true"); bagEl.inert = true;
  if (bagFrom && bagFrom.isConnected) bagFrom.focus({ preventScroll: true });
}
function renderBag() {
  const L = T[lang()].bag;
  if (!bagEl) {
    bagEl = h("div", { class: "x-bag", "aria-hidden": "true" });
    document.body.append(bagEl);
    addEventListener("keydown", (e) => e.key === "Escape" && closeBag());
  }
  const lines = Bag.lines();
  bagEl.replaceChildren(
    h("button", { class: "x-bag__scrim", type: "button", tabindex: "-1", "aria-label": T[lang()].page.close, onclick: closeBag }),
    h("aside", { class: "x-bag__panel", role: "dialog", "aria-modal": "true", "aria-label": L.title },
      h("header", { class: "x-bag__head" }, h("h2", {}, L.title), h("button", { class: "x-bag__x", type: "button", "aria-label": T[lang()].page.close, onclick: closeBag }, "×")),
      lines.length
        ? h("ul", { class: "x-bag__lines" }, lines.map((x, i) => {
          const p = BY[x.slug];
          return h("li", {},
            h("a", { class: "x-bag__img", href: prodHref(p), tabindex: "-1", "aria-hidden": "true", onclick: closeBag, style: `--a:${p.theme[0]};--b:${p.theme[1]}` }, h("img", { src: U(p.img), alt: "" })),
            h("div", { class: "x-bag__mid" },
              h("a", { href: prodHref(p), onclick: closeBag }, nm(p)),
              h("span", {}, money(x.price)),
              h("div", { class: "x-qty x-qty--sm" },
                h("button", { type: "button", "aria-label": `${lang() === "tr" ? "Azalt" : "Decrease quantity"}: ${nm(p)}`, onclick: () => Bag.set(i, x.qty - 1) }, "−"), h("output", { class: "x-qty__n", "aria-live": "polite" }, String(x.qty)),
                h("button", { type: "button", "aria-label": `${lang() === "tr" ? "Artır" : "Increase quantity"}: ${nm(p)}`, onclick: () => Bag.set(i, x.qty + 1) }, "+"))),
            h("button", { class: "x-bag__rm", type: "button", onclick: () => Bag.set(i, 0) }, L.remove));
        }))
        : h("div", { class: "x-bag__empty" }, h("p", {}, L.empty), h("a", { class: "x-btn x-btn--light", href: "#/magaza", onclick: closeBag }, L.browse, arrow())),
      lines.length ? h("footer", { class: "x-bag__foot" },
        h("p", { class: "x-bag__sum" }, h("span", {}, L.subtotal), h("strong", {}, money(Math.round(Bag.total() * 100) / 100))),
        h("a", { class: "x-btn x-btn--light x-bag__go", href: Bag.url() }, L.checkout, arrow()),
        h("p", { class: "x-bag__note" }, L.note)) : null));
  bagEl.setAttribute("aria-hidden", "false");
  syncBagBtn();
}
Bag.on(() => { if (bagEl && bagEl.classList.contains("is-open")) renderBag(); syncBagBtn(); });
function syncBagBtn() {
  const b = document.querySelector(".header .cart-btn");
  if (!b) return;
  const n = Bag.count();
  document.documentElement.classList.toggle("x-has-bag", n > 0);
  let c = b.querySelector(".x-bag-n");
  if (!c) { c = h("span", { class: "x-bag-n", "aria-hidden": "true" }); b.append(c); }
  if (c.textContent !== String(n)) c.textContent = n;
  c.hidden = !n;
  const lbl = T[lang()].bag.open(n);
  if (b.getAttribute("aria-label") !== lbl) b.setAttribute("aria-label", lbl);
}
document.addEventListener("click", (e) => {
  const b = e.target.closest(".cart-btn");
  if (!b) return;
  e.preventDefault(); e.stopPropagation();
  openBag();
}, true);
/* ------------------------------------------------------------------ legal pages, notice */
// The company's details in one place. Fill `entity` (registered trade name) and confirm the rest
// before launch; every legal page reads from here.
const LEGAL = {
  brand: "Turkish Coffee Lady",
  entity: "", // e.g. "… Gıda Ticaret Ltd. Şti." — registered trade name (ticaret unvanı)
  address: "Altıntepe Mah. İstasyon Yolu Sok. No: 3/1, 34840 İstanbul, Türkiye",
  email: "hello@turkishcoffeelady.com",
  phone: "+1 (202) 670-4360",
  updated: { tr: "17 Aralık 2026", en: "December 17, 2026" },
  store: "https://turkishcoffeelady.com/policies/",
};
const lWho = () => LEGAL.entity || LEGAL.brand;
const LEGAL_PAGES = ["kvkk", "gizlilik", "cerez", "kosullar", "iade", "erisilebilirlik"];
const LEGAL_T = {
  tr: { kvkk: "KVKK Aydınlatma Metni", gizlilik: "Gizlilik Politikası", cerez: "Çerez ve Depolama Politikası", kosullar: "Kullanım Koşulları", iade: "Teslimat ve İade", erisilebilirlik: "Erişilebilirlik Beyanı", eyebrow: "Yasal", updated: "Son güncelleme", contact: "İletişim" },
  en: { kvkk: "Personal Data Notice (KVKK)", gizlilik: "Privacy Policy", cerez: "Cookie & Storage Policy", kosullar: "Terms of Use", iade: "Shipping & Returns", erisilebilirlik: "Accessibility Statement", eyebrow: "Legal", updated: "Last updated", contact: "Contact" },
};
const lMail = () => h("a", { href: `mailto:${LEGAL.email}` }, LEGAL.email);
const lExt = (href, t) => h("a", { href, target: "_blank", rel: "noopener" }, t);
const lSec = (t, ...body) => h("section", { class: "x-legal__sec" }, h("h2", {}, t), ...body);
const lP = (...c) => h("p", {}, ...c);
const lUl = (items) => h("ul", {}, items.map((i) => h("li", {}, ...[].concat(i))));

function legalBody(id, l) {
  const tr = l === "tr";
  const controller = h("p", { class: "x-legal__card" },
    h("strong", {}, lWho()), h("br"), LEGAL.address, h("br"), lMail());
  if (id === "kvkk") return tr ? [
    lP(`6698 sayılı Kişisel Verilerin Korunması Kanunu (“KVKK”) uyarınca, veri sorumlusu sıfatıyla ${lWho()} olarak, bu internet sitesini ziyaret ettiğinizde ve bizimle iletişime geçtiğinizde kişisel verilerinizi nasıl işlediğimizi aşağıda açıklıyoruz.`),
    lSec("1. Veri sorumlusu", controller),
    lSec("2. İşlenen kişisel veriler",
      lUl([
        [h("strong", {}, "Kimlik ve iletişim: "), "ad soyad, e-posta adresi ve mesajınızın içeriği (yalnızca bize e-posta yazdığınızda)."],
        [h("strong", {}, "Müşteri işlem: "), "sipariş, fatura ve teslimat bilgileri. Siparişler Shopify ödeme sayfasında tamamlanır; kart bilgileriniz bize ulaşmaz."],
        [h("strong", {}, "İşlem güvenliği: "), "IP adresi, tarayıcı ve cihaz bilgisi, erişim zamanı (barındırma sağlayıcısının sunucu kayıtları)."],
        [h("strong", {}, "Tercihler: "), "sepet içeriği ve dil seçimi. Bunlar yalnızca kendi tarayıcınızda saklanır, bize gönderilmez."],
      ])),
    lSec("3. İşleme amaçları",
      lUl(["Sitenin çalışması, güvenliği ve hataların giderilmesi;", "sipariş, ödeme, teslimat ve iade süreçlerinin yürütülmesi;", "sorularınızın ve taleplerinizin yanıtlanması;", "hukuki yükümlülüklerin yerine getirilmesi ve olası uyuşmazlıklarda hakların korunması;", "açık rızanız olması hâlinde kampanya ve yeniliklerden haberdar edilmeniz."])),
    lSec("4. Hukuki sebepler",
      lP("Kişisel verileriniz KVKK m. 5/2 uyarınca; bir sözleşmenin kurulması veya ifasıyla doğrudan ilgili olması (c), veri sorumlusunun hukuki yükümlülüğü (ç), bir hakkın tesisi, kullanılması veya korunması (e) ve temel hak ve özgürlüklerinize zarar vermemek kaydıyla meşru menfaatimiz (f) sebeplerine dayanılarak işlenir. Ticari elektronik ileti gönderimi yalnızca açık rızanızla (m. 5/1) yapılır.")),
    lSec("5. Aktarım",
      lP("Verileriniz yalnızca yukarıdaki amaçlarla sınırlı olarak; çevrimiçi mağaza ve ödeme altyapısı sağlayıcısı Shopify, site barındırma sağlayıcısı, kargo şirketleri ve talep hâlinde yetkili kamu kurum ve kuruluşları ile paylaşılabilir. Shopify ve barındırma sağlayıcısının sunucuları yurt dışında (AB, Kanada, ABD) bulunduğundan, bu aktarımlar KVKK m. 9’da öngörülen şartlara uygun olarak gerçekleştirilir.")),
    lSec("6. Toplama yöntemi",
      lP("Veriler; internet sitesi, e-posta, Shopify ödeme sayfası ve sunucu kayıtları aracılığıyla, kısmen otomatik yollarla elektronik ortamda toplanır.")),
    lSec("7. Haklarınız (KVKK m. 11)",
      lUl(["Kişisel verilerinizin işlenip işlenmediğini öğrenme, işlenmişse bilgi talep etme;", "işlenme amacını ve amacına uygun kullanılıp kullanılmadığını öğrenme;", "yurt içinde veya yurt dışında aktarıldığı üçüncü kişileri bilme;", "eksik veya yanlış işlenmişse düzeltilmesini, şartları oluştuğunda silinmesini ya da yok edilmesini isteme ve bu işlemlerin aktarılan üçüncü kişilere bildirilmesini isteme;", "münhasıran otomatik sistemlerle analiz edilmesi sonucu aleyhinize bir sonuç çıkmasına itiraz etme;", "kanuna aykırı işleme sebebiyle zarara uğramanız hâlinde zararın giderilmesini talep etme."])),
    lSec("8. Başvuru",
      lP("Taleplerinizi, Veri Sorumlusuna Başvuru Usul ve Esasları Hakkında Tebliğ’e uygun olarak yukarıdaki adrese yazılı olarak ya da kayıtlı e-posta adresinizden ", lMail(), " adresine iletebilirsiniz. Başvurunuz en geç 30 gün içinde ücretsiz olarak sonuçlandırılır; işlemin ayrıca bir maliyet gerektirmesi hâlinde Kurul’ca belirlenen tarife uygulanabilir.")),
  ] : [
    lP(`Under Turkey’s Personal Data Protection Law No. 6698 (“KVKK”), ${lWho()}, as data controller, explains below how personal data is processed when you visit this website or contact us.`),
    lSec("1. Data controller", controller),
    lSec("2. Data we process",
      lUl([
        [h("strong", {}, "Identity and contact: "), "name, e-mail address and the content of your message (only when you write to us)."],
        [h("strong", {}, "Orders: "), "order, billing and delivery details. Orders are completed on Shopify’s checkout; we never receive your card details."],
        [h("strong", {}, "Security: "), "IP address, browser and device information, time of access (the hosting provider’s server logs)."],
        [h("strong", {}, "Preferences: "), "your bag and language choice, kept only in your own browser and never sent to us."],
      ])),
    lSec("3. Purposes",
      lUl(["Running and securing the website and fixing faults;", "processing orders, payments, deliveries and returns;", "answering your questions and requests;", "meeting legal obligations and protecting our rights in disputes;", "with your explicit consent, telling you about news and offers."])),
    lSec("4. Legal grounds",
      lP("Data is processed under KVKK Art. 5/2: performance of a contract (c), legal obligation (ç), establishing, exercising or defending a right (e) and our legitimate interest, provided it does not harm your fundamental rights (f). Marketing messages are sent only with your explicit consent (Art. 5/1).")),
    lSec("5. Transfers",
      lP("Data may be shared, only for the purposes above, with Shopify (online store and checkout), the website’s hosting provider, couriers and, on request, competent authorities. Because Shopify’s and the hosting provider’s servers are abroad (EU, Canada, USA), such transfers are made under the conditions of KVKK Art. 9.")),
    lSec("6. How data is collected",
      lP("Through the website, e-mail, Shopify’s checkout and server logs, partly by automated means, electronically.")),
    lSec("7. Your rights (KVKK Art. 11)",
      lUl(["To learn whether your data is processed and to request information about it;", "to learn the purpose of processing and whether it is used accordingly;", "to know the third parties it is transferred to in Turkey or abroad;", "to request correction, deletion or destruction, and that third parties be notified of this;", "to object to a result against you arising solely from automated analysis;", "to claim compensation for damage caused by unlawful processing."])),
    lSec("8. Requests",
      lP("Send requests in writing to the address above, or from a registered e-mail address to ", lMail(), ". Requests are answered free of charge within 30 days at the latest.")),
  ];

  if (id === "gizlilik") return tr ? [
    lP(`Bu politika, ${lWho()} tarafından işletilen bu internet sitesi için geçerlidir. Kişisel verilerinizi yalnızca gerektiği kadar, açıkça belirttiğimiz amaçlarla işleriz ve satmayız.`),
    lSec("Sitede ne topluyoruz?", lP("Bu site üyelik, form ile veri gönderimi, analiz veya reklam takibi içermez. İletişim formu bilgilerinizi bir sunucuya göndermez; yalnızca kendi e-posta uygulamanızda bir taslak açar. Sepetiniz ve dil tercihiniz tarayıcınızın yerel depolamasında tutulur. Yazı tipleri ve videolar sitenin kendi sunucusundan yüklenir; ziyaretiniz üçüncü taraf yazı tipi veya video servislerine bildirilmez.")),
    lSec("Harita", lP("İletişim sayfasındaki Google Haritalar, siz “Haritayı göster” düğmesine basana kadar yüklenmez. Bastığınızda harita Google’ın sunucularından yüklenir ve Google, IP adresiniz gibi teknik bilgileri kendi gizlilik politikasına göre işler: ", lExt("https://policies.google.com/privacy", "Google Gizlilik Politikası"), ".")),
    lSec("Sipariş ve ödeme", lP("“Ödemeye geç” dediğinizde Shopify’ın güvenli ödeme sayfasına yönlendirilirsiniz. Sipariş, ödeme ve teslimat bilgileriniz orada Shopify tarafından işlenir ve mağazanın gizlilik politikasına tabidir: ", lExt(LEGAL.store + "privacy-policy", "mağaza gizlilik politikası"), ".")),
    lSec("Sunucu kayıtları", lP("Barındırma sağlayıcımız, güvenlik ve hizmetin sürekliliği için IP adresi, tarayıcı türü ve erişim zamanı gibi teknik kayıtları sınırlı bir süre tutar.")),
    lSec("Saklama süresi", lP("Verilerinizi işleme amacının gerektirdiği süre ve yasal saklama süreleri boyunca saklar, sonrasında siler, yok eder veya anonim hâle getiririz.")),
    lSec("Haklarınız", lP("KVKK ve uygulanabildiği ölçüde GDPR kapsamındaki haklarınız için ", h("a", { href: "#/yasal/kvkk" }, "KVKK Aydınlatma Metni"), "’ne bakın veya ", lMail(), " adresine yazın.")),
    lSec("Değişiklikler", lP("Bu politikayı güncelleyebiliriz; geçerli sürüm her zaman bu sayfadadır.")),
  ] : [
    lP(`This policy covers this website, operated by ${lWho()}. We process personal data only as far as needed, for the purposes stated, and we do not sell it.`),
    lSec("What the site collects", lP("This site has no accounts, no form that sends data to a server, and no analytics or advertising trackers. The contact form sends nothing: it only opens a draft in your own e-mail app. Your bag and language are kept in your browser’s local storage. Fonts and videos are served from the site itself, so third-party font or video services are not told about your visit.")),
    lSec("Map", lP("The Google map on the contact page does not load until you press “Show map”. When you do, it loads from Google’s servers and Google processes technical data such as your IP address under its own privacy policy: ", lExt("https://policies.google.com/privacy", "Google Privacy Policy"), ".")),
    lSec("Orders and payment", lP("When you check out you are taken to Shopify’s secure checkout. Order, payment and delivery details are processed there by Shopify under the store’s privacy policy: ", lExt(LEGAL.store + "privacy-policy", "store privacy policy"), ".")),
    lSec("Server logs", lP("Our hosting provider keeps technical logs such as IP address, browser type and time of access for a limited period, for security and to keep the service running.")),
    lSec("Retention", lP("We keep data only as long as its purpose and legal retention periods require, then delete, destroy or anonymise it.")),
    lSec("Your rights", lP("For your rights under KVKK and, where it applies, the GDPR, see the ", h("a", { href: "#/yasal/kvkk" }, "Personal Data Notice"), " or write to ", lMail(), ".")),
    lSec("Changes", lP("We may update this policy; the current version is always on this page.")),
  ];

  if (id === "cerez") {
    const rows = tr
      ? [["tcl-x-bag", "Yerel depolama", "Sepetinizdeki ürünler", "Siz silene kadar"], ["tcl-x-notice", "Yerel depolama", "Bu bildirimi kapattığınızın kaydı", "Siz silene kadar"], ["Dil ve oynatıcı tercihleri", "Yerel depolama", "Seçtiğiniz dil, video ayarları", "Siz silene kadar"]]
      : [["tcl-x-bag", "Local storage", "The items in your bag", "Until you clear it"], ["tcl-x-notice", "Local storage", "That you closed this notice", "Until you clear it"], ["Language and player settings", "Local storage", "Your language and video settings", "Until you clear it"]];
    const table = h("div", { class: "x-legal__table" }, h("table", {},
      h("thead", {}, h("tr", {}, (tr ? ["Ad", "Tür", "Amaç", "Süre"] : ["Name", "Type", "Purpose", "Duration"]).map((t) => h("th", {}, t)))),
      h("tbody", {}, rows.map((r) => h("tr", {}, r.map((c) => h("td", {}, c)))))));
    return tr ? [
      lP("Bu site çerez kullanmaz. Yalnızca sitenin çalışması için zorunlu olan birkaç bilgiyi tarayıcınızın yerel depolamasında tutar; bu bilgiler bize veya üçüncü taraflara gönderilmez. Analiz, reklam veya sosyal medya takibi yoktur."),
      lSec("Kullandığımız depolama", table),
      lSec("Ödeme sayfası", lP("Ödeme adımında Shopify’ın alan adına geçersiniz; orada Shopify’ın kendi zorunlu ve analiz çerezleri geçerlidir: ", lExt("https://www.shopify.com/legal/cookies", "Shopify çerez politikası"), ".")),
      lSec("Harita", lP("İletişim sayfasındaki Google Haritalar yalnızca siz “Haritayı göster” dediğinizde yüklenir; o andan itibaren Google’ın kendi çerezleri ve politikası geçerlidir: ", lExt("https://policies.google.com/technologies/cookies", "Google çerez politikası"), ".")),
      lSec("Nasıl silerim?", lP("Tarayıcınızın ayarlarından “site verilerini temizle” seçeneğiyle bu bilgileri istediğiniz an silebilirsiniz. Silerseniz sepetiniz boşalır; site çalışmaya devam eder.")),
    ] : [
      lP("This site does not use cookies. It keeps only a few items your visit needs in your browser’s local storage; they are never sent to us or to third parties. There is no analytics, advertising or social-media tracking."),
      lSec("Storage we use", table),
      lSec("Checkout", lP("At checkout you move to Shopify’s domain, where Shopify’s own necessary and analytics cookies apply: ", lExt("https://www.shopify.com/legal/cookies", "Shopify cookie policy"), ".")),
      lSec("Map", lP("The Google map on the contact page loads only when you choose “Show map”; from then on Google’s own cookies and policy apply: ", lExt("https://policies.google.com/technologies/cookies", "Google cookie policy"), ".")),
      lSec("How to clear it", lP("Use “clear site data” in your browser settings at any time. Your bag will empty; the site keeps working.")),
    ];
  }

  if (id === "kosullar") return tr ? [
    lP(`Bu siteyi kullanarak aşağıdaki koşulları kabul etmiş olursunuz. Site ${lWho()} tarafından işletilir.`),
    lSec("Ürünler ve fiyatlar", lP("Fiyatlar ABD doları cinsindendir ve önceden haber verilmeksizin değişebilir. Görseller ürünü tanıtmak içindir; renk ve ambalajda küçük farklar olabilir. “Çok yakında” ve “ön sipariş” olarak işaretlenen ürünlerin teslim tarihleri ürün sayfasında belirtilir.")),
    lSec("Sipariş", lP("Siparişler Shopify ödeme sayfasında tamamlanır ve mağazanın satış koşullarına tabidir: ", lExt(LEGAL.store + "terms-of-service", "mağaza hizmet koşulları"), ". Sepetinizdeki ürünler, ödeme tamamlanana kadar size ayrılmış sayılmaz.")),
    lSec("Fikrî mülkiyet", lP("Turkish Coffee Lady ve Bold Istanbul adları, logolar, ambalaj tasarımları, Hasan Kale’ye ait eserler, fotoğraflar, videolar ve site içeriği ilgili hak sahiplerine aittir; izinsiz kopyalanamaz, çoğaltılamaz veya ticari amaçla kullanılamaz.")),
    lSec("Sorumluluk", lP("Siteyi kesintisiz ve hatasız tutmak için özen gösteririz ancak bunu garanti edemeyiz. Dış bağlantılı sitelerin içeriğinden sorumlu değiliz. Yasaların izin verdiği ölçüde, sitenin kullanımından doğan dolaylı zararlardan sorumluluk kabul edilmez.")),
    lSec("Uygulanacak hukuk", lP("Bu koşullar Türkiye Cumhuriyeti hukukuna tabidir. Tüketici işlemlerinde tüketici mevzuatından doğan haklarınız saklıdır.")),
  ] : [
    lP(`By using this site you accept the terms below. The site is operated by ${lWho()}.`),
    lSec("Products and prices", lP("Prices are in US dollars and may change without notice. Images present the product; colour and packaging may differ slightly. Items marked “coming soon” or “pre-order” show their delivery dates on the product page.")),
    lSec("Orders", lP("Orders are completed on Shopify’s checkout and are subject to the store’s terms of sale: ", lExt(LEGAL.store + "terms-of-service", "store terms of service"), ". Items in your bag are not reserved until payment is complete.")),
    lSec("Intellectual property", lP("The Turkish Coffee Lady and Bold Istanbul names, logos, packaging designs, Hasan Kale’s works, photographs, videos and site content belong to their respective owners and may not be copied, reproduced or used commercially without permission.")),
    lSec("Liability", lP("We take care to keep the site available and accurate but cannot guarantee it. We are not responsible for the content of linked sites. To the extent the law allows, we are not liable for indirect loss arising from use of the site.")),
    lSec("Governing law", lP("These terms are governed by the laws of the Republic of Türkiye. Your statutory consumer rights are not affected.")),
  ];

  if (id === "iade") return tr ? [
    lP("Siparişleriniz mağazanın teslimat ve iade politikalarına tabidir. Özet aşağıdadır; bağlayıcı metinler bağlantılardadır."),
    lSec("İade", lUl(["Çoğu ürün, satın alma tarihinden itibaren 14 gün içinde iade veya değişim için gönderilebilir.", "Ürün kullanılmamış, orijinal durumunda ve tüm ambalajıyla olmalıdır.", "Son satış ürünleri, hediye kartları ve bozulabilir ürünler iade edilemez.", "Onaylanan iadeler, ürün tarafımıza ulaştıktan sonra 7–10 iş günü içinde ödeme yönteminize yapılır."]),
      lP(lExt(LEGAL.store + "refund-policy", "İade politikasının tamamı"))),
    lSec("Teslimat", lP("Kargo süreleri, bölgeler ve ücretler için: ", lExt(LEGAL.store + "shipping-policy", "teslimat politikası"), ". Ön siparişteki Yılbaşı Paketi’nin teslimatı 23 Aralık 2026’dan sonra başlar.")),
    lSec("Yardım", lP("Siparişinizle ilgili her soru için sipariş numaranızla birlikte ", lMail(), " adresine yazın.")),
  ] : [
    lP("Orders are subject to the store’s shipping and refund policies. A summary is below; the binding texts are linked."),
    lSec("Returns", lUl(["Most items can be returned for a refund or exchange within 14 days of the purchase date.", "Items must be unused, in their original condition, with all packaging.", "Final-sale items, gift cards and perishable products cannot be returned.", "Approved refunds go back to your payment method within 7–10 business days after we receive the item."]),
      lP(lExt(LEGAL.store + "refund-policy", "Full refund policy"))),
    lSec("Shipping", lP("For delivery times, regions and costs see the ", lExt(LEGAL.store + "shipping-policy", "shipping policy"), ". The Holiday Bundle on pre-order ships after December 23, 2026.")),
    lSec("Help", lP("For any question about an order, write to ", lMail(), " with your order number.")),
  ];
  if (id === "erisilebilirlik") return tr ? [
    lP(`${LEGAL.brand} olarak sitemizi engelli bireyler dahil herkesin rahatça kullanabilmesini istiyoruz. Site, Web İçeriği Erişilebilirlik Yönergeleri (WCAG) 2.1 AA düzeyi esas alınarak düzenlenmiştir. Bu, ABD’deki Engelli Amerikalılar Yasası (ADA) kapsamında da kabul gören standarttır.`),
    lSec("Neler yaptık", lUl([
      "Tüm sayfalar klavyeyle gezilebilir; odaklanılan öğe belirgin bir çerçeveyle gösterilir. Her sayfanın başında “İçeriğe geç” bağlantısı vardır.",
      "Görsellerin metin karşılıkları, düğme ve bağlantıların okunabilir adları vardır; sayfalar başlık düzeniyle ekran okuyuculara uygundur.",
      "Metin renkleri arka planlarıyla yeterli kontrastta seçilmiştir.",
      "Cihazınızda “hareketi azalt” açıksa animasyonlar, 3D dönüşler ve otomatik oynayan videolar durdurulur. Ana sayfadaki önizleme videosunu bir düğmeyle durdurabilirsiniz.",
      "Belgesel ve kısa film YouTube üzerinden altyazılı izlenebilir.",
      "Ödeme ve sepet adımları, kendi erişilebilirlik standartlarını uygulayan Shopify tarafından sunulur.",
    ])),
    lSec("Bilinen sınırlar", lP("Ürünlerin 3D görünümleri görsel bir sunumdur; aynı bilgiler (ürün adı, içerik, fiyat) sayfada yazılı olarak da yer alır. YouTube oynatıcısının erişilebilirliği YouTube’un sorumluluğundadır.")),
    lSec("Geri bildirim", lP("Sitede erişmekte zorlandığınız bir içerik olursa lütfen ", lMail(), " adresine yazın veya ", LEGAL.phone, " numarasını arayın. Size iki iş günü içinde dönüş yapar, içeriği uygun bir biçimde sunarız.")),
  ] : [
    lP(`${LEGAL.brand} wants everyone, including people with disabilities, to be able to use this website with ease. The site has been built to the Web Content Accessibility Guidelines (WCAG) 2.1 Level AA, the standard generally used for websites under the Americans with Disabilities Act (ADA).`),
    lSec("What we have done", lUl([
      "Every page can be used with a keyboard alone, with a clearly visible focus outline. Each page starts with a “Skip to content” link.",
      "Images have text alternatives, buttons and links have readable names, and pages use a heading structure that works with screen readers.",
      "Text colours have sufficient contrast against their backgrounds.",
      "If “reduce motion” is on in your device settings, animations, 3D turning and autoplaying video are stopped. The preview video on the home page can be paused with a button.",
      "The documentary and the short film can be watched with captions on YouTube.",
      "Checkout and the cart are provided by Shopify, which maintains its own accessibility standards.",
    ])),
    lSec("Known limitations", lP("The 3D product views are a visual presentation; the same information (product name, contents, price) is also given as text on the page. The accessibility of the YouTube player is the responsibility of YouTube.")),
    lSec("Feedback", lP("If any part of the site is hard for you to use, please write to ", lMail(), " or call ", LEGAL.phone, ". We will reply within two business days and provide the content in a form that works for you.")),
  ];
  return [];
}

function pageLegal(id) {
  const l = lang(), t = LEGAL_T[l];
  return h("div", { class: "x-pg x-legal" },
    h("div", { class: "x-legal__wrap" },
      h("nav", { class: "x-legal__nav", "aria-label": t.eyebrow }, LEGAL_PAGES.map((k) => h("a", { href: `#/yasal/${k}`, "aria-current": k === id ? "page" : null }, t[k]))),
      h("article", { class: "x-legal__doc" },
        h("p", { class: "x-legal__eyebrow" }, t.eyebrow),
        h("h1", {}, t[id]),
        h("p", { class: "x-legal__date" }, `${t.updated}: ${LEGAL.updated[l]}`),
        ...legalBody(id, l))));
}

// the legal links, used in the footers
function legalLinks() {
  const t = LEGAL_T[lang()];
  return h("nav", { class: "x-legal-links", "aria-label": t.eyebrow }, LEGAL_PAGES.map((k) => h("a", { href: `#/yasal/${k}` }, t[k])));
}

// a quiet, one-time notice: the site sets no cookies; it says so and links the policy
function notice() {
  try { if (localStorage.getItem("tcl-x-notice")) return; } catch { return; }
  const old = document.querySelector(".x-notice");
  if (old && old.dataset.lang === lang()) return;
  const tr = lang() === "tr";
  const el = h("div", { class: "x-notice" + (old ? " is-in" : ""), "data-lang": lang(), role: "region", "aria-label": tr ? "Çerez bildirimi" : "Cookie notice" },
    h("p", {}, tr ? "Bu site çerez kullanmaz. Sepetiniz ve dil tercihiniz yalnızca tarayıcınızda saklanır. " : "This site uses no cookies. Your bag and language are kept only in your browser. ",
      h("a", { href: "#/yasal/cerez" }, tr ? "Ayrıntılar" : "Details")),
    h("button", { type: "button", class: "x-btn x-btn--light", onclick: () => { try { localStorage.setItem("tcl-x-notice", "1"); } catch {} el.classList.add("is-out"); setTimeout(() => el.remove(), 400); } }, tr ? "Tamam" : "OK"));
  if (old) { old.replaceWith(el); return; }
  document.body.append(el);
  setTimeout(() => el.classList.add("is-in"), 1800);
}

// the contact form only opens an e-mail draft; say so beside it, with the notice link
function formNote() {
  document.querySelectorAll("form.tcl-form").forEach((f) => {
    const l = lang();
    const prev = f.querySelector(".x-formnote");
    if (prev && prev.dataset.lang === l) return;
    prev && prev.remove();
    const btn = f.querySelector("button[type=submit]");
    const n = h("p", { class: "x-formnote", "data-lang": l },
      l === "tr" ? "Bilgileriniz bir sunucuya gönderilmez; e-posta uygulamanızda bir taslak açılır. Kişisel verileriniz " : "Nothing is sent to a server: a draft opens in your e-mail app. Your personal data is handled as described in the ",
      h("a", { href: "#/yasal/kvkk" }, l === "tr" ? "KVKK Aydınlatma Metni" : "Personal Data Notice"),
      l === "tr" ? " kapsamında işlenir." : ".");
    btn ? btn.before(n) : f.append(n);
  });
}

// contact: where to find us, and a Google map that loads only when asked
const MAP_SRC = "https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3109.1690367737624!2d-77.05296102459923!3d38.8056799521118!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x89b64ae8bb84aa33%3A0xe32d07c6cec170df!2sTurkish%20Coffee%20Lady!5e0!3m2!1str!2str!4v1796217040502!5m2!1str!2str";
const MAP_DIR = "https://www.google.com/maps/dir/?api=1&destination=Turkish+Coffee+Lady%2C+1001+King+St%2C+Alexandria%2C+VA+22314";
function contactMap() {
  const sec = document.querySelector("section.tcl-contact");
  if (!sec) return;
  const l = lang();
  const prev = document.querySelector(".x-visit");
  if (prev && prev.dataset.lang === l && prev.isConnected) return;
  prev && prev.remove();
  const tr = l === "tr";
  const frame = h("div", { class: "x-visit__map" },
    h("div", { class: "x-visit__gate" },
      h("p", {}, tr ? "Harita Google’dan yüklenir. Göstermek için dokunun." : "The map loads from Google. Tap to show it."),
      h("button", { type: "button", class: "x-btn x-btn--light", onclick: (e) => {
        const f = h("iframe", { src: MAP_SRC, title: tr ? "Turkish Coffee Lady haritada" : "Turkish Coffee Lady on the map", loading: "lazy", allowfullscreen: "", referrerpolicy: "strict-origin-when-cross-origin" });
        e.currentTarget.closest(".x-visit__gate").replaceWith(f);
      } }, tr ? "Haritayı göster" : "Show map"),
      h("a", { href: "#/yasal/gizlilik", class: "x-visit__why" }, tr ? "Gizlilik" : "Privacy")));
  const el = h("section", { class: "tcl x-visit", "data-lang": l },
    h("div", { class: "x-visit__grid" },
      h("div", { class: "x-visit__info" },
        h("p", { class: "mono section__eyebrow" }, tr ? "Bizi ziyaret edin" : "Visit us"),
        h("h2", { class: "x-visit__title" }, "Turkish Coffee Lady"),
        h("address", { class: "x-visit__addr" }, "1001 King Street", h("br"), "Alexandria, VA 22314", h("br"), tr ? "Amerika Birleşik Devletleri" : "United States"),
        h("p", { class: "x-visit__note" }, tr ? "Old Town Alexandria’da, King Street ile N Patrick Street’in köşesinde." : "In Old Town Alexandria, on the corner of King Street and N Patrick Street."),
        h("a", { class: "x-btn x-btn--ghost", href: MAP_DIR, target: "_blank", rel: "noopener" }, tr ? "Yol tarifi al" : "Get directions", arrow())),
      frame));
  sec.after(el);
}

/* ------------------------------------------------------------------ mount */
const state = { lang: null, mounted: null, page: null, pageKey: null };
let io;
function reveal(root) {
  io = io || new IntersectionObserver((es) => es.forEach((e) => e.isIntersecting && (e.target.classList.add("is-on"), io.unobserve(e.target))), { rootMargin: "0px 0px -8% 0px" });
  root.querySelectorAll(".x-fx").forEach((el) => io.observe(el));
}
const run3d = (root) => {
  if (root._3d) root._3d();
  root.querySelectorAll("*").forEach((el) => el._3d && el._3d());
};

/* ------------------------------------------------------------------ home: short film (YouTube), plays muted in a
   cinemascope frame; a click opens it full screen with sound. The link comes from Theme settings (window.__YT.film2). */
const CIN = {
  tr: { eyebrow: "Kısa film · 1:44", title: "Türk kahvesi 500 yıl önce dünyayı nasıl değiştirdi?", lead: "Turkish Coffee Lady'den kısa bir film. Tıkla; tam ekran ve sesli açılsın.", cta: "Sesli izle", close: "Kapat", mute: "Sesi kapat", unmute: "Sesi aç", pause: "Durdur", play: "Oynat" },
  en: { eyebrow: "Short film · 1:44", title: "How did Turkish coffee change the world 500 years ago?", lead: "A short film by Turkish Coffee Lady. Click to watch it full screen, with sound.", cta: "Watch with sound", close: "Close", mute: "Mute", unmute: "Unmute", pause: "Pause", play: "Play" },
};
const ytIdOf = (u) => {
  u = String(u || "").trim();
  if (!u) return null;
  const m = u.match(/(?:[?&]v=|youtu\.be\/|embed\/|shorts\/|live\/)([\w-]{11})/);
  return m ? m[1] : /^[\w-]{11}$/.test(u) ? u : null;
};
const cinId = () => (window.__YT ? ytIdOf(window.__YT.film2) : "o63oOu4L7rc");

// talks to a YouTube embed through postMessage (the iframe API without loading its script)
function ytBridge(ifr, onInfo) {
  let ready = false, n = 0;
  const q = [];
  const post = (m) => { try { ifr.contentWindow && ifr.contentWindow.postMessage(JSON.stringify(m), "*"); } catch (e) { /* not loaded yet */ } };
  const onMsg = (e) => {
    if (e.source !== ifr.contentWindow) return;
    let d;
    try { d = typeof e.data === "string" ? JSON.parse(e.data) : e.data; } catch (x) { return; }
    if (!d || !d.event) return;
    if (!ready) { ready = true; q.splice(0).forEach(post); }
    if (d.info && onInfo) onInfo(d.info);
  };
  addEventListener("message", onMsg);
  const t = setInterval(() => { if (ready || ++n > 50 || !ifr.isConnected) return clearInterval(t); post({ event: "listening", id: "x-cin", channel: "widget" }); }, 400);
  return {
    cmd(func, args = []) { const m = { event: "command", func, args }; ready ? post(m) : q.push(m); },
    stop() { removeEventListener("message", onMsg); clearInterval(t); },
  };
}

function secCinema() {
  const id = cinId();
  if (!id) return null;
  const c = CIN[lang()];
  const ico = (d) => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;
  const SOUND = "M4 9v6h4l5 4V5L8 9H4zm12.5 3a4.5 4.5 0 0 0-2.5-4v8a4.5 4.5 0 0 0 2.5-4zM14 3.2v2.1a7 7 0 0 1 0 13.4v2.1a9 9 0 0 0 0-17.6z";
  const MUTED = "M4 9v6h4l5 4V5L8 9H4zm16.6 3 2.1-2.1-1.4-1.4-2.1 2.1-2.1-2.1-1.4 1.4 2.1 2.1-2.1 2.1 1.4 1.4 2.1-2.1 2.1 2.1 1.4-1.4z";
  const video = h("div", { class: "x-cin__video", "aria-hidden": "true" });
  const poster = h("img", { class: "x-cin__poster", src: `https://i.ytimg.com/vi/${id}/maxresdefault.jpg`, alt: "", decoding: "async",
    // maxresdefault does not exist for every video; YouTube then answers with a 120 px grey placeholder
    onload: (e) => { if (e.target.naturalWidth <= 120 && !e.target.dataset.f) { e.target.dataset.f = 1; e.target.classList.add("is-hq"); e.target.src = `https://i.ytimg.com/vi/${id}/hqdefault.jpg`; } },
    onerror: (e) => { if (!e.target.dataset.f) { e.target.dataset.f = 1; e.target.classList.add("is-hq"); e.target.src = `https://i.ytimg.com/vi/${id}/hqdefault.jpg`; } } });
  const bar = h("i");
  const muteBtn = h("button", { type: "button", class: "x-cin__btn x-cin__mute", "aria-label": c.unmute, html: ico(MUTED) });
  const closeBtn = h("button", { type: "button", class: "x-cin__btn x-cin__close", "aria-label": c.close }, h("span", {}, c.close), h("b", { "aria-hidden": "true" }, "×"));
  const PAUSE = "M7 5h3.5v14H7zM13.5 5H17v14h-3.5z", PLAY = "M8 5v14l11-7z";
  // WCAG 2.2.2: the silent preview loops, so it gets a visible pause control; mute and close only exist while it is open
  const pauseBtn = h("button", { type: "button", class: "x-cin__btn x-cin__pause", "aria-label": reduce ? c.play : c.pause, html: ico(reduce ? PLAY : PAUSE) });
  muteBtn.inert = true; closeBtn.inert = true;
  // the frame itself is mouse-only; keyboard and screen readers use the "Watch with sound" button and the controls
  const frame = h("div", { class: "x-cin__frame", tabindex: "-1" },
    video, poster,
    h("div", { class: "x-cin__shade", "aria-hidden": "true" }),
    h("span", { class: "x-cin__chip", "aria-hidden": "true" }, h("span", { class: "x-cin__ico", html: ico(SOUND) }), c.cta),
    h("div", { class: "x-cin__ui" }, muteBtn, closeBtn), pauseBtn,
    h("div", { class: "x-cin__bar", "aria-hidden": "true" }, bar));
  const wrap = h("div", { class: "x-cin__wrap" }, frame);
  const sec = h("section", { class: "x-sec x-cin", id: "x-cinema" },
    h("header", { class: "x-cin__head x-art__head" },
      h("div", { class: "x-cin__t" }, h("p", { class: "x-cin__eyebrow" }, c.eyebrow), h("h2", {}, c.title)),
      h("div", {}, h("p", {}, c.lead), h("button", { type: "button", class: "x-link x-cin__go", onclick: () => openIt() }, c.cta, arrow()))),
    wrap);

  let ifr = null, yt = null, open = false, muted = true, seen = false, state = -1, dur = 104, held = false;
  const quiet = reduce;
  const build = () => {
    if (ifr) return;
    const o = encodeURIComponent(location.origin);
    ifr = h("iframe", {
      src: `https://www.youtube-nocookie.com/embed/${id}?autoplay=${quiet ? 0 : 1}&mute=1&loop=1&playlist=${id}&controls=0&rel=0&playsinline=1&modestbranding=1&iv_load_policy=3&disablekb=1&fs=0&enablejsapi=1&origin=${o}`,
      title: c.title, allow: "autoplay; encrypted-media; picture-in-picture", referrerpolicy: "strict-origin-when-cross-origin", tabindex: "-1",
    });
    video.append(ifr);
    yt = ytBridge(ifr, (info) => {
      if (typeof info.duration === "number" && info.duration > 0) dur = info.duration;
      if (typeof info.currentTime === "number") bar.style.transform = `scaleX(${Math.min(1, info.currentTime / dur)})`;
      if (typeof info.playerState === "number") {
        state = info.playerState;
        if (state === 1 && !seen) { seen = true; sec.classList.add("is-live"); }
        frame.classList.toggle("is-paused", open && state === 2);
        const paused = state !== 1; pauseBtn.innerHTML = ico(paused ? PLAY : PAUSE);
        pauseBtn.setAttribute("aria-label", paused ? c.play : c.pause);
      }
      if (typeof info.muted === "boolean") setMuted(info.muted, true);
    });
    if (!quiet) yt.cmd("playVideo");
  };
  const setMuted = (m, fromPlayer) => {
    muted = m;
    muteBtn.innerHTML = ico(m ? MUTED : SOUND);
    muteBtn.setAttribute("aria-label", m ? c.unmute : c.mute);
    if (!fromPlayer && yt) { if (m) yt.cmd("mute"); else { yt.cmd("unMute"); yt.cmd("setVolume", [100]); } }
  };
  const place = (r) => Object.assign(frame.style, { top: `${r.top}px`, left: `${r.left}px`, width: `${r.width}px`, height: `${r.height}px` });
  const onKey = (e) => {
    if (e.key === "Escape") closeIt();
    if (e.key === "Tab") trapTab(e, [muteBtn, closeBtn, pauseBtn]);
  };
  function openIt() {
    if (open) return;
    build();
    open = true;
    place(wrap.getBoundingClientRect());
    frame.classList.add("is-fixed");
    void frame.offsetWidth;
    document.documentElement.classList.add("x-cin-lock");
    frame.classList.add("is-open");
    frame.setAttribute("data-lenis-prevent", "");
    frame.setAttribute("role", "dialog"); frame.setAttribute("aria-modal", "true"); frame.setAttribute("aria-label", c.title);
    muteBtn.inert = false; closeBtn.inert = false;
    Object.assign(frame.style, { top: "0px", left: "0px", width: "100vw", height: "100dvh" });
    setMuted(false);
    yt.cmd("seekTo", [0, true]);
    yt.cmd("playVideo");
    addEventListener("keydown", onKey);
    setTimeout(() => closeBtn.focus({ preventScroll: true }), 400);
  }
  function closeIt() {
    if (!open) return;
    open = false;
    removeEventListener("keydown", onKey);
    setMuted(true);
    frame.classList.remove("is-open", "is-paused");
    ["role", "aria-modal", "aria-label"].forEach((a) => frame.removeAttribute(a));
    muteBtn.inert = true; closeBtn.inert = true;
    place(wrap.getBoundingClientRect());
    const done = () => {
      frame.classList.remove("is-fixed");
      frame.removeAttribute("style");
      frame.removeAttribute("data-lenis-prevent");
      document.documentElement.classList.remove("x-cin-lock");
      if (quiet && yt) yt.cmd("pauseVideo");
    };
    reduce ? done() : setTimeout(done, 750);
    sec.querySelector(".x-cin__go").focus({ preventScroll: true });
  }
  frame.addEventListener("click", (e) => {
    if (e.target.closest(".x-cin__btn")) return;
    if (!open) return openIt();
    if (!yt) return;
    yt.cmd(state === 1 ? "pauseVideo" : "playVideo");
  });
  frame.addEventListener("keydown", (e) => { if ((e.key === "Enter" || e.key === " ") && e.target === frame) { e.preventDefault(); frame.click(); } });
  closeBtn.addEventListener("click", (e) => { e.stopPropagation(); closeIt(); });
  pauseBtn.addEventListener("click", (e) => {
    e.stopPropagation(); build();
    const play = state !== 1; held = !play;
    yt.cmd(play ? "playVideo" : "pauseVideo");
  });
  muteBtn.addEventListener("click", (e) => { e.stopPropagation(); setMuted(!muted); if (yt && state !== 1) yt.cmd("playVideo"); });
  // load when it comes near, pause while it is off screen
  new IntersectionObserver(([en]) => {
    if (en.isIntersecting) { if (!quiet && !held) { build(); yt.cmd("playVideo"); } }
    else if (yt && !open) yt.cmd("pauseVideo");
  }, { rootMargin: "300px 0px" }).observe(sec);
  return sec;
}

function mount() {
  const main = document.querySelector("main");
  const L = T[lang()];
  main.querySelectorAll(":scope > .x-sec, :scope > .x-foot").forEach((s) => { Stage.remove(s); s.remove(); });
  const secs = [secIced(L), secGround(), secHoliday(L), secCinema(), secDecade(L), xFoot()].filter(Boolean); // Turkish Bazaar and Hasan Kale live under Products
  secs.forEach((s) => s.querySelectorAll("h2, .x-tile, .x-hol__buy, .x-decade__lead, .x-foot__cols").forEach((el) => el.classList.add("x-fx")));
  main.append(...secs);
  secs.forEach((s) => s._3d && s._3d());
  reveal(main);
  state.lang = lang();
  state.mounted = main;
}

/* ------------------------------------------------------------------ router: our pages live inside the site */
function routeKey(hash = location.hash) {
  const lg = hash.match(/^#\/yasal\/([a-z]+)\/?$/);
  if (lg) return `legal:${LEGAL_PAGES.includes(lg[1]) ? lg[1] : "kvkk"}`;
  const m = hash.match(/^#\/(magaza(?:\/(buzlu|turk-kahvesi|kitap))?|carsi|hasan-kale|yilbasi|kitap|p\/([\w-]+))\/?$/);
  if (!m) return null;
  if (m[3]) return BY[m[3]] ? `p:${m[3]}` : "group:all";
  if (m[1] === "kitap") return "p:brew-your-dream";
  if (m[1] === "carsi") return "group:bazaar";
  if (m[1] === "hasan-kale") return "group:art";
  if (m[1] === "yilbasi") return "holiday";
  return `group:${{ buzlu: "iced", "turk-kahvesi": "coffee", kitap: "book" }[m[2]] || "all"}`;
}
function renderPage(key) {
  if (key.startsWith("p:")) return pageProduct(BY[key.slice(2)]);
  if (key.startsWith("legal:")) return pageLegal(key.slice(6));
  if (key === "holiday") return pageHoliday();
  return pageGroup(key.slice(6));
}
function syncPage() {
  const key = routeKey(), main = document.querySelector("main");
  document.documentElement.classList.toggle("x-routed", !!key);
  if (location.hash !== "#/urun") document.documentElement.classList.remove("x-urun-on");
  if (!key) {
    if (state.page) { Stage.remove(state.page); state.page.remove(); state.page = null; state.pageKey = null; }
    return;
  }
  const k = `${key}|${lang()}`;
  if (state.page && state.pageKey === k && main.contains(state.page)) return;
  const fresh = state.pageKey == null || state.pageKey.split("|")[0] !== key;
  if (state.page) { Stage.remove(state.page); state.page.remove(); }
  const pg = h("section", { class: "x-page", id: "x-page" }, renderPage(key));
  main.prepend(pg);
  state.page = pg; state.pageKey = k;
  run3d(pg.firstChild);
  pg.querySelectorAll(".x-more__head h2, .x-pp__story").forEach((el) => el.classList.add("x-fx"));
  scrollFx();
  reveal(pg);
  if (fresh) { toTop(); requestAnimationFrame(toTop); setTimeout(toTop, 120); }
  document.title = `${pg.querySelector("h1")?.textContent || "Shop"} · Turkish Coffee Lady`;
}

/* ------------------------------------------------------------------ navigation */
let mega = null, megaT = 0;
// every range stands as the same kind of 3D render on its own colour, so the menu reads as one set
const MEGA_TONE = { iced: ["#14285a", "#2f6cc0"], coffee: ["#5a0f14", "#b8323a"], book: ["#3a0c0f", "#8a2424"], bazaar: ["#0b4f52", "#1c8a86"], art: ["#1a171e", "#4a4152"], holiday: ["#0f2a22", "#2a6a52"] };
function buildMega() {
  const L = T[lang()], tr = lang() === "tr";
  const m = h("div", { class: "x-mega", id: "x-mega", "aria-label": L.nav.products },
    h("div", { class: "x-mega__in" },
      h("div", { class: "x-mega__head" },
        h("p", { class: "x-mega__eyebrow" }, tr ? "Koleksiyonlar" : "Collections"),
        h("a", { class: "x-link x-mega__all", href: "#/magaza" }, L.nav.all, arrow())),
      h("div", { class: "x-mega__grid" }, GROUPS.map((g, i) => {
        const [a, b] = MEGA_TONE[g.id] || [g.tone, g.tone];
        return h("a", { class: `x-mega__item x-mega__item--${g.id}`, href: g.route, style: `--a:${a};--b:${b}` },
          h("span", { class: "x-mega__card" },
            h("span", { class: "x-mega__n", "aria-hidden": "true" }, String(i + 1).padStart(2, "0")),
            h("img", { src: U(`ext/img/mega/${g.id}.webp`), alt: "", loading: "lazy", decoding: "async" })),
          h("span", { class: "x-mega__t" }, L.groups[g.id][0], h("small", {}, L.groups[g.id][1])));
      }))));
  m.dataset.lang = lang();
  m.addEventListener("pointerenter", () => clearTimeout(megaT));
  m.addEventListener("pointerleave", () => hideMega(180));
  m.addEventListener("click", (e) => e.target.closest("a") && hideMega(0));
  return m;
}
function showMega() {
  clearTimeout(megaT);
  if (!mega) return;
  mega.classList.add("is-open");
  document.querySelector(".x-nav--drop")?.setAttribute("aria-expanded", "true");
}
function hideMega(ms = 180) {
  clearTimeout(megaT);
  megaT = setTimeout(() => { mega && mega.classList.remove("is-open"); document.querySelector(".x-nav--drop")?.setAttribute("aria-expanded", "false"); }, ms);
}
addEventListener("keydown", (e) => e.key === "Escape" && hideMega(0));

const chev = () => h("span", { class: "x-chev", "aria-hidden": "true", html: '<svg viewBox="0 0 12 12"><path d="M2.5 4.5 6 8l3.5-3.5"/></svg>' });
function navLinks() {
  const L = T[lang()].nav, l = lang();
  const header = document.querySelector(".header");
  // header: Bold Istanbul · Products ▾ · Story · Film · Contact (Turkish Bazaar and Hasan Kale are inside Products)
  const nav = document.querySelector(".header__nav");
  if (nav && !(nav.querySelector(".x-nav--drop") && nav.dataset.xLang === l)) {
    nav.querySelectorAll(".x-nav").forEach((a) => a.remove());
    const drop = h("a", { href: "#/magaza", class: "x-nav x-nav--drop", "aria-haspopup": "true", "aria-expanded": "false", "aria-controls": "x-mega" }, L.products, chev());
    drop.addEventListener("pointerenter", showMega);
    drop.addEventListener("pointerleave", () => hideMega(220));
    drop.addEventListener("focus", showMega);
    const items = [drop];
    const after = nav.querySelectorAll("a:not(.x-nav)")[1] || null;
    items.forEach((a) => nav.insertBefore(a, after));
    nav.dataset.xLang = l;
  }
  if (header && (!mega || !header.contains(mega) || mega.dataset.lang !== l)) {
    mega && mega.remove();
    mega = buildMega();
    header.append(mega);
  }
  // mobile menu
  const menu = document.querySelector("#menu .menu__links");
  if (menu && menu.dataset.xLang !== l) {
    menu.querySelectorAll(".x-nav").forEach((a) => a.remove());
    const ref = menu.querySelectorAll("a:not(.x-nav)")[1] || null;
    const add = [["#/magaza", L.products], ["#/carsi", L.bazaar], ["#/hasan-kale", L.art], ["#/yilbasi", L.holiday]];
    add.forEach(([href, t]) => menu.insertBefore(h("a", { href, class: "x-nav", lang: href === "#/carsi" ? "en" : null }, t), ref));
    menu.dataset.xLang = l;
  }
  // footer
  const foot = document.querySelector(".tcl-footer__top nav");
  if (foot && foot.dataset.xLang !== l) {
    foot.querySelectorAll(".x-nav").forEach((a) => a.remove());
    [["#/magaza", L.menuShop], ["#/carsi", L.bazaar], ["#/hasan-kale", L.art], ["#/yilbasi", L.holiday]].forEach(([href, t]) => foot.append(h("a", { href, class: "x-nav" }, t)));
    foot.dataset.xLang = l;
  }
  // current page marker
  const key = routeKey();
  document.querySelectorAll(".header__nav .x-nav").forEach((a) => {
    const on = key && ((a.classList.contains("x-nav--drop") && /^(group:(all|iced|coffee|book|art|bazaar)|p:|holiday)/.test(key)));
    a.classList.toggle("is-current", !!on);
  });
  syncBagBtn();
}
// close the mobile menu when one of our links is used
document.addEventListener("click", (e) => {
  if (e.target.closest("#menu a.x-nav") && document.querySelector(".menu.is-open")) document.querySelector(".menu-btn, .header__menu, [aria-controls='menu']")?.click();
});

// the legal links under the site's own footer line
function footLegal() {
  const fb = document.querySelector(".tcl-footer__bottom");
  if (!fb) return;
  const cur = fb.querySelector(".x-legal-links");
  if (cur && cur.dataset.lang === lang()) return;
  cur && cur.remove();
  fb.querySelector(".x-made") && fb.querySelector(".x-made").remove();
  const n = legalLinks(); n.dataset.lang = lang();
  // the maker's mark: one quiet line at the very end of the page
  const made = h("p", { class: "x-made", "data-lang": lang() },
    h("span", { class: "x-made__k" }, lang() === "tr" ? "Tasarım ve geliştirme" : "Designed & built by"),
    h("span", { class: "x-made__mark", "aria-hidden": "true", html: '<svg viewBox="0 0 12 12"><path d="M6 0l1.3 4.7L12 6l-4.7 1.3L6 12 4.7 7.3 0 6l4.7-1.3z"/></svg>' }),
    h("span", { class: "x-made__n" }, "BerkAI Studio"));
  fb.append(n, made);
}

/* Bold Istanbul is sold two ways: the single can, and with the founder's book in the Holiday Bundle */
function buyWays() {
  const l = lang(), can = BY["bold-istanbul-can"], bun = BY["brew-your-dream"], tr = l === "tr";
  const way = (cls, k, t, sub, price, badge, btn) => h("div", { class: `x-way ${cls}` },
    h("p", { class: "x-way__k" }, k), h("h2", { class: "x-way__t" }, t), h("p", { class: "x-way__sub" }, sub),
    h("div", { class: "x-way__row" }, h("strong", { class: "x-way__price" }, price), badge), btn);
  return h("div", { class: "x-ways" },
    way("x-way--can", tr ? "Tek kutu" : "Single can", "Bold Istanbul", tr ? "Buzlu Türk kahvesi · 250 ml" : "Iced Turkish coffee · 8.5 fl oz",
      can.soon ? (tr ? "Çok yakında" : "Coming soon") : money(can.price), null,
      can.soon
        ? h("a", { class: "x-btn x-btn--ghost x-way__btn", href: "#/iletisim" }, tr ? "Haber ver" : "Get notified", arrow())
        : h("button", { class: "x-btn x-btn--light x-way__btn", type: "button", onclick: () => { Bag.add(can.slug, can.vid, can.price); openBag(); } }, tr ? "Sepete ekle" : "Add to bag", arrow())),
    way("x-way--book", tr ? "Kitapla birlikte" : "With the book", tr ? "Yılbaşı Paketi" : "Holiday Bundle", tr ? "Hayalini Demle kitabı + 1 kutu Bold Istanbul" : "Brew Your Dream book + 1 can of Bold Istanbul",
      money(bun.price), h("span", { class: "x-badge x-badge--gold" }, T[l].page.preorder),
      bun.out
        ? h("button", { class: "x-btn x-btn--gold x-way__btn", type: "button", disabled: "" }, tr ? "Tükendi" : "Sold out")
        : h("button", { class: "x-btn x-btn--gold x-way__btn", type: "button", onclick: () => { Bag.add(bun.slug, bun.vid, bun.price); openBag(); } }, tr ? "Satın al" : "Buy now", arrow())));
}

/* the Bold Istanbul page (#/urun): the two ways to buy beside the can, and the can itself
   in front of a real Istanbul evening instead of the low-poly city */
function urunBuy() {
  if (location.hash !== "#/urun") return;
  const acts = document.querySelector(".pp-copy .pp-actions");
  if (!acts) return;
  const l = lang(), prev = acts.previousElementSibling;
  // our stage draws the can here, so the app's own model loader must not sit over the page waiting for it
  document.documentElement.classList.add("x-urun-on");
  document.querySelectorAll('.pp-breadcrumb a[href="#flavors"]').forEach((a) => a.setAttribute("href", "#/"));
  urunVis();
  uvLabels();
  document.querySelectorAll(".x-urun .pp-copy h1").forEach((t) => { const n = [...t.childNodes].reverse().find((c) => c.nodeType === 3 && c.textContent.trim()); if (n && /\.\s*$/.test(n.textContent)) n.textContent = n.textContent.replace(/\.\s*$/, ""); });
  if (prev && prev.classList.contains("x-ubuy") && prev.dataset.lang === l) return;
  document.querySelectorAll(".x-ubuy").forEach((e) => e.remove());
  const el = h("div", { class: "x-ubuy", "data-lang": l }, buyWays(),
    h("p", { class: "x-ubuy__note" }, l === "tr" ? "Yılbaşı Paketi ön siparişte; teslimat 23 Aralık 2026 sonrası." : "The Holiday Bundle is on pre-order; delivery after December 23, 2026."));
  acts.parentNode.insertBefore(el, acts);
}
// the inspect controls follow the page language
function uvLabels() {
  const c = document.querySelector(".x-uvc");
  if (!c) return;
  const tr = lang() === "tr", z = c.querySelector(".x-uvc__z"), on = z.getAttribute("aria-pressed") === "true";
  const t = { front: tr ? "Ön" : "Front", side: tr ? "Yan" : "Side", back: tr ? "Arka" : "Back" };
  c.querySelectorAll("[data-v]").forEach((b) => (b.textContent = t[b.dataset.v]));
  z.querySelector(".x-uvc__zt").textContent = on ? (tr ? "Uzaklaş" : "Zoom out") : (tr ? "Yakınlaş" : "Zoom in");
  const hint = c.querySelector(".x-uvc__hint");
  hint.textContent = tr ? "Sürükleyerek çevirin" : "Drag to turn";
  hint.dataset.z = tr ? "Yukarı aşağı sürükleyerek gezinin" : "Drag up or down to move along";
  c.setAttribute("aria-label", tr ? "Ürünü incele" : "Inspect the product");
}
function urunVis() {
  const hero = document.querySelector(".pp-hero");
  if (!hero || hero.querySelector(":scope > .x-uv")) return;
  hero.classList.add("x-urun");
  const stage = h("div", { class: "x-uv__stage", "data-hover": "", title: lang() === "tr" ? "Sürükleyerek çevirin" : "Drag to turn" });
  const uv = h("div", { class: "x-uv", "aria-hidden": "true" }, h("div", { class: "x-uv__bg" }), h("div", { class: "x-uv__glow" }));
  hero.prepend(uv);
  // inside the grid so phones can stack it above the copy; on desktop it is placed against the hero
  const grid = hero.querySelector(".pp-grid") || hero;
  grid.prepend(stage);
  const view = Stage.add(stage, "can", { id: "bold-istanbul", norm: true, clipTop: true, plinth: true, stone: true, plinthR: 1.55, cine: true, fit: 1.1, wpad: 0.5, elev: 7, spin: !reduce, sway: 0.12, fov: 20 });
  // look closer: turn to a side, move in on the print, drag along it
  const tr = lang() === "tr";
  const V = [["front", tr ? "Ön" : "Front", 0], ["side", tr ? "Yan" : "Side", -Math.PI / 2], ["back", tr ? "Arka" : "Back", Math.PI]];
  let zoomed = false;
  const zbtn = h("button", { type: "button", class: "x-uvc__z", "aria-pressed": "false", onclick: () => setZoom(!zoomed) },
    h("span", { class: "x-uvc__zi", "aria-hidden": "true", html: '<svg viewBox="0 0 24 24"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21M10.5 7.5v6M7.5 10.5h6"/></svg>' }),
    h("span", { class: "x-uvc__zt" }, tr ? "Yakınlaş" : "Zoom in"));
  const setZoom = (on) => {
    zoomed = on;
    Stage.look(view, { zoom: on ? 2.3 : 1, focus: on ? 0.6 : null, hold: on || ctl.querySelector("[aria-pressed='true'][data-v]") != null });
    zbtn.setAttribute("aria-pressed", on);
    uvLabels();
    zbtn.querySelector(".x-uvc__zi").innerHTML = on ? '<svg viewBox="0 0 24 24"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21M7.5 10.5h6"/></svg>' : '<svg viewBox="0 0 24 24"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21M10.5 7.5v6M7.5 10.5h6"/></svg>';
    stage.classList.toggle("is-zoom", on);
  };
  const ctl = h("div", { class: "x-uvc", role: "group", "aria-label": tr ? "Ürünü incele" : "Inspect the product" },
    h("div", { class: "x-uvc__views" }, V.map(([k, t, yaw]) => h("button", { type: "button", "data-v": k, "aria-pressed": "false", onclick: (e) => {
      const was = e.currentTarget.getAttribute("aria-pressed") === "true";
      ctl.querySelectorAll("[data-v]").forEach((b) => b.setAttribute("aria-pressed", "false"));
      if (!was) e.currentTarget.setAttribute("aria-pressed", "true");
      Stage.look(view, { yaw, hold: !was || zoomed });
    } }, t))),
    h("i", { class: "x-uvc__sep", "aria-hidden": "true" }), zbtn,
    h("p", { class: "x-uvc__hint" }, tr ? "Sürükleyerek çevirin" : "Drag to turn"));
  stage.addEventListener("dblclick", () => setZoom(!zoomed));
  stage.after(ctl);
  ctl.querySelector(".x-uvc__hint").dataset.z = tr ? "Yukarı aşağı sürükleyerek gezinin" : "Drag up or down to move along";
}

/* the opening's last frame: a Buy button beside "Explore in 3D", with both ways to buy */
function openBuy() {
  const cta = document.querySelector(".tcl-open__cta");
  if (!cta || cta.querySelector(".x-obuy")) return;
  const l = lang();
  const btn = h("button", { class: "tcl-btn tcl-btn--gold x-obuy", type: "button", "aria-haspopup": "dialog", onclick: () => chooser() }, l === "tr" ? "Satın al" : "Buy now");
  cta.prepend(btn);
}
function chooser() {
  document.querySelector(".x-choose")?.remove();
  const l = lang();
  const close = () => { box.classList.remove("is-on"); setTimeout(() => box.remove(), 350); removeEventListener("keydown", esc); };
  const esc = (e) => e.key === "Escape" && close();
  const box = h("div", { class: "x-choose", role: "dialog", "aria-modal": "true", "aria-label": l === "tr" ? "Bold Istanbul satın al" : "Buy Bold Istanbul" },
    h("button", { class: "x-choose__scrim", type: "button", tabindex: "-1", "aria-label": T[l].page.close, onclick: close }),
    h("div", { class: "x-choose__panel" },
      h("header", { class: "x-choose__head" },
        h("h2", {}, l === "tr" ? "Bold Istanbul'u nasıl istersiniz?" : "How would you like Bold Istanbul?"),
        h("button", { class: "x-choose__x", type: "button", "aria-label": T[l].page.close, onclick: close }, "×")),
      buyWays(),
      h("a", { class: "x-link", href: "#/urun" }, l === "tr" ? "Ürün sayfası" : "Product page", arrow())));
  box.addEventListener("click", (e) => { if (e.target.closest(".x-way__btn, .x-link")) close(); });
  addEventListener("keydown", esc);
  document.body.append(box);
  requestAnimationFrame(() => box.classList.add("is-on"));
  box.querySelector(".x-way__btn").focus();
}

const ALIAS = { "#/incele": "#/urun", "#/p/bold-istanbul-can": "#/urun", "#/urunler": "#/magaza", "#/kitap": "#/magaza/kitap", "#/magaza/hasan-kale": "#/hasan-kale" };
function canon() {
  const hs = location.hash.split("?")[0].replace(/\/$/, "");
  // Shopify product URLs arrive as #/p/<shopify-handle>; send them to the site's own page
  const ph = hs.match(/^#\/p\/([\w-]+)$/), byHandle = ph && !BY[ph[1]] && CATALOG.find((p) => p.handle === ph[1]);
  const to = ALIAS[hs] || (byHandle ? prodHref(byHandle) : null) || (/^#\/urunler\//.test(hs) ? "#/magaza" : null);
  if (to) { location.replace(location.pathname + location.search + to); return true; }
  return false;
}
addEventListener("hashchange", canon);
canon();

let raf = 0;
function check() {
  raf = 0;
  const main = document.querySelector("main");
  if (!main) return;
  if (isHome() && (state.mounted !== main || !main.querySelector(":scope > #x-shop") || state.lang !== lang())) mount();
  syncPage();
  navLinks();
  urunBuy();
  openBuy();
  formNote();
  contactMap();
  footLegal();
  notice();
  a11y();
  setTimeout(hdr, 60);
}
const queue = () => { if (!raf) raf = requestAnimationFrame(check); };
new MutationObserver(queue).observe(document.getElementById("root") || document.body, { childList: true, subtree: true });
new MutationObserver(queue).observe(document.documentElement, { attributes: true, attributeFilter: ["lang"] });
addEventListener("hashchange", () => { hideMega(0); closeBag(); queue(); });
check();

// scroll-driven showcases
function scrollFx() { document.querySelectorAll(".x-sc").forEach((s) => s._scroll && s._scroll()); }
let scRaf = 0;
addEventListener("scroll", () => { if (!scRaf) scRaf = requestAnimationFrame(() => { scRaf = 0; scrollFx(); }); }, { passive: true });
addEventListener("resize", scrollFx);

// solid header over light sections and on the shop pages
const LIGHT = ".tcl-film";
let hdrRaf = 0;
function hdr() {
  hdrRaf = 0;
  const el = document.elementFromPoint(innerWidth / 2, 96);
  document.documentElement.classList.toggle("x-hdr-light", !!(el && el.closest(LIGHT)));
}
addEventListener("scroll", () => { if (!hdrRaf) hdrRaf = requestAnimationFrame(hdr); }, { passive: true });

// a home link pressed on the home page goes back to the top instead of doing nothing
document.addEventListener("click", (e) => {
  const a = e.target.closest && e.target.closest('a[href="#/"]');
  if (!a || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey) return;
  if ((location.hash || "#/").split("?")[0].replace(/\/$/, "") !== "#") return;
  e.preventDefault();
  scrollTo({ top: 0, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
});


/* ------------------------------------------------------------------ accessibility (WCAG 2.1 AA, the ADA standard) */
function trapTab(e, els) {
  const f = els.filter((x) => x && !x.inert && !x.disabled && x.getClientRects().length);
  if (!f.length) return;
  e.preventDefault();
  const i = f.indexOf(document.activeElement);
  f[e.shiftKey ? (i <= 0 ? f.length - 1 : i - 1) : (i < 0 || i === f.length - 1 ? 0 : i + 1)].focus();
}
// Tab stays inside whichever dialog is open
const FOCUSABLE = 'a[href]:not([tabindex="-1"]), button:not([tabindex="-1"]), input, select, textarea, [tabindex="0"]';
addEventListener("keydown", (e) => {
  if (e.key !== "Tab") return;
  const dlg = document.querySelector(".x-bag.is-open .x-bag__panel, .x-choose.is-on, .x-lb.is-on");
  if (dlg) trapTab(e, [...dlg.querySelectorAll(FOCUSABLE)]);
});
// blocks that fade in on scroll show at once when the keyboard reaches them
document.addEventListener("focusin", (e) => { const fx = e.target.closest && e.target.closest(".x-fx, .tcl-fx"); if (fx) fx.classList.add("is-on"); });

const A11Y = {
  tr: { skip: "İçeriğe geç", h1: "Bold Istanbul soğuk Türk kahvesi · Turkish Coffee Lady" },
  en: { skip: "Skip to content", h1: "Bold Istanbul iced Turkish coffee · Turkish Coffee Lady" },
};
function a11y() {
  const t = A11Y[lang()], main = document.querySelector("main");
  // a skip link, first in the tab order
  let sk = document.querySelector(".x-skip");
  if (!sk) {
    sk = h("a", { class: "x-skip", href: "#icerik", onclick: (e) => {
      e.preventDefault();
      const m = document.querySelector("main");
      if (!m) return;
      m.setAttribute("tabindex", "-1");
      m.focus();
    } });
    document.body.prepend(sk);
  }
  if (sk.textContent !== t.skip) sk.textContent = t.skip;
  if (!main) return;
  if (!main.id) main.id = "icerik";
  // every page has one main heading; the home page's is for screen readers only
  const sr = main.querySelector(":scope > .x-sr-h1");
  const other = [...document.querySelectorAll("h1")].some((x) => !x.classList.contains("x-sr-h1"));
  if (other) sr && sr.remove();
  else if (!sr) main.prepend(h("h1", { class: "x-sr-h1 x-sr" }, t.h1));
  else if (sr.textContent !== t.h1) sr.textContent = t.h1;
  domOrder(main);
  // reduced motion: looping background videos stay still
  if (reduce) document.querySelectorAll("video[loop]").forEach((v) => { v.autoplay = false; if (!v.paused) v.pause(); });
}
// The home sections are laid out with CSS `order`; screen readers and Tab follow the DOM, so our sections are moved
// to sit right before the element drawn after them (WCAG 1.3.2, 2.4.3). The site's own sections are never moved.
function domOrder(main) {
  const ours = (e) => e.matches(".x-sec, .x-foot, .x-page, .x-pg, .x-sr-h1");
  const kids = [...main.children].filter((e) => e.matches(".x-sr-h1") || getComputedStyle(e).display !== "none");
  const pos = new Map(kids.map((e, i) => [e, [e.matches(".x-sr-h1") ? -1e9 : e.getBoundingClientRect().top, i]]));
  const want = kids.slice().sort((a, b) => pos.get(a)[0] - pos.get(b)[0] || pos.get(a)[1] - pos.get(b)[1]);
  let anchor = null;
  for (let i = want.length - 1; i >= 0; i--) {
    const el = want[i];
    if (ours(el)) {
      if (anchor ? el.nextElementSibling !== anchor : main.lastElementChild !== el) {
        // moving a block keeps its focus and its animation state
        main.insertBefore(el, anchor);
      }
    }
    anchor = el;
  }
}
