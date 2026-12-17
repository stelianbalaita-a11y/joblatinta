// Pagina „Explorează”: căutare, filtre, listă, detaliu.
(function () {
  // Decizie: anunțurile neverificate nu apar deloc (docs/DECIZII.md).
  const joburi = (window.JOBURI || []).filter(j => j.stare_verificare === "verificat");
  const profil = citesteProfil();
  const $ = id => document.getElementById(id);
  let selectat = null;

  bannerDemo();
  if (profil) {
    $("intro-profil").innerHTML = 'Anunțurile au un scor de potrivire cu <a href="profil.html">profilul tău</a>. Apasă pe un anunț ca să vezi de ce.';
    $("ordine").value = "potrivire";
  }

  // opțiunile filtrelor vin din date, nu sunt scrise de mână
  const unice = camp => [...new Set(joburi.map(j => j[camp]).filter(Boolean))].sort((a, b) => a.localeCompare(b, "ro"));
  unice("categorie").forEach(c => $("f-categorie").add(new Option(c, c)));
  unice("judet").forEach(c => $("f-judet").add(new Option(c, c)));

  // Benzile se aplică doar pe salarii net, lunare, în lei, publicate.
  // Un interval apare în toate benzile pe care le atinge (vezi INTREBARI.md, întrebarea 32).
  function inBanda(job, banda) {
    const s = job.salariu;
    if (banda === "nepublicat") return !s;
    if (banda === "negociabil") return !!(s && s.negociabil);
    if (!s || s.negociabil || s.tip !== "net" || s.moneda !== "RON" || s.perioada !== "luna") return false;
    const [jos, sus] = banda.split("-").map(v => (v === "" ? Infinity : Number(v)));
    const min = s.min ?? s.max, max = s.max ?? s.min;
    return min < sus && max >= jos;
  }

  function filtrate() {
    const q = $("q").value.trim().toLowerCase();
    const cat = $("f-categorie").value, jud = $("f-judet").value, mod = $("f-mod").value;
    const sal = $("f-salariu").value, intl = $("f-international").checked;
    let rez = joburi.filter(j =>
      (!q || [j.titlu, j.angajator, j.categorie, ...j.competente].join(" ").toLowerCase().includes(q)) &&
      (!cat || j.categorie === cat) &&
      (!jud || j.judet === jud) &&
      (!mod || j.mod_lucru === mod) &&
      (!sal || inBanda(j, sal)) &&
      (!intl || j.tara !== "RO")
    ).map(j => ({ job: j, pot: potrivire(j, profil) }));

    if ($("ordine").value === "potrivire" && profil) rez.sort((a, b) => (b.pot?.scor ?? -1) - (a.pot?.scor ?? -1));
    else rez.sort((a, b) => (b.job.data_publicarii || "").localeCompare(a.job.data_publicarii || ""));
    return rez;
  }

  function eticheteJob(j) {
    const e = [`<span class="eticheta">${esc(eticheta("mod_lucru", j.mod_lucru))}</span>`,
               `<span class="eticheta">${esc(locatie(j))}</span>`];
    if (j.norma) e.push(`<span class="eticheta">${esc(eticheta("norma", j.norma))}</span>`);
    if (j.stare_verificare !== "verificat") e.push('<span class="eticheta atentie">Neverificat</span>');
    if (j.demo) e.push('<span class="eticheta atentie">Exemplu fictiv</span>');
    return `<div class="etichete">${e.join("")}</div>`;
  }

  function randeazaLista() {
    const rez = filtrate();
    $("numar").textContent = rez.length === 1 ? "1 loc de muncă" : `${rez.length} locuri de muncă`;
    if (!rez.length) {
      $("lista").innerHTML = '<p class="gol">Niciun anunț nu se potrivește filtrelor. Încearcă să elimini unul.</p>';
      return;
    }
    $("lista").innerHTML = rez.map(({ job: j, pot }) => {
      const s = textSalariu(j.salariu);
      return `<button class="card-job" role="option" data-id="${esc(j.id)}" aria-selected="${j.id === selectat}">
        ${pot ? `<span class="potrivire" title="Potrivire cu profilul tău">${pot.scor}%</span>` : ""}
        <h3>${esc(j.titlu)}</h3>
        <div class="angajator">${esc(j.angajator || "Angajator nespecificat")}</div>
        <div class="salariu">${esc(s.text)}${s.nota ? ` <span class="eticheta atentie">${esc(s.nota)}</span>` : ""}</div>
        ${eticheteJob(j)}
      </button>`;
    }).join("");
  }

  function lista(titlu, elemente) {
    if (!elemente || !elemente.length) return `<section><h4>${titlu}</h4><p>Nespecificat în anunț.</p></section>`;
    return `<section><h4>${titlu}</h4><ul>${elemente.map(e => `<li>${esc(e)}</li>`).join("")}</ul></section>`;
  }

  function randeazaDetaliu(id) {
    const j = joburi.find(x => x.id === id);
    if (!j) return;
    selectat = id;
    const s = textSalariu(j.salariu);
    const pot = potrivire(j, profil);
    const salvat = citesteSalvate().includes(j.id);
    const simbol = ok => (ok === true ? "✔" : ok === false ? "✘" : "?");

    $("detaliu").innerHTML = `
      <h2>${esc(j.titlu)}</h2>
      <div class="angajator">${esc(j.angajator || "Angajator nespecificat")}</div>
      ${eticheteJob(j)}
      <dl class="fapte">
        <dt>Salariu</dt><dd>${esc(s.text)}${s.nota ? ` (${esc(s.nota)})` : ""}</dd>
        <dt>Domeniu</dt><dd>${esc(j.categorie)}</dd>
        <dt>Experiență</dt><dd>${esc(eticheta("nivel_experienta", j.nivel_experienta))}</dd>
        <dt>Contract</dt><dd>${esc(eticheta("tip_contract", j.tip_contract))}</dd>
        <dt>Competențe</dt><dd>${esc(j.competente.join(", ") || "Nespecificat în anunț")}</dd>
      </dl>
      ${pot ? `<section><h4>De ce ți se potrivește (${pot.scor}%)</h4>
        <ul class="explicatii">${pot.explicatii.map(e => `<li>${simbol(e.ok)} ${esc(e.text)}</li>`).join("")}</ul></section>`
        : `<section><p><a href="profil.html">Completează profilul</a> ca să vezi potrivirea.</p></section>`}
      ${lista("Responsabilități", j.responsabilitati)}
      ${lista("Cerințe", j.cerinte)}
      ${lista("Beneficii", j.beneficii)}
      <div class="actiuni">
        <a class="buton" href="${esc(j.url_original)}" target="_blank" rel="noopener nofollow">Aplică pe site-ul sursei ↗</a>
        <button class="buton secundar" id="salveaza">${salvat ? "Salvat ✓" : "Salvează"}</button>
      </div>
      <p class="sursa">Sursa: ${esc(j.sursa)} · Publicat: ${esc(dataRo(j.data_publicarii))} · Ultima verificare: ${esc(dataRo(j.ultima_verificare))}<br>
        Aplicarea se face pe site-ul sursei. JobLaȚintă nu trimite datele tale nicăieri.</p>`;

    $("salveaza").onclick = e => { e.target.textContent = comutaSalvat(j.id) ? "Salvat ✓" : "Salvează"; };
    document.querySelectorAll(".card-job").forEach(c => c.setAttribute("aria-selected", c.dataset.id === id));
    if (window.matchMedia("(max-width: 860px)").matches) $("detaliu").scrollIntoView({ behavior: "smooth" });
  }

  $("lista").addEventListener("click", e => {
    const card = e.target.closest(".card-job");
    if (card) randeazaDetaliu(card.dataset.id);
  });
  ["q", "f-categorie", "f-judet", "f-mod", "f-salariu", "f-international", "ordine"]
    .forEach(id => $(id).addEventListener("input", randeazaLista));

  randeazaLista();
  const primul = document.querySelector(".card-job");
  if (primul && !window.matchMedia("(max-width: 860px)").matches) randeazaDetaliu(primul.dataset.id);
})();
