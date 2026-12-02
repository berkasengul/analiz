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
    decade: {
      title: ["A decade", "of courage"],
      lead: "Ten years ago the Turkish Coffee Lady set out with one cezve, a hand-drawn food truck and a sentence she refused to believe: nobody in America drinks Turkish coffee.",
      cta: "Shop the anniversary collection",
      end: "Ten years on, the same courage fits in a can.",
    },
    iced: {
      title: "Iced Turkish coffee",
      lead: "The world's first, in a can. Five cities of Türkiye, cold and with zero sugar.",
      size: "8.5 fl oz · 250 ml · zero sugar",
      bundle: "Available now in the Holiday Bundle",
      soon: "Coming soon",
      pre: "Pre-order",
      notify: "Get notified",
      hint: "Drag to turn the can",
    },
    ground: {
      title: "Ground for the cezve",
      lead: "100% Arabica, ground fine as flour for the slow brew. 8.8 oz each.",
      buy: "Add to bag",
    },
    book: {
      title: "Brew Your Dream",
      sub: "It all started with a cup of courage.",
      by: "Gizem Şalcıgil White · signed first edition",
      lead: "The 17-year story behind the brand: a young woman, a cezve, and a sentence she refused to accept. From a hand-drawn food truck to Times Square and the world's first iced Turkish coffee can.",
      with: "Paired with a can of Bold Istanbul. Published with Elma Yayınevi; in Turkish as Hayalini Demle.",
      price: "$29.95",
      note: "Holiday Bundle · book + iced coffee",
      cta: "Pre-order the bundle",
      gift: "Or send an e-gift card",
    },
    bazaar: {
      title: "The Turkish Bazaar",
      lead: "The table around the cup: hand-painted ceramics, mosaic lamps and coffee sets chosen in Türkiye.",
      art: "Hasan Kale originals",
      artLead: "Original works by the micro-artist whose Istanbul is painted on every Bold Istanbul can.",
    },
  },
  tr: {
    nav: { shop: "Mağaza", book: "Kitap", bazaar: "Çarşı" },
    decade: {
      title: ["Cesaretle", "geçen on yıl"],
      lead: "On yıl önce Turkish Coffee Lady bir cezve, elle çizilmiş bir kahve kamyonu ve inanmadığı bir cümleyle yola çıktı: Amerika'da kimse Türk kahvesi içmez.",
      cta: "Yıl dönümü koleksiyonu",
      end: "On yıl sonra aynı cesaret bir kutuya sığıyor.",
    },
    iced: {
      title: "Buzlu Türk kahvesi",
      lead: "Dünyanın ilki, kutuda. Türkiye'den beş şehir; soğuk ve sıfır şeker.",
      size: "250 ml · sıfır şeker",
      bundle: "Şimdi yılbaşı paketinde",
      soon: "Yakında",
      pre: "Ön sipariş",
      notify: "Haber ver",
      hint: "Kutuyu çevirmek için sürükle",
    },
    ground: {
      title: "Cezve için öğütülmüş",
      lead: "%100 Arabica, ağır demleme için un gibi ince öğütülmüş. Her biri 250 g.",
      buy: "Sepete ekle",
    },
    book: {
      title: "Hayalini Demle",
      sub: "Her şey bir fincan cesaretle başladı.",
      by: "Gizem Şalcıgil White · imzalı ilk baskı",
      lead: "Markanın ardındaki 17 yıllık hikâye: bir genç kadın, bir cezve ve kabul etmediği bir cümle. Elle çizilmiş bir kahve kamyonundan Times Meydanı'na ve dünyanın ilk buzlu Türk kahvesi kutusuna.",
      with: "Yanında bir kutu Bold Istanbul. Elma Yayınevi iş birliğiyle; İngilizcesi Brew Your Dream.",
      price: "$29.95",
      note: "Yılbaşı paketi · kitap + buzlu kahve",
      cta: "Paketi ön sipariş et",
      gift: "Ya da e-hediye kartı gönder",
    },
    bazaar: {
      title: "Turkish Bazaar",
      lead: "Fincanın etrafındaki sofra: el boyaması seramikler, mozaik lambalar ve Türkiye'de seçilmiş kahve takımları.",
      art: "Hasan Kale orijinalleri",
      artLead: "İstanbul'u her Bold Istanbul kutusunun üzerinde olan minyatür sanatçısının orijinal eserleri.",
    },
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
  { id: "bold-istanbul", name: "Bold Istanbul", note: { en: "Dark & rich", tr: "Koyu ve yoğun" }, city: { en: "Galata, the Maiden's Tower and the Bosphorus", tr: "Galata, Kız Kulesi ve Boğaz" }, wall: "fon/bold-istanbul-duvar.webp", c1: "#14285a", c2: "#2f6cc0", live: true },
  { id: "silky-mardin", name: "Silky Mardin", note: { en: "Milky & creamy", tr: "Sütlü ve kremsi" }, city: { en: "The stone arches of Mardin", tr: "Mardin'in taş kemerleri" }, wall: "fon/silky-mardin-duvar.webp", c1: "#0f4a63", c2: "#2f95bd" },
  { id: "piney-aegean", name: "Piney Aegean", note: { en: "Mastic gum & Aegean herbs", tr: "Damla sakızı ve Ege otları" }, city: { en: "İzmir's Clock Tower", tr: "İzmir Saat Kulesi" }, wall: "fon/piney-aegean-duvar.webp", c1: "#6a1f40", c2: "#d0628c" },
  { id: "minty-cappadocia", name: "Minty Cappadocia", note: { en: "Mint & cardamom", tr: "Nane ve kakule" }, city: { en: "The fairy chimneys of Cappadocia", tr: "Kapadokya peribacaları" }, wall: "fon/minty-cappadocia-duvar.webp", c1: "#5a430c", c2: "#d2a32e" },
  { id: "pistachio-zeugma", name: "Pistachio Zeugma", note: { en: "Mild pistachio", tr: "Hafif fıstık" }, city: { en: "The mosaics of Zeugma", tr: "Zeugma mozaikleri" }, wall: "fon/pistachio-zeugma-duvar.webp", c1: "#33461a", c2: "#86a83c" },
];

