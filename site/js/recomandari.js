// Pagina „Recomandări”: primele anunțuri după potrivirea cu profilul, cu explicații. Totul local.
(function () {
  bannerDemo();
  const profil = citesteProfil();
  const joburi = (window.JOBURI || []).filter(j => j.verificat === true);
  const $ = id => document.getElementById(id);
  if (!profil) {
    $("stare").innerHTML = 'Nu ai încă un profil. <a href="profil.html">Completează-l în 3 pași</a> ca să primești recomandări personalizate.';
    return;
  }
  const rez = joburi.map(j => ({ j, p: potrivire(j, profil) })).filter(x => x.p)
    .sort((a, b) => b.p.scor - a.p.scor || (b.j.data_publicarii || "").localeCompare(a.j.data_publicarii || "") || a.j.id.localeCompare(b.j.id));
  // Un anunț fără nicio legătură de conținut (titlu/competențe) cu profilul nu e recomandat, oricât de bine ar fi locația sau salariul.
  const bune = rez.filter(x => x.p.scor >= 50 && x.p.continut !== false).slice(0, 10);
  $("stare").innerHTML = `Pe baza profilului tău (${esc(profil.functie || "fără funcție precizată")}${profil.localitate ? ", " + esc(profil.localitate) : ""}). <a href="profil.html">Modifică profilul</a>.`;
  if (!bune.length) { $("rezultate").innerHTML = '<p class="gol">Nu avem acum anunțuri cu potrivire de cel puțin 50%. Nu forțăm recomandări slabe; revino după următoarea actualizare sau extinde preferințele.</p>'; return; }
  const simbol = ok => (ok === true ? "✔" : ok === false ? "✘" : "?");
  $("rezultate").innerHTML = bune.map(({ j, p }) => {
    const s = textSalariu(j.salariu);
    return `<article class="card-job" style="cursor:default;margin-bottom:12px">
      <span class="potrivire">${p.scor}%</span>
      <h3><a href="index.html#${encodeURIComponent(j.id)}">${esc(j.titlu)}</a></h3>
      <div class="angajator">${esc(j.angajator || "Angajator nespecificat")} · ${esc(locatie(j))}</div>
      <div class="salariu">${esc(s.text)}${s.nota ? ` <span class="eticheta atentie">${esc(s.nota)}</span>` : ""}</div>
      <ul class="explicatii">${p.explicatii.map(e => `<li>${simbol(e.ok)} ${esc(e.text)}</li>`).join("")}</ul>
      <p class="ajutor">Scor calculat din ${p.acoperire}% dintre criterii (cele pe care le-ai completat și pe care anunțul le conține).${p.acoperire < 50 ? " <strong>Potrivire orientativă (scor plafonat):</strong> completează mai mult profilul (competențe, localitate, salariu) pentru un scor mai de încredere." : ""}</p>
      <a class="buton" href="${esc(j.url_original)}" target="_blank" rel="noopener nofollow">Aplică pe site-ul sursei ↗</a>
    </article>`;
  }).join("");
})();
