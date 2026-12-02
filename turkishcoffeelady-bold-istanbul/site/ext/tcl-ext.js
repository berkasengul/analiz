// Turkish Coffee Lady · home extensions: 10th anniversary, 3D collection, book pre-order,
// Turkish Bazaar and art. Mounted next to the opening film; the documentary moves to the bottom.
import * as THREE from "three";
import { RGBELoader } from "three/addons/loaders/RGBELoader.js";

const BASE = new URL("../", import.meta.url).href;
const U = (p) => new URL(p, BASE).href;
const SHOP = "https://turkishcoffeelady.com/products/";

/* ------------------------------------------------------------------ content */
const T = {
  en: {
    nav: { shop: "Shop", book: "The Book", bazaar: "Bazaar" },
    ten: {
      eyebrow: "Anniversary edition",
      title: ["Ten years", "of good coffee,", "good fortune."],
      lead: "A decade ago a single cezve and a hand-drawn truck set out to prove that America would fall in love with Turkish coffee. Ten years later the same courage is poured into the world's first iced Turkish coffee can.",
      stats: [["10", "years of Turkish Coffee Lady"], ["4", "signature ground blends"], ["5", "iced flavors, one can"], ["Dec 5", "World Turkish Coffee Day"]],
      cta: "Shop the anniversary collection",
    },
    shop: {
      eyebrow: "The collection",
      title: "Brewed in Istanbul. Poured for America.",
      lead: "Every blend is named after a corner of Türkiye. Turn each one in your hand: drag to rotate.",
      tabs: { iced: "Iced Turkish Coffee", ground: "Turkish Coffee", gift: "Gift Sets" },
      sub: {
        iced: "Ready to drink · 8.5 fl oz (250 ml) · zero sugar",
        ground: "100% Arabica · finely ground · 8.8 oz (250 g)",
        gift: "Limited holiday edition · signed by the author",
      },
      buy: "Shop now",
      pre: "Pre-order",
      notify: "Notify me",
      soon: "Coming soon",
      bundle: "In the Holiday Bundle",
      drag: "Drag to rotate",
    },
    book: {
      eyebrow: "New book · Pre-order",
      title: "Brew Your Dream",
      sub: "It all started with a cup of courage.",
      by: "by Gizem Şalcıgil White, the Turkish Coffee Lady",
      lead: "The 17-year story behind the brand: a young woman, a cezve, and a sentence she refused to accept. Brew Your Dream follows the road from a hand-drawn food truck to the White House lawn and the world's first iced Turkish coffee can.",
      points: ["Signed first edition", "Paired with a can of Bold Istanbul", "Published with Elma Yayınevi", "Also in Turkish: Hayalini Demle"],
      price: "$29.95",
      priceNote: "Holiday Bundle · book + iced coffee",
      cta: "Pre-order the bundle",
      more: "Read the story",
    },
    bazaar: {
      eyebrow: "Turkish Bazaar",
      title: "Gifts from the Grand Bazaar.",
      lead: "Hand-painted ceramics, mosaic lamps and coffee sets chosen in Türkiye: the table around the cup.",
      art: "Art collection",
      artTitle: "Hasan Kale originals",
      artLead: "Original works by the micro-artist who painted the Bold Istanbul can.",
      view: "View",
    },
  },
  tr: {
    nav: { shop: "Mağaza", book: "Kitap", bazaar: "Çarşı" },
    ten: {
      eyebrow: "Yıl dönümü özel",
      title: ["On yıl", "iyi kahve,", "iyi fal."],
      lead: "On yıl önce bir cezve ve elle çizilmiş bir kamyon, Amerika'nın Türk kahvesini seveceğini kanıtlamak için yola çıktı. On yıl sonra aynı cesaret, dünyanın ilk buzlu Türk kahvesi kutusunda.",
      stats: [["10", "yıllık Turkish Coffee Lady"], ["4", "imza öğütülmüş harman"], ["5", "buzlu lezzet, tek kutu"], ["5 Aralık", "Dünya Türk Kahvesi Günü"]],
      cta: "Yıl dönümü koleksiyonu",
    },
    shop: {
      eyebrow: "Koleksiyon",
      title: "İstanbul'da demlendi. Amerika için dolduruldu.",
      lead: "Her harman Türkiye'nin bir köşesinin adını taşıyor. Sürükleyerek her birini elinde çevir.",
      tabs: { iced: "Buzlu Türk Kahvesi", ground: "Türk Kahvesi", gift: "Hediye Setleri" },
      sub: {
        iced: "İçime hazır · 250 ml · sıfır şeker",
        ground: "%100 Arabica · ince öğütülmüş · 250 g",
        gift: "Sınırlı yılbaşı serisi · yazar imzalı",
      },
      buy: "Satın al",
      pre: "Ön sipariş",
      notify: "Haber ver",
      soon: "Yakında",
      bundle: "Yılbaşı paketinde",
      drag: "Çevirmek için sürükle",
    },
    book: {
      eyebrow: "Yeni kitap · Ön sipariş",
      title: "Hayalini Demle",
      sub: "Her şey bir fincan cesaretle başladı.",
      by: "Gizem Şalcıgil White, Turkish Coffee Lady",
      lead: "Markanın ardındaki 17 yıllık hikâye: bir genç kadın, bir cezve ve kabul etmediği bir cümle. Elle çizilmiş bir kahve kamyonundan Beyaz Saray bahçesine ve dünyanın ilk buzlu Türk kahvesi kutusuna uzanan yol.",
      points: ["İmzalı ilk baskı", "Yanında bir kutu Bold Istanbul", "Elma Yayınevi iş birliğiyle", "İngilizcesi: Brew Your Dream"],
      price: "$29.95",
      priceNote: "Yılbaşı paketi · kitap + buzlu kahve",
      cta: "Paketi ön sipariş et",
      more: "Hikâyeyi oku",
    },
    bazaar: {
      eyebrow: "Turkish Bazaar",
      title: "Kapalıçarşı'dan hediyeler.",
      lead: "El boyaması seramikler, mozaik lambalar ve kahve takımları: fincanın etrafındaki sofra.",
      art: "Sanat koleksiyonu",
      artTitle: "Hasan Kale orijinalleri",
      artLead: "Bold Istanbul kutusunu çizen minyatür sanatçısının orijinal eserleri.",
      view: "İncele",
    },
  },
};

