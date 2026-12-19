"""Liens Wikipédia posés automatiquement sur la première mention de chaque notion dans une page.

Pour ajouter un lien : une ligne (expression, langue, titre de l'article) dans NOTIONS.
"""
import re
from urllib.parse import quote

NOTIONS = [
    # Apprentissage
    (r"[Mm]achine learning", "fr", "Apprentissage automatique"),
    (r"[Dd]eep learning", "fr", "Apprentissage profond"),
    (r"[Rr]éseaux? de neurones", "fr", "Réseau de neurones artificiels"),
    (r"[Nn]on supervisé", "fr", "Apprentissage non supervisé"),
    (r"[Ss]upervisé", "fr", "Apprentissage supervisé"),
    (r"[Ss]urapprentissage", "fr", "Surapprentissage"),
    (r"[Bb]iais-variance", "fr", "Dilemme biais-variance"),
    (r"[Vv]alidation croisée", "fr", "Validation croisée"),
    (r"troisième partie", "fr", "Jeux d'entrainement, de validation et de test"),
    (r"fuite de données", "en", "Leakage (machine learning)"),
    # Modèles
    (r"[Rr]égressions? linéaires?", "fr", "Régression linéaire"),
    (r"[Rr]égression logistique", "fr", "Régression logistique"),
    (r"polynôme", "fr", "Fonction polynomiale"),
    (r"[Rr]égularisation", "fr", "Régularisation (mathématiques)"),
    (r"Ridge", "fr", "Régularisation de Tikhonov"),
    (r"Lasso", "fr", "Lasso (statistiques)"),
    (r"Huber", "en", "Huber loss"),
    (r"k plus proches voisins", "fr", "Méthode des k plus proches voisins"),
    (r"[Kk]-moyennes", "fr", "K-moyennes"),
    (r"DBSCAN", "fr", "DBSCAN"),
    (r"classification hiérarchique", "fr", "Regroupement hiérarchique"),
    (r"mélanges gaussiens", "fr", "Modèle de mélange gaussien"),
    (r"[Aa]rbres? de décision", "fr", "Arbre de décision (apprentissage)"),
    (r"indice de Gini", "en", "Decision tree learning"),
    (r"élagage", "en", "Decision tree pruning"),
    (r"[Ff]orêts? aléatoires?", "fr", "Forêt d'arbres décisionnels"),
    (r"bagging", "fr", "Bootstrap aggregating"),
    (r"[Gg]radient boosting", "en", "Gradient boosting"),
    (r"[Bb]oosting", "fr", "Boosting"),
    (r"One-Class SVM", "en", "One-class classification"),
    (r"SVM", "fr", "Machine à vecteurs de support"),
    (r"noyau", "fr", "Astuce du noyau"),
    (r"réduction de dimension", "fr", "Réduction de la dimensionnalité"),
    (r"ACP", "fr", "Analyse en composantes principales"),
    (r"t-SNE", "fr", "Algorithme t-SNE"),
    (r"UMAP", "en", "Nonlinear dimensionality reduction"),
    (r"analyse discriminante", "fr", "Analyse discriminante linéaire"),
    # Mesures et statistiques
    (r"R²", "fr", "Coefficient de détermination"),
    (r"[Mm]atrice de confusion", "fr", "Matrice de confusion"),
    (r"rappel", "fr", "Précision et rappel"),
    (r"score F1", "fr", "F-mesure"),
    (r"courbe ROC", "fr", "Courbe ROC"),
    (r"silhouette", "fr", "Silhouette (clustering)"),
    (r"coude", "en", "Elbow method (clustering)"),
    (r"variance", "fr", "Variance (mathématiques)"),
    (r"[Mm]édiane", "fr", "Médiane (statistiques)"),
    (r"écart interquartile", "fr", "Écart interquartile"),
    (r"écart-type", "fr", "Écart type"),
    (r"logarithme", "fr", "Logarithme"),
    (r"pas une cause|preuve de cause|association et cause", "fr", "Corrélation n'implique pas causalité"),
    # Préparation des données
    (r"[Ss]tandardis(?:er|ation|ées?)|[Mm]ise à l(?:'|&#39;)échelle", "fr", "Variable centrée réduite"),
    (r"[Vv]aleurs? aberrantes?", "fr", "Donnée aberrante"),
    (r"[Dd]onnées? manquantes?|[Vv]aleurs manquantes", "fr", "Données manquantes"),
    (r"ingénierie des variables", "fr", "Ingénierie des caractéristiques"),
    (r"sélection de variables", "en", "Feature selection"),
    (r"[Ss]éries temporelles", "fr", "Série temporelle"),
    # Noms propres et outils
    (r"scikit-learn", "fr", "Scikit-learn"),
    (r"pandas", "fr", "Pandas"),
    (r"NumPy", "fr", "NumPy"),
    (r"XGBoost", "fr", "XGBoost"),
    (r"LightGBM", "en", "LightGBM"),
    (r"CatBoost", "en", "CatBoost"),
    (r"PyTorch", "fr", "PyTorch"),
    (r"TensorFlow", "fr", "TensorFlow"),
    (r"Keras", "fr", "Keras"),
    (r"Spark", "fr", "Apache Spark"),
    (r"Python", "fr", "Python (langage)"),
    (r"Kaggle", "fr", "Kaggle"),
    (r"CSV", "fr", "Comma-separated values"),
    (r"IMC", "fr", "Indice de masse corporelle"),
    (r"Titanic", "fr", "Naufrage du Titanic"),
    (r"Iris", "fr", "Iris de Fisher"),
]
# Les expressions les plus longues d'abord : « non supervisé » avant « supervisé ».
_TRI = sorted(NOTIONS, key=lambda n: -len(n[0]))
_MOTIF = re.compile("|".join(rf"(?P<n{i}>(?<![\w-])(?:{m})(?![\w-]))" for i, (m, _, _) in enumerate(_TRI)))
_BALISE = re.compile(r"(<!--.*?-->|<[^>]+>)", re.S)
# Pas de lien dans les titres, le code, les commandes, les quiz ni les liens existants.
_EXCLUES = {"a", "h1", "h2", "h3", "code", "pre", "button", "form", "fieldset", "thead", "summary", "svg"}


