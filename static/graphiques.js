"use strict";
// Petits graphiques SVG sans dépendance. Chaque fonction reçoit la description envoyée par labos.py.
const NS = "http://www.w3.org/2000/svg";
const svg = (nom, attrs = {}, parent) => {
  const e = document.createElementNS(NS, nom);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (parent) parent.append(e);
  return e;
};
const el = (nom, classe, texte) => {
  const e = document.createElement(nom);
  if (classe) e.className = classe;
  if (texte !== undefined) e.textContent = texte;
  return e;
};
const nombre = v => v.toLocaleString("fr-FR", { maximumFractionDigits: Math.abs(v) < 10 ? 3 : 1 });
const couleur = c => (c ? `var(--s${c})` : "var(--encre)");

const bulle = el("div", "bulle");
bulle.hidden = true;
function montrer(ev, texte) {
  if (!bulle.isConnected) document.body.append(bulle);
  bulle.textContent = texte;
  bulle.hidden = false;
  const r = bulle.getBoundingClientRect();
  bulle.style.left = Math.max(4, Math.min(ev.clientX + 14, innerWidth - r.width - 8)) + "px";
  bulle.style.top = Math.max(4, ev.clientY - r.height - 12) + "px";
}
const cacher = () => { bulle.hidden = true; };

function graduations(a, b, n, entier) {
  const brut = (b - a) / n, p = 10 ** Math.floor(Math.log10(brut));
  let pas = [1, 2, 5, 10].map(m => m * p).find(x => x >= brut);
  if (entier) pas = Math.max(1, Math.round(pas));
  const t = [];
  for (let v = Math.ceil(a / pas - 1e-9) * pas; v <= b + pas * 1e-6; v += pas) t.push(+v.toPrecision(10));
  return t;
}

function marque(mode, x, y, c, parent, texte) {
  if (mode === "ligne") return svg("line", { x1: x - 8, x2: x + 8, y1: y, y2: y, stroke: couleur(c), "stroke-width": 2.5 }, parent);
  if (mode === "losange") return svg("path", { d: `M${x} ${y - 6.5}L${x + 6.5} ${y}L${x} ${y + 6.5}L${x - 6.5} ${y}Z`, fill: couleur(c), stroke: "var(--surface)", "stroke-width": 0.8 }, parent);
  if (mode === "anneau") return svg("circle", { cx: x, cy: y, r: 6.5, fill: "none", stroke: couleur(0), "stroke-width": 1.2 }, parent);
  if (mode === "croix") {
    const g = svg("g", {}, parent);
    for (const [s, w] of [["var(--surface)", 7], [couleur(0), 3]])
      svg("path", { d: `M${x - 7} ${y - 7}l14 14m0-14l-14 14`, stroke: s, "stroke-width": w, "stroke-linecap": "round" }, g);
    return g;
  }
  if (mode === "chiffres") {
    const g = svg("g", {}, parent);
    svg("circle", { cx: x, cy: y, r: 8, fill: "var(--surface)", stroke: couleur(c), "stroke-width": 2.5 }, g);
    svg("text", { x, y: y + 4, "text-anchor": "middle", class: "fort gras", style: "font-size:11px" }, g).textContent = texte;
    return g;
  }
  return svg("circle", { cx: x, cy: y, r: mode === "gros" ? 8 : 4.5, fill: couleur(c), stroke: "var(--surface)", "stroke-width": mode === "gros" ? 2 : 0.8 }, parent);
}

// Séries masquées par l'utilisateur : gardées en mémoire quand un réglage redessine le graphique.
const masquees = new Set();