const PRODUCTS = {
  iced: [
    { id: "bold-istanbul", kind: "can", name: "Bold Istanbul", note: { en: "Dark & rich", tr: "Koyu ve yoğun" }, place: { en: "Galata · Maiden's Tower · Bosphorus", tr: "Galata · Kız Kulesi · Boğaz" }, cta: "bundle", accent: "#2a5fae" },
    { id: "silky-mardin", kind: "can", name: "Silky Mardin", note: { en: "Milky & creamy", tr: "Sütlü ve kremsi" }, place: { en: "Mardin's stone arches", tr: "Mardin'in taş kemerleri" }, cta: "soon", accent: "#3e8fb8" },
    { id: "piney-aegean", kind: "can", name: "Piney Aegean", note: { en: "Mastic gum & herbs", tr: "Damla sakızı ve otlar" }, place: { en: "İzmir Clock Tower", tr: "İzmir Saat Kulesi" }, cta: "soon", accent: "#c95f86" },
    { id: "minty-cappadocia", kind: "can", name: "Minty Cappadocia", note: { en: "Mint & cardamom", tr: "Nane ve kakule" }, place: { en: "Cappadocia's fairy chimneys", tr: "Kapadokya peribacaları" }, cta: "soon", accent: "#c79a2c" },
    { id: "pistachio-zeugma", kind: "can", name: "Pistachio Zeugma", note: { en: "Mild pistachio", tr: "Hafif fıstık" }, place: { en: "Zeugma mosaics", tr: "Zeugma mozaikleri" }, cta: "soon", accent: "#7a9a3a" },
  ],
  ground: [
    { id: "pouch-bold-istanbul", kind: "pouch", tex: "ext/img/pouch-bold-istanbul.webp", name: "Bold Istanbul", note: { en: "Traditional · strong & rich", tr: "Geleneksel · sert ve yoğun" }, price: "$21.99", handle: "bold-istanbul", accent: "#b0262f" },
    { id: "pouch-silky-mardin", kind: "pouch", tex: "ext/img/pouch-silky-mardin.webp", name: "Silky Mardin", note: { en: "Mixed · light & milky", tr: "Karışık · hafif ve sütlü" }, price: "$21.99", handle: "silky-mardin", accent: "#d46a1e" },
    { id: "pouch-sweet-aegean", kind: "pouch", tex: "ext/img/pouch-sweet-aegean.webp", name: "Piney Aegean", note: { en: "Mastic gum · slightly sweet", tr: "Damla sakızı · hafif tatlı" }, price: "$21.99", handle: "sweet-aegean", accent: "#2c4f9e" },
    { id: "pouch-pistachio-zeugma", kind: "pouch", tex: "ext/img/pouch-pistachio-zeugma.webp", name: "Pistachio Zeugma", note: { en: "Pistachio · decaffeinated", tr: "Fıstıklı · kafeinsiz" }, price: "$21.99", handle: "pistachio-zeugma", accent: "#3f8a3a" },
  ],
  gift: [
    { id: "gift-bundle", kind: "bundle", name: "Brew Your Dream + Bold Istanbul", note: { en: "Signed book · iced Turkish coffee", tr: "İmzalı kitap · buzlu Türk kahvesi" }, price: "$29.95", handle: "pre-order-the-brew-your-dream", cta: "pre", accent: "#b23a2a" },
    { id: "gift-card", kind: "card", name: "Turkish Coffee Lady E-Gift Card", note: { en: "From $10 · delivered by email", tr: "$10'dan başlayan · e-postayla" }, price: "$10+", handle: "turkish-coffee-lady-e-gift-card", accent: "#7fb6dc" },
  ],
};

