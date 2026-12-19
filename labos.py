"""Les laboratoires interactifs : chaque fonction entraîne un modèle et décrit ses graphiques."""
from functools import lru_cache

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.datasets import make_blobs, make_circles, make_moons
from sklearn.decomposition import PCA
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.impute import KNNImputer, SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import HuberRegressor, Lasso, LinearRegression, LogisticRegression, Ridge
from sklearn.manifold import TSNE
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score, mean_absolute_error,
                             precision_score, r2_score, recall_score, roc_auc_score, roc_curve,
                             silhouette_score)
from sklearn.model_selection import KFold, StratifiedKFold, cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.svm import SVC, SVR
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

from donnees import lire, xy

GRAINE = 42


# ---------- Petits outils ----------

def pts(x, y):
    return [[round(float(a), 4), round(float(b), 4)] for a, b in zip(x, y)]


def pct(v):
    return f"{100 * v:.1f} %".replace(".", ",")


def dec(v, n=2):
    return f"{round(v, n) + 0.0:.{n}f}".replace(".", ",")


def dollars(v):
    return f"{v:,.0f} $".replace(",", "\u202f")


def mesure(nom, valeur, aide=""):
    return {"nom": nom, "valeur": valeur, "aide": aide}


def serie(nom, points, couleur, mode="points"):
    return {"nom": nom, "pts": points, "c": couleur, "mode": mode}


def decoupe(cle):
    X, y = xy(cle)
    strat = y if cle != "assurance" else None
    return train_test_split(X, y, test_size=0.25, random_state=GRAINE, stratify=strat)


def fond(modele, x0, x1, y0, y1, n=70):
    """Classe prédite (0 ou 1) au centre de chaque case d'une grille n × n."""
    gx = x0 + (np.arange(n) + 0.5) * (x1 - x0) / n
    gy = y0 + (np.arange(n) + 0.5) * (y1 - y0) / n
    xx, yy = np.meshgrid(gx, gy)
    z = modele.predict(np.c_[xx.ravel(), yy.ravel()]).astype(int)
    return {"n": n, "z": ["".join(map(str, ligne)) for ligne in z.reshape(n, n)]}


def bornes(v, marge=0.05):
    a, b = float(np.min(v)), float(np.max(v))
    return a - marge * (b - a), b + marge * (b - a)


# ---------- 1. Régression ----------

def _courbe(degre):
    return make_pipeline(StandardScaler(), PolynomialFeatures(degre, include_bias=False),
                         StandardScaler(), LinearRegression())


EXPOSANTS = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")


def signif(v, n=5):
    """Nombre écrit en français avec n chiffres significatifs."""
    decimales = max(0, n - 1 - int(np.floor(np.log10(abs(v))))) if v else 0
    return f"{v:,.{decimales}f}".replace(",", "\u202f").replace(".", ",")


def somme(termes):
    """[(coefficient, nom)] -> « 12 × a − 3 × b + 4 » ; un nom vide désigne la constante."""
    return " ".join(ecrire_termes(termes))


def ecrire_termes(termes):
    return [("− " if c < 0 else "+ " if i else "") + signif(abs(c)) + (f" × {nom}" if nom else "")
            for i, (c, nom) in enumerate(termes)]


def _formule(m, variable, degre, exemple):
    """Réécrit le modèle (appris sur des valeurs standardisées) en formule lisible."""
    ech, puissances, reg = m[0], m[2], m[3]
    a = reg.coef_ / puissances.scale_
    poly = np.polynomial.Polynomial([reg.intercept_ - (a * puissances.mean_).sum(), *a])
    mu, sigma = float(ech.mean_[0]), float(ech.scale_[0])
    nom, notes = variable, []
    if degre <= 3:
        poly = poly(np.polynomial.Polynomial([-mu / sigma, 1 / sigma]))
    else:
        # En puissances de x, les grands degrés donnent des coefficients énormes qui se compensent.
        nom = "z"
        notes.append(f"avec z = ({variable} − {signif(mu)}) ÷ {signif(sigma)}. On recentre la variable, "
                     "sinon les puissances élevées donnent des nombres illisibles.")
    coefs = list(poly.coef)
    termes = [(c, nom + (str(p).translate(EXPOSANTS) if p > 1 else "") if p else "")
              for p, c in reversed(list(enumerate(coefs)))]
    if degre == 1:
        unite = "année d'âge" if variable == "Âge" else "point d'IMC"
        verbe = "ajoute" if coefs[1] >= 0 else "retire"
        notes.append(f"Pente : chaque {unite} en plus {verbe} {dollars(abs(coefs[1]))} aux frais prédits. "
                     f"Le dernier nombre est la constante : la hauteur de la droite quand {variable} = 0.")
    notes.append(f"Exemple : pour {variable} = {exemple:.0f}, le modèle prédit "
                 f"{dollars(m.predict([[exemple]])[0])}.")
    return {"type": "formule", "large": True, "notes": notes, "texte": "frais = " + somme(termes),
            "titre": "Formule de la droite" if degre == 1 else f"Formule de la courbe (degré {degre})"}


