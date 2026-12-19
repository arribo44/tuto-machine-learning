# Tuto machine learning

Neuf leçons interactives en français : régression, nettoyage des données, classification, linéaire ou non linéaire, k-moyennes,
arbres de décision, forêts aléatoires, SVM et réduction de dimension.

## Lancer

```bash
python3 -m venv .venv                          # si le dossier .venv n'existe pas
.venv/bin/pip install -r requirements.txt
.venv/bin/python app.py
```

Puis ouvrir <http://127.0.0.1:5000>. Les jeux Kaggle se téléchargent depuis la page « Jeux de données ».

## Organisation

| Fichier | Rôle |
|---|---|
| `app.py` | Les pages et l'API (Flask) |
| `lecons.py` | Les textes des leçons et les quiz |
| `labos.py` | Les modèles scikit-learn et leurs graphiques |
| `liens.py` | Les liens Wikipédia, posés automatiquement dans les textes |
| `donnees.py` | Téléchargement et lecture des jeux Kaggle |
| `exemples/` | Un script autonome par leçon, avec son résultat attendu |
| `static/`, `templates/` | L'interface ; les quatre thèmes sont en tête de `static/style.css`, les dessins dans `templates/illustrations/` |

## Tests

```bash
.venv/bin/python -m unittest discover tests
```