const BAZAAR = [
  { img: "authentic-turkish-coffee-set-with-colorful-tray", name: { en: "Turkish Coffee Set with Colorful Tray", tr: "Renkli Tepsili Türk Kahvesi Takımı" }, price: "$120" },
  { img: "ceramic-mosaic-table-lamp-1", name: { en: "Ceramic Mosaic Table Lamp", tr: "Seramik Mozaik Masa Lambası" }, price: "$150" },
  { img: "yellow-handmade-bowl", name: { en: "Yellow Handmade Bowl", tr: "Sarı El Yapımı Kase" }, sub: { en: "Hand-painted in Cappadocia", tr: "Kapadokya'da el boyaması" }, price: "$45" },
  { img: "evil-eye-decor", name: { en: "Evil Eye Decor", tr: "Nazar Boncuğu Süs" }, price: "$65" },
];
const ART = [
  { img: "galata-dreams-miniature-framed-artwork-by-hasan-kale", name: { en: "“Galata Dreams”", tr: "“Galata Düşleri”" }, sub: { en: "Miniature framed artwork", tr: "Çerçeveli minyatür eser" }, price: "$650" },
  { img: "the-silent-harmony-original-oil-painting-by-hasan-kale", name: { en: "“The Silent Harmony”", tr: "“Sessiz Ahenk”" }, sub: { en: "Original oil painting", tr: "Orijinal yağlı boya" }, price: "$1,750" },
  { img: "hand-painted-turkish-coffee-cup-istanbul-nights-by-hasan-kale", name: { en: "“Still Life of Time”", tr: "“Zamanın Natürmortu”" }, sub: { en: "Original oil painting", tr: "Orijinal yağlı boya" }, price: "$2,750" },
];

/* ------------------------------------------------------------------ helpers */
const lang = () => (document.documentElement.lang === "tr" ? "tr" : "en");
const h = (tag, attrs = {}, ...kids) => {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v == null) continue;
    if (k === "class") el.className = v;
    else if (k === "html") el.innerHTML = v;
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v);
  }
  for (const c of kids.flat()) if (c != null) el.append(c.nodeType ? c : document.createTextNode(c));
  return el;
};
const arrow = () => h("span", { class: "x-arrow", "aria-hidden": "true", html: '<svg viewBox="0 0 24 24"><path d="M5 12h13M13 6l6 6-6 6"/></svg>' });
const ext = (handle) => ({ href: SHOP + handle, target: "_blank", rel: "noopener" });
const isHome = () => !!document.querySelector("main > section#acilis");