def regression(variable, population, degre):
    Xa, Xt, ya, yt = decoupe("assurance")
    if population != "tous":
        garde = 1 if population == "fumeurs" else 0
        ma, mt = Xa["Fumeur"] == garde, Xt["Fumeur"] == garde
        Xa, ya, Xt, yt = Xa[ma], ya[ma], Xt[mt], yt[mt]
    a, t = Xa[[variable]].to_numpy(), Xt[[variable]].to_numpy()
    m = _courbe(degre).fit(a, ya)
    grille = np.linspace(a.min(), a.max(), 120)
    degres = list(range(1, 13))
    scores = [(_courbe(d).fit(a, ya)) for d in degres]
    ra = [s.score(a, ya) for s in scores]
    rt = [s.score(t, yt) for s in scores]
    unite = "Âge (années)" if variable == "Âge" else "IMC (kg/m²)"
    return {
        "mesures": [
            mesure("R² entraînement", dec(m.score(a, ya)), "1 = parfait, 0 = pas mieux que la moyenne"),
            mesure("R² test", dec(m.score(t, yt)), "sur des assurés jamais vus"),
            mesure("Erreur moyenne", dollars(mean_absolute_error(yt, m.predict(t))), "écart moyen sur le test"),
        ],
        "graphiques": [
            {"type": "xy", "titre": f"Frais médicaux selon {'l’âge' if variable == 'Âge' else 'l’IMC'}", "large": True,
             "x": {"nom": unite}, "y": {"nom": "Frais ($)", "min": 0, "max": float(max(ya.max(), yt.max())) * 1.04},
             "series": [serie("Assurés (entraînement)", pts(a[:, 0], ya), 1),
                        serie("Assurés (test)", pts(t[:, 0], yt), 2, "losange"),
                        serie("Prédiction du modèle", pts(grille, m.predict(grille[:, None])), 0, "ligne")]},
            _formule(m, variable, degre, float(np.round(a.mean()))),
            {"type": "xy", "titre": "R² selon le degré du polynôme", "large": True, "repere": degre,
             "x": {"nom": "Degré", "entier": True}, "y": {"nom": "R²"},
             "series": [serie("Entraînement", pts(degres, ra), 1, "ligne"),
                        serie("Test", pts(degres, rt), 2, "ligne")]},
        ],
    }


# ---------- 1 bis. Aider le modèle ----------

COLONNES_BASE = {"age": "Âge", "imc": "IMC", "enfants": "Enfants", "sexe": "Sexe", "tabac": "Tabac", "region": "Région"}
COLONNES_AIDE = {
    "imc_tabac": "IMC × fumeur",
    "obese": "Obèse (IMC ≥ 30)",
    "obese_tabac": "Obèse × fumeur",
    "age2": "Âge²",
    "age_tabac": "Âge × fumeur",
    "hasard": "200 colonnes de hasard",
}


# Une couleur fixe par colonne, commune aux cases à cocher et à la formule (0 = neutre).
COULEURS = {c: i + 1 for i, c in enumerate([*COLONNES_BASE, *COLONNES_AIDE])} | {"hasard": 0}


def _colonne(X, cle):
    """Une case cochée -> une ou plusieurs colonnes du tableau."""
    if cle == "region":
        return X.loc[:, X.columns.str.startswith("Région")]
    simples = {"age": "Âge", "imc": "IMC", "enfants": "Enfants", "sexe": "Homme", "tabac": "Fumeur"}
    if cle in simples:
        return X[[simples[cle]]]
    if cle == "hasard":
        tirage = np.random.default_rng(GRAINE).normal(size=(len(X), 200))
        return pd.DataFrame(tirage, index=X.index, columns=[f"hasard {i}" for i in range(200)])
    obese = (X["IMC"] >= 30).astype(int)
    valeurs = {"imc_tabac": X["IMC"] * X["Fumeur"], "obese": obese, "obese_tabac": obese * X["Fumeur"],
               "age2": X["Âge"] ** 2, "age_tabac": X["Âge"] * X["Fumeur"]}[cle]
    return valeurs.to_frame(COLONNES_AIDE[cle].split(" (")[0])


def colonnes(base, aides):
    X, y = xy("assurance")
    ia, it = train_test_split(X.index, test_size=0.25, random_state=GRAINE)  # même découpage que decoupe()
    ya, yt = y[ia], y[it]
    toutes = {c: _colonne(X, c) for c in (*COLONNES_BASE, *COLONNES_AIDE)}

    def essai(cles):
        if not cles:
            vide = pd.DataFrame({"rien": 0}, index=X.index)
            return DummyRegressor().fit(vide.loc[ia], ya), vide
        T = pd.concat([toutes[c] for c in cles], axis=1)
        return LinearRegression().fit(T.loc[ia], ya), T

    choisies = [*base, *aides]
    m, T = essai(choisies)
    pa, pt = m.predict(T.loc[ia]), m.predict(T.loc[it])
    plis = KFold(5, shuffle=True, random_state=GRAINE)
    vc = cross_val_score(m, T.loc[ia], ya, cv=plis).mean()
    ra, rt, erreur = r2_score(ya, pa), r2_score(yt, pt), mean_absolute_error(yt, pt)

    items = []
    for c in (None, *COLONNES_AIDE):
        mm, TT = essai([*base, *([c] if c else [])])
        v = max(0.0, mm.score(TT.loc[it], yt))
        items.append({"nom": f"+ {COLONNES_AIDE[c]}" if c else "Colonnes de départ seules",
                      "v": v, "t": dec(v, 3), "actif": c in aides})

    visibles = [(float(k), n) for k, n in zip(getattr(m, "coef_", []), T.columns) if not n.startswith("hasard")]
    constante = float(np.ravel(getattr(m, "intercept_", m.predict(T.iloc[:1])))[0])
    origine = {n: c for c in choisies for n in toutes[c].columns}
    termes = [{"t": t, "cle": origine.get(n, ""), "c": COULEURS.get(origine.get(n), 0)}
              for t, (_, n) in zip(ecrire_termes([*visibles, (constante, "")]), [*visibles, (0, "")])]
    notes = ["« Homme », « Fumeur », « Obèse » et les régions valent 1 pour oui et 0 pour non."]
    if not choisies:
        notes = ["Sans aucune colonne, la meilleure réponse est toujours la même : la moyenne des frais."]
    if "hasard" in aides:
        termes.append({"t": "+ … (hasard)", "cle": "hasard", "c": 0})
        notes.append("Les 200 coefficients des colonnes de hasard ne sont pas affichés.")
    haut = float(max(y.max(), pt.max())) * 1.03
    nom = " + ".join([("Toutes les colonnes" if len(base) == len(COLONNES_BASE)
                       else ", ".join(COLONNES_BASE[c] for c in base) or "Aucune colonne de départ"),
                      *(COLONNES_AIDE[c] for c in aides)])
    return {
        "entetes": ["Colonnes utilisées", "R² entraînement", "R² validation croisée", "R² test", "Erreur moyenne"],
        "essai": [nom, dec(ra, 3), dec(vc, 3), dec(rt, 3), dollars(erreur)],
        "mesures": [mesure("R² entraînement", dec(ra, 3)),
                    mesure("R² validation croisée", dec(vc, 3), "à regarder pour choisir les colonnes"),
                    mesure("R² test", dec(rt, 3), "la note finale"),
                    mesure("Erreur moyenne", dollars(erreur), "écart moyen sur le test")],
        "graphiques": [
            {"type": "formule", "titre": "Formule apprise", "large": True, "termes": termes, "notes": notes},
            {"type": "xy", "titre": "Frais prédits et frais réels",
             "x": {"nom": "Frais réels ($)", "min": 0, "max": haut}, "y": {"nom": "Frais prédits ($)", "max": haut},
             "series": [serie("Assurés (test)", pts(yt, pt), 2, "losange"),
                        serie("Prédiction parfaite", [[0, 0], [haut, haut]], 0, "ligne")]},
            {"type": "barres", "titre": "Et avec une seule aide ajoutée ? (R² test)", "max": 1, "items": items},
        ],
    }


