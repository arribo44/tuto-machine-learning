"use strict";
async function telecharger(cle) {
  const r = await fetch(`/api/donnees/${cle}`, { method: "POST" });
  if (!r.ok) throw new Error((await r.json()).erreur);
}

function labo(section) {
  const form = section.querySelector("form"), message = section.querySelector(".message");
  const mesures = section.querySelector(".mesures"), zone = section.querySelector(".graphiques");
  let numero = 0, minuterie;

  const parametres = () => {
    const p = new URLSearchParams(new FormData(form));
    form.querySelectorAll("[data-cases]").forEach(f =>
      p.set(f.dataset.cases, [...f.querySelectorAll(":checked")].map(c => c.value).join(",")));
    return p;
  };

  // Journal : une ligne par configuration essayée, pour comparer les conséquences.
  const essais = new Map();
  let journal;
  function noter(essai, entetes) {
    if (!journal) {
      journal = el("figure", "journal");
      zone.after(journal);
    }
    essais.set(essai[0], essai);
    const t = el("table"), tete = el("tr"), effacer = el("button", "", "Effacer le journal"), boite = el("div", "defile");
    for (const n of entetes) tete.append(el("th", "", n));
    t.append(tete);
    for (const e of essais.values()) {
      const l = el("tr", e[0] === essai[0] ? "actif" : "");
      l.append(...e.map(v => el("td", "", v)));
      t.append(l);
    }
    effacer.type = "button";
    effacer.addEventListener("click", () => { essais.clear(); noter(essai, entetes); });
    boite.append(t);
    journal.replaceChildren(el("figcaption", "", "Journal de tes essais"), boite, effacer);
  }

  async function calculer() {
    const n = ++numero;
    const lent = setTimeout(() => { message.textContent = "Entraînement en cours…"; }, 250);
    zone.classList.add("attente");
    try {
      const rep = await fetch(`/api/labo/${section.dataset.labo}?${parametres()}`);
      const r = rep.headers.get("content-type")?.includes("json") ? await rep.json() : { erreur: "Le calcul a échoué. Le détail est dans le terminal." };
      if (n !== numero) return; // une réponse plus récente est attendue
      mesures.replaceChildren();
      zone.replaceChildren();
      message.textContent = r.erreur || "";
      if (r.absent) {
        const b = el("button", "", "Télécharger depuis Kaggle");
        b.type = "button";
        b.dataset.telecharger = r.absent;
        message.append(" ", b);
      }
      if (r.erreur) return;
      for (const m of r.mesures) {
        const d = el("div"), dd = el("dd");
        dd.append(el("strong", "", m.valeur));
        if (m.aide) dd.append(el("span", "", m.aide));
        d.append(el("dt", "", m.nom), dd);
        mesures.append(d);
      }
      zone.append(...r.graphiques.map(dessiner));
      if (r.essai) noter(r.essai, r.entetes);
    } catch {
      if (n === numero) message.textContent = "Le serveur ne répond pas. Vérifie que app.py tourne toujours.";
    } finally {
      clearTimeout(lent);
      if (n === numero) zone.classList.remove("attente");
    }
  }
  const afficher = () => form.querySelectorAll("input[type=range]").forEach(i => {
    i.closest("label").querySelector("output").textContent = i.value + i.dataset.unite;
  });
  form.addEventListener("input", () => { afficher(); clearTimeout(minuterie); minuterie = setTimeout(calculer, 180); });
  form.addEventListener("submit", e => e.preventDefault());
  afficher(); // le navigateur peut restaurer d'anciens réglages
  calculer();
}
document.querySelectorAll("[data-labo]").forEach(labo);

document.addEventListener("click", async ev => {
  const b = ev.target.closest("button");
  if (!b) return;
  if (b.dataset.telecharger) {
    b.disabled = true;
    b.textContent = "Téléchargement…";
    try { await telecharger(b.dataset.telecharger); location.reload(); }
    catch (e) {
      b.disabled = false;
      b.textContent = "Réessayer";
      const p = el("p", "", e.message);
      b.parentElement.querySelector(".echec")?.remove();
      p.classList.add("echec");
      b.after(p);
    }
  } else if ("copier" in b.dataset) {
    try { await navigator.clipboard.writeText(b.parentElement.querySelector("pre").textContent); b.textContent = "Copié"; }
    catch { b.textContent = "Copie refusée"; }
    setTimeout(() => { b.textContent = "Copier"; }, 1800);
  } else if (b.closest(".quiz")) {
    const q = b.closest(".quiz"), choix = [...q.querySelectorAll("button")], juste = choix.indexOf(b) === +q.dataset.bonne;
    choix.forEach(c => c.classList.remove("juste", "faux"));
    b.classList.add(juste ? "juste" : "faux");
    const retour = q.querySelector(".retour");
    retour.textContent = juste ? `✓ Exact. ${retour.dataset.pourquoi}` : "✗ Pas tout à fait. Essaie une autre réponse.";
  }
});

const haut = document.querySelector(".haut");
const ajusterHaut = () => { haut.hidden = scrollY < 400; };
addEventListener("scroll", ajusterHaut, { passive: true });
ajusterHaut();
haut.addEventListener("click", () =>
  scrollTo({ top: 0, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" }));

// Survol d'une colonne : la case et ses termes dans la formule s'éclairent ensemble.
const relier = cle => document.querySelectorAll("[data-cle]").forEach(e => e.classList.toggle("relie", e.dataset.cle === cle));
for (const type of ["pointerover", "focusin"])
  document.addEventListener(type, ev => relier(ev.target.closest?.("[data-cle]")?.dataset.cle));

const theme = document.getElementById("theme");
theme.value = document.documentElement.dataset.theme;
theme.addEventListener("change", () => {
  document.documentElement.dataset.theme = theme.value;
  try { localStorage.setItem("theme", theme.value); } catch { /* stockage refusé : le choix vaut pour cette page */ }
});
