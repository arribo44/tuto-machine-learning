import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

# 1. Charger les données et transformer les textes en colonnes 0/1
df = pd.read_csv("data/insurance.csv").drop_duplicates()
X = pd.get_dummies(df.drop(columns="charges"), drop_first=True, dtype=int)
y = df["charges"]

# 2. Garder 25 % des lignes de côté pour l'examen final
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)

# 3. Apprendre, puis prédire sur des assurés jamais vus
modele = LinearRegression().fit(X_train, y_train)
pred = modele.predict(X_test)
print(f"R² test        : {r2_score(y_test, pred):.2f}")
print(f"Erreur moyenne : {mean_absolute_error(y_test, pred):.0f} $")

# 4. Aider le modèle : l'effet de l'IMC dépend du tabac
for X_ in (X_train, X_test):
    X_.insert(0, "imc_x_fumeur", X_["bmi"] * X_["smoker_yes"])
modele = LinearRegression().fit(X_train, y_train)
print(f"R² avec croisement IMC × fumeur : {modele.score(X_test, y_test):.2f}")