# ---------- 1 ter. Ridge et Lasso ----------

def penalite(methode, force):
    X, y = xy("assurance")
    ia, it = train_test_split(X.index, test_size=0.25, random_state=GRAINE)
    T = pd.concat([_colonne(X, c) for c in (*COLONNES_BASE, *COLONNES_AIDE)], axis=1)
    A, B, ya, yt = T.loc[ia], T.loc[it], y[ia], y[it]
    plis = KFold(5, shuffle=True, random_state=GRAINE)

    def modele(f):
        if f == 0:
            m = LinearRegression()
        elif methode == "lasso":
            m = Lasso(alpha=10 ** (0.4 * f), max_iter=20000)
        else:
            m = Ridge(alpha=10 ** (0.45 * f))
        return make_pipeline(StandardScaler(), m)

    forces = list(range(11))
    appris = [modele(f).fit(A, ya) for f in forces]
    ra, rt = [m.score(A, ya) for m in appris], [m.score(B, yt) for m in appris]
    vc = [float(cross_val_score(modele(f), A, ya, cv=plis).mean()) for f in forces]
    coefs = dict(zip(T.columns, appris[force][-1].coef_))
    vrais = {n: c for n, c in coefs.items() if not n.startswith("hasard")}
    bruit = [c for n, c in coefs.items() if n.startswith("hasard")]
    items = [{"nom": n, "v": float(c), "t": signif(c, 3).replace("-", "−") if c else "0 (éliminée)"}
             for n, c in sorted(vrais.items(), key=lambda p: -abs(p[1]))]
    items.append({"nom": "Hasard (moyenne des 200, sans signe)", "v": float(np.mean(np.abs(bruit))),
                  "t": signif(np.mean(np.abs(bruit)), 3)})
    nom = "Lasso" if methode == "lasso" else "Ridge"
    return {
        "mesures": [mesure("R² entraînement", dec(ra[force], 3)),
                    mesure("R² validation croisée", dec(vc[force], 3), f"meilleure force : {int(np.argmax(vc))}"),
                    mesure("R² test", dec(rt[force], 3)),
                    mesure("Colonnes de hasard gardées", f"{sum(c != 0 for c in bruit)} / 200", "coefficient différent de 0"),
                    mesure("Vraies colonnes gardées", f"{sum(c != 0 for c in vrais.values())} / {len(vrais)}")],
        "graphiques": [
            {"type": "xy", "titre": f"{nom} : R² selon la force de la pénalité", "repere": force,
             "x": {"nom": "Force de la pénalité (0 = aucune)", "entier": True}, "y": {"nom": "R²"},
             "series": [serie("Entraînement", pts(forces, ra), 1, "ligne"),
                        serie("Validation croisée", pts(forces, vc), 3, "ligne"),
                        serie("Test", pts(forces, rt), 2, "ligne")]},
            {"type": "barres", "titre": "Coefficients (colonnes standardisées, en $)", "items": items}],
    }


# ---------- 2. Nettoyer les données ----------

IDENTIFIANTS = ["PassengerId", "CustomerID", "id", "Id"]
CONSTATS = {
    "titanic": "Un billet à 0 £ n'est pas vide, mais il est suspect : passager invité, employé, ou prix inconnu ? Seule une enquête peut le dire.",
    "assurance": "Les frais ont beaucoup de valeurs « extrêmes », mais ce ne sont pas des erreurs : ce sont surtout des fumeurs.",
    "cancer": "La colonne « Unnamed: 32 » est entièrement vide : elle vient d'une virgule en trop à la fin de la ligne d'en-tête du fichier.",
    "vin": "Les lignes en double sont nombreuses. Si on les garde, le même vin peut se retrouver dans l'entraînement et dans le test.",
    "clients": "Fichier propre. Les valeurs extrêmes sont rares et plausibles.",
    "iris": "Quelques fleurs ont exactement les mêmes mesures. Avec une précision d'un millimètre, c'est plausible : ce ne sont pas forcément des doublons.",
}


def court(v):
    t = signif(v, 4)
    return t.rstrip("0").rstrip(",") if "," in t else t


def _extremes(v):
    """Règle de l'écart interquartile : trop loin des 50 % de valeurs centrales."""
    q1, q3 = v.quantile([0.25, 0.75])
    return (v < q1 - 1.5 * (q3 - q1)) | (v > q3 + 1.5 * (q3 - q1))


def audit(jeu):
    d = lire(jeu).drop(columns=IDENTIFIANTS, errors="ignore")
    lignes, extremes = [], 0
    for c in d.columns:
        v, vides = d[c], int(d[c].isna().sum())
        numerique = pd.api.types.is_numeric_dtype(v) and v.nunique() > 2
        n = int(_extremes(v).sum()) if numerique else None
        extremes += n or 0
        lignes.append([c, f"{vides} ({pct(vides / len(d))})" if vides else "0",
                       f"{court(v.min())} à {court(v.max())}" if numerique else f"{v.nunique()} valeur(s) différente(s)",
                       str(int((v == 0).sum())) if numerique else "—", str(n) if numerique else "—"])
    manque = d.isna().mean().sort_values(ascending=False)
    manque = manque[manque > 0]
    graphiques = []
    if len(manque):
        graphiques.append({"type": "barres", "titre": "Part de cases vides par colonne", "max": 1, "large": True,
                           "items": [{"nom": c, "v": float(v), "t": pct(v)} for c, v in manque.items()]})
    graphiques.append({"type": "tableau", "titre": "Contrôle colonne par colonne", "large": True, "notes": [CONSTATS[jeu]],
                       "colonnes": ["Colonne", "Cases vides", "Étendue", "Zéros", "Valeurs extrêmes"], "lignes": lignes})
    return {"mesures": [mesure("Lignes", f"{len(d):,}".replace(",", "\u202f")),
                        mesure("Cases vides", f"{int(d.isna().sum().sum()):,}".replace(",", "\u202f")),
                        mesure("Lignes en double", str(int(d.duplicated().sum())), "identifiant ignoré"),
                        mesure("Valeurs extrêmes", str(extremes), "à vérifier, pas forcément fausses")],
            "graphiques": graphiques}