function xy(g, fig, rang) {
  const cle = r => `${rang}|${r.nom}`, visible = r => !masquees.has(cle(r)), groupes = new Map();
  const large = g.large && innerWidth > 860; // sur petit écran, garder un texte lisible
  const W = large ? 960 : 480, H = large ? 440 : g.large ? 380 : 300, m = { g: 74, d: 14, h: 10, b: 46 };
  if (g.series.length > 1) {
    const leg = el("div", "legende");
    g.series.forEach(s => {
      const e = el("button"), i = svg("svg", { viewBox: "0 0 18 18", "aria-hidden": "true" });
      marque(s.mode === "gros" ? "points" : s.mode, 9, 9, s.c, i, s.mode === "chiffres" ? s.c : "");
      e.type = "button";
      e.setAttribute("aria-pressed", visible(s));
      e.addEventListener("click", () => {
        if (visible(s)) masquees.add(cle(s)); else masquees.delete(cle(s));
        e.setAttribute("aria-pressed", visible(s));
        groupes.get(s).style.display = visible(s) ? "" : "none";
      });
      e.append(i, s.nom);
      leg.append(e);
    });
    fig.append(leg, el("p", "aide", "Clique sur un élément de la légende pour le masquer ou l'afficher."));
  }
  const tous = g.series.flatMap(s => s.pts);
  const etendue = (axe, i) => {
    const v = tous.map(p => p[i]);
    let a = Math.min(...v), b = Math.max(...v);
    const marge = (b - a || 1) * 0.04;
    if (axe.entier) return [a, b];
    return [axe.min ?? a - marge, axe.max ?? b + marge];
  };
  const [x0, x1] = etendue(g.x, 0), [y0, y1] = etendue(g.y, 1);
  const px = v => m.g + (v - x0) / (x1 - x0) * (W - m.g - m.d);
  const py = v => H - m.b - (v - y0) / (y1 - y0) * (H - m.h - m.b);
  const s = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": g.titre }, fig);
  const id = "c" + Math.random().toString(36).slice(2);
  svg("rect", { x: m.g, y: m.h, width: W - m.g - m.d, height: H - m.h - m.b }, svg("clipPath", { id }, svg("defs", {}, s)));

  if (g.fond) {
    // Cases voisines de même classe fusionnées en une seule bande.
    const f = svg("g", { opacity: 0.2, "shape-rendering": "crispEdges" }, s), n = g.fond.n;
    const l = (W - m.g - m.d) / n, h = (H - m.h - m.b) / n;
    g.fond.z.forEach((ligne, j) => {
      for (const t of ligne.matchAll(/0+|1+/g))
        svg("rect", { x: m.g + t.index * l, y: H - m.b - (j + 1) * h, width: t[0].length * l, height: h, fill: couleur(t[0][0] === "0" ? 1 : 2) }, f);
    });
  }
  for (const v of graduations(y0, y1, 5)) {
    svg("line", { x1: m.g, x2: W - m.d, y1: py(v), y2: py(v), class: "grille" }, s);
    svg("text", { x: m.g - 8, y: py(v) + 4, "text-anchor": "end" }, s).textContent = nombre(v);
  }
  for (const v of graduations(x0, x1, large ? 10 : 6, g.x.entier))
    svg("text", { x: px(v), y: H - m.b + 18, "text-anchor": "middle" }, s).textContent = nombre(v);
  svg("text", { x: (m.g + W - m.d) / 2, y: H - 6, "text-anchor": "middle" }, s).textContent = g.x.nom;
  svg("text", { transform: `translate(13 ${(H - m.b) / 2}) rotate(-90)`, "text-anchor": "middle" }, s).textContent = g.y.nom;
  if (g.repere !== undefined)
    svg("line", { x1: px(g.repere), x2: px(g.repere), y1: m.h, y2: H - m.b, class: "repere" }, s);

  const cadre = svg("g", { "clip-path": `url(#${id})` }, s);
  for (const r of g.series) {
    const zone = svg("g", visible(r) ? {} : { style: "display:none" }, cadre);
    groupes.set(r, zone);
    if (r.mode === "ligne")
      svg("path", { d: r.pts.map((p, i) => (i ? "L" : "M") + px(p[0]).toFixed(1) + " " + py(p[1]).toFixed(1)).join(""), fill: "none", stroke: couleur(r.c), "stroke-width": 2.5, "stroke-linejoin": "round" }, zone);
    else for (const p of r.pts) marque(r.mode, px(p[0]), py(p[1]), r.c, zone, r.mode === "chiffres" ? r.c : "");
  }

  // Survol : lignes => toutes les valeurs à cette abscisse ; nuage => le point le plus proche.
  const guide = svg("line", { y1: m.h, y2: H - m.b, class: "repere", visibility: "hidden" }, s);
  const lignes = g.series.filter(r => r.mode === "ligne"), points = g.series.filter(r => r.mode !== "ligne" && r.mode !== "anneau");
  const position = ev => { const r = s.getBoundingClientRect(); return [(ev.clientX - r.left) * W / r.width, (ev.clientY - r.top) * H / r.height]; };
  s.addEventListener("pointermove", ev => {
    const [mx, my] = position(ev);
    let mieux = null, d = 22;
    for (const r of points.filter(visible)) for (const p of r.pts) {
      const e = Math.hypot(px(p[0]) - mx, py(p[1]) - my);
      if (e < d) { d = e; mieux = [r, p]; }
    }
    guide.setAttribute("visibility", "hidden");
    if (mieux) return montrer(ev, `${mieux[0].nom}\n${g.x.nom} : ${nombre(mieux[1][0])}\n${g.y.nom} : ${nombre(mieux[1][1])}`);
    const tracees = lignes.filter(visible);
    if (!tracees.length || mx < m.g || mx > W - m.d || my > H - m.b) return cacher();
    const pres = tracees.map(r => [r, r.pts.reduce((a, b) => Math.abs(px(b[0]) - mx) < Math.abs(px(a[0]) - mx) ? b : a)]);
    const x = pres[0][1][0];
    guide.setAttribute("x1", px(x)); guide.setAttribute("x2", px(x)); guide.setAttribute("visibility", "visible");
    montrer(ev, `${g.x.nom} : ${nombre(x)}\n` + pres.map(([r, p]) => `${r.nom} : ${nombre(p[1])}`).join("\n"));
  });
  s.addEventListener("pointerleave", () => { cacher(); guide.setAttribute("visibility", "hidden"); });
  tableau(g, fig);
}

