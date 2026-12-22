// Check the dashboard's translations: both languages define the same keys, every t("...") call in
// app.js uses a key that exists, and placeholders like {n} match between languages.
// Usage: node scripts/check_i18n.mjs
import { readFileSync } from "node:fs";

const src = readFileSync(new URL("../web/public/app.js", import.meta.url), "utf8");
const start = src.indexOf("const STRINGS = {");
const end = src.indexOf("\n};", start);
if (start < 0 || end < 0) throw new Error("STRINGS table not found in app.js");
// The table is a plain object literal of strings, so it can be evaluated on its own.
const STRINGS = Function(`return ${src.slice(start + "const STRINGS = ".length, end + 2)}`)();

const problems = [];
const langs = Object.keys(STRINGS);
const keys = new Set(langs.flatMap((l) => Object.keys(STRINGS[l])));
const vars = (s) => [...s.matchAll(/\{(\w+)\}/g)].map((m) => m[1]).sort().join(",");

// Greek translations of text the API already sends in English (area names, flag descriptions).
const GREEK_ONLY = ["area.", "flagdesc."];

for (const key of keys) {
  for (const l of langs) {
    if (key in STRINGS[l] || (l === "en" && GREEK_ONLY.some((p) => key.startsWith(p)))) continue;
    problems.push(`"${key}" is missing in ${l}`);
  }
  const [a, b] = langs.map((l) => STRINGS[l][key]).filter(Boolean);
  if (a && b && vars(a) !== vars(b)) problems.push(`"${key}" uses different placeholders: {${vars(a)}} vs {${vars(b)}}`);
}
const html = readFileSync(new URL("../web/public/index.html", import.meta.url), "utf8");
const used = [
  ...[...src.matchAll(/\bt\("([\w.]+)"/g)].map((m) => m[1]),
  ...[...html.matchAll(/data-i18n(?:-[\w-]+)?="([\w.]+)"/g)].map((m) => m[1]),
];
for (const key of new Set(used)) if (!keys.has(key)) problems.push(`"${key}" is used but not defined`);

problems.forEach((p) => console.log(p));
console.log(problems.length ? `${problems.length} problem(s)` : `translations ok: ${keys.size} keys in ${langs.join(", ")}`);
process.exit(problems.length ? 1 : 0);
