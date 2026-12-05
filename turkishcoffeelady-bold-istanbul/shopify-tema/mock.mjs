// Mock storefront: renders the theme's Liquid with fake store data and serves assets
// like Shopify's CDN (flat /cdn/shop/t/1/assets/). For local QA only.
import { Liquid, Tag } from "liquidjs";
import http from "http"; import fs from "fs"; import path from "path";
const OUT = process.argv[2], PORT = +process.argv[3] || 8830;
const SITE = "/home/user/analiz/turkishcoffeelady-bold-istanbul/site";
const products = [
  { id: 1, handle: "brew-your-dream-holiday-bundle", title: "Brew Your Dream", variants: [{ id: 51180079972592, price: 2995, available: true }] },
  { id: 2, handle: "duo-gift-set", title: "Duo", variants: [{ id: 51259729248496, price: 3900, available: true }] },
  { id: 3, handle: "bold-istanbul-iced-turkish-coffee", title: "Can", variants: [{ id: 99999, price: 499, available: true }] },
];
const settings = { seo_description: "Bold Istanbul iced Turkish coffee.", video_m9_url: `http://localhost:${PORT}/film/open/acilis-m9.mp4`, video_v8_url: `http://localhost:${PORT}/film/open/acilis-v8-1920.mp4`, video_film_url: `http://localhost:${PORT}/film/bir-fincan-cesaret.mp4`, video_loop_url: `http://localhost:${PORT}/film/loop.mp4`, can_product: process.env.CAN ? { id: 3, selected_or_first_available_variant: products[2].variants[0] } : null };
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
    if (p.startsWith("/film/")) return file(res, path.join(SITE, p), req);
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
