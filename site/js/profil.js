// Profilul candidatului în 3 pași, salvat doar local (localStorage).
(function () {
  const JUDETE = ["Alba", "Arad", "Argeș", "Bacău", "Bihor", "Bistrița-Năsăud", "Botoșani", "Brașov", "Brăila",
    "București", "Buzău", "Caraș-Severin", "Călărași", "Cluj", "Constanța", "Covasna", "Dâmbovița", "Dolj",
    "Galați", "Giurgiu", "Gorj", "Harghita", "Hunedoara", "Ialomița", "Iași", "Ilfov", "Maramureș", "Mehedinți",
    "Mureș", "Neamț", "Olt", "Prahova", "Satu Mare", "Sălaj", "Sibiu", "Suceava", "Teleorman", "Timiș",
    "Tulcea", "Vaslui", "Vâlcea", "Vrancea"];
  const TITLURI = ["Pasul 1 din 3: ce cauți", "Pasul 2 din 3: competențele tale", "Pasul 3 din 3: preferințe"];

  const f = document.getElementById("formular");
  const $ = id => document.getElementById(id);
  JUDETE.forEach(j => $("judet").add(new Option(j, j)));
  ((window.CONFIG && window.CONFIG.localitati) || []).slice().sort((a, b) => a.nume.localeCompare(b.nume, "ro"))
    .forEach(l => $("localitate").add(new Option(`${l.nume} (${l.judet})`, l.nume)));
  let pas = 1;

  // încarcă profilul existent
  const p = citesteProfil();
  if (p) {
    $("functie").value = p.functie || "";
    $("nivel_experienta").value = p.nivel_experienta || "";
    $("competente").value = (p.competente || []).join(", ");
    $("studii").value = p.studii || "";
    $("judet").value = p.judet || "";
    $("salariu_min").value = p.salariu_min || "";
    $("localitate").value = p.localitate || "";
    $("distanta_max").value = String(p.distanta_max || 50);
    $("norma").value = p.norma || "oricare";
    $("tip_contract").value = p.tip_contract || "oricare";
    f.relocare.checked = !!p.relocare;
    f.querySelectorAll('[name="mod_lucru"]').forEach(c => { c.checked = (p.mod_lucru || []).includes(c.value); });
    $("sterge").classList.remove("ascuns");
  }

  function arata() {
    f.querySelectorAll("fieldset").forEach(fs => fs.classList.toggle("ascuns", Number(fs.dataset.pas) !== pas));
    f.querySelectorAll(".pas").forEach((b, i) => b.classList.toggle("activ", i < pas));
    $("eticheta-pas").textContent = TITLURI[pas - 1];
    $("inapoi").classList.toggle("ascuns", pas === 1);
    $("inainte").textContent = pas === 3 ? "Salvează și vezi recomandările" : "Continuă";
  }

  $("inapoi").onclick = () => { pas--; arata(); };
  $("sterge").onclick = () => {
    if (confirm("Ștergi profilul și joburile salvate din acest browser?")) { stergeProfil(); location.reload(); }
  };

  f.onsubmit = e => {
    e.preventDefault();
    if (pas < 3) { pas++; arata(); return; }
    scrieProfil({
      functie: $("functie").value.trim(),
      nivel_experienta: $("nivel_experienta").value || null,
      competente: $("competente").value.split(",").map(s => s.trim()).filter(Boolean),
      studii: $("studii").value || null,
      judet: $("judet").value || null,
      mod_lucru: [...f.querySelectorAll('[name="mod_lucru"]:checked')].map(c => c.value),
      localitate: $("localitate").value || null,
      distanta_max: Number($("distanta_max").value) || 50,
      norma: $("norma").value, tip_contract: $("tip_contract").value,
      salariu_min: Number($("salariu_min").value) || null,
      relocare: f.relocare.checked
    });
    location.href = "recomandari.html";
  };

  arata();
})();
