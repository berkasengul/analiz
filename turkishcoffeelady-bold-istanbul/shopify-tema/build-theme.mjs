// Packs the static Bold Istanbul site into an Online Store theme.
// Theme assets/ is flat, so every file gets a flat name (dir__sub__file.ext) and every
// reference to it in JS and CSS is rewritten. Videos cannot live in theme assets: they
// come from Content → Files via theme settings (window.__TV).
import * as acorn from "acorn";
import * as walk from "acorn-walk";
import MagicString from "magic-string";
import fs from "fs";
import path from "path";

const SITE = process.env.SITE || path.resolve(path.dirname(new URL(import.meta.url).pathname), "../site");
const HERE = path.dirname(new URL(import.meta.url).pathname);
const OUT = process.argv[2] || path.join(HERE, "out");
const SKEL = path.join(HERE, "skeleton");

const SKIP = [
  /^baslat\.bat$/, /^sunucu\.py$/, /^_headers$/, /^robots\.txt$/, /^index\.html$/,
  /\.mp4$/, /\.txt$/, /^fonts\/g\/fonts\.css$/, /\.hdr$/,
  /^product\/photos\/(back|side|back-angle)\./,
];
const VIDEO = {
  "film/open/acilis-m9.mp4": "m9",
  "film/open/acilis-v8-1920.mp4": "v8",
  "film/bir-fincan-cesaret.mp4": "film",
  "film/loop.mp4": "loop",
};
const DOC_DIRS = /^(\.\/)?(film|ext|fon|sahne|cut|brand|foto|product|fonts|vendor|assets)\//;
const HDR = fs.readFileSync(path.join(SITE, "assets/potsdamer_platz_0.256k-Nbnl77fg.hdr"));
const HDR_URL = "data:application/octet-stream;base64," + HDR.toString("base64");

