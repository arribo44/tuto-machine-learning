import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

df = pd.read_csv("data/Titanic-Dataset.csv")
df["Femme"] = (df["Sex"] == "female").astype(int)
X = df[["Pclass", "Femme", "Age", "SibSp", "Parch", "Fare"]]
y = df["Survived"]

# stratify=y garde la même proportion de survivants dans les deux parties
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y)

# Le pipeline apprend la médiane et l'échelle sur l'entraînement seulement
modele = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression())
modele.fit(X_train, y_train)

proba = modele.predict_proba(X_test)[:, 1]
seuil = 0.5  # à changer selon le coût des erreurs
print(classification_report(y_test, proba >= seuil, target_names=["décédé", "survivant"]))
print(f"AUC : {roc_auc_score(y_test, proba):.2f}")