TRAITEMENTS = {"rien": "Ne rien faire", "supprimer": "Supprimer les lignes suspectes",
               "mediane": "Remplacer par la médiane", "robuste": "Modèle robuste (Huber)"}


def _abimer(x, y, probleme, part):
    """Abîme une part des lignes d'entraînement ; renvoie aussi lesquelles."""
    touche = np.zeros(len(x), bool)
    touche[np.random.default_rng(GRAINE).permutation(len(x))[:round(len(x) * part / 100)]] = True
    x, y = x.copy(), y.copy()
    if probleme == "frais":
        y[touche] *= 10
    else:
        x[touche] = 999 if probleme == "code" else np.nan
    return x, y, touche


def _traiter(x, y, probleme, traitement):
    """Nettoie sans connaître les vraies erreurs, puis apprend une droite. Renvoie None si le calcul est impossible."""
    if probleme == "frais":
        suspect = _extremes(pd.Series(y)).to_numpy()
    else:
        suspect = ~((x >= 0) & (x <= 120))  # une case vide est aussi suspecte
    if traitement == "supprimer":
        x, y = x[~suspect], y[~suspect]
    elif traitement == "mediane":
        x, y = x.copy(), y.copy()
        cible = y if probleme == "frais" else x
        cible[suspect] = np.median(cible[~suspect])
    if np.isnan(x).any():
        return None, suspect
    m = make_pipeline(StandardScaler(), HuberRegressor(max_iter=500) if traitement == "robuste" else LinearRegression())
    return m.fit(x[:, None], y), suspect


def nettoyage(probleme, part, traitement, vue):
    Xa, Xt, ya, yt = decoupe("assurance")
    na, nt = Xa["Fumeur"] == 0, Xt["Fumeur"] == 0
    x0, y0 = Xa.loc[na, "Âge"].to_numpy(float), ya[na].to_numpy(float)
    xt, yt = Xt.loc[nt, "Âge"].to_numpy(float)[:, None], yt[nt].to_numpy(float)
    propre = LinearRegression().fit(x0[:, None], y0)
    x, y, touche = _abimer(x0, y0, probleme, part)

    items = [{"nom": "Référence : données propres", "v": propre.score(xt, yt), "t": dec(propre.score(xt, yt))}]
    for t, nom in TRAITEMENTS.items():
        m, suspect = _traiter(x, y, probleme, t)
        r = m.score(xt, yt) if m else None
        items.append({"nom": nom, "v": max(0, r or 0), "t": dec(r) if m else "impossible", "actif": t == traitement})
        if t == traitement:
            choisi, r2, sus = m, r, suspect
    g = np.linspace(18, 64, 30)
    visible = ~np.isnan(x)
    sains = visible & ~touche
    series = [serie("Lignes intactes", pts(x[sains], y[sains]), 1),
              serie("Lignes abîmées", pts(x[visible & touche], y[visible & touche]), 2, "losange"),
              serie("Droite des données propres", pts(g, propre.predict(g[:, None])), 3, "ligne")]
    if choisi:
        series.append(serie("Droite obtenue", pts(g, choisi.predict(g[:, None])), 0, "ligne"))
    axes = {"x": {"nom": "Âge (années)"}, "y": {"nom": "Frais ($)"}}
    if vue == "zoom":
        axes = {"x": {"nom": "Âge (années)", "min": 16, "max": 66}, "y": {"nom": "Frais ($)", "min": 0, "max": 40000}}
    erreur = mean_absolute_error(yt, choisi.predict(xt)) if choisi else None
    trouvees, fausses = int((sus & touche).sum()), int((sus & ~touche).sum())
    return {
        "entetes": ["Erreur et traitement", "R² test", "Erreur moyenne"],
        "essai": [f"{PROBLEMES[probleme]}, {part} % · {TRAITEMENTS[traitement]}",
                  dec(r2) if choisi else "impossible", dollars(erreur) if choisi else "—"],
        "mesures": [mesure("R² test", dec(r2) if choisi else "Impossible",
                           "le test, lui, reste propre" if choisi else "scikit-learn refuse les cases vides (NaN)"),
                    mesure("Erreur moyenne", dollars(erreur) if choisi else "—", "écart moyen sur le test"),
                    mesure("Erreurs repérées", f"{trouvees} / {int(touche.sum())}", "par la règle de contrôle"),
                    mesure("Bonnes lignes accusées à tort", str(fausses))],
        "graphiques": [
            {"type": "xy", "titre": "Frais selon l'âge, non-fumeurs (erreurs simulées)", "large": True, **axes, "series": series},
            {"type": "barres", "titre": "R² test selon le traitement", "large": True, "max": 1, "items": items}],
    }


PROBLEMES = {"frais": "Frais avec un zéro de trop", "code": "Âge inconnu noté 999", "vide": "Âge laissé vide"}


