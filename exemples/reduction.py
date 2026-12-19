import pandas as pd
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

df = pd.read_csv("data/breast_cancer.csv")  # « data.csv » dans l'archive Kaggle
X = df.drop(columns=["id", "diagnosis"]).dropna(axis=1, how="all")
y = (df["diagnosis"] == "M").astype(int)

# Combien d'axes faut-il pour garder 95 % de la variance ?
acp = PCA(n_components=0.95).fit(StandardScaler().fit_transform(X))
print(f"{X.shape[1]} variables -> {acp.n_components_} axes pour 95 % de la variance")

# Que perd-on à prédire avec moins de dimensions ?
for n in (1, 2, 5, 10, 30):
    modele = make_pipeline(StandardScaler(), PCA(n), LogisticRegression(max_iter=5000))
    print(f"{n:2} axes : exactitude {cross_val_score(modele, X, y, cv=5).mean():.1%}")
