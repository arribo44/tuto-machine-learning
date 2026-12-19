import pandas as pd
from sklearn.metrics import classification_report
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

df = pd.read_csv("data/breast_cancer.csv")  # « data.csv » dans l'archive Kaggle
X = df.drop(columns=["id", "diagnosis"]).dropna(axis=1, how="all")
y = (df["diagnosis"] == "M").astype(int)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y)

# Un SVM raisonne en distances : toujours mettre à l'échelle
pipeline = make_pipeline(StandardScaler(), SVC())
grille = [
    {"svc__kernel": ["linear"], "svc__C": [0.01, 0.1, 1, 10]},
    {"svc__kernel": ["rbf"], "svc__C": [0.1, 1, 10, 100], "svc__gamma": ["scale", 0.01, 0.1]},
]
recherche = GridSearchCV(pipeline, grille, cv=5).fit(X_train, y_train)

print("Meilleurs réglages :", recherche.best_params_)
print(classification_report(y_test, recherche.predict(X_test), target_names=["bénigne", "maligne"]))