def manquants(modele):
    X, y = xy("titanic")
    sans = X.drop(columns="Âge")
    algo = (lambda: LogisticRegression(max_iter=1000)) if modele == "logistique" else (
        lambda: RandomForestClassifier(200, min_samples_leaf=3, random_state=GRAINE))
    plis = StratifiedKFold(5, shuffle=True, random_state=GRAINE)
    essais = {
        "Supprimer la colonne Âge": (make_pipeline(StandardScaler(), algo()), sans),
        "Médiane": (make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), algo()), X),
        "Médiane + colonne « âge manquant »": (make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler(), algo()), X),
        "Passagers les plus ressemblants (KNN)": (make_pipeline(StandardScaler(), KNNImputer(), algo()), X),
    }
    items = []
    for nom, (m, T) in essais.items():
        s = cross_val_score(m, T, y, cv=plis)
        items.append({"nom": nom, "v": float(s.mean()), "t": f"{pct(s.mean())} (± {pct(s.std())})"})
    vide = X["Âge"].isna()
    return {"mesures": [mesure("Âges manquants", f"{int(vide.sum())} / {len(X)}", pct(vide.mean())),
                        mesure("Survie quand l'âge est connu", pct(y[~vide].mean())),
                        mesure("Survie quand l'âge manque", pct(y[vide].mean()), "le vide contient une information")],
            "graphiques": [{"type": "barres", "titre": "Exactitude en validation croisée selon le traitement (± = écart-type entre plis)",
                            "large": True, "max": 1, "items": items}]}


# ---------- 3. Classification ----------

def _logistique():
    return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression())


def classification(seuil):
    Xa, Xt, ya, yt = decoupe("titanic")
    m = _logistique().fit(Xa, ya)
    p = m.predict_proba(Xt)[:, 1]
    s = seuil / 100
    pred = (p >= s).astype(int)
    vn, fp, fn, vp = (int(v) for v in confusion_matrix(yt, pred, labels=[0, 1]).ravel())
    fpr, tpr, _ = roc_curve(yt, p)
    coefs = sorted(zip(Xa.columns, m[-1].coef_[0]), key=lambda c: -abs(c[1]))
    return {
        "mesures": [
            mesure("Exactitude", pct(accuracy_score(yt, pred)),
                   f"en disant toujours « décédé » : {pct(1 - yt.mean())}"),
            mesure("Précision", pct(precision_score(yt, pred)) if pred.any() else "—",
                   "parmi les « survivants » annoncés, combien le sont"),
            mesure("Rappel", pct(recall_score(yt, pred)), "parmi les vrais survivants, combien sont trouvés"),
            mesure("F1", dec(f1_score(yt, pred, zero_division=0)), "équilibre précision / rappel"),
            mesure("AUC", dec(roc_auc_score(yt, p)), "qualité tous seuils confondus ; 0,5 = hasard"),
        ],
        "graphiques": [
            {"type": "matrice", "titre": "Matrice de confusion (passagers de test)",
             "cases": [["Vrai : décédé", vn, fp], ["Vrai : survivant", fn, vp]],
             "colonnes": ["Prédit : décédé", "Prédit : survivant"]},
            {"type": "xy", "titre": "Courbe ROC", "x": {"nom": "Taux de faux positifs", "min": 0, "max": 1},
             "y": {"nom": "Rappel", "min": 0, "max": 1},
             "series": [serie("Modèle", pts(fpr, tpr), 1, "ligne"),
                        serie("Seuil choisi", pts([fp / (fp + vn)], [vp / (vp + fn)]), 2, "gros")]},
            {"type": "barres", "titre": "Poids de chaque variable (variables standardisées)",
             "items": [{"nom": n, "v": float(c), "t": f"{c:+.2f}".replace(".", ",")} for n, c in coefs]},
        ],
    }


# ---------- 4. Linéaire ou non linéaire ----------

NOMS_MODELES = {
    "logistique": "Régression logistique (linéaire)",
    "svm_lineaire": "SVM linéaire",
    "knn": "k plus proches voisins",
    "arbre": "Arbre de décision",
    "foret": "Forêt aléatoire",
    "svm_rbf": "SVM noyau RBF",
}


def _modele(nom):
    if nom == "logistique":
        return make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    if nom == "svm_lineaire":
        return make_pipeline(StandardScaler(), SVC(kernel="linear"))
    if nom == "knn":
        return make_pipeline(StandardScaler(), KNeighborsClassifier(9))
    if nom == "arbre":
        return DecisionTreeClassifier(max_depth=5, random_state=GRAINE)
    if nom == "foret":
        return RandomForestClassifier(100, random_state=GRAINE)
    return make_pipeline(StandardScaler(), SVC(kernel="rbf"))


def frontieres(forme, modele, bruit):
    b = bruit / 100
    if forme == "lunes":
        X, y = make_moons(400, noise=b, random_state=GRAINE)
    elif forme == "cercles":
        X, y = make_circles(400, noise=b, factor=0.45, random_state=GRAINE)
    else:
        X, y = make_blobs(400, centers=[[-1, -1], [1, 1]], cluster_std=0.4 + 2 * b, random_state=GRAINE)
    Xa, Xt, ya, yt = train_test_split(X, y, test_size=0.4, random_state=GRAINE, stratify=y)
    scores = {n: _modele(n).fit(Xa, ya).score(Xt, yt) for n in NOMS_MODELES}
    m = _modele(modele).fit(Xa, ya)
    (x0, x1), (y0, y1) = bornes(X[:, 0]), bornes(X[:, 1])
    return {
        "mesures": [mesure("Exactitude entraînement", pct(m.score(Xa, ya))),
                    mesure("Exactitude test", pct(scores[modele]), "sur 160 points jamais vus")],
        "graphiques": [
            {"type": "xy", "titre": "Frontière de décision (données simulées)",
             "x": {"nom": "Variable 1", "min": x0, "max": x1}, "y": {"nom": "Variable 2", "min": y0, "max": y1},
             "fond": fond(m, x0, x1, y0, y1),
             "series": [serie("Classe A", pts(*Xt[yt == 0].T), 1), serie("Classe B", pts(*Xt[yt == 1].T), 2)]},
            {"type": "barres", "titre": "Exactitude test des six modèles (données simulées)", "max": 1,
             "items": [{"nom": NOMS_MODELES[n], "v": s, "t": pct(s), "actif": n == modele}
                       for n, s in scores.items()]},
        ],
    }


