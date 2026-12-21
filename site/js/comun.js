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
  if (s.min && s.max) suma = s.min === s.max ? numar(s.min) : `${numar(s.min)}–${numar(s.max)}`;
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
// Scor 0–100 + explicații generate DOAR din câmpurile prezente în anunț. Nu e evaluare AI:
// e o comparație simplă, deterministă și explicabilă între profil și anunț (aceeași intrare, același rezultat).
const STUDII = ["gimnaziu", "profesionala", "liceu", "postliceala", "superioare", "master"];
const PONDERI = { competente: 30, locatie: 20, salariu: 20, experienta: 15, functie: 5, contract: 5, studii: 5 };

function distantaKm(a, b) {
  const R = 6371, r = x => x * Math.PI / 180;
  const dLat = r(b.lat - a.lat), dLng = r(b.lng - a.lng);
  const h = Math.sin(dLat / 2) ** 2 + Math.cos(r(a.lat)) * Math.cos(r(b.lat)) * Math.sin(dLng / 2) ** 2;
  return Math.round(2 * R * Math.asin(Math.sqrt(h)));
}
function localitateProfil(p) {
  if (!p || !p.localitate) return null;
  return ((window.CONFIG && window.CONFIG.localitati) || []).find(l => l.nume === p.localitate) || null;
}
const norm = t => String(t ?? "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();

function potrivire(job, p) {
  if (!p) return null;
  const exp = []; let puncte = 0, maxim = 0, semnalContinut = null; // semnalContinut: true dacă titlul/competențele se potrivesc
  const adauga = (cheie, fractie, ok, text) => { maxim += PONDERI[cheie]; puncte += PONDERI[cheie] * fractie; exp.push({ ok, text }); };

  if (p.competente && p.competente.length && job.competente.length) {
    const mele = p.competente.map(norm);
    const comune = job.competente.filter(c => mele.some(m => norm(c).includes(m) || m.includes(norm(c))));
    if (comune.length) semnalContinut = true; else if (semnalContinut === null) semnalContinut = false;
    adauga("competente", comune.length / job.competente.length, comune.length ? true : false,
      comune.length ? `Ai ${comune.length} din ${job.competente.length} competențe cerute: ${comune.join(", ")}`
                    : `Nu ai indicat competențele cerute: ${job.competente.join(", ")}`);
  }

  if (p.mod_lucru && p.mod_lucru.length && job.mod_lucru) {
    if (!p.mod_lucru.includes(job.mod_lucru)) adauga("locatie", 0, false, `Modul de lucru e „${eticheta("mod_lucru", job.mod_lucru)}”, diferit de ce ai ales`);
    else if (job.mod_lucru === "remote") adauga("locatie", 1, true, "Remote, cum ai cerut");
    else {
      const acasa = localitateProfil(p);
      if (acasa && job.lat != null) {
        const d = distantaKm(acasa, job), max = p.distanta_max || 50;
        if (d <= max) adauga("locatie", 1, true, `${eticheta("mod_lucru", job.mod_lucru)}, la ~${d} km de ${acasa.nume} (maxim ${max} km)`);
        else if (p.relocare) adauga("locatie", 0.6, null, `La ~${d} km de ${acasa.nume}, peste limita ta, dar accepți relocarea`);
        else adauga("locatie", 0, false, `La ~${d} km de ${acasa.nume}, peste limita ta de ${max} km`);
      } else if (!p.judet || p.judet === job.judet || p.relocare) {
        adauga("locatie", 1, true, `${eticheta("mod_lucru", job.mod_lucru)}, în ${locatie(job)}`);
      } else adauga("locatie", 0, false, `Este în ${locatie(job)}, iar tu cauți în jud. ${p.judet} fără relocare`);
    }
  }

  if (p.salariu_min) {
    const n = job.salariu_net, s = job.salariu;
    if (!s || s.negociabil) adauga("salariu", 0.5, null, s ? "Salariul e negociabil" : "Salariul nu este publicat");
    else if (n) {
      const sus = n.max || n.min;
      const f = n.estimat ? 0.75 : 1;
      if (sus >= p.salariu_min) adauga("salariu", f, n.estimat ? null : true, `Salariul ajunge la ${numar(sus)} lei net${n.estimat ? " (ESTIMAT de platformă, nu declarat de angajator)" : ""}, minimul tău fiind ${numar(p.salariu_min)}`);
      else adauga("salariu", 0, false, `Salariul maxim (${numar(sus)} lei net${n.estimat ? ", estimat" : ""}) e sub minimul tău`);
    } else adauga("salariu", 0.5, null, "Salariul nu poate fi comparat cu minimul tău net (nu e lunar în lei sau net/brut nespecificat)");
  }

  if (p.nivel_experienta && job.nivel_experienta) {
    const dif = NIVELURI.indexOf(job.nivel_experienta) - NIVELURI.indexOf(p.nivel_experienta);
    if (dif <= 0) adauga("experienta", 1, true, `Nivel cerut: ${eticheta("nivel_experienta", job.nivel_experienta)}, potrivit cu experiența ta`);
    else if (dif === 1) adauga("experienta", 0.5, null, `Cere nivel ${eticheta("nivel_experienta", job.nivel_experienta)}, cu un pas peste al tău`);
    else adauga("experienta", 0, false, `Cere nivel ${eticheta("nivel_experienta", job.nivel_experienta)}`);
  }

  if (p.functie && p.functie.trim()) {
    const t = norm(p.functie);
    const gasit = norm([job.titlu, job.categorie].join(" ")).includes(t) || t.split(/\s+/).some(w => w.length > 3 && norm(job.titlu).includes(w));
    if (gasit) semnalContinut = true; else if (semnalContinut === null) semnalContinut = false;
    adauga("functie", gasit ? 1 : 0, gasit ? true : false, gasit ? `Titlul se potrivește cu „${p.functie}”` : `Titlul nu conține „${p.functie}”`);
  }

  if ((p.norma && p.norma !== "oricare" && job.norma) || (p.tip_contract && p.tip_contract !== "oricare" && job.tip_contract)) {
    const bune = (!p.norma || p.norma === "oricare" || !job.norma || p.norma === job.norma) &&
                 (!p.tip_contract || p.tip_contract === "oricare" || !job.tip_contract || p.tip_contract === job.tip_contract);
    adauga("contract", bune ? 1 : 0, bune, bune ? "Norma și contractul corespund preferințelor" : "Norma sau tipul de contract diferă de preferințele tale");
  }

  if (p.studii && job.studii) {
    const ok = STUDII.indexOf(p.studii) >= STUDII.indexOf(job.studii);
    adauga("studii", ok ? 1 : 0, ok, ok ? "Studiile tale îndeplinesc cerința" : `Anunțul cere studii: ${job.studii}`);
  }

  if (!maxim) return null;
  // Acoperirea = ce parte din criterii s-a putut compara. Cu un profil sau anunț sărac, scorul nu poate ajunge la 100%:
  // plafon = 60 + 40 × acoperire (profil complet → plafon 100%).
  const total = Object.values(PONDERI).reduce((a, b) => a + b, 0);
  const acoperire = Math.round(100 * maxim / total);
  const brut = Math.round(100 * puncte / maxim);
  return { continut: semnalContinut, scor: Math.min(brut, Math.round(60 + 0.4 * acoperire)), scor_brut: brut, explicatii: exp, acoperire };
}

function bannerDemo() {
  if (!window.META || !window.META.nota) return;
  const b = document.createElement("div");
  b.className = "banner-demo";
  b.setAttribute("role", "note");
  b.textContent = "Versiune de test: " + window.META.nota + " Datele provin dintr-o simulare de câteva zile; ultima zi simulată: " + dataRo(window.META.actualizat) + ". Datele de publicare și verificare din anunțuri sunt tot simulate.";
  document.body.prepend(b);
}
