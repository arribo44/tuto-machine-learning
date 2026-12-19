import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

# Attention : ce fichier contient des lignes en double, à retirer avant de découper
df = pd.read_csv("data/winequality-red.csv").drop_duplicates()
X = df.drop(columns="quality")
y = (df["quality"] >= 6).astype(int)  # 1 = bon vin
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y)

arbre = DecisionTreeClassifier(random_state=42).fit(X_train, y_train)
foret = RandomForestClassifier(n_estimators=200, random_state=42).fit(X_train, y_train)
print(f"Un arbre   : {arbre.score(X_test, y_test):.1%}")
print(f"200 arbres : {foret.score(X_test, y_test):.1%}")

# Quelles variables comptent ? On mélange chacune et on mesure la perte
imp = permutation_importance(foret, X_test, y_test, n_repeats=5, random_state=42)
print(pd.Series(imp.importances_mean, X.columns).sort_values(ascending=False).round(3))