function tableau(g, fig) {
  const d = el("details"), boite = el("div");
  d.append(el("summary", "", "Voir les valeurs"), boite);
  d.addEventListener("toggle", () => {
    if (!d.open || boite.firstChild) return;
    const t = el("table"), tete = el("tr");
    for (const n of ["Série", g.x.nom, g.y.nom]) tete.append(el("th", "", n));
    t.append(tete);
    for (const s of g.series) for (const p of s.pts) {
      const l = el("tr");
      l.append(el("td", "", s.nom), el("td", "", nombre(p[0])), el("td", "", nombre(p[1])));
      t.append(l);
    }
    boite.append(t);
  });
  fig.append(d);
}

function barres(g, fig) {
  const b = el("div", "barres"), v = g.items.map(i => i.v);
  const haut = g.max ?? Math.max(0, ...v), bas = Math.min(0, ...v), total = haut - bas || 1;
  for (const i of g.items) {
    const piste = el("div", "piste" + (i.actif ? " actif" : "")), barre = el("div", "barre" + (i.v < 0 ? " neg" : ""));
    // 30 % de la largeur sont réservés au texte de la valeur.
    const echelle = 70 / total;
    barre.style.width = Math.abs(i.v) * echelle + "%";
    barre.style.marginLeft = (Math.min(0, i.v) - bas) * echelle + "%";
    piste.append(barre, el("b", "", i.t));
    b.append(el("span", i.actif ? "actif" : "", i.nom), piste);
  }
  fig.append(b);
}