const GROUND = [
  { tex: "ext/img/pouch-bold-istanbul.webp", name: "Bold Istanbul", note: { en: "Traditional · strong & rich", tr: "Geleneksel · sert ve yoğun" }, price: "$21.99", handle: "bold-istanbul", c: "#8f1c22", c2: "#c2343b" },
  { tex: "ext/img/pouch-silky-mardin.webp", name: "Silky Mardin", note: { en: "Light & milky", tr: "Hafif ve sütlü" }, price: "$21.99", handle: "silky-mardin", c: "#a8461a", c2: "#df7a2c" },
  { tex: "ext/img/pouch-sweet-aegean.webp", name: "Piney Aegean", note: { en: "Mastic gum · slightly sweet", tr: "Damla sakızı · hafif tatlı" }, price: "$21.99", handle: "sweet-aegean", c: "#1d3a7c", c2: "#3a62b8" },
  { tex: "ext/img/pouch-pistachio-zeugma.webp", name: "Pistachio Zeugma", note: { en: "Pistachio · decaf", tr: "Fıstıklı · kafeinsiz" }, price: "$21.99", handle: "pistachio-zeugma", c: "#2f5f24", c2: "#5a9a3a" },
];

const BAZAAR = [
  { img: "authentic-turkish-coffee-set-with-colorful-tray", name: { en: "Turkish coffee set with colorful tray", tr: "Renkli tepsili Türk kahvesi takımı" }, price: "$120" },
  { img: "ceramic-mosaic-table-lamp-1", name: { en: "Ceramic mosaic table lamp", tr: "Seramik mozaik masa lambası" }, price: "$150" },
  { img: "yellow-handmade-bowl", name: { en: "Yellow bowl, hand-painted in Cappadocia", tr: "Kapadokya'da el boyaması sarı kase" }, price: "$45" },
  { img: "evil-eye-decor", name: { en: "Evil eye wall hanging", tr: "Nazar boncuklu duvar süsü" }, price: "$65" },
  { img: "turkish-coffee-lady-e-gift-card", name: { en: "E-gift card", tr: "E-hediye kartı" }, price: "$10+" },
];
const ART = [
  { img: "galata-dreams-miniature-framed-artwork-by-hasan-kale", name: { en: "Galata Dreams", tr: "Galata Düşleri" }, sub: { en: "Miniature, framed", tr: "Çerçeveli minyatür" }, price: "$650" },
  { img: "the-silent-harmony-original-oil-painting-by-hasan-kale", name: { en: "The Silent Harmony", tr: "Sessiz Ahenk" }, sub: { en: "Oil on canvas", tr: "Tuval üzerine yağlı boya" }, price: "$1,750" },
  { img: "hand-painted-turkish-coffee-cup-istanbul-nights-by-hasan-kale", name: { en: "Still Life of Time", tr: "Zamanın Natürmortu" }, sub: { en: "Oil on canvas", tr: "Tuval üzerine yağlı boya" }, price: "$2,750" },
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
      view.box = { w: Math.max(w, 0.42), h: hh, fit: opt.fit || (kind === "can" ? 1.42 : 1.2) };
      camera.position.set(0, hh * 0.62, 3);
      view.dist = 3;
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
    const card = el.closest("[data-hover]") || el;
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
      if (v.box) {
        const tn = 2 * Math.tan((v.camera.fov * Math.PI) / 360), asp = r.width / r.height;
        const d = Math.max((v.box.h * v.box.fit) / tn, (v.box.w * v.box.fit * 1.25) / (tn * asp));
        v.camera.position.set(0, v.box.h * 0.6, d * (1 - v.hover * 0.05));
        v.camera.lookAt(0, v.box.h * 0.5, 0);
      }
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
  function swap(view, kind, opt) {
    const go = () => {
      view.pivot.clear();
      view.pivot.add(build(kind, opt));
      view.vel = -0.26;
    };
    profiles || (kind !== "can" && kind !== "bundle") ? go() : (view.pending = go);
  }
  return { add, remove, swap };
})();


