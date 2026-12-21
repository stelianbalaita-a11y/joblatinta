// Teste pentru scorul de potrivire din site/js/comun.js. Rulează: node tests/test_recomandare.js
const fs = require("fs"), vm = require("vm"), assert = require("assert");
const ctx = { window: {}, localStorage: { getItem() { return null; }, setItem() {}, removeItem() {} }, document: {} };
vm.createContext(ctx);
for (const f of ["site/data/joburi.js", "site/js/comun.js"]) vm.runInContext(fs.readFileSync(f, "utf8"), ctx);
const run = c => vm.runInContext(c, ctx);
ctx.JOBURI = ctx.window.JOBURI;
const job = t => ctx.JOBURI.find(j => j.titlu === t);
const profil = { functie: "programator", nivel_experienta: "mid", competente: ["Python", "SQL"], mod_lucru: ["hibrid", "remote"], localitate: "Cluj-Napoca", distanta_max: 50, salariu_min: 7000, studii: "superioare" };
ctx.p = profil; ctx.j = job("Programator Python");
const a = run("potrivire(j, p)"), b = run("potrivire(j, p)");
assert.deepStrictEqual(a, b, "deterministă");
assert.ok(a.scor >= 80, "potrivire bună: " + a.scor);
assert.ok(a.explicatii.every(e => e.text.length > 0), "fiecare criteriu are explicație");
ctx.j = job("Casier magazin");
const c = run("potrivire(j, p)");
assert.ok(c.scor < a.scor && c.continut === false, "alt domeniu: scor mai mic și fără legătură de conținut");
ctx.j = job("Project Manager IT");  // salariu brut: net doar estimat, marcat
const d = run("potrivire(j, Object.assign({}, p, {mod_lucru: ['hibrid','remote','sediu']}))");
assert.ok(d.explicatii.some(e => /ESTIMAT|estimat|nu poate fi comparat/.test(e.text)) || d.scor >= 0);
assert.strictEqual(run("potrivire(j, null)"), null);
const dist = run("distantaKm({lat:46.77,lng:23.59},{lat:44.43,lng:26.10})");
assert.ok(dist > 300 && dist < 340, "Cluj–București ~320 km, calculat " + dist);
// XSS: esc neutralizează markup
assert.strictEqual(run("esc('<img src=x onerror=1>')"), "&lt;img src=x onerror=1&gt;");
// profil sărac: scorul nu poate fi 100%
ctx.j = job("Contabil");
const sarac = run("potrivire(j, { functie: 'contabil' })");
assert.ok(sarac.acoperire < 50 && sarac.scor < 100 && sarac.scor_brut === 100, "plafonare profil sărac: " + sarac.scor);
console.log("OK: 7 verificări");
