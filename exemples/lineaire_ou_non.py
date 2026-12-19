import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold, cross_val_score

df = pd.read_csv("data/insurance.csv").drop_duplicates()
X = pd.get_dummies(df.drop(columns="charges"), drop_first=True, dtype=int)
y = df["charges"]

modeles = {
    "Linéaire (régression)": LinearRegression(),
    "Non linéaire (forêt)": RandomForestRegressor(100, min_samples_leaf=5, random_state=42),
}

# Validation croisée : 5 examens différents, donc un score plus fiable
plis = KFold(5, shuffle=True, random_state=42)
for nom, modele in modeles.items():
    scores = cross_val_score(modele, X, y, cv=plis)
    print(f"{nom:24} R² = {scores.mean():.2f} ± {scores.std():.2f}")
