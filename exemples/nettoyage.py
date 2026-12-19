import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

# 1. Inspecter : cases vides, doublons, étendue de chaque colonne
titanic = pd.read_csv("data/Titanic-Dataset.csv")
vides = titanic.isna().sum()
print("Cases vides :", vides[vides > 0].to_dict())
print("Lignes sans aucun vide :", len(titanic.dropna()), "sur", len(titanic))
vin = pd.read_csv("data/winequality-red.csv")
print("Vins en double :", vin.duplicated().sum(), "sur", len(vin))

# 2. Une valeur extrême n'est pas toujours une erreur
df = pd.read_csv("data/insurance.csv").drop_duplicates()
q1, q3 = df["charges"].quantile([0.25, 0.75])
extreme = df["charges"] > q3 + 1.5 * (q3 - q1)
print("Frais extrêmes :", extreme.sum(), "dont fumeurs :", (df[extreme]["smoker"] == "yes").sum())

# 3. Ce que coûte une vraie erreur : 1 % d'âges notés 999
# (découpage différent de celui du site : les scores changent un peu, pas la conclusion)
non_fumeurs = df[df["smoker"] == "no"]
X_train, X_test, y_train, y_test = train_test_split(
    non_fumeurs[["age"]].astype(float), non_fumeurs["charges"], test_size=0.25, random_state=42)
abime = X_train.copy()
abime.loc[abime.sample(frac=0.01, random_state=42).index, "age"] = 999

# 4. Réparer : un âge impossible devient une case vide, remplie par la médiane de l'entraînement
repare = abime.where(abime["age"].between(0, 120))
modele = make_pipeline(SimpleImputer(strategy="median"), LinearRegression())
for nom, donnees in [("propres", X_train), ("abîmées", abime), ("réparées", repare)]:
    print(f"Données {nom:9} R² test = {modele.fit(donnees, y_train).score(X_test, y_test):.2f}")