def duel(jeu):
    X, y = xy(jeu)
    if jeu == "assurance":
        modeles = {
            "Régression linéaire": LinearRegression(),
            "SVM linéaire (SVR)": make_pipeline(StandardScaler(), SVR(kernel="linear", C=1000)),
            "k plus proches voisins": make_pipeline(StandardScaler(), KNeighborsRegressor(9)),
            "Arbre de décision": DecisionTreeRegressor(max_depth=5, random_state=GRAINE),
            "Forêt aléatoire": RandomForestRegressor(100, min_samples_leaf=5, random_state=GRAINE),
            "SVM noyau RBF (SVR)": make_pipeline(StandardScaler(), SVR(C=10000)),
        }
        plis, nom, ecrire = KFold(5, shuffle=True, random_state=GRAINE), "R²", dec
    else:
        modeles = {NOMS_MODELES[n]: _modele(n) for n in NOMS_MODELES}
        plis, nom, ecrire = StratifiedKFold(5, shuffle=True, random_state=GRAINE), "Exactitude", pct
    items = []
    for n, m in modeles.items():
        s = cross_val_score(make_pipeline(SimpleImputer(strategy="median"), m), X, y, cv=plis)
        items.append({"nom": n, "v": float(s.mean()), "t": f"{ecrire(s.mean())} (± {ecrire(s.std())})"})
    meilleur = max(items, key=lambda i: i["v"])
    meilleur["actif"] = True
    return {"mesures": [mesure("Meilleur score moyen", meilleur["t"].split(" (")[0], meilleur["nom"])],
            "graphiques": [{"type": "barres", "large": True, "max": 1, "items": items,
                            "titre": f"{nom} en validation croisée (5 plis ; ± = écart-type entre plis)"}]}


# ---------- 5. K-moyennes ----------

COLONNES_CLIENTS = {"revenu": ("Annual Income (k$)", "Revenu annuel (k$)"), "age": ("Age", "Âge (années)")}


def kmoyennes(variable, k):
    d = lire("clients")
    col, nom = COLONNES_CLIENTS[variable]
    X = d[[col, "Spending Score (1-100)"]].to_numpy(dtype=float)
    ech = StandardScaler().fit(X)
    Z = ech.transform(X)
    essais = {n: KMeans(n, n_init=10, random_state=GRAINE).fit(Z) for n in range(1, 9)}
    sil = {n: float(silhouette_score(Z, essais[n].labels_)) for n in range(2, 9)}
    m = essais[k]
    centres = ech.inverse_transform(m.cluster_centers_)
    # Numérotation stable : de gauche à droite.
    ordre = np.argsort(centres[:, 0])
    tailles = np.bincount(m.labels_, minlength=k)
    return {
        "mesures": [mesure("Silhouette", dec(sil[k]), "de −1 à 1 ; plus haut = groupes mieux séparés"),
                    mesure("Inertie", dec(m.inertia_, 1), "somme des distances² aux centres"),
                    mesure("Meilleure silhouette", f"k = {max(sil, key=sil.get)}")],
        "graphiques": [
            {"type": "xy", "titre": "Les clients et leurs groupes", "large": True,
             "x": {"nom": nom}, "y": {"nom": "Score de dépense"},
             "series": [serie(f"Groupe {r + 1} ({tailles[g]} clients)", pts(*X[m.labels_ == g].T), r + 1, "chiffres")
                        for r, g in enumerate(ordre)]
                       + [serie("Centre du groupe", pts(*centres[ordre].T), 0, "croix")]},
            {"type": "xy", "titre": "Méthode du coude : inertie selon k", "repere": k,
             "x": {"nom": "Nombre de groupes k", "entier": True}, "y": {"nom": "Inertie", "min": 0},
             "series": [serie("Inertie", pts(essais, [e.inertia_ for e in essais.values()]), 1, "ligne")]},
            {"type": "xy", "titre": "Silhouette selon k", "repere": k,
             "x": {"nom": "Nombre de groupes k", "entier": True}, "y": {"nom": "Silhouette", "min": 0},
             "series": [serie("Silhouette", pts(sil, sil.values()), 1, "ligne")]},
        ],
    }


# ---------- 6. Arbre de décision ----------

def _noeud(t, colonnes, i=0, niveau=0, limite=3):
    parts = t.value[i][0]
    n = {"n": int(t.n_node_samples[i]), "p": round(float(parts[1] / parts.sum()), 3)}
    if t.children_left[i] != -1:
        if niveau == limite:
            n["suite"] = True
        else:
            nom, s = colonnes[t.feature[i]], float(t.threshold[i])
            binaire = nom == "Femme" or nom.startswith("Embarqué")
            n["q"] = f"{nom} ?" if binaire else f"{nom} > {dec(s, 1)} ?"
            n["non"] = _noeud(t, colonnes, t.children_left[i], niveau + 1, limite)
            n["oui"] = _noeud(t, colonnes, t.children_right[i], niveau + 1, limite)
    return n


def arbre(profondeur, feuille):
    Xa, Xt, ya, yt = decoupe("titanic")
    imp = SimpleImputer(strategy="median").fit(Xa)
    A, T = imp.transform(Xa), imp.transform(Xt)
    profondeurs = list(range(1, 16))
    arbres = {p: DecisionTreeClassifier(max_depth=p, min_samples_leaf=feuille, random_state=GRAINE).fit(A, ya)
              for p in profondeurs}
    m = arbres[profondeur]
    ra = [arbres[p].score(A, ya) for p in profondeurs]
    rt = [arbres[p].score(T, yt) for p in profondeurs]
    return {
        "mesures": [mesure("Exactitude entraînement", pct(m.score(A, ya))),
                    mesure("Exactitude test", pct(m.score(T, yt)), "sur des passagers jamais vus"),
                    mesure("Feuilles", str(m.get_n_leaves()), "nombre de règles apprises")],
        "graphiques": [
            {"type": "arbre", "titre": "L'arbre appris (3 premiers niveaux)", "large": True,
             "racine": _noeud(m.tree_, list(Xa.columns))},
            {"type": "xy", "titre": "Exactitude selon la profondeur", "large": True, "repere": profondeur,
             "x": {"nom": "Profondeur maximale", "entier": True}, "y": {"nom": "Exactitude"},
             "series": [serie("Entraînement", pts(profondeurs, ra), 1, "ligne"),
                        serie("Test", pts(profondeurs, rt), 2, "ligne")]},
        ],
    }