/* ------------------------------------------------------------------ sections */
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

function secDecade(L) {
  const d = L.decade, l = lang();
  const track = h("div", { class: "x-decade__track" },
    h("div", { class: "x-decade__intro" },
      h("p", { class: "x-decade__ten", "aria-hidden": "true" }, "10"),
      h("h2", { class: "x-decade__title" }, d.title[0], h("br"), h("em", {}, d.title[1])),
      h("p", { class: "x-decade__lead" }, d.lead)),
    DECADE.map((it, i) => h("figure", { class: `x-frame x-frame--${i % 3}` },
      h("div", { class: "x-frame__img" }, h("img", { src: U(it.img), alt: `${it.k[l]}, ${it.d[l]}`, loading: "lazy", decoding: "async" })),
      h("figcaption", {}, h("strong", {}, it.k[l]), h("span", {}, it.d[l])))),
    h("div", { class: "x-decade__end" },
      h("p", {}, d.end),
      h("a", { class: "x-btn x-btn--light", href: "#/magaza", "data-x-go": "x-shop" }, d.cta, arrow())));
  const pin = h("div", { class: "x-decade__pin" }, track, h("div", { class: "x-decade__bar", "aria-hidden": "true" }, h("i")));
  const sec = h("section", { class: "x-sec x-decade", id: "x-ten" }, pin);
  sec._layout = () => {
    if (reduce) return;
    const over = Math.max(0, track.scrollWidth - innerWidth);
    sec.style.height = `${innerHeight + over}px`;
    sec._over = over;
  };
  sec._scroll = () => {
    if (reduce || !sec._over) return;
    const r = sec.getBoundingClientRect();
    const p = Math.min(1, Math.max(0, -r.top / (r.height - innerHeight)));
    track.style.transform = `translate3d(${-p * sec._over}px,0,0)`;
    pin.style.setProperty("--p", p.toFixed(4));
  };
  return sec;
}

