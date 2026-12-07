// Mock storefront: renders the theme's Liquid with fake store data and serves assets
// like Shopify's CDN (flat /cdn/shop/t/1/assets/). For local QA only.
import { Liquid, Tag } from "liquidjs";
import http from "http"; import fs from "fs"; import path from "path";
const OUT = process.argv[2], PORT = +process.argv[3] || 8830;
const SITE = "/home/user/analiz/turkishcoffeelady-bold-istanbul/site";
const img = (src, w, h) => ({ src, width: w, height: h, media_type: "image" });
const mf = (o) => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, { value: v }]));
const products = [
  { id: 1, handle: "brew-your-dream-holiday-bundle", title: "Brew Your Dream", variants: [{ id: 51180079972592, price: 2995, available: true }] },
  { id: 2, handle: "duo-gift-set", title: "Duo", variants: [{ id: 51259729248496, price: 3900, available: true }] },
  { id: 3, handle: "bold-istanbul-iced-turkish-coffee", title: "Can", variants: [{ id: 99999, price: 499, available: true }] },
];
// every variant the site's own catalogue sells, as live store products (GONE=id,id drops some)
{ const ext = fs.readFileSync(path.join(SITE, "ext/tcl-ext.js"), "utf8"); const cat = ext.slice(ext.indexOf("const CATALOG = ["), ext.indexOf("const BY = "));
  const gone = String(process.env.GONE || "").split(",");
  for (const id of new Set(cat.match(/\b\d{13,15}\b/g))) if (!products.some((p) => p.variants.some((v) => String(v.id) === id)) && !gone.includes(id))
    products.push({ id: +id, handle: "known-" + id, title: "Known", variants: [{ id: +id, price: 1000, available: true, title: "Default Title" }] }); }