# ---------- 7. Forêt aléatoire ----------

def foret(arbres, profondeur):
    Xa, Xt, ya, yt = decoupe("vin")
    p = None if profondeur == "illimitee" else int(profondeur)
    m = RandomForestClassifier(200, max_depth=p, random_state=GRAINE).fit(Xa, ya)
    # Vote cumulé : le score d'une forêt de n arbres est lu dans les n premiers arbres.
    votes = np.cumsum([e.predict_proba(Xt.to_numpy())[:, 1] for e in m.estimators_], axis=0)
    tailles = np.arange(1, 201)
    scores = [accuracy_score(yt, v / n > 0.5) for n, v in zip(tailles, votes)]
    seuls = [e.score(Xt.to_numpy(), yt) for e in m.estimators_]
    m.estimators_ = m.estimators_[:arbres]
    m.n_estimators = arbres
    imp = permutation_importance(m, Xt, yt, n_repeats=5, random_state=GRAINE).importances_mean
    tri = sorted(zip(Xa.columns, imp), key=lambda c: -c[1])
    return {
        "mesures": [mesure("Forêt, entraînement", pct(m.score(Xa, ya))),
                    mesure("Forêt, test", pct(scores[arbres - 1]), f"{arbres} arbre{'s' if arbres > 1 else ''}"),
                    mesure("Un arbre seul, test", pct(np.mean(seuls)), "moyenne des 200 arbres pris un par un")],
        "graphiques": [
            {"type": "xy", "titre": "Exactitude test selon le nombre d'arbres", "repere": arbres,
             "x": {"nom": "Nombre d'arbres", "entier": True}, "y": {"nom": "Exactitude"},
             "series": [serie("Forêt", pts(tailles, scores), 1, "ligne")]},
            {"type": "barres", "titre": "Importance : exactitude perdue si on mélange la variable",
             "items": [{"nom": n, "v": float(v), "t": f"{100 * v:+.1f} pts".replace(".", ",")} for n, v in tri]},
        ],
    }


# ---------- 8. SVM ----------

def svm(noyau, c, gamma):
    Xa, Xt, ya, yt = decoupe("cancer")
    cols = ["radius_mean", "texture_mean"]
    a, t = Xa[cols].to_numpy(), Xt[cols].to_numpy()
    m = make_pipeline(StandardScaler(), SVC(kernel=noyau, C=float(c), gamma=float(gamma), degree=3)).fit(a, ya)
    complet = make_pipeline(StandardScaler(), SVC(kernel=noyau, C=float(c))).fit(Xa, ya)
    (x0, x1), (y0, y1) = bornes(a[:, 0]), bornes(a[:, 1])
    sv = a[m[-1].support_]
    ya = ya.to_numpy()
    return {
        "mesures": [mesure("Exactitude entraînement", pct(m.score(a, ya))),
                    mesure("Exactitude test", pct(m.score(t, yt)), "avec 2 variables"),
                    mesure("Vecteurs de support", f"{len(sv)} / {len(a)}", "points qui fixent la frontière"),
                    mesure("Test avec les 30 variables", pct(complet.score(Xt, yt)),
                           "même noyau et même C, gamma automatique")],
        "graphiques": [
            {"type": "xy", "titre": "Frontière du SVM sur les tumeurs d'entraînement", "large": True,
             "x": {"nom": "Rayon moyen", "min": x0, "max": x1}, "y": {"nom": "Texture moyenne", "min": y0, "max": y1},
             "fond": fond(m, x0, x1, y0, y1, 90),
             "series": [serie("Bénigne", pts(*a[ya == 0].T), 1), serie("Maligne", pts(*a[ya == 1].T), 2),
                        serie("Vecteur de support", pts(*sv.T), 0, "anneau")]},
        ],
    }


# ---------- 9. Réduction de dimension ----------

def reduction(jeu, methode, normaliser):
    X, y = xy(jeu)
    noms = {"cancer": {0: "Bénigne", 1: "Maligne"}, "vin": {0: "Moyen", 1: "Bon"},
            "iris": {"setosa": "Setosa", "versicolor": "Versicolor", "virginica": "Virginica"}}[jeu]
    prep = [StandardScaler()] if normaliser == "oui" else []
    Z = make_pipeline(*prep).fit_transform(X) if prep else X.to_numpy(dtype=float)
    acp = PCA().fit(Z)
    cumul = np.cumsum(acp.explained_variance_ratio_)
    if methode == "acp":
        P, axes = acp.transform(Z)[:, :2], ("Composante 1", "Composante 2")
    else:
        P, axes = TSNE(2, perplexity=30, random_state=GRAINE).fit_transform(Z), ("t-SNE 1", "t-SNE 2")
    plis = StratifiedKFold(5, shuffle=True, random_state=GRAINE)
    reg = lambda: LogisticRegression(max_iter=5000)
    tout = cross_val_score(make_pipeline(StandardScaler(), reg()), X, y, cv=plis).mean()
    deux = cross_val_score(make_pipeline(*prep, PCA(2), StandardScaler(), reg()), X, y, cv=plis).mean()
    axe = acp.components_[0]
    poids = sorted(zip(X.columns, axe), key=lambda c: -abs(c[1]))[:8]
    return {
        "mesures": [mesure("Variance gardée par 2 axes d'ACP", pct(cumul[1]), f"sur {X.shape[1]} variables"),
                    mesure("Axes pour garder 95 %", str(int(np.searchsorted(cumul, 0.95) + 1))),
                    mesure("Exactitude, toutes les variables", pct(tout), "régression logistique"),
                    mesure("Exactitude, 2 axes d'ACP", pct(deux), "même modèle")],
        "graphiques": [
            {"type": "xy", "titre": f"{X.shape[1]} variables résumées en 2 ({'ACP' if methode == 'acp' else 't-SNE'})",
             "large": True, "x": {"nom": axes[0]}, "y": {"nom": axes[1]},
             "series": [serie(n, pts(*P[(y == c).to_numpy()].T), i + 1) for i, (c, n) in enumerate(noms.items())]},
            {"type": "xy", "titre": "ACP : variance cumulée selon le nombre d'axes",
             "x": {"nom": "Nombre d'axes", "entier": True}, "y": {"nom": "Part de variance", "min": 0, "max": 1},
             "series": [serie("Variance cumulée", pts(range(1, len(cumul) + 1), cumul), 1, "ligne")]},
            {"type": "barres", "titre": "Ce qui compose le premier axe de l'ACP",
             "items": [{"nom": n, "v": float(v), "t": f"{v:+.2f}".replace(".", ",")} for n, v in poids]},
        ],
    }


