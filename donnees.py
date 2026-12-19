"""Jeux de données Kaggle : description, téléchargement et lecture."""
import io
import os
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

DOSSIER = Path(__file__).parent / "data"
TAILLE_MAX = 20 * 1024 * 1024

JEUX = {
    "assurance": {
        "titre": "Medical Cost Personal Datasets",
        "kaggle": "mirichoi0218/insurance",
        "fichier": "insurance.csv",
        "colonnes": ["age", "sex", "bmi", "children", "smoker", "region", "charges"],
        "resume": "1 338 assurés américains : âge, IMC, tabac, région et frais médicaux annuels.",
        "cible": "charges (un montant en dollars)",
    },
    "titanic": {
        "titre": "Titanic Dataset",
        "kaggle": "yasserh/titanic-dataset",
        "fichier": "Titanic-Dataset.csv",
        "colonnes": ["Survived", "Pclass", "Sex", "Age", "SibSp", "Parch", "Fare", "Embarked"],
        "resume": "891 passagers du Titanic : classe, sexe, âge, prix du billet et survie.",
        "cible": "Survived (0 = décédé, 1 = survivant)",
    },
    "cancer": {
        "titre": "Breast Cancer Wisconsin (Diagnostic)",
        "kaggle": "uciml/breast-cancer-wisconsin-data",
        "fichier": "data.csv",
        "local": "breast_cancer.csv",
        "colonnes": ["diagnosis", "radius_mean", "texture_mean"],
        "resume": "569 tumeurs du sein décrites par 30 mesures de noyaux cellulaires.",
        "cible": "diagnosis (M = maligne, B = bénigne)",
    },
    "clients": {
        "titre": "Mall Customer Segmentation Data",
        "kaggle": "vjchoudhary7/customer-segmentation-tutorial-in-python",
        "fichier": "Mall_Customers.csv",
        "colonnes": ["Age", "Annual Income (k$)", "Spending Score (1-100)"],
        "resume": "200 clients d'un centre commercial : âge, revenu annuel et score de dépense.",
        "cible": "aucune : c'est de l'apprentissage non supervisé",
    },
    "vin": {
        "titre": "Red Wine Quality",
        "kaggle": "uciml/red-wine-quality-cortez-et-al-2009",
        "fichier": "winequality-red.csv",
        "colonnes": ["alcohol", "sulphates", "volatile acidity", "quality"],
        "resume": "1 599 vins rouges portugais : 11 mesures chimiques et une note de dégustation.",
        "cible": "quality (note), transformée ici en « bon » (6 ou plus) ou « moyen »",
    },
    "iris": {
        "titre": "Iris Species",
        "kaggle": "uciml/iris",
        "fichier": "Iris.csv",
        "colonnes": ["SepalLengthCm", "SepalWidthCm", "PetalLengthCm", "PetalWidthCm", "Species"],
        "resume": "150 fleurs de trois espèces d'iris, décrites par 4 longueurs et largeurs.",
        "cible": "Species (trois espèces)",
    },
}


class JeuAbsent(Exception):
    def __init__(self, cle):
        super().__init__(cle)
        self.cle = cle


def chemin(cle):
    return DOSSIER / JEUX[cle].get("local", JEUX[cle]["fichier"])


def url(cle):
    return f"https://www.kaggle.com/datasets/{JEUX[cle]['kaggle']}"


def present(cle):
    return chemin(cle).is_file()


def lire(cle):
    if not present(cle):
        raise JeuAbsent(cle)
    return pd.read_csv(chemin(cle))


def telecharger(cle):
    """Télécharge l'archive publique et n'en garde que le CSV attendu."""
    jeu = JEUX[cle]
    requete = urllib.request.Request(
        f"https://www.kaggle.com/api/v1/datasets/download/{jeu['kaggle']}",
        headers={"User-Agent": "tuto-ml"},
    )
    with urllib.request.urlopen(requete, timeout=30) as reponse:
        contenu = reponse.read(TAILLE_MAX + 1)
    if len(contenu) > TAILLE_MAX:
        raise ValueError("archive trop volumineuse")
    with zipfile.ZipFile(io.BytesIO(contenu)) as archive:
        if archive.getinfo(jeu["fichier"]).file_size > TAILLE_MAX:
            raise ValueError("fichier trop volumineux")
        brut = archive.read(jeu["fichier"])
    manquantes = set(jeu["colonnes"]) - set(pd.read_csv(io.BytesIO(brut), nrows=5).columns)
    if manquantes:
        raise ValueError(f"colonnes absentes : {', '.join(sorted(manquantes))}")
    DOSSIER.mkdir(exist_ok=True)
    provisoire = chemin(cle).with_suffix(".partiel")
    provisoire.write_bytes(brut)
    os.replace(provisoire, chemin(cle))


def xy(cle):
    """Variables explicatives (encodées en nombres) et cible, prêtes pour scikit-learn."""
    d = lire(cle)
    if cle == "assurance":
        d = d.drop_duplicates()
        X = pd.DataFrame({
            "Âge": d["age"], "IMC": d["bmi"], "Enfants": d["children"],
            "Homme": (d["sex"] == "male").astype(int),
            "Fumeur": (d["smoker"] == "yes").astype(int),
        })
        for region in ("northwest", "southeast", "southwest"):
            X[f"Région {region}"] = (d["region"] == region).astype(int)
        return X, d["charges"]
    if cle == "titanic":
        X = pd.DataFrame({
            "Classe": d["Pclass"], "Femme": (d["Sex"] == "female").astype(int),
            "Âge": d["Age"], "Frères/sœurs/conjoint": d["SibSp"],
            "Parents/enfants": d["Parch"], "Prix du billet": d["Fare"],
            "Embarqué à Cherbourg": (d["Embarked"] == "C").astype(int),
        })
        return X, d["Survived"]
    if cle == "cancer":
        X = d.drop(columns=["id", "diagnosis"], errors="ignore")
        X = X.loc[:, ~X.columns.str.startswith("Unnamed")]
        return X, (d["diagnosis"] == "M").astype(int)
    if cle == "vin":
        # Le fichier contient des vins en double : les garder ferait fuiter
        # des lignes d'entraînement dans le test.
        d = d.drop_duplicates()
        return d.drop(columns="quality"), (d["quality"] >= 6).astype(int)
    if cle == "iris":
        return d.drop(columns=["Id", "Species"], errors="ignore"), d["Species"].str.replace("Iris-", "")
    raise KeyError(cle)
