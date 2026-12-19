import pandas as pd
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.tree import DecisionTreeClassifier, export_text

df = pd.read_csv("data/Titanic-Dataset.csv")
df["Femme"] = (df["Sex"] == "female").astype(int)
X = df[["Pclass", "Femme", "Age", "SibSp", "Parch", "Fare"]]
y = df["Survived"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y)

# Remplacer les âges manquants par la médiane de l'entraînement
mediane = X_train["Age"].median()
X_train, X_test = X_train.fillna({"Age": mediane}), X_test.fillna({"Age": mediane})

# Choisir la profondeur par validation croisée, sans regarder le test
recherche = GridSearchCV(DecisionTreeClassifier(random_state=42),
                         {"max_depth": [2, 3, 4, 5, 8, None], "min_samples_leaf": [1, 5, 10]}, cv=5)
recherche.fit(X_train, y_train)
print("Meilleurs réglages :", recherche.best_params_)
print(f"Exactitude test    : {recherche.score(X_test, y_test):.1%}")

# Lire les règles apprises
petit = DecisionTreeClassifier(max_depth=3, random_state=42).fit(X_train, y_train)
print(export_text(petit, feature_names=list(X.columns)))
