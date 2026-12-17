// Funcții comune: formatare, profil salvat local, calculul potrivirii.
// Totul rulează în browser. Nicio dată a utilizatorului nu pleacă de pe dispozitiv.

const ETICHETE = {
  mod_lucru: { remote: "Remote", hibrid: "Hibrid", sediu: "La sediu" },
  norma: { full_time: "Full-time", part_time: "Part-time", colaborare: "Colaborare" },
  tip_contract: {
    cim_nedeterminat: "Contract pe perioadă nedeterminată",
    cim_determinat: "Contract pe perioadă determinată",
    pfa_colaborare: "PFA / colaborare",
    internship: "Internship", sezonier: "Sezonier"
  },
  nivel_experienta: {
    fara_experienta: "Fără experiență", junior: "Junior", mid: "Mid",
    senior: "Senior", lead: "Lead", management: "Management"
  },
  perioada: { ora: "oră", zi: "zi", luna: "lună", an: "an" }
};
const NIVELURI = ["fara_experienta", "junior", "mid", "senior", "lead", "management"];

function eticheta(grup, valoare) {
  if (valoare === null || valoare === undefined) return "Nespecificat în anunț";
  return (ETICHETE[grup] && ETICHETE[grup][valoare]) || valoare;
}

function esc(text) {
  return String(text ?? "").replace(/[&<>"']/g, c => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[c]));
}

function numar(n) { return n.toLocaleString("ro-RO"); }

// Afișează salariul exact cum e în anunț. Nu convertește brut↔net (R3).
function textSalariu(s) {
  if (!s) return { text: "Salariu nepublicat", nota: null };
  if (s.negociabil) return { text: "Salariu negociabil", nota: null };
  let suma;
  if (s.min && s.max) suma = `${numar(s.min)}–${numar(s.max)}`;
  else if (s.min) suma = `de la ${numar(s.min)}`;
  else suma = `până la ${numar(s.max)}`;
  const moneda = s.moneda === "RON" ? "lei" : s.moneda;
  const tip = { net: "net", brut: "brut", necunoscut: "" }[s.tip];
  const text = `${suma} ${moneda}${tip ? " " + tip : ""} / ${eticheta("perioada", s.perioada)}`;
  const nota = s.tip === "necunoscut" ? "Net/brut nespecificat" : (s.estimat ? "Estimat" : null);
  return { text, nota };
}

function locatie(j) {
  if (j.tara === "UE") return "Internațional (UE)";
  return [j.localitate, j.judet && j.judet !== j.localitate ? "jud. " + j.judet : null]
    .filter(Boolean).join(", ") || "Locație nespecificată";
}

function dataRo(iso) {
  if (!iso) return "nespecificată";
  return new Date(iso + "T00:00:00").toLocaleDateString("ro-RO", { day: "numeric", month: "long", year: "numeric" });
}

// ---------- profil (localStorage) ----------
const CHEIE_PROFIL = "joblatinta.profil";
const CHEIE_SALVATE = "joblatinta.salvate";

function citesteProfil() {
  try { return JSON.parse(localStorage.getItem(CHEIE_PROFIL)); } catch { return null; }
}
function scrieProfil(p) { localStorage.setItem(CHEIE_PROFIL, JSON.stringify(p)); }
function stergeProfil() { localStorage.removeItem(CHEIE_PROFIL); localStorage.removeItem(CHEIE_SALVATE); }

function citesteSalvate() {
  try { return JSON.parse(localStorage.getItem(CHEIE_SALVATE)) || []; } catch { return []; }
}
function comutaSalvat(id) {
  const s = new Set(citesteSalvate());
  s.has(id) ? s.delete(id) : s.add(id);
  localStorage.setItem(CHEIE_SALVATE, JSON.stringify([...s]));
  return s.has(id);
}

// ---------- potrivire ----------
// Scor 0–100 + explicații generate DOAR din câmpurile prezente în anunț.
// Nu e evaluare AI. Este o comparație simplă, explicabilă, între profil și anunț.
function potrivire(job, p) {
  if (!p) return null;
  const exp = [];
  let puncte = 0, maxim = 0;

  // competențe (40)
  if (p.competente && p.competente.length) {
    maxim += 40;
    const ale_mele = p.competente.map(c => c.toLowerCase());
    const comune = job.competente.filter(c => ale_mele.some(m => c.toLowerCase().includes(m) || m.includes(c.toLowerCase())));
    if (job.competente.length) {
      puncte += 40 * comune.length / job.competente.length;
      if (comune.length) exp.push({ ok: true, text: `Ai ${comune.length} din ${job.competente.length} competențe cerute: ${comune.join(", ")}` });
      else exp.push({ ok: false, text: `Nu ai indicat competențele cerute: ${job.competente.join(", ")}` });
    }
  }

  // mod de lucru și locație (25)
  if (p.mod_lucru && p.mod_lucru.length) {
    maxim += 25;
    if (p.mod_lucru.includes(job.mod_lucru)) {
      if (job.mod_lucru === "remote") { puncte += 25; exp.push({ ok: true, text: "Remote, cum ai cerut" }); }
      else if (!p.judet || p.judet === job.judet || p.relocare) {
        puncte += 25;
        exp.push({ ok: true, text: `${eticheta("mod_lucru", job.mod_lucru)}, în ${locatie(job)}` });
      } else {
        exp.push({ ok: false, text: `Este în ${locatie(job)}, iar tu cauți în jud. ${p.judet} fără relocare` });
      }
    } else {
      exp.push({ ok: false, text: `Modul de lucru e „${eticheta("mod_lucru", job.mod_lucru)}”, diferit de ce ai ales` });
    }
  }

  // salariu (20): doar dacă anunțul e în RON, net, lunar
  if (p.salariu_min) {
    maxim += 20;
    const s = job.salariu;
    if (!s || s.negociabil) {
      puncte += 10;
      exp.push({ ok: null, text: s ? "Salariul e negociabil" : "Salariul nu este publicat" });
    } else if (s.moneda === "RON" && s.perioada === "luna" && s.tip === "net") {
      const sus = s.max || s.min;
      if (sus >= p.salariu_min) { puncte += 20; exp.push({ ok: true, text: `Salariul ajunge la ${numar(sus)} lei net, peste minimul tău de ${numar(p.salariu_min)}` }); }
      else exp.push({ ok: false, text: `Salariul maxim (${numar(sus)} lei net) e sub minimul tău` });
    } else {
      puncte += 10;
      const motiv = s.tip === "brut" ? "e exprimat brut" : s.tip === "necunoscut" ? "nu se știe dacă e net sau brut" : "nu e lunar, în lei";
      exp.push({ ok: null, text: `Salariul ${motiv}, deci nu îl comparăm direct cu minimul tău net` });
    }
  }

  // experiență (15)
  if (p.nivel_experienta && job.nivel_experienta) {
    maxim += 15;
    const dif = NIVELURI.indexOf(job.nivel_experienta) - NIVELURI.indexOf(p.nivel_experienta);
    if (dif <= 0) { puncte += 15; exp.push({ ok: true, text: `Nivel cerut: ${eticheta("nivel_experienta", job.nivel_experienta)}, potrivit cu experiența ta` }); }
    else if (dif === 1) { puncte += 7; exp.push({ ok: null, text: `Cere nivel ${eticheta("nivel_experienta", job.nivel_experienta)}, cu un pas peste al tău` }); }
    else exp.push({ ok: false, text: `Cere nivel ${eticheta("nivel_experienta", job.nivel_experienta)}` });
  }

  if (!maxim) return null;
  return { scor: Math.round(100 * puncte / maxim), explicatii: exp };
}

function bannerDemo() {
  if (!(window.JOBURI || []).some(j => j.demo)) return;
  const b = document.createElement("div");
  b.className = "banner-demo";
  b.setAttribute("role", "note");
  b.textContent = "Versiune de test: anunțurile afișate sunt exemple fictive, nu locuri de muncă reale.";
  document.body.prepend(b);
}