function secIced(L) {
  const s = L.iced, l = lang();
  const stage = h("div", { class: "x-show__stage", title: s.hint, "data-hover": "" });
  const wallA = h("div", { class: "x-show__wall" }), wallB = h("div", { class: "x-show__wall" });
  const name = h("h3", { class: "x-show__name" });
  const note = h("p", { class: "x-show__note" });
  const city = h("p", { class: "x-show__city" });
  const status = h("p", { class: "x-show__status" });
  const act = h("div", { class: "x-show__act" });
  const list = h("ul", { class: "x-show__list", role: "list" });
  const sec = h("section", { class: "x-sec x-show", id: "x-shop" },
    wallA, wallB,
    h("div", { class: "x-show__grid" },
      h("div", { class: "x-show__copy" },
        h("h2", { class: "x-show__title" }, s.title),
        h("p", { class: "x-show__lead" }, s.lead),
        h("div", { class: "x-show__flavor", "aria-live": "polite" }, name, note, city),
        status, act),
      stage,
      h("div", { class: "x-show__side" }, list, h("p", { class: "x-show__size" }, s.size))));
  let cur = -1, front = wallA, view = null;
  function pick(i) {
    if (i === cur) return;
    const p = ICED[i];
    cur = i;
    sec.style.setProperty("--c1", p.c1);
    sec.style.setProperty("--c2", p.c2);
    const back = front === wallA ? wallB : wallA;
    back.style.backgroundImage = `url("${U(p.wall)}")`;
    back.classList.add("is-on");
    front.classList.remove("is-on");
    front = back;
    name.textContent = p.name;
    note.textContent = p.note[l];
    city.textContent = p.city[l];
    status.textContent = p.live ? s.bundle : s.soon;
    act.replaceChildren(p.live
      ? h("a", { class: "x-btn x-btn--light", ...ext("pre-order-the-brew-your-dream") }, s.pre, arrow())
      : h("a", { class: "x-btn x-btn--ghost", href: "#/iletisim" }, s.notify));
    list.querySelectorAll("button").forEach((b, j) => b.setAttribute("aria-pressed", j === i));
    sec.classList.remove("is-swap"); void sec.offsetWidth; sec.classList.add("is-swap");
    if (view) Stage.swap(view, "can", { id: p.id });
  }
  ICED.forEach((p, i) => list.append(h("li", {}, h("button", { type: "button", style: `--sw:${p.c2}`, onclick: () => pick(i) }, h("span", { class: "x-show__dot", "aria-hidden": "true" }), p.name))));
  pick(0);
  sec._3d = () => { view = Stage.add(stage, "can", { id: ICED[cur].id, fit: 1.12, fov: 22 }); };
  return sec;
}

function secGround(L) {
  const g = L.ground, l = lang();
  const panels = GROUND.map((p) => {
    const stage = h("div", { class: "x-panel__stage" });
    const el = h("article", { class: "x-panel", style: `--c:${p.c};--c2:${p.c2}`, "data-hover": "" },
      stage,
      h("div", { class: "x-panel__info" },
        h("h3", {}, p.name),
        h("p", {}, p.note[l]),
        h("div", { class: "x-panel__row" },
          h("span", { class: "x-panel__price" }, p.price),
          h("a", { class: "x-btn x-btn--light x-btn--sm", ...ext(p.handle) }, g.buy, arrow()))));
    el._3d = () => Stage.add(stage, "pouch", { tex: p.tex, fit: 1.08 });
    return el;
  });
  const sec = h("section", { class: "x-sec x-ground", id: "x-ground" },
    h("header", { class: "x-ground__head" },
      h("h2", {}, g.title),
      h("p", {}, g.lead)),
    h("div", { class: "x-ground__row" }, panels));
  sec._3d = () => panels.forEach((p) => p._3d());
  return sec;
}

