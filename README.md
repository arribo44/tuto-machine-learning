# Tuto machine learning

Neuf leçons interactives en français : régression, nettoyage des données, classification, linéaire ou non linéaire, k-moyennes,
arbres de décision, forêts aléatoires, SVM et réduction de dimension.

![Page d'accueil du tuto, thème clair](docs/captures/accueil.png)

## Aperçu

Chaque leçon contient des réglages à manipuler : les modèles sont réentraînés et les graphiques se mettent à jour. Quatre thèmes sont proposés.

| Régression : choisir les colonnes et lire la formule (Tableau noir) | K-moyennes : former des groupes de clients (Cahier d'écolier) |
|---|---|
| ![Cases à cocher colorées et formule apprise par la régression](docs/captures/regression.png) | ![Nuage de points de 200 clients répartis en cinq groupes](docs/captures/k-moyennes.png) |

**SVM : voir la frontière entre deux classes (Sombre)**

![Frontière courbe d'un SVM entre tumeurs bénignes et malignes](docs/captures/svm.png)

## Technologies

| Technologie | Rôle |
|---|---|
| Python (testé avec la version 3.12) | Langage du serveur, des modèles et des exemples |
| Flask et Jinja2 | Serveur web, pages et API |
| scikit-learn | Modèles de machine learning et mesures |
| pandas et NumPy | Lecture des CSV et calculs |
| HTML, CSS et JavaScript, sans framework | Interface, thèmes et réglages interactifs |
| SVG | Graphiques et illustrations, sans bibliothèque externe |
| unittest | Tests automatiques |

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

## Licence

Code sous licence [MIT](LICENSE). Les jeux de données ne sont pas inclus : ils viennent de Kaggle et gardent chacun leur propre licence.
