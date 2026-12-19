import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

df = pd.read_csv("data/Mall_Customers.csv")
colonnes = ["Annual Income (k$)", "Spending Score (1-100)"]

# Indispensable : sans mise à l'échelle, la plus grande unité domine les distances
X = StandardScaler().fit_transform(df[colonnes])

# Essayer plusieurs valeurs de k
for k in range(2, 9):
    modele = KMeans(n_clusters=k, n_init=10, random_state=42).fit(X)
    print(f"k={k}  silhouette={silhouette_score(X, modele.labels_):.2f}  inertie={modele.inertia_:.0f}")

# Décrire les groupes du meilleur k
df["groupe"] = KMeans(n_clusters=5, n_init=10, random_state=42).fit_predict(X)
print(df.groupby("groupe")[["Age", *colonnes]].mean().round(0))