/* ------------------------------------------------------------------ 3D stage */
const Stage = (() => {
  let renderer, canvas, env, loader, running = false, views = [];
  const clock = new THREE.Clock();
  const texCache = new Map();
  const tex = (p) => {
    if (!texCache.has(p)) {
      const t = loader.load(U(p));
      t.colorSpace = THREE.SRGBColorSpace;
      t.anisotropy = 8;
      texCache.set(p, t);
    }
    return texCache.get(p);
  };
  let profiles = null;

  function init() {
    if (renderer) return;
    canvas = h("canvas", { class: "x-stage", "aria-hidden": "true" });
    document.body.append(canvas);
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(2, devicePixelRatio || 1));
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
    resize();
    addEventListener("resize", resize);
    fetch(U("ext/can-profiles.json")).then((r) => r.json()).then((j) => {
      profiles = j;
      views.forEach((v) => v.pending && v.pending());
    });
    loop();
  }
  function resize() {
    renderer.setSize(innerWidth, innerHeight, false);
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

  function makeCan(id) {
    const g = new THREE.Group();
    const front = profiles[id], back = profiles["bold-istanbul-arka"];
    const H = 1, k = H / (front.rows[front.rows.length - 1][0] - front.rows[0][0]);
    const y0 = front.rows[0][0];
    const seg = 64;
    for (const isBack of [false, true]) {
      const P = isBack ? back : front;
      const pos = [], uv = [], idx = [];
      const rows = front.rows;
      rows.forEach(([y, a, b], j) => {
        const r = (b - a) / 2;
        const tr = P.rows.find((q) => q[0] === y) || P.rows[Math.min(j, P.rows.length - 1)];
        const tcx = (tr[1] + tr[2]) / 2, trr = (tr[2] - tr[1]) / 2;
        for (let i = 0; i <= seg; i++) {
          const th = -Math.PI / 2 + (i / seg) * Math.PI;
          const s = Math.sin(th), c = Math.cos(th);
          const X = s * r * k * (isBack ? -1 : 1), Z = c * r * k * (isBack ? -1 : 1);
          pos.push(X, H - (y - y0) * k, Z);
          uv.push((tcx + s * trr * 0.955) / P.W, 1 - y / P.H);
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
      const map = tex(isBack ? "cut/bold-istanbul-arka.webp" : `cut/${id}.webp`);
      const m = new THREE.MeshStandardMaterial({ map, roughness: 0.32, metalness: 0.25, envMapIntensity: 0.9, emissiveMap: map, emissive: 0xffffff, emissiveIntensity: 0.22 });
      g.add(new THREE.Mesh(geo, m));
    }
    const top = front.rows[0];
    const lid = new THREE.Mesh(new THREE.CircleGeometry(((top[2] - top[1]) / 2) * k * 0.98, 48), new THREE.MeshStandardMaterial({ color: 0xd4d7dc, metalness: 1, roughness: 0.22 }));
    lid.rotation.x = -Math.PI / 2;
    lid.position.y = H - 0.002;
    g.add(lid);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(((top[2] - top[1]) / 2) * k * 0.9, 0.008, 8, 48), lid.material);
    ring.rotation.x = Math.PI / 2;
    ring.position.y = H + 0.002;
    g.add(ring);
    g.userData.size = { w: 0.42, h: 1 };
    return g;
  }

  function makePouch(path, w = 0.62, h = 1.05, d = 0.11) {
    const g = new THREE.Group();
    const map = tex(path);
    const sx = 40, sy = 60;
    for (const isBack of [false, true]) {
      const geo = new THREE.PlaneGeometry(w, h, sx, sy);
      const p = geo.attributes.position;
      for (let i = 0; i < p.count; i++) {
        const u = p.getX(i) / w + 0.5, v = p.getY(i) / h + 0.5;
        const top = v > 0.955 ? 0 : 1; // flat heat-seal
        const cl = (x) => Math.min(1, Math.max(0, x));
        const bulge = Math.pow(Math.sin(Math.PI * cl(u)), 0.45) * Math.pow(Math.sin(Math.PI * cl(v / 0.955)), 0.35) * top;
        p.setZ(i, d * bulge);
        p.setX(i, p.getX(i) * (1 - 0.035 * bulge));
      }
      geo.computeVertexNormals();
      const m = isBack
        ? new THREE.MeshStandardMaterial({ color: 0xf1efea, roughness: 0.5, metalness: 0.05 })
        : new THREE.MeshStandardMaterial({ map, roughness: 0.42, metalness: 0.06, emissiveMap: map, emissive: 0xffffff, emissiveIntensity: 0.18 });
      const mesh = new THREE.Mesh(geo, m);
      if (isBack) mesh.rotation.y = Math.PI;
      mesh.position.y = h / 2;
      g.add(mesh);
    }
    g.userData.size = { w, h };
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
    x.font = "italic 64px 'Cormorant Garamond', Georgia, serif";
    x.textAlign = "center";
    x.fillText("A gift for you", 320, 215);
    x.font = "500 22px Jost, Arial, sans-serif";
    x.fillText("TURKISH COFFEE LADY", 320, 110);
    x.strokeStyle = "rgba(255,255,255,.7)"; x.lineWidth = 2; x.strokeRect(24, 24, 592, 352);
    x.font = "500 20px Jost, Arial"; x.fillText("E-GIFT CARD", 320, 320);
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
    if (kind === "can") return makeCan(opt.id);
    if (kind === "pouch") return makePouch(opt.tex);
    if (kind === "book") return makeBook();
    if (kind === "card") return makeCard();
    if (kind === "bundle") {
      const g = new THREE.Group();
      const b = makeBook(); b.position.x = -0.22; b.rotation.y = 0.18; g.add(b);
      const c = makeCan("bold-istanbul"); c.scale.setScalar(0.72); c.position.set(0.3, 0, 0.12); c.rotation.y = -0.3; g.add(c);
      g.userData.size = { w: 1.05, h: 0.95 };
      return g;
    }
  }

  function add(el, kind, opt = {}) {
    init();
    const scene = new THREE.Scene();
    if (env) scene.environment = env;
    scene.add(new THREE.HemisphereLight(0xfff6e8, 0xb8a58a, 1.1));
    const key = new THREE.DirectionalLight(0xffffff, 1.6);
    key.position.set(-2, 3, 4);
    scene.add(key);
    const rim = new THREE.DirectionalLight(0xffe2b8, 1.2);
    rim.position.set(3, 2, -3);
    scene.add(rim);
    const camera = new THREE.PerspectiveCamera(opt.fov || 24, 1, 0.1, 50);
    const pivot = new THREE.Group();
    scene.add(pivot);
    const view = { el, scene, camera, pivot, kind, opt, spin: opt.spin ?? false, yaw: opt.yaw || 0, drag: 0, vel: 0, hover: 0, t0: Math.random() * 10 };
    const ready = () => {
      const obj = build(kind, opt);
      const { w, h: hh } = obj.userData.size;
      pivot.add(obj);
      scene.add(shadowPlane(Math.max(w, 0.5) * 1.5));
      const dist = (Math.max(hh, w * 1.2) * (opt.fit || (kind === "can" ? 1.42 : 1.2))) / (2 * Math.tan((camera.fov * Math.PI) / 360));
      camera.position.set(0, hh * 0.62, dist);
      camera.lookAt(0, hh * 0.48, 0);
      view.dist = dist;
      view.pending = null;
    };
    if (kind === "can" || kind === "bundle") profiles ? ready() : (view.pending = ready);
    else ready();
    // interaction
    let down = null;
    el.addEventListener("pointerdown", (e) => { down = { x: e.clientX, yaw: view.drag }; el.setPointerCapture(e.pointerId); el.classList.add("is-drag"); });
    el.addEventListener("pointermove", (e) => {
      if (!down) return;
      const nd = down.yaw + (e.clientX - down.x) * 0.012;
      view.vel = nd - view.drag;
      view.drag = nd;
    });
    const up = () => { down = null; el.classList.remove("is-drag"); };
    el.addEventListener("pointerup", up);
    el.addEventListener("pointercancel", up);
    const card = el.closest(".x-card, .x-book__stage") || el;
    card.addEventListener("pointerenter", () => (view.hoverOn = true));
    card.addEventListener("pointerleave", () => (view.hoverOn = false));
    views.push(view);
    return view;
  }

  function remove(container) {
    views = views.filter((v) => {
      if (container.contains(v.el)) {
        v.scene.traverse((o) => { o.geometry && o.geometry.dispose(); });
        return false;
      }
      return true;
    });
  }

  function loop() {
    requestAnimationFrame(loop);
    const dt = Math.min(0.05, clock.getDelta());
    const t = clock.elapsedTime;
    if (document.hidden || !views.length) return;
    const W = innerWidth, H = innerHeight;
    if (canvas.clientWidth !== W) resize();
    renderer.setScissorTest(false);
    renderer.clear();
    renderer.setScissorTest(true);
    const menuOpen = document.querySelector(".menu.is-open, .drawer.is-open");
    if (menuOpen) return;
    const headerH = 78;
    for (const v of views) {
      const r = v.el.getBoundingClientRect();
      if (r.bottom < headerH || r.top > H || r.right < 0 || r.left > W || r.width < 2 || !v.el.offsetParent) continue;
      // animation
      v.hover += ((v.hoverOn ? 1 : 0) - v.hover) * Math.min(1, dt * 5);
      if (!v.el.classList.contains("is-drag")) {
        v.drag += v.vel;
        v.vel *= 0.92;
        if (!v.spin) v.drag *= 0.97;
      }
      const base = v.spin ? (t + v.t0) * (0.35 + v.hover * 0.5) : Math.sin((t + v.t0) * 0.55) * 0.5 + v.hover * 0.3;
      v.pivot.rotation.y = v.yaw + base + v.drag;
      v.pivot.position.y = Math.sin((t + v.t0) * 1.2) * 0.008 + v.hover * 0.02;
      if (v.dist) v.camera.position.z = v.dist * (1 - v.hover * 0.06);
      // clip under fixed header
      const top = Math.max(r.top, headerH);
      const sh = r.bottom - top;
      if (sh <= 0) continue;
      v.camera.aspect = r.width / r.height;
      v.camera.updateProjectionMatrix();
      renderer.setViewport(r.left, H - r.bottom, r.width, r.height);
      renderer.setScissor(r.left, H - r.bottom, r.width, sh);
      renderer.render(v.scene, v.camera);
    }
  }
  return { add, remove };
})();

/* ------------------------------------------------------------------ sections */
function secTen(L) {
  const t = L.ten;
  return h("section", { class: "x-sec x-ten", id: "x-ten" },
    h("div", { class: "x-ten__glow", "aria-hidden": "true" }),
    h("div", { class: "x-ten__inner" },
      h("div", { class: "x-ten__badge x-fx", "aria-hidden": "true" },
        h("span", { class: "x-ten__num" }, "10"),
        h("span", { class: "x-ten__ring", html: `<svg viewBox="0 0 200 200"><defs><path id="xr" d="M100,100 m-78,0 a78,78 0 1,1 156,0 a78,78 0 1,1 -156,0"/></defs><text><textPath href="#xr">${lang() === "tr" ? "TURKISH COFFEE LADY · ON YIL · İYİ KAHVE · İYİ FAL · " : "TURKISH COFFEE LADY · TEN YEARS · GOOD COFFEE · GOOD FORTUNE · "}</textPath></text></svg>` })),
      h("div", { class: "x-ten__copy" },
        h("p", { class: "x-eyebrow x-fx" }, t.eyebrow),
        h("h2", { class: "x-ten__title x-fx" }, t.title[0], h("br"), h("em", {}, t.title[1]), h("br"), t.title[2]),
        h("p", { class: "x-lead x-fx" }, t.lead),
        h("a", { class: "x-btn x-btn--gold x-fx", href: "#/magaza", "data-x-go": "x-shop" }, t.cta, arrow()))),
    h("ul", { class: "x-ten__stats" }, t.stats.map(([n, l]) => h("li", { class: "x-fx" }, h("strong", {}, n), h("span", {}, l)))));
}

function productCard(p, L, i) {
  const l = lang();
  const s = L.shop;
  let action;
  if (p.handle) action = h("a", { class: "x-btn x-btn--ink", ...ext(p.handle) }, p.cta === "pre" ? s.pre : s.buy, arrow());
  else if (p.cta === "bundle") action = h("a", { class: "x-btn x-btn--ink", ...ext("pre-order-the-brew-your-dream") }, s.pre, arrow());
  else action = h("a", { class: "x-btn x-btn--line", href: "#/iletisim" }, s.notify);
  const tag = p.cta === "bundle" ? s.bundle : p.cta === "soon" ? s.soon : null;
  const stage = h("div", { class: "x-card__stage", title: s.drag });
  const card = h("article", { class: "x-card x-fx", style: `--acc:${p.accent};--i:${i}` },
    h("div", { class: "x-card__halo", "aria-hidden": "true" }),
    tag ? h("span", { class: "x-card__tag" }, tag) : null,
    stage,
    h("div", { class: "x-card__info" },
      h("h3", { class: "x-card__name" }, p.name),
      h("p", { class: "x-card__note" }, p.note[l]),
      p.place ? h("p", { class: "x-card__place" }, p.place[l]) : null,
      h("div", { class: "x-card__row" }, p.price ? h("span", { class: "x-card__price" }, p.price) : h("span", { class: "x-card__price x-card__price--soft" }, "8.5 fl oz"), action)));
  card._3d = () => Stage.add(stage, p.kind, { id: p.id, tex: p.tex, spin: false });
  return card;
}

function secShop(L, tab) {
  const s = L.shop;
  const tabs = Object.keys(PRODUCTS);
  const grid = h("div", { class: "x-shop__grid" });
  const sub = h("p", { class: "x-shop__sub" });
  const sec = h("section", { class: "x-sec x-shop", id: "x-shop" },
    h("header", { class: "x-head" },
      h("p", { class: "x-eyebrow x-fx" }, s.eyebrow),
      h("h2", { class: "x-title x-fx" }, s.title),
      h("p", { class: "x-lead x-fx" }, s.lead)),
    h("nav", { class: "x-tabs x-fx", role: "tablist" }, tabs.map((k) => h("button", { class: "x-tab", role: "tab", "data-tab": k, onclick: () => show(k) }, s.tabs[k]))),
    sub, grid);
  function show(k) {
    sec.dataset.tab = k;
    sec.querySelectorAll(".x-tab").forEach((b) => b.setAttribute("aria-selected", b.dataset.tab === k));
    Stage.remove(grid);
    grid.replaceChildren(...PRODUCTS[k].map((p, i) => productCard(p, L, i)));
    grid.dataset.n = PRODUCTS[k].length;
    sub.textContent = s.sub[k];
    requestAnimationFrame(() => grid.querySelectorAll(".x-card").forEach((c) => { c._3d(); c.classList.add("is-on"); }));
    state.tab = k;
  }
  show(tab || "iced");
  return sec;
}

function secBook(L) {
  const b = L.book;
  const stage = h("div", { class: "x-book__stage" }, h("div", { class: "x-book__3d" }));
  const sec = h("section", { class: "x-sec x-book", id: "x-book" },
    h("div", { class: "x-book__inner" },
      stage,
      h("div", { class: "x-book__copy" },
        h("p", { class: "x-eyebrow x-fx" }, b.eyebrow),
        h("h2", { class: "x-book__title x-fx" }, b.title),
        h("p", { class: "x-book__sub x-fx" }, b.sub),
        h("p", { class: "x-book__by x-fx" }, b.by),
        h("p", { class: "x-lead x-fx" }, b.lead),
        h("ul", { class: "x-book__points x-fx" }, b.points.map((p) => h("li", {}, p))),
        h("div", { class: "x-book__buy x-fx" },
          h("div", {}, h("strong", { class: "x-book__price" }, b.price), h("span", { class: "x-book__note" }, b.priceNote)),
          h("a", { class: "x-btn x-btn--gold", ...ext("pre-order-the-brew-your-dream") }, b.cta, arrow())),
        h("a", { class: "x-link x-fx", href: "#/hikaye" }, b.more, arrow()))));
  sec._3d = () => Stage.add(stage.firstChild, "bundle", { fov: 22 });
  return sec;
}

function tile(it, l, L, cls) {
  const img = h("img", { src: U(`ext/img/${it.img}.webp`), alt: it.name[l], loading: "lazy", decoding: "async" });
  const el = h("a", { class: `x-tile ${cls || ""} x-fx`, ...ext(it.img) },
    h("div", { class: "x-tile__img" }, img, h("span", { class: "x-tile__shine", "aria-hidden": "true" })),
    h("div", { class: "x-tile__info" },
      h("div", {}, h("h3", {}, it.name[l]), it.sub ? h("p", {}, it.sub[l]) : null),
      h("span", { class: "x-tile__price" }, it.price)));
  el.addEventListener("pointermove", (e) => {
    const r = el.getBoundingClientRect();
    const x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5;
    el.style.setProperty("--rx", `${-y * 8}deg`);
    el.style.setProperty("--ry", `${x * 10}deg`);
    el.style.setProperty("--mx", `${(x + 0.5) * 100}%`);
    el.style.setProperty("--my", `${(y + 0.5) * 100}%`);
  });
  el.addEventListener("pointerleave", () => { el.style.setProperty("--rx", "0deg"); el.style.setProperty("--ry", "0deg"); });
  return el;
}

function secBazaar(L) {
  const z = L.bazaar, l = lang();
  return h("section", { class: "x-sec x-bazaar", id: "x-bazaar" },
    h("div", { class: "x-bazaar__pattern", "aria-hidden": "true" }),
    h("header", { class: "x-head" },
      h("p", { class: "x-eyebrow x-fx" }, z.eyebrow),
      h("h2", { class: "x-title x-fx" }, z.title),
      h("p", { class: "x-lead x-fx" }, z.lead)),
    h("div", { class: "x-bazaar__grid" }, BAZAAR.map((it) => tile(it, l, L))),
    h("div", { class: "x-art" },
      h("header", { class: "x-art__head" },
        h("p", { class: "x-eyebrow x-fx" }, z.art),
        h("h3", { class: "x-art__title x-fx" }, z.artTitle),
        h("p", { class: "x-lead x-fx" }, z.artLead)),
      h("div", { class: "x-art__grid" }, ART.map((it) => tile(it, l, L, "x-tile--art")))));
}

/* ------------------------------------------------------------------ mount */
const state = { tab: "iced", lang: null, mounted: null };
let io;
function reveal(root) {
  io = io || new IntersectionObserver((es) => es.forEach((e) => e.isIntersecting && (e.target.classList.add("is-on"), io.unobserve(e.target))), { rootMargin: "0px 0px -8% 0px" });
  root.querySelectorAll(".x-fx").forEach((el) => io.observe(el));
}

function mount() {
  const main = document.querySelector("main");
  const L = T[lang()];
  const old = main.querySelectorAll(":scope > .x-sec");
  old.forEach((s) => { Stage.remove(s); s.remove(); });
  const secs = [secTen(L), secShop(L, state.tab), secBook(L), secBazaar(L)];
  main.append(...secs);
  secs.forEach((s) => s._3d && s._3d());
  reveal(main);
  state.lang = lang();
  state.mounted = main;
  document.documentElement.classList.add("x-ready");
}

function navLinks() {
  const L = T[lang()].nav;
  const items = [["#/magaza", "x-shop", L.shop], ["#/carsi", "x-bazaar", L.bazaar], ["#/kitap", "x-book", L.book]];
  for (const sel of [".header__nav", "#menu .menu__links", ".tcl-footer__top nav"]) {
    const nav = document.querySelector(sel);
    if (!nav) continue;
    const have = nav.querySelectorAll("a[data-x-go]");
    if (have.length === items.length && have[0].textContent === items[0][2]) continue;
    have.forEach((a) => a.remove());
    const first = nav.querySelector("a");
    items.forEach(([href, go, label], i) => {
      const a = h("a", { href, "data-x-go": go, class: "x-nav" }, label);
      // shop first, before the existing links in the header; others after
      if (sel !== ".tcl-footer__top nav" && first) nav.insertBefore(a, nav.querySelectorAll("a")[1 + i] || null);
      else nav.append(a);
    });
  }
}

function settle(id) {
  // after a route change React resets the scroll; wait for the home sections, then land (twice to win the reset)
  let n = 0;
  const go = () => {
    const el = isHome() && document.getElementById(id);
    if (!el) return n++ < 50 && setTimeout(go, 100);
    setTimeout(() => goTo(id, false), 250);
    setTimeout(() => {
      const y = document.getElementById(id)?.getBoundingClientRect().top;
      if (y != null && Math.abs(y - 70) > 120) goTo(id, false);
    }, 1100);
  };
  go();
}
const ROUTES = { "#/magaza": "x-shop", "#/kitap": "x-book", "#/carsi": "x-bazaar", "#/10-yil": "x-ten" };
function goTo(id, smooth = true) {
  let n = 0;
  const tryIt = () => {
    const el = document.getElementById(id);
    if (el) {
      const y = el.getBoundingClientRect().top + scrollY - 70;
      scrollTo({ top: y, behavior: smooth ? "smooth" : "auto" });
    } else if (n++ < 40) setTimeout(tryIt, 100);
  };
  tryIt();
}
document.addEventListener("click", (e) => {
  const a = e.target.closest("a[data-x-go]");
  if (!a) return;
  e.preventDefault();
  document.querySelector(".menu.is-open") && document.querySelector(".menu-btn")?.click();
  if (isHome()) goTo(a.dataset.xGo);
  else {
    location.hash = "#/";
    settle(a.dataset.xGo);
  }
}, true);

let raf = 0;
function check() {
  raf = 0;
  if (!document.querySelector("main")) return;
  if (isHome()) {
    const main = document.querySelector("main");
    if (state.mounted !== main || !main.querySelector(":scope > .x-shop") || state.lang !== lang()) mount();
  }
  navLinks();
  if (typeof hdr === "function") setTimeout(hdr, 60);
}
const mo = new MutationObserver(() => { if (!raf) raf = requestAnimationFrame(check); });
mo.observe(document.getElementById("root") || document.body, { childList: true, subtree: true });
new MutationObserver(() => { if (!raf) raf = requestAnimationFrame(check); }).observe(document.documentElement, { attributes: true, attributeFilter: ["lang"] });
check();
if (ROUTES[location.hash]) settle(ROUTES[location.hash]);
addEventListener("hashchange", () => ROUTES[location.hash] && setTimeout(() => goTo(ROUTES[location.hash]), 250));

// solid header over the light sections
const LIGHT = ".x-shop, .x-book, .x-bazaar, .tcl-film";
let hdrRaf = 0;
function hdr() {
  hdrRaf = 0;
  const el = document.elementFromPoint(innerWidth / 2, 96);
  document.documentElement.classList.toggle("x-hdr-light", !!(el && el.closest(LIGHT)));
}
addEventListener("scroll", () => { if (!hdrRaf) hdrRaf = requestAnimationFrame(hdr); }, { passive: true });