const flat = (rel) => (rel.startsWith("assets/") ? rel.slice(7) : rel.replace(/\//g, "__"));

function list(dir, base = "") {
  const out = [];
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const rel = base ? `${base}/${e.name}` : e.name;
    if (e.isDirectory()) out.push(...list(path.join(dir, e.name), rel));
    else out.push(rel);
  }
  return out;
}

const files = list(SITE).filter((f) => !SKIP.some((r) => r.test(f)));
const seen = new Map();
for (const f of files) {
  const n = flat(f);
  if (seen.has(n)) throw new Error(`flat name clash: ${f} vs ${seen.get(n)}`);
  seen.set(n, f);
}

const problems = [];
// document-relative path (relative to the site root) → JS expression
function docExpr(p, from) {
  const rel = p.replace(/^\.\//, "");
  if (VIDEO[rel]) return `(window.__TV&&window.__TV.${VIDEO[rel]}||"")`;
  if (rel.endsWith(".hdr")) return JSON.stringify(HDR_URL);
  if (rel.startsWith("assets/labels/")) return null; // import.meta.glob keys, not URLs
  const n = flat(rel);
  if (!seen.has(n)) problems.push(`${from}: missing ${rel}`);
  return `(window.__TA+${JSON.stringify(n)})`;
}
// module-relative path → "./flat"
function modRel(p, fileRel) {
  if (/^(data:|https?:|\/\/)/.test(p) || p.endsWith("/")) return null;
  const abs = path.posix.normalize(path.posix.join(path.posix.dirname(fileRel), p));
  if (abs.endsWith(".hdr")) return HDR_URL;
  const n = flat(abs);
  if (!seen.has(n)) problems.push(`${fileRel}: missing module ref ${abs}`);
  return "./" + n;
}

function rewriteJS(src, fileRel) {
  const ast = acorn.parse(src, { ecmaVersion: "latest", sourceType: "module" });
  const ms = new MagicString(src);
  const done = new Set();
  const setLit = (node, val) => { ms.overwrite(node.start, node.end, JSON.stringify(val)); done.add(node); };
  const isMetaUrl = (n) => n && n.type === "MemberExpression" && n.object.type === "MetaProperty" && n.property.name === "url";

  walk.full(ast, (n) => {
    const src = n.source;
    if ((n.type === "ImportDeclaration" || n.type === "ExportAllDeclaration" || n.type === "ExportNamedDeclaration" || n.type === "ImportExpression") && src && src.type === "Literal") {
      if (/^\.\.?\//.test(src.value)) setLit(src, modRel(src.value, fileRel)); else done.add(src);
    }
    if (n.type === "NewExpression" && n.callee.name === "URL" && n.arguments.length === 2 && isMetaUrl(n.arguments[1]) && n.arguments[0].type === "Literal") {
      const r = modRel(n.arguments[0].value, fileRel);
      if (r) setLit(n.arguments[0], r);
    }
  });

  walk.ancestor(ast, {
    Literal(n, _s, anc) {
      if (done.has(n) || typeof n.value !== "string") return;
      const parent = anc[anc.length - 2];
      if (parent && parent.type === "Property" && parent.key === n && !parent.computed) return;
      if (n.value === "./" && fileRel.startsWith("assets/")) { ms.overwrite(n.start, n.end, '""'); return; }
      if (!DOC_DIRS.test(n.value)) return;
      const e = docExpr(n.value, fileRel);
      if (e) ms.overwrite(n.start, n.end, e);
    },
    TemplateLiteral(n, _s, anc) {
      const parent = anc[anc.length - 2];
      if (parent && parent.type === "TaggedTemplateExpression") return;
      n.quasis.forEach((q, i) => {
        // `./${x}` where x is now an absolute asset URL
        if (i === 0 && q.value.raw === "./" && n.quasis.length > 1 && fileRel.startsWith("assets/")) { ms.overwrite(q.start, q.end, ""); return; }
        if (!DOC_DIRS.test(q.value.raw) || /^(\.\/)?assets\/labels\//.test(q.value.raw)) return; // glob keys stay
        if (i !== 0) { problems.push(`${fileRel}: path in non-first template part: ${q.value.raw}`); return; }
        const raw = q.value.raw;
        const m = raw.match(/^(\.\/)?((?:[\w.-]+\/)+)/);
        const prefix = m[2].replace(/\//g, "__");
        ms.overwrite(q.start, q.start + m[0].length, "${window.__TA}" + (prefix.startsWith("assets__") ? prefix.slice(8) : prefix));
      });
    },
  });
  return ms.toString();
}

function rewriteCSS(src, fileRel) {
  return src.replace(/url\(\s*(['"]?)([^'")]+)\1\s*\)/g, (all, q, u) => {
    if (/^(data:|https?:|\/\/|#|%23)/.test(u)) return all;
    const abs = path.posix.normalize(path.posix.join(path.posix.dirname(fileRel), u.split(/[?#]/)[0]));
    const n = flat(abs);
    if (!seen.has(n)) problems.push(`${fileRel}: css missing ${abs}`);
    return `url("${n}")`;
  });
}

fs.rmSync(OUT, { recursive: true, force: true });
fs.cpSync(SKEL, OUT, { recursive: true });
fs.mkdirSync(path.join(OUT, "assets"), { recursive: true });

const licences = list(path.join(SITE, "fonts")).filter((f) => f.endsWith(".txt"))
  .map((f) => `/* ${f}\n${fs.readFileSync(path.join(SITE, "fonts", f), "utf8").replace(/\*\//g, "* /")}\n*/`).join("\n");

for (const f of files) {
  const from = path.join(SITE, f), to = path.join(OUT, "assets", flat(f));
  if (f.endsWith(".js")) fs.writeFileSync(to, rewriteJS(fs.readFileSync(from, "utf8"), f));
  else if (f.endsWith(".css")) {
    let css = rewriteCSS(fs.readFileSync(from, "utf8"), f);
    if (f === "fonts/c/fonts.css") css = licences + "\n" + css;
    fs.writeFileSync(to, css);
  } else fs.copyFileSync(from, to);
}

// product redirects: every variant id the site's own catalogue sells (theme.liquid checks a product against it)
const ext = fs.readFileSync(path.join(SITE, "ext/tcl-ext.js"), "utf8");
const cat = ext.slice(ext.indexOf("const CATALOG = ["), ext.indexOf("const BY = "));
const known = [...new Set(cat.match(/\b\d{13,15}\b/g))];
if (known.length < 10) problems.push(`only ${known.length} catalogue variant ids found`);
const lay = path.join(OUT, "layout/theme.liquid");
fs.writeFileSync(lay, fs.readFileSync(lay, "utf8").replace("__KNOWN__", "," + known.join(",") + ","));
console.log("catalogue variants", known.length);

if (problems.length) { console.log("PROBLEMS:\n" + problems.join("\n")); process.exitCode = 1; }
console.log("files", files.length, "→", OUT);