def adresse(langue, titre):
    return f"https://{langue}.wikipedia.org/wiki/{quote(titre.replace(' ', '_'), safe='(),')}"


def lier(html):
    """Ajoute les liens dans <main> ; chaque article n'est lié qu'une fois par page."""
    debut, fin = html.find("<main"), html.rfind("</main>")
    if debut < 0 or fin < 0:
        return html
    vus, ouvertes, sortie = set(), [], []

    def remplacer(m):
        _, langue, titre = _TRI[int(m.lastgroup[1:])]
        if titre in vus:
            return m[0]
        vus.add(titre)
        info = "Wikipédia" if langue == "fr" else "Wikipédia en anglais"
        return (f'<a class="wiki" href="{adresse(langue, titre)}" hreflang="{langue}" target="_blank" '
                f'rel="noopener" title="{info}">{m[0]}</a>')

    for bout in _BALISE.split(html[debut:fin]):
        if bout.startswith("<"):
            nom = re.match(r"</?([a-z0-9]+)", bout)
            if nom and nom[1] in _EXCLUES:
                if bout.startswith("</"):
                    ouvertes.pop()
                else:
                    ouvertes.append(nom[1])
            sortie.append(bout)
        else:
            sortie.append(bout if ouvertes else _MOTIF.sub(remplacer, bout))
    return html[:debut] + "".join(sortie) + html[fin:]


# Articles principaux de chaque leçon, affichés sous son titre.
SUJETS = {cle: [(nom, langue, adresse(langue, titre)) for nom, langue, titre in articles] for cle, articles in {
    "regression": [("Régression linéaire", "fr", "Régression linéaire"), ("Ridge", "fr", "Régularisation de Tikhonov"),
                   ("Lasso", "fr", "Lasso (statistiques)")],
    "nettoyage": [("Nettoyage de données", "fr", "Nettoyage de données"), ("Données manquantes", "fr", "Données manquantes"),
                  ("Donnée aberrante", "fr", "Donnée aberrante")],
    "classification": [("Classement automatique", "fr", "Classement automatique"),
                       ("Régression logistique", "fr", "Régression logistique")],
    "lineaire": [("Dilemme biais-variance", "fr", "Dilemme biais-variance")],
    "kmoyennes": [("K-moyennes", "fr", "K-moyennes"), ("Partitionnement de données", "fr", "Partitionnement de données")],
    "arbre": [("Arbre de décision", "fr", "Arbre de décision (apprentissage)")],
    "foret": [("Forêt aléatoire", "fr", "Forêt d'arbres décisionnels")],
    "svm": [("Machine à vecteurs de support", "fr", "Machine à vecteurs de support")],
    "reduction": [("Réduction de la dimensionnalité", "fr", "Réduction de la dimensionnalité"),
                  ("ACP", "fr", "Analyse en composantes principales"), ("t-SNE", "fr", "Algorithme t-SNE")],
}.items()}
