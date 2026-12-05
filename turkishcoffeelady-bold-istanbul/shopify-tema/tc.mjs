import { themeCheckRun } from "@shopify/theme-check-node";
const out = process.argv[2];
const { offenses } = await themeCheckRun(out, undefined, (m) => {});
const sev = ["error", "warning", "info"];
const by = {};
for (const o of offenses) { const k = `${sev[o.severity]} ${o.check}`; (by[k] ||= []).push(`${o.uri.split("/out/")[1]}:${o.start?.line ?? ""} ${o.message.slice(0, 140)}`); }
for (const [k, v] of Object.entries(by).sort()) { console.log(`${k} (${v.length})`); v.slice(0, 4).forEach((x) => console.log("   ", x)); }
console.log("total", offenses.length);