# ---------- Réglages proposés à l'écran ----------

def curseur(cle, nom, mini, maxi, defaut, pas=1, unite=""):
    return {"cle": cle, "nom": nom, "type": "curseur", "min": mini, "max": maxi, "pas": pas,
            "defaut": defaut, "unite": unite}


def choix(cle, nom, options, defaut):
    return {"cle": cle, "nom": nom, "type": "choix", "options": options, "defaut": defaut}


def cases(cle, nom, options, defaut):
    return {"cle": cle, "nom": nom, "type": "cases", "options": options, "defaut": ",".join(defaut),
            "couleurs": COULEURS}


LABOS = {
    "regression": (regression, [
        choix("variable", "Variable", {"IMC": "IMC", "Âge": "Âge"}, "IMC"),
        choix("population", "Assurés", {"tous": "Tous", "fumeurs": "Fumeurs", "non_fumeurs": "Non-fumeurs"}, "tous"),
        curseur("degre", "Degré du polynôme", 1, 12, 1)]),
    "colonnes": (colonnes, [
        cases("base", "Colonnes de départ", COLONNES_BASE, COLONNES_BASE),
        cases("aides", "Colonnes d'aide à ajouter", COLONNES_AIDE, [])]),
    "penalite": (penalite, [choix("methode", "Méthode", {"ridge": "Ridge", "lasso": "Lasso"}, "ridge"),
                            curseur("force", "Force de la pénalité", 0, 10, 0)]),
    "audit": (audit, [choix("jeu", "Jeu Kaggle", {"titanic": "Titanic", "assurance": "Assurance", "cancer": "Cancer du sein",
                                                  "vin": "Vin rouge", "clients": "Clients", "iris": "Iris"}, "titanic")]),
    "nettoyage": (nettoyage, [
        choix("probleme", "Erreur à introduire", PROBLEMES, "frais"),
        curseur("part", "Part des lignes abîmées", 0, 20, 5, 1, " %"),
        choix("traitement", "Traitement", TRAITEMENTS, "rien"),
        choix("vue", "Affichage", {"tout": "Tout voir", "zoom": "Zoom sur les vraies valeurs"}, "tout")]),
    "manquants": (manquants, [choix("modele", "Modèle", {"logistique": "Régression logistique", "foret": "Forêt aléatoire"}, "logistique")]),
    "classification": (classification, [curseur("seuil", "Seuil de décision", 5, 95, 50, 5, " %")]),
    "frontieres": (frontieres, [
        choix("forme", "Forme des données", {"lunes": "Deux lunes", "cercles": "Cercles emboîtés",
                                             "nuages": "Deux nuages"}, "lunes"),
        choix("modele", "Modèle", NOMS_MODELES, "logistique"),
        curseur("bruit", "Bruit", 5, 40, 20, 5, " %")]),
    "duel": (duel, [choix("jeu", "Jeu Kaggle", {"assurance": "Assurance (régression)", "titanic": "Titanic",
                                                "cancer": "Cancer du sein", "vin": "Vin rouge"}, "assurance")]),
    "kmoyennes": (kmoyennes, [
        choix("variable", "Axe horizontal", {"revenu": "Revenu annuel", "age": "Âge"}, "revenu"),
        curseur("k", "Nombre de groupes k", 2, 8, 3)]),
    "arbre": (arbre, [curseur("profondeur", "Profondeur maximale", 1, 15, 3),
                      curseur("feuille", "Passagers minimum par feuille", 1, 30, 1)]),
    "foret": (foret, [
        curseur("arbres", "Nombre d'arbres", 1, 200, 10),
        choix("profondeur", "Profondeur des arbres", {"2": "2", "5": "5", "10": "10", "illimitee": "Illimitée"},
              "illimitee")]),
    "svm": (svm, [
        choix("noyau", "Noyau", {"linear": "Linéaire", "poly": "Polynomial (degré 3)", "rbf": "RBF (gaussien)"}, "linear"),
        choix("c", "C (sévérité)", {v: v.replace(".", ",") for v in ("0.01", "0.1", "1", "10", "100")}, "1"),
        choix("gamma", "Gamma (noyaux courbes)", {v: v.replace(".", ",") for v in ("0.1", "0.5", "2", "10", "50")}, "0.5")]),
    "reduction": (reduction, [
        choix("jeu", "Jeu Kaggle", {"cancer": "Cancer du sein", "iris": "Iris", "vin": "Vin rouge"}, "cancer"),
        choix("methode", "Méthode", {"acp": "ACP", "tsne": "t-SNE"}, "acp"),
        choix("normaliser", "Standardiser d'abord", {"oui": "Oui", "non": "Non"}, "oui")]),
}


def valider(nom, args):
    """Convertit les paramètres de l'URL ; lève ValueError si une valeur sort des réglages."""
    valeurs = []
    for r in LABOS[nom][1]:
        brut = args.get(r["cle"], r["defaut"])
        if r["type"] == "curseur":
            v = int(brut)
            if not r["min"] <= v <= r["max"]:
                raise ValueError(r["cle"])
        elif r["type"] == "cases":
            demandees = set(filter(None, brut.split(",")))
            if not demandees <= set(r["options"]):
                raise ValueError(r["cle"])
            v = tuple(c for c in r["options"] if c in demandees)
        else:
            v = brut
            if v not in r["options"]:
                raise ValueError(r["cle"])
        valeurs.append(v)
    return tuple(valeurs)


@lru_cache(maxsize=256)
def calculer(nom, valeurs):
    return LABOS[nom][0](*valeurs)
