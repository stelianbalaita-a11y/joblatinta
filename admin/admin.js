// Panou de administrare LOCAL. Citește data.js (generat de agentul WEBSITE). Nu are server și nu scrie în baza de date:
// deciziile se exportă într-un fișier (data/decizii_admin.json) pe care MANAGER îl aplică la următoarea rulare.
(function () {
  const A = window.ADMIN; if (!A) return;
  const $ = id => document.getElementById(id);
  const esc = t => String(t ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const pct = v => (v === null || v === undefined ? "–" : v + "%");
  const rapoarte = A.rapoarte, ultim = rapoarte[rapoarte.length - 1];
  const decizii = [];
  const TAB = { dash: "Panou", anunturi: "Anunțuri", verificare: "De verificat", surse: "Surse", erori: "Erori agenți", istoric: "Istoric", config: "Configurare" };
  let tab = "dash";

  function eticheta(s) { const c = { activ: "", verificat: "", auto_aprobat: "", suspect: "a", posibil_indisponibil: "a", respins: "r", expirat: "r" }[s]; return `<span class="et ${c || ""}">${esc(s)}</span>`; }
  const tabel = (cap, rows) => `<table><thead><tr>${cap.map(c => `<th>${esc(c)}</th>`).join("")}</tr></thead><tbody>${rows.map(r => `<tr>${r.map(c => `<td>${c}</td>`).join("")}</tr>`).join("")}</tbody></table>`;

  const vederi = {
    dash() {
      const t = ultim.totaluri, q = ultim.calitate, r = ultim.rezultate;
      return `<h2>Panou (ultima rulare: ${esc(ultim.data)}, ${esc(ultim.status)})</h2>
      <div class="kpi"><div><b>${t.publice}</b>anunțuri publicate</div><div><b>${t.active}</b>active în bază</div><div><b>${t.in_baza}</b>total în bază</div>
      <div><b>${r.noi_in_asteptare}</b>noi în așteptare (ultima zi)</div><div><b>${pct(q.pct_salariu_publicat)}</b>cu salariu publicat</div>
      <div><b>${pct(q.pct_net_brut_necunoscut)}</b>net/brut necunoscut</div><div><b>${q.incredere_medie_clasificare ?? "–"}</b>încredere medie clasificare</div></div>
      <h3>Istoricul rulărilor</h3>` + tabel(["Data", "Zi", "Status", "Brute", "Noi", "Publicate noi", "Respinse", "Modificate", "Duplicate", "Monitor", "Publice"],
        rapoarte.map(x => [esc(x.data), x.ziua, eticheta(x.status === "OK" ? "activ" : "suspect") + " " + esc(x.status), x.rezultate.brute, x.rezultate.noi, x.rezultate.noi_publicate, x.rezultate.noi_respinse,
          x.rezultate.modificate, x.rezultate.duplicate_legate, esc(Object.entries(x.monitor).map(([k, v]) => k + ":" + v).join(", ")), x.anunturi_publice ?? "–"]))
        + `<h3>Distribuție pe stări</h3>` + tabel(["Stare", "Număr"], Object.entries(t.pe_stari).map(([k, v]) => [esc(k), v]));
    },
    anunturi() {
      const q = ($("fq")?.value || "").toLowerCase(), st = $("fs")?.value || "";
      const rez = A.anunturi.filter(a => (!q || (a.titlu + " " + (a.angajator_nume_afisat || "")).toLowerCase().includes(q)) && (!st || a.stare_ciclu === st || a.stare_verificare === st));
      return `<h2>Anunțuri (${rez.length})</h2><p><input id="fq" placeholder="Caută…" value="${esc($("fq")?.value || "")}"> <select id="fs"><option value="">Orice stare</option>${["activ", "posibil_indisponibil", "expirat", "suspect", "respins"].map(s => `<option ${s === st ? "selected" : ""}>${s}</option>`).join("")}</select></p>`
        + tabel(["Titlu", "Angajator", "Sursă", "Ciclu", "Verificare", "Publicat?", "Duplicat", "Salariu (cum e în sursă)", "Ultima verificare"],
          rez.map(a => [esc(a.titlu), esc(a.angajator_nume_afisat), esc(a.sursa_id), eticheta(a.stare_ciclu), eticheta(a.stare_verificare),
            (a.stare_ciclu === "activ" || a.stare_ciclu === "posibil_indisponibil") && a.stare_verificare === "verificat" && a.este_principal_in_grup ? "da" : "nu",
            a.grup_duplicate_id ? (a.este_principal_in_grup ? "principal" : "secundar") + ` (${esc(a.duplicat_tip)})` : "–", esc(a.salariu_text || "nepublicat") + " " + esc(a.tip_salariu || ""), esc((a.ultima_verificare || "").slice(0, 10))]));
    },
    verificare() {
      const c = A.anunturi.filter(a => a.stare_verificare === "suspect" && !a.decizie_admin);
      return `<h2>De verificat manual (${c.length})</h2><p class="nota">Aprobarea publică anunțul; respingerea îl ascunde definitiv de public. Deciziile se exportă într-un fișier și se aplică la următoarea rulare, cu istoric.</p>`
        + (c.length ? tabel(["Anunț", "Motive suspiciune", "Link sursă", "Decizie"], c.map(a => [`<b>${esc(a.titlu)}</b><br>${esc(a.angajator_nume_afisat)}`, esc((a.motive_suspect || []).join("; ")),
          /^https:\/\//.test(a.url_original) ? `<a href="${esc(a.url_original)}" rel="noopener noreferrer" target="_blank">sursa</a>` : "–",
          decizii.find(d => d.id === a.id) ? eticheta("activ").replace("></", ">") + esc(decizii.find(d => d.id === a.id).actiune) : `<button class="b" data-d="aprobat" data-id="${esc(a.id)}">Aprobă</button> <button class="b r" data-d="respins" data-id="${esc(a.id)}">Respinge</button>`]))
          : "<p>Nimic de verificat.</p>")
        + `<p><button class="b s" id="export" ${decizii.length ? "" : "disabled"}>Exportă deciziile (${decizii.length}) în decizii_admin.json</button></p><p class="nota">Salvează fișierul în <code>data/decizii_admin.json</code> (îmbină cu cel existent dacă există) și rulează din nou <code>python3 -m agents.run</code>.</p>`;
    },
    surse() {
      return `<h2>Surse</h2><p class="nota">R7: se colectează numai din surse cu stare juridică „permis”. Orice altă stare = refuz automat.</p>` + tabel(["Sursă", "Tip", "Metodă", "Stare juridică", "Activ", "Condiții", "Ultima stare"],
        A.surse.map(s => [esc(s.nume), esc(s.tip), esc(s.metoda), eticheta(s.stare_juridica.startsWith("permis") ? "activ" : "suspect") + " " + esc(s.stare_juridica), s.activ ? "da" : "nu", esc(s.conditii_utilizare || ""),
          esc((ultim.surse[s.id] || {}).stare || "–")]));
    },
    erori() {
      const e = Object.entries(ultim.erori_pe_agent);
      return `<h2>Erori și avertismente (ultima rulare)</h2>` + (e.length ? tabel(["Agent", "Mesaje"], e.map(([a, l]) => [esc(a), l.map(esc).join("<br>")])) : "<p>Nicio eroare.</p>")
        + `<h3>Jurnal recent</h3>` + tabel(["Rulare", "Agent", "Nivel", "Cod", "Mesaj"], A.jurnal.slice(-60).reverse().map(j => [esc(j.rulare_id), esc(j.agent), esc(j.nivel), esc(j.cod), esc(j.mesaj)]));
    },
    istoric() {
      return `<h2>Istoric modificări (append-only, ultimele ${A.istoric.length})</h2>` + tabel(["Timp", "Anunț", "Câmp", "Vechi", "Nou", "Agent", "Motiv"],
        A.istoric.slice().reverse().map(h => { const a = A.anunturi.find(x => x.id === h.anunt_id); return [esc(h.timestamp), esc(a ? a.titlu : h.anunt_id), esc(h.camp), esc(h.valoare_veche), esc(h.valoare_noua), esc(h.agent), esc(h.motiv)]; }));
    },
    config() {
      return `<h2>Configurare (citire)</h2><p class="nota">Se modifică în <code>config/*.json</code>, cu revizuire în git. Panoul nu scrie configurația, ca să nu existe o a doua cale de modificare fără urmă.</p><pre>${esc(JSON.stringify(A.config, null, 2))}</pre>
        <h3>Taxonomie (${A.taxonomie.length} categorii)</h3><p>${A.taxonomie.map(c => esc(c.nume)).join(" · ")}</p>`;
    }
  };

  function randeaza() {
    $("meniu").innerHTML = Object.entries(TAB).map(([k, v]) => `<button role="tab" data-t="${k}" aria-pressed="${k === tab}">${v}</button>`).join("");
    $("continut").innerHTML = vederi[tab]();
  }
  document.addEventListener("click", e => {
    const t = e.target.closest("[data-t]"); if (t) { tab = t.dataset.t; randeaza(); return; }
    const d = e.target.closest("[data-d]");
    if (d) {
      const motiv = d.dataset.d === "respins" ? (prompt("Motivul respingerii:") || "respins manual") : "aprobat manual";
      decizii.push({ id: d.dataset.id, actiune: d.dataset.d, motiv, data: new Date().toISOString().slice(0, 10) }); randeaza(); return;
    }
    if (e.target.id === "export") {
      const blob = new Blob([JSON.stringify({ decizii }, null, 2)], { type: "application/json" });
      const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "decizii_admin.json"; a.click();
    }
  });
  document.addEventListener("input", e => { if (e.target.id === "fq" || e.target.id === "fs") { const p = e.target.selectionStart; randeaza(); const n = $(e.target.id); n.focus(); try { n.setSelectionRange(p, p); } catch {} } });
  randeaza();
})();