function secBook(L) {
  const b = L.book;
  const stage = h("div", { class: "x-book__stage", "data-hover": "" });
  const sec = h("section", { class: "x-sec x-book", id: "x-book" },
    h("div", { class: "x-book__inner" },
      stage,
      h("div", { class: "x-book__copy" },
        h("h2", { class: "x-book__title" }, b.title),
        h("p", { class: "x-book__sub" }, b.sub),
        h("p", { class: "x-book__by" }, b.by),
        h("p", { class: "x-book__lead" }, b.lead),
        h("p", { class: "x-book__with" }, b.with),
        h("div", { class: "x-book__buy" },
          h("strong", { class: "x-book__price" }, b.price, h("small", {}, b.note)),
          h("a", { class: "x-btn x-btn--light", ...ext("pre-order-the-brew-your-dream") }, b.cta, arrow())),
        h("a", { class: "x-link", ...ext("turkish-coffee-lady-e-gift-card") }, b.gift, arrow()))));
  sec._3d = () => Stage.add(stage, "bundle", { fov: 22, fit: 1.08 });
  return sec;
}

function tile(it, l, cls) {
  return h("a", { class: `x-tile ${cls || ""}`, ...ext(it.img) },
    h("div", { class: "x-tile__img" }, h("img", { src: U(`ext/img/${it.img}.webp`), alt: it.name[l], loading: "lazy", decoding: "async" })),
    h("div", { class: "x-tile__info" },
      h("h3", {}, it.name[l], it.sub ? h("small", {}, it.sub[l]) : null),
      h("span", { class: "x-tile__price" }, it.price)));
}

function secBazaar(L) {
  const z = L.bazaar, l = lang();
  return h("section", { class: "x-sec x-bazaar", id: "x-bazaar" },
    h("header", { class: "x-bazaar__head" },
      h("h2", {}, z.title),
      h("p", {}, z.lead)),
    h("div", { class: "x-bazaar__grid" }, BAZAAR.map((it, i) => tile(it, l, i === 0 ? "x-tile--hero" : ""))),
    h("div", { class: "x-art" },
      h("header", { class: "x-art__head" }, h("h2", {}, z.art), h("p", {}, z.artLead)),
      h("div", { class: "x-art__grid" }, ART.map((it) => tile(it, l, "x-tile--art")))));
}
/* ------------------------------------------------------------------ mount */
const state = { tab: "iced", lang: null, mounted: null };
let io;
function reveal(root) {
  io = io || new IntersectionObserver((es) => es.forEach((e) => e.isIntersecting && (e.target.classList.add("is-on"), io.unobserve(e.target))), { rootMargin: "0px 0px -8% 0px" });
  root.querySelectorAll(".x-fx").forEach((el) => io.observe(el));
}

let secsLive = [];
function mount() {
  const main = document.querySelector("main");
  const L = T[lang()];
  main.querySelectorAll(":scope > .x-sec").forEach((s) => { Stage.remove(s); s.remove(); });
  const secs = [secDecade(L), secIced(L), secGround(L), secBook(L), secBazaar(L)];
  secs.forEach((s) => s.querySelectorAll("h2, .x-tile, .x-panel, figure, .x-book__buy").forEach((el) => el.classList.add("x-fx")));
  main.append(...secs);
  secs.forEach((s) => s._3d && s._3d());
  secsLive = secs;
  layout();
  reveal(main);
  state.lang = lang();
  state.mounted = main;
}
function layout() { secsLive.forEach((s) => s._layout && s._layout()); onScroll(); }
function onScroll() { secsLive.forEach((s) => s._scroll && s._scroll()); }
addEventListener("resize", () => requestAnimationFrame(layout));
addEventListener("load", () => setTimeout(layout, 200));
document.addEventListener("load", (e) => { if (e.target.tagName === "IMG" && e.target.closest(".x-decade")) requestAnimationFrame(layout); }, true);
let scRaf = 0;
addEventListener("scroll", () => { if (!scRaf) scRaf = requestAnimationFrame(() => { scRaf = 0; onScroll(); }); }, { passive: true });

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
    if (state.mounted !== main || !main.querySelector(":scope > #x-shop") || state.lang !== lang()) mount();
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
const LIGHT = ".tcl-film";
let hdrRaf = 0;
function hdr() {
  hdrRaf = 0;
  const el = document.elementFromPoint(innerWidth / 2, 96);
  document.documentElement.classList.toggle("x-hdr-light", !!(el && el.closest(LIGHT)));
}
addEventListener("scroll", () => { if (!hdrRaf) hdrRaf = requestAnimationFrame(hdr); }, { passive: true });