function matrice(g, fig) {
  const t = el("table", "matrice"), tete = el("tr");
  tete.append(el("th"), ...g.colonnes.map(c => el("th", "", c)));
  t.append(tete);
  g.cases.forEach(([nom, ...v], i) => {
    const l = el("tr");
    l.append(el("th", "", nom));
    v.forEach((n, j) => {
      const c = el("td", "", String(n));
      c.append(el("small", "", i === j ? "✓ bien classés" : j ? "✗ fausses alertes" : "✗ manqués"));
      l.append(c);
    });
    t.append(l);
  });
  fig.append(t);
}

function arbre(g, fig) {
  const prof = n => (n.q ? 1 + Math.max(prof(n.non), prof(n.oui)) : 0), p = prof(g.racine);
  const W = 1000, dy = 108, H = p * dy + 74, boite = el("div", "defile");
  const s = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": g.titre, style: "min-width:820px" }, boite);
  (function dessiner(n, a, b, y) {
    const x = (a + b) / 2, l = Math.min(b - a - 6, 190);
    if (n.q) for (const [f, c, d, mot] of [[n.non, a, x, "non"], [n.oui, x, b, "oui"]]) {
      const fx = (c + d) / 2;
      svg("line", { x1: x, y1: y + 62, x2: fx, y2: y + dy, stroke: "var(--doux)" }, s);
      svg("text", { x: (x + fx) / 2 + (mot === "oui" ? 8 : -8), y: y + 84, "text-anchor": mot === "oui" ? "start" : "end", class: "fort" }, s).textContent = mot;
      dessiner(f, c, d, y + dy);
    }
    const survie = n.p >= 0.5;
    svg("rect", { x: x - l / 2, y: y + 2, width: l, height: 60, rx: 6, fill: "var(--surface)", stroke: couleur(survie ? 1 : 2), "stroke-width": 2 }, s);
    const t = (dyy, texte, cl) => { svg("text", { x, y: y + dyy, "text-anchor": "middle", class: cl, style: "font-size:12px" }, s).textContent = texte; };
    t(18, n.q || (n.suite ? (survie ? "Survie…" : "Décès…") : (survie ? "Survie" : "Décès")), "fort gras");
    t(35, `${n.n} passagers`, ""); t(52, `${Math.round(n.p * 100)} % survivent`, "");
  })(g.racine, 0, W, 0);
  fig.append(boite, el("p", "doux", "Bord bleu : la majorité survit. Bord orange : la majorité décède. « … » : l'arbre continue plus bas. Chiffres d'entraînement."));
}

function formule(g, fig) {
  const souder = t => t.replace(/ × /g, "\u00a0×\u00a0").replace(/([+−]) /g, "$1\u00a0");
  const p = el("p", "formule", g.termes ? "frais = " : souder(g.texte));
  for (const t of g.termes || []) {
    const e = el("span", t.cle ? "terme" : "", souder(t.t));
    if (t.cle) e.dataset.cle = t.cle;
    e.style.setProperty("--c", `var(--s${t.c})`);
    p.append(e, " ");
  }
  fig.append(p, ...g.notes.map(n => el("p", "aide", n)));
}

function controle(g, fig) {
  const boite = el("div", "defile"), t = el("table"), tete = el("tr");
  tete.append(...g.colonnes.map(c => el("th", "", c)));
  t.append(tete);
  for (const ligne of g.lignes) {
    const l = el("tr");
    l.append(...ligne.map(v => el("td", "", v)));
    t.append(l);
  }
  boite.append(t);
  fig.append(...g.notes.map(n => el("p", "constat", n)), boite);
}

const DESSINS = { tableau: controle, formule, xy, barres, matrice, arbre };
function dessiner(g, rang) {
  const fig = el("figure", g.large ? "large" : "");
  fig.append(el("figcaption", "", g.titre));
  DESSINS[g.type](g, fig, rang);
  return fig;
}