if (process.env.GONE) products.splice(0, products.length, ...products.filter((p) => !p.variants.some((v) => process.env.GONE.split(",").includes(String(v.id)))));
// TEST=1: products a store owner adds in Shopify (tag "site" and/or 3D metafields)
if (process.env.TEST) products.push(
  { id: 10, handle: "minty-cappadocia-can", title: "Minty Cappadocia Can", type: "Iced coffee", tags: ["site"], collections: [{ handle: "iced" }],
    description: "<p>Cold Turkish coffee with mint &amp; cardamom.</p><p>Second line.</p>", featured_image: img("/ext/img/can-minty-cappadocia.webp", 916, 2400),
    variants: [{ id: 70000000000001, price: 549, available: true, title: "Default Title" }],
    metafields: { custom: mf({ tcl_shape: "kutu", tcl_label: img("/mockimg/wrap-test.jpg", 2280, 2000), tcl_group: "buzlu", tcl_subtitle: "Naneli · 250 ml" }) } },
  { id: 11, handle: "piney-aegean-500g", title: "Piney Aegean 500 g", tags: ["Site"], description: "Pine-scented roast.",
    variants: [{ id: 70000000000002, price: 1800, available: true, title: "250 g" }, { id: 70000000000003, price: 3200, available: true, title: "500 g" }],
    metafields: { custom: mf({ tcl_shape: "paket", tcl_label: img("/ext/img/3d/pouch-piney-aegean.webp", 1024, 2509), tcl_label_back: img("/ext/img/3d/pouch-piney-aegean-back.webp", 1024, 2509), tcl_color: "#2f6b4f" }) } },
  { id: 12, handle: "still-life-print", title: "Still Life Print", tags: [], description: "Giclée print.",
    variants: [{ id: 70000000000004, price: 9500, available: true, title: "Default Title" }],
    metafields: { custom: mf({ tcl_shape: "tablo", tcl_label: img("/ext/img/3d/art-still.webp", 1024, 1024), tcl_group: "sanat" }) } },
  { id: 13, handle: "yellow-bowl-large", title: "Large Yellow Bowl", tags: ["site"], description: "Hand-made in Kütahya.", featured_image: img("/ext/img/yellow-handmade-bowl.webp", 938, 1000),
    variants: [{ id: 70000000000005, price: 4200, available: true, title: "Default Title" }], metafields: { custom: {} } },
  { id: 14, handle: "sold-out-cup", title: "Sold Out Cup", tags: ["site"], description: "Gone for now.", featured_image: img("/ext/img/3d/cup.webp", 1024, 1024),
    variants: [{ id: 70000000000006, price: 2500, available: false, title: "Default Title" }], metafields: { custom: {} } },
  { id: 15, handle: "pistachio-baklava", title: "Pistachio Baklava", tags: ["cafe"], description: "Café item.", featured_image: img("/ext/img/yellow-handmade-bowl.webp", 938, 1000),
    variants: [{ id: 70000000000007, price: 650, available: true, title: "Default Title" }], metafields: { custom: {} } },
);
const NV = (process.env.NOVID || "").split(",");
const settings = { seo_description: "Bold Istanbul iced Turkish coffee.", video_m9_url: `http://localhost:${PORT}/film/open/acilis-m9.mp4`, video_v8_url: `http://localhost:${PORT}/film/open/acilis-v8-1920.mp4`, video_film_url: `http://localhost:${PORT}/film/bir-fincan-cesaret.mp4`, video_loop_url: `http://localhost:${PORT}/film/loop.mp4`, can_product: process.env.CAN ? { id: 3, selected_or_first_available_variant: products[2].variants[0] } : null };
for (const k of NV) if (k) settings[`video_${k}_url`] = "";
settings.video_film_youtube = "https://www.youtube.com/watch?v=zXI4Pu0NAJY&t=1245s"; settings.video_film2_youtube = "https://youtu.be/o63oOu4L7rc";
const base = { shop: { name: "Turkish Coffee Lady", policies: [{ url: "/policies/privacy-policy", title: "Privacy" }] }, settings, routes: { root_url: "/", cart_url: "/cart", search_url: "/search", all_products_collection_url: "/collections/all" }, request: { locale: { iso_code: "en" } }, canonical_url: "http://x/", page_title: "Turkish Coffee Lady", cart: { currency: { iso_code: "USD" }, item_count: 0 }, collections: { all: { products } }, content_for_header: "<script>window.Shopify={routes:{root:'/'}}</script>" };
const eng = new Liquid({ root: [path.join(OUT, "templates"), path.join(OUT, "layout"), path.join(OUT, "snippets")], extname: ".liquid", strictFilters: false, globals: base });
const block = (name) => class extends Tag {
  constructor(t, rem, l) { super(t, rem, l); this.tpls = []; let tk;
    while ((tk = rem.shift())) { if (tk.name === "end" + name) return; this.tpls.push(l.parser.parseToken(tk, rem)); } }
  *render(ctx, emitter) { yield this.liquid.renderer.renderTemplates(this.tpls, ctx, emitter); }
};
eng.registerTag("paginate", block("paginate")); eng.registerTag("form", block("form"));
eng.registerTag("layout", class extends Tag { render() {} });
eng.registerFilter("asset_url", (n) => `http://localhost:${PORT}/cdn/shop/t/1/assets/${n}?v=123`);
eng.registerFilter("json", (v) => JSON.stringify(v ?? null));
eng.registerFilter("image_url", (f) => `//localhost:${PORT}${typeof f === "string" ? f : f && f.src}`);
eng.registerFilter("prepend", (v, a) => (a === "https:" && String(v).startsWith("//localhost") ? "http:" + v : a + v));
eng.registerFilter("money", (c) => "$" + (c / 100).toFixed(2));
async function page(tpl, extra) {
  const ctx = { ...base, ...extra, template: { name: tpl } };
  ctx.content_for_layout = await eng.renderFile(tpl, ctx);
  return eng.renderFile("theme", ctx);
}
const types = { ".js": "text/javascript", ".css": "text/css", ".webp": "image/webp", ".png": "image/png", ".jpg": "image/jpeg", ".svg": "image/svg+xml", ".woff2": "font/woff2", ".ttf": "font/ttf", ".json": "application/json", ".mp4": "video/mp4" };
function file(res, f, req) {
  if (!fs.existsSync(f)) { res.writeHead(404); return res.end("nf"); }
  const st = fs.statSync(f), t = types[path.extname(f)] || "application/octet-stream", r = req.headers.range;
  if (r) { const [a, b] = r.replace("bytes=", "").split("-"); const s = +a, e = b ? +b : st.size - 1;
    res.writeHead(206, { "Content-Type": t, "Content-Range": `bytes ${s}-${e}/${st.size}`, "Accept-Ranges": "bytes", "Content-Length": e - s + 1 }); return fs.createReadStream(f, { start: s, end: e }).pipe(res); }
  res.writeHead(200, { "Content-Type": t, "Content-Length": st.size, "Accept-Ranges": "bytes" }); fs.createReadStream(f).pipe(res);
}
http.createServer(async (req, res) => {
  const u = new URL(req.url, "http://x"); const p = decodeURIComponent(u.pathname);
  try {
    if (p.startsWith("/cdn/shop/t/1/assets/")) return file(res, path.join(OUT, "assets", path.basename(p)), req);
    if (p.startsWith("/film/") || p.startsWith("/ext/")) return file(res, path.join(SITE, path.normalize(p)), req);
    if (p.startsWith("/mockimg/")) return file(res, path.join(process.env.MOCKIMG || "", path.basename(p)), req);
    let html;
    if (p === "/") html = await page("index", {});
    else if (p.startsWith("/products/")) { const h = p.split("/")[2]; html = await page("product", { product: products.find((x) => x.handle === h) || { handle: h, variants: [] } }); }
    else if (p.startsWith("/collections/")) html = await page("collection", { collection: { handle: p.split("/")[2], title: "C", products } });
    else if (p.startsWith("/pages/")) html = await page("page", { page: { handle: p.split("/")[2], title: "Page", content: "<p>Hello</p>" } });
    else if (p === "/cart") html = await page("cart", {});
    else if (p.startsWith("/cart/")) { res.writeHead(200, { "Content-Type": "text/plain" }); return res.end("CHECKOUT " + p); }
    else html = await page("404", {});
    res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" }); res.end(html);
  } catch (e) { res.writeHead(500); res.end(String(e.stack)); }
}).listen(PORT, () => console.log("mock on", PORT));
