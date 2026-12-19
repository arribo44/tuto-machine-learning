"""Contenu pédagogique. Les chiffres cités viennent des laboratoires et des scripts du dossier exemples/."""

LECONS = [
    {
        "cle": "regression", "titre": "La régression", "jeux": ["assurance"], "famille": "Supervisé, prédire un nombre",
        "resume": "Prédire un nombre : un prix, une durée, une température.",
        "idee": [
            "La régression cherche la droite (ou la courbe) qui passe au plus près des points. Une fois la droite trouvée, "
            "on lit dessus la valeur prédite pour un nouveau cas.",
            "Avec plusieurs variables, le principe ne change pas : <code>frais = a × âge + b × IMC + c × fumeur + … + constante</code>. "
            "Apprendre, c'est trouver les coefficients a, b, c qui rendent la somme des erreurs au carré la plus petite possible.",
            "Une droite ne suffit pas toujours. Le <strong>degré du polynôme</strong> règle la souplesse de la courbe. "
            "Degré 1 : <code>frais = a × IMC + b</code>, une droite. Degré 2 : on ajoute un terme <code>IMC²</code>, la courbe peut tourner une fois, comme un U. "
            "Degré 3 : on ajoute <code>IMC³</code>, elle peut tourner deux fois, comme un S. Et ainsi de suite : au degré 12, jusqu'à onze virages. "
            "Trop bas, la courbe rate la vraie forme ; trop haut, elle se tord pour suivre le hasard de quelques points.",
            "Le <strong>R²</strong> mesure la qualité : 1 si tout est prédit parfaitement, 0 si on ne fait pas mieux qu'en répondant toujours la moyenne.",
        ],
        "labos": [{"nom": "regression", "titre": "Prédire des frais médicaux", "essais": [
            "Laisse « IMC », « Tous », degré 1. Le R² test est de 0,06 : l'IMC seul n'explique presque rien.",
            "Choisis « Fumeurs ». Le R² test passe à 0,65. L'IMC pèse lourd chez les fumeurs et presque pas chez les autres. Ce filtre sert à explorer, pas à choisir les données du modèle final (voir l'encadré plus bas).",
            "Reviens à « Tous » et monte le degré jusqu'à 12. Le score d'entraînement monte, celui de test baisse : c'est le <strong>surapprentissage</strong>.",
            "Lis la formule sous le graphique : elle se met à jour avec tes réglages. Au degré 1 avec « Tous », chaque point d'IMC ajoute 322 $ ; avec « Fumeurs », 1 480 $.",
            "Dans la légende du premier graphique, clique sur « Assurés (entraînement) » pour ne garder que les assurés de test, ou l'inverse.",
        ],
         "encadre": {"titre": "Faut-il ne garder que les fumeurs ?", "textes": [
            "<strong>Non. On veut prédire les frais de n'importe quel assuré, donc on garde tout le monde.</strong> "
            "Le filtre sert à comprendre pourquoi la première droite est mauvaise : elle mélange deux groupes très différents. "
            "Le R² de 0,65 est mesuré sur les fumeurs et ne vaut que pour eux.",
            "Un modèle appris sur les seuls fumeurs se tromperait lourdement sur les autres. Pour un IMC de 30, il prédit environ 30 700 $, "
            "alors qu'un non-fumeur coûte en moyenne environ 8 400 $. Or huit assurés sur dix ne fument pas.",
            "<strong>La règle :</strong> les données d'entraînement et de test doivent ressembler à la population pour laquelle on veut prédire.",
            "<strong>Que faire de cette découverte ?</strong> Garder tous les assurés et donner l'information au modèle, avec la colonne « Tabac » et une colonne « IMC × fumeur » : "
            "c'est la partie suivante, où le R² test atteint 0,877 sur tout le monde. On pourrait aussi entraîner deux modèles séparés, "
            "mais chacun apprendrait sur moins de données.",
         ]}},
        {"nom": "colonnes", "titre": "Aider le modèle avec de meilleures colonnes",
         "intro": [
            "Une régression linéaire ne sait qu'additionner : tant par année d'âge, tant par point d'IMC, tant si la personne fume. "
            "Elle ne peut pas découvrir seule que l'IMC coûte surtout cher <em>chez les fumeurs</em>. "
            "On l'aide en calculant de nouvelles colonnes à partir de celles qu'on a déjà : c'est l'<strong>ingénierie des variables</strong> (<em>feature engineering</em>).",
         ],
         "reperes": [
            ("IMC × fumeur", "Croisement", "Vaut l'IMC pour un fumeur, 0 sinon. Donne un poids de l'IMC propre aux fumeurs."),
            ("Obèse (IMC ≥ 30)", "Seuil", "Vaut 1 à partir de 30, 0 en dessous. Permet un saut au lieu d'une pente."),
            ("Obèse × fumeur", "Seuil et croisement", "Vaut 1 seulement pour un fumeur obèse."),
            ("Âge²", "Puissance", "Permet aux frais de grimper de plus en plus vite avec l'âge."),
            ("Âge × fumeur", "Croisement", "Donne un poids de l'âge propre aux fumeurs."),
            ("200 colonnes de hasard", "Piège", "Des nombres tirés au sort, sans aucun lien avec les frais."),
         ],
         "essais": [
            "Point de départ : les six colonnes du fichier, R² test de 0,796 et erreur moyenne de 4 069 $.",
            "Coche « IMC × fumeur » : 0,877, et l'erreur tombe à 2 803 $. Dans la formule, le poids de l'IMC seul passe de 322 à 9 $ : presque tout l'effet passe dans la nouvelle colonne.",
            "Décoche-la et coche « Obèse × fumeur » : encore mieux, 0,890. Sur le nuage, les points se rapprochent de la ligne noire, la prédiction parfaite.",
            "Coche les deux : 0,896. En ajoutant ensuite toutes les autres aides sauf le hasard, le R² test ne bouge plus. Une fois le bon signal donné, le reste n'apporte presque rien.",
            "Coche seulement « Âge × fumeur » : rien ne change. Une colonne n'aide que si elle décrit un effet réel.",
            "Coche seulement les « 200 colonnes de hasard ». Le R² d'entraînement monte de 0,730 à 0,780, mais la validation croisée chute à 0,623 et le test à 0,747 : surapprentissage.",
            "Sans aucune aide, décoche « Tabac » : le R² test s'effondre à 0,154. Garde au contraire « Tabac » seul : 0,654 avec une seule colonne.",
         ],
         "apres": [
            "<strong>Comment choisir ?</strong> Regarde le R² de validation croisée, calculé sur l'entraînement seulement. Le test sert à la note finale ; à force de choisir d'après lui, il deviendrait trop optimiste.",
            "<strong>Autres façons d'aider un modèle :</strong> corriger les valeurs aberrantes ou manquantes ; prédire le logarithme quand quelques montants sont énormes ; "
            "freiner les coefficients avec Ridge ou Lasso quand il y a trop de colonnes ; récolter plus de lignes ou une information nouvelle "
            "(ici, les antécédents médicaux manquent) ; ou passer à une forêt aléatoire, qui trouve seule les seuils et les croisements (leçon 7).",
         ]},
        {"nom": "penalite", "titre": "Freiner le modèle avec Ridge et Lasso",
         "intro": [
            "Avec beaucoup de colonnes, la régression donne un poids à chacune, même à celles qui ne servent à rien. Elle colle ainsi au hasard de l'entraînement. "
            "La <strong>régularisation</strong> ajoute une règle : <em>chaque coefficient a un prix</em>. Le modèle ne garde un grand coefficient que s'il réduit vraiment l'erreur.",
            "<code>à minimiser = erreurs² + force × taille des coefficients</code>",
            "Ridge et Lasso ne diffèrent que par la façon de mesurer cette taille, et cela change tout :",
         ],
         "reperes_titre": ["", "Ridge", "Lasso"],
         "reperes": [
            ("Ce qui est pénalisé", "La somme des coefficients au carré", "La somme des coefficients sans leur signe"),
            ("Effet", "Rapetisse tous les coefficients, sans les annuler", "Met certains coefficients exactement à zéro"),
            ("Image", "Baisser le volume de tous les instruments", "Couper le micro de ceux qui jouent faux"),
            ("Colonnes qui se ressemblent", "Partage le poids entre elles", "En garde souvent une et élimine les autres, un peu au hasard"),
            ("À choisir quand", "Toutes les colonnes sont un peu utiles", "Beaucoup de colonnes sont sans doute inutiles"),
         ],
         "essais": [
            "Le modèle reçoit ici les onze colonnes de la partie précédente (treize avec les trois régions) et les 200 colonnes de hasard. À force 0, sans pénalité : 0,890 à l'entraînement, mais 0,801 en validation croisée.",
            "Avec Ridge, monte à 5 : la validation croisée atteint son maximum, 0,810. Les coefficients rapetissent, mais les 200 colonnes de hasard sont toujours là.",
            "Passe à Lasso, force 6 : la validation croisée monte à 0,853. Il ne reste que 14 colonnes de hasard sur 200, et les trois plus gros coefficients sont « IMC × fumeur », « Obèse × fumeur » et « Âge² ».",
            "Pousse jusqu'à 10 : Lasso élimine tout et répond toujours la moyenne (R² de 0). Trop de frein, c'est le sous-apprentissage.",
            "Ici Lasso gagne nettement, car presque toutes les colonnes sont inutiles. Avec des colonnes toutes utiles, Ridge serait souvent le meilleur choix.",
         ],
         "apres": [
            "<strong>Deux précautions.</strong> Il faut standardiser les colonnes avant : la pénalité compare la taille des coefficients, qui dépend de l'unité. "
            "Et la force, appelée <code>alpha</code> dans scikit-learn, se choisit par validation croisée : <code>RidgeCV</code> et <code>LassoCV</code> le font automatiquement.",
            "<strong>Attention à l'interprétation.</strong> Une colonne éliminée par Lasso n'est pas forcément sans effet. Ici l'IMC seul tombe à zéro parce que « IMC × fumeur » le remplace.",
         ]}],
        "plus": ["Très rapide, même sur des millions de lignes", "Chaque coefficient se lit et s'explique",
                 "Excellent point de départ pour juger les autres modèles"],
        "moins": ["Ne voit que des effets en ligne droite si on ne l'aide pas", "Les valeurs extrêmes tirent fortement la droite",
                  "Deux variables très corrélées rendent les coefficients instables"],
        "limites": "Hors de la zone observée, la droite continue sans fin : elle peut prédire des frais négatifs ou absurdes. "
                   "Un coefficient montre une association, pas une cause.",
        "usages": ["Estimer un prix immobilier ou une prime d'assurance", "Prévoir une consommation d'énergie", "Mesurer l'effet d'un budget publicitaire"],
        "variantes": "<strong>Elastic Net</strong> combine les pénalités de Ridge et de Lasso : elle trie les colonnes tout en restant stable quand certaines se ressemblent. "
                     "Pour des réponses aberrantes, la régression de Huber est plus résistante.",
        "quiz": [
            ("Le R² vaut 0,95 à l'entraînement et 0,40 au test. Que se passe-t-il ?",
             ["Le modèle est excellent", "Le modèle surapprend", "Le test est trop facile"], 1,
             "Il a appris par cœur les exemples, bruit compris, et généralise mal."),
            ("Pourquoi ajouter la colonne « IMC × fumeur » aide-t-il la régression linéaire ?",
             ["Parce que l'effet de l'IMC dépend du tabac", "Parce que plus de colonnes est toujours mieux", "Parce que cela supprime des données"], 0,
             "Un modèle linéaire donne un seul poids à l'IMC. La colonne croisée lui permet d'en avoir un autre pour les fumeurs."),
        ],
    },
    {
        "cle": "nettoyage", "titre": "Nettoyer les données", "jeux": ["titanic", "assurance", "vin"], "famille": "Préparer avant de modéliser",
        "resume": "Cases vides, erreurs, doublons, valeurs aberrantes : les repérer et décider quoi en faire.",
        "idee": [
            "Un modèle croit tout ce qu'on lui donne. Si un âge inconnu est noté 999, il apprend qu'il existe des assurés de 999 ans. Aucun algorithme ne compense des données fausses.",
            "Quatre défauts reviennent toujours : la <strong>donnée manquante</strong> (case vide), la <strong>donnée erronée</strong> (faute de frappe, mauvaise unité, code 999), "
            "le <strong>doublon</strong> (même ligne deux fois) et la <strong>valeur aberrante</strong> (très loin des autres).",
            "Attention à la dernière : une valeur extrême peut être <strong>vraie</strong>. Un âge de 999 ans est impossible, donc faux. Une facture de 60 000 $ est rare, mais réelle. "
            "On ne supprime pas une valeur parce qu'elle dérange, seulement parce qu'on a une raison de la croire fausse.",
        ],
        "labos": [
            {"nom": "audit", "titre": "Inspecter les vrais fichiers Kaggle",
             "intro": ["Ces défauts sont d'origine, rien n'a été ajouté. La colonne « Valeurs extrêmes » compte les points situés à plus de 1,5 fois l'écart interquartile (la largeur de la moitié centrale des données)."],
             "essais": [
                "Titanic : 177 âges manquent (19,9 %) et 77,1 % des cabines sont inconnues. Garder seulement les lignes complètes ferait tomber le fichier de 891 à 183 passagers.",
                "Vin rouge : 240 lignes sur 1 599 sont des doublons.",
                "Cancer du sein : une colonne entièrement vide, à supprimer.",
                "Assurance : 139 frais « extrêmes ». Ce sont 136 fumeurs et 3 non-fumeurs, donc de vraies factures.",
             ]},
            {"nom": "nettoyage", "titre": "Abîmer puis réparer",
             "intro": ["On part des données d'assurance, qui sont propres, et on y introduit des erreurs <strong>volontairement</strong>. On ne montre que les non-fumeurs, pour que l'effet se voie sur une seule droite. "
                       "Seul l'entraînement est abîmé : le test reste propre, pour mesurer les vrais dégâts."],
             "essais": [
                "Avec 5 % de frais ayant un zéro de trop et aucun traitement, le R² test passe de 0,48 à 0,09. La droite noire s'écarte de la verte, celle des données propres. Choisis « Zoom » pour mieux les voir.",
                "Monte à 20 % : le R² devient négatif (−6,70). Le modèle fait bien pire que répondre toujours la moyenne.",
                "Reviens à 5 % et essaie les traitements : les trois ramènent le R² entre 0,43 et 0,45.",
                "Choisis « Âge inconnu noté 999 » à 1 %, sans traitement : huit lignes sur 797 suffisent à tomber à 0,02. La droite est presque plate. Le modèle robuste échoue aussi, car il résiste aux réponses folles, pas aux âges fous.",
                "Choisis « Âge laissé vide » sans traitement : le calcul est refusé. C'est une chance, car l'erreur se voit, alors que le 999 passe en silence.",
                "Mets 0 % d'erreurs sur les frais et « Supprimer » : 37 bonnes lignes sont accusées à tort et le score baisse un peu. Nettoyer trop fort abîme aussi.",
             ],
             "encadre": {"titre": "Faut-il supprimer les valeurs extrêmes ?", "textes": [
                "<strong>Pas sans comprendre d'où elles viennent.</strong> Sur l'assurance complète, retirer de l'entraînement tous les frais extrêmes fait chuter le R² test de 0,80 à 0,62 : "
                "on a effacé une grande partie des fumeurs, justement ceux qui coûtent cher.",
                "<strong>Les bonnes questions :</strong> est-ce possible physiquement ? Est-ce une erreur d'unité ou de saisie que je peux corriger à la source ? "
                "Est-ce un groupe particulier que mon modèle doit connaître ?",
             ]}},
            {"nom": "manquants", "titre": "Que faire des 177 âges manquants du Titanic ?",
             "intro": ["Cette fois les vides sont réels. On compare plusieurs façons de les traiter."],
             "essais": [
                "Régression logistique : les quatre méthodes se valent, entre 78,9 et 79,7 %, moins d'écart que la variation entre plis. L'âge aide peu ce modèle.",
                "Forêt aléatoire : jeter la colonne Âge coûte près de 3 points (81,6 % contre 84,4 % avec la médiane). Réparer vaut mieux que jeter.",
                "Regarde les deux taux de survie : 29,4 % quand l'âge manque, 40,6 % quand il est connu. Le vide n'est pas dû au hasard ; on peut le signaler par une colonne « âge manquant », même si elle n'améliore pas le score ici.",
             ],
             "reperes_titre": ["Traitement", "Quand", "Risque"],
             "reperes": [
                ("Supprimer les lignes", "Peu de lignes touchées, au hasard", "Perdre des données, ou un groupe entier"),
                ("Supprimer la colonne", "Presque tout est vide, comme la cabine", "Perdre une information utile"),
                ("Médiane ou valeur fréquente", "Solution simple par défaut", "Écraser les différences entre individus"),
                ("Médiane + colonne « manquant »", "Le vide a peut-être un sens", "Une colonne de plus à apprendre"),
                ("Cas ressemblants (KNN)", "Les colonnes sont liées entre elles", "Plus lent, demande une mise à l'échelle"),
             ],
             "apres": ["<strong>La moyenne ou la médiane ?</strong> Plutôt la médiane : une seule valeur folle déplace la moyenne, presque pas la médiane. "
                       "Et calcule-la sur l'entraînement seulement, avec un <code>Pipeline</code>, sinon le test influence l'apprentissage."]},
        ],
        "plus": ["Souvent plus rentable que de changer d'algorithme", "Fait découvrir le contenu réel du fichier", "Évite des scores faussés, par exemple par les doublons"],
        "moins": ["Prend du temps et demande de connaître le sujet", "Chaque choix peut introduire un biais", "Trop nettoyer supprime de vrais cas rares"],
        "limites": "Aucune règle automatique ne distingue à coup sûr une erreur d'un cas rare. Une erreur plausible, comme un âge de 35 ans au lieu de 53, reste invisible. "
                   "Et le modèle doit recevoir le même nettoyage une fois en service.",
        "usages": ["Toujours, avant tout modèle", "Surtout avec des données saisies à la main ou issues de capteurs", "Quand plusieurs fichiers d'origines différentes sont fusionnés"],
        "variantes": "<code>HistGradientBoostingClassifier</code> accepte directement les cases vides. <code>IsolationForest</code> repère les lignes inhabituelles en regardant toutes les colonnes à la fois. "
                     "Pour une régression, <code>HuberRegressor</code> limite l'effet des réponses aberrantes.",
        "quiz": [
            ("Une facture de 60 000 $ est très loin des autres. Que faire d'abord ?",
             ["La supprimer", "La remplacer par la médiane", "Vérifier si elle est plausible"], 2,
             "Ici elle est réelle. La supprimer empêcherait le modèle d'apprendre les cas coûteux."),
            ("Pourquoi noter 999 un âge inconnu est-il plus dangereux que laisser la case vide ?",
             ["Le fichier devient plus lourd", "Le modèle l'utilise sans prévenir", "999 est interdit en Python"], 1,
             "La case vide provoque une erreur visible. Le 999 est pris pour un vrai âge et fausse la droite en silence."),
        ],
    },
    {
        "cle": "classification", "titre": "La classification", "jeux": ["titanic"], "famille": "Supervisé, prédire une catégorie",
        "resume": "Prédire une catégorie : oui ou non, sain ou malade, spam ou pas.",
        "idee": [
            "Ici la réponse n'est plus un nombre mais une étiquette. La <strong>régression logistique</strong>, malgré son nom, est un algorithme de classification : "
            "elle calcule une probabilité entre 0 et 1.",
            "On transforme ensuite cette probabilité en décision avec un <strong>seuil</strong>. Au-dessus de 50 %, on prédit « survivant » ; mais rien n'oblige à garder 50 %.",
            "L'exactitude (part de bonnes réponses) ne suffit pas. Si 1 % des transactions sont frauduleuses, répondre toujours « pas de fraude » donne 99 % d'exactitude "
            "et ne sert à rien. On regarde donc aussi la <strong>précision</strong> et le <strong>rappel</strong>.",
            "La <strong>matrice de confusion</strong> compte les bonnes réponses et les deux types d'erreurs. Le <strong>score F1</strong> résume précision et rappel en un nombre, "
            "et la <strong>courbe ROC</strong> montre tous les seuils à la fois.",
        ],
        "labos": [{"nom": "classification", "titre": "Qui a survécu au Titanic ?", "essais": [
            "Au seuil de 50 %, le modèle a raison pour 77,6 % des passagers. La réponse naïve « tous décédés » donne déjà 61,4 %.",
            "Baisse le seuil à 30 %. Le rappel monte à 81,4 %, la précision descend à 64,2 % : on trouve plus de survivants, avec plus de fausses alertes.",
            "Monte le seuil à 70 %. C'est l'inverse : 93 % de précision, mais plus de la moitié des survivants sont manqués.",
            "Regarde le graphique des poids : être une femme compte le plus, puis la classe du billet.",
        ]}],
        "plus": ["Donne une probabilité, pas seulement une réponse", "Rapide et facile à expliquer", "Le seuil s'adapte au coût réel des erreurs"],
        "moins": ["La frontière entre les classes est une droite (ou un plan)", "Demande des variables numériques et sans valeurs manquantes",
                  "Trompeuse si on ne regarde que l'exactitude sur des classes déséquilibrées"],
        "limites": "Les probabilités ne valent que pour une population semblable à celle de l'entraînement. Un modèle appris sur le Titanic ne dit rien d'un autre naufrage.",
        "usages": ["Détecter un spam ou une fraude", "Estimer un risque de maladie (rappel élevé souhaité)", "Prédire le départ d'un client"],
        "variantes": "Presque tous les algorithmes suivants savent aussi classer : arbres, forêts, SVM, k plus proches voisins. Avec plus de deux classes, on parle de classification multiclasse.",
        "quiz": [
            ("Pour dépister une maladie grave, quelle mesure privilégier ?",
             ["Le rappel", "La précision", "Le R²"], 0, "Manquer un malade coûte plus cher qu'un examen de contrôle inutile."),
            ("Que se passe-t-il en général quand on baisse le seuil ?",
             ["Le rappel baisse", "Le modèle est réentraîné", "Le rappel monte ou reste égal"], 2,
             "On dit « oui » plus souvent : on ne peut que retrouver autant ou plus de vrais cas. Le modèle, lui, ne change pas."),
        ],
    },
    {
        "cle": "lineaire", "titre": "Linéaire ou non linéaire ?", "jeux": ["assurance", "titanic", "cancer", "vin"], "famille": "Choisir une famille de modèles",
        "resume": "Savoir quand une droite suffit et quand il faut une courbe.",
        "idee": [
            "Un modèle <strong>linéaire</strong> sépare les classes par une droite (un plan s'il y a plus de variables). "
            "Un modèle <strong>non linéaire</strong> peut tracer une frontière courbe, en escalier, ou en plusieurs morceaux.",
            "Plus un modèle est souple, plus il peut suivre la vraie forme des données, et plus il risque de suivre aussi leur bruit. C'est le compromis <strong>biais-variance</strong>.",
            "La bonne méthode : commencer par un modèle linéaire, puis ne garder un modèle plus complexe que s'il fait nettement mieux sur des données jamais vues.",
        ],
        "labos": [
            {"nom": "frontieres", "titre": "Voir la frontière", "essais": [
                "Les points sont simulés, pour que la forme soit visible en deux dimensions.",
                "Choisis « Cercles emboîtés » avec la régression logistique : 52,5 %, à peine mieux que pile ou face. Aucune droite ne sépare deux cercles.",
                "Garde les cercles et passe au SVM noyau RBF : 92,5 %.",
                "Choisis « Deux nuages » : les six modèles se valent presque. Ici, la complexité n'apporte rien.",
                "Compare l'arbre (frontière en escalier) et le SVM RBF (frontière lisse).",
            ]},
            {"nom": "duel", "titre": "Le même duel sur les données Kaggle", "essais": [
                "Assurance : la forêt atteint un R² de 0,85 contre 0,74 pour la régression linéaire. Les effets croisés favorisent le non linéaire.",
                "Cancer du sein : la régression logistique obtient 97,4 %, le SVM RBF 97,7 %. L'écart est plus petit que la variation entre plis : le modèle simple suffit.",
                "Vin et Titanic : le non linéaire gagne de 2 à 3 points, à peine plus que l'écart-type.",
            ]},
        ],
        "plus": ["Linéaire : rapide, stable, explicable, peu gourmand en données", "Non linéaire : capte les seuils, les courbes et les effets croisés"],
        "moins": ["Linéaire : rate les formes complexes si on ne crée pas les bonnes variables", "Non linéaire : plus de réglages, surapprentissage plus facile, décisions moins lisibles"],
        "limites": "Aucun algorithme ne gagne partout. Seule la comparaison sur tes propres données, par validation croisée, permet de trancher.",
        "usages": ["Linéaire : peu de lignes, beaucoup de colonnes, textes, besoin de justifier", "Non linéaire : beaucoup de lignes, relations complexes, la précision prime"],
        "variantes": "Linéaires : régression linéaire, logistique, SVM linéaire, ACP. Non linéaires : arbres, forêts, boosting, SVM à noyau, k plus proches voisins, réseaux de neurones.",
        "quiz": [
            ("Un modèle linéaire obtient 97,4 % (± 1,7) et un non linéaire 97,7 % (± 1,6). Lequel choisir ?",
             ["Le non linéaire, il est meilleur", "Le linéaire, plus simple pour un score équivalent", "Aucun des deux"], 1,
             "L'écart de 0,3 point est bien inférieur à la variation d'un découpage à l'autre."),
            ("Une régression linéaire peut-elle suivre une courbe ?",
             ["Jamais", "Oui, si on ajoute des colonnes comme x²", "Oui, en augmentant le nombre de lignes"], 1,
             "Elle reste linéaire en ses coefficients, mais la courbe obtenue en fonction de x ne l'est plus. C'est ce que fait le degré du polynôme dans la leçon 1."),
        ],
    },
    {
        "cle": "kmoyennes", "titre": "Les k-moyennes", "jeux": ["clients"], "famille": "Non supervisé, former des groupes",
        "resume": "Découvrir des groupes dans des données sans étiquette.",
        "idee": [
            "Personne ne donne la bonne réponse à l'algorithme : il cherche seul des groupes de points proches. C'est de l'apprentissage <strong>non supervisé</strong>.",
            "Il place k centres, rattache chaque point au centre le plus proche, déplace chaque centre à la moyenne de ses points, puis recommence jusqu'à ce que plus rien ne bouge.",
            "C'est à toi de choisir k. Deux aides : le <strong>coude</strong> (le moment où ajouter un groupe ne réduit plus beaucoup l'inertie) "
            "et la <strong>silhouette</strong> (des groupes serrés et éloignés les uns des autres donnent une valeur proche de 1).",
        ],
        "labos": [{"nom": "kmoyennes", "titre": "Segmenter les clients d'un centre commercial", "essais": [
            "Avec k = 3, la silhouette vaut 0,47 : des clients visiblement différents sont mélangés.",
            "Passe à k = 5. La silhouette culmine à 0,55 et le coude apparaît. Les cinq groupes ont un sens : par exemple « revenu élevé, dépense faible ».",
            "Continue à k = 8 : l'algorithme coupe des groupes naturels en morceaux. Il donnera toujours k groupes, même s'ils n'existent pas.",
            "Remplace le revenu par l'âge : la silhouette reste sous 0,48 quel que soit k. Les groupes sont moins nets.",
        ]}],
        "plus": ["Simple à comprendre et rapide sur de gros volumes", "Aucune étiquette nécessaire", "Le centre de chaque groupe en fait un portrait moyen"],
        "moins": ["Il faut choisir k soi-même", "Sensible aux valeurs extrêmes et à l'échelle des variables", "Le résultat dépend des centres de départ (d'où <code>n_init=10</code>)"],
        "limites": "Suppose des groupes ronds et de taille comparable : il échoue sur des formes allongées ou emboîtées. Et les groupes trouvés ne sont pas une vérité : "
                   "c'est à toi de vérifier qu'ils sont utiles.",
        "usages": ["Segmenter une clientèle", "Réduire le nombre de couleurs d'une image", "Regrouper des documents ou des capteurs similaires"],
        "variantes": "<strong>DBSCAN</strong> trouve des formes quelconques et isole les points aberrants. La <strong>classification hiérarchique</strong> évite de fixer k d'avance. "
                     "Les <strong>mélanges gaussiens</strong> acceptent des groupes ovales.",
        "quiz": [
            ("Pourquoi standardiser les variables avant les k-moyennes ?",
             ["Pour accélérer le calcul", "Pour qu'une grande unité ne domine pas les distances", "Pour supprimer les valeurs manquantes"], 1,
             "Un salaire en euros écraserait un âge en années : les groupes ne dépendraient que du salaire."),
            ("L'inertie baisse toujours quand k augmente. Faut-il prendre le plus grand k ?",
             ["Non, on cherche le coude", "Oui", "Seulement avec beaucoup de données"], 0,
             "Avec autant de groupes que de points, l'inertie vaut 0 et le résultat n'apprend rien."),
        ],
    },
    {
        "cle": "arbre", "titre": "Les arbres de décision", "jeux": ["titanic"], "famille": "Supervisé, nombre ou catégorie",
        "resume": "Une suite de questions oui/non que l'on peut lire.",
        "idee": [
            "L'arbre joue aux devinettes : « Est-ce une femme ? », puis « Son billet est-il en 3ᵉ classe ? »… À chaque étape, il choisit la question qui sépare le mieux les classes.",
            "Le mélange d'un groupe se mesure par l'<strong>indice de Gini</strong> : 0 si tous les passagers du groupe ont le même sort, 0,5 si c'est moitié-moitié.",
            "Sans limite, l'arbre pose des questions jusqu'à isoler presque chaque passager. Il récite alors l'entraînement au lieu d'apprendre. "
            "On le freine avec une profondeur maximale ou un nombre minimum de passagers par feuille.",
        ],
        "labos": [{"nom": "arbre", "titre": "Faire pousser un arbre sur le Titanic", "essais": [
            "Profondeur 1 : une seule question, « Femme ? », donne déjà 76,7 % au test.",
            "Profondeur 3 : 78,5 % au test, avec 8 feuilles. L'arbre se lit en entier.",
            "Profondeur 15 : 96,4 % à l'entraînement mais 74,4 % au test, moins bien qu'avec une seule question. L'écart entre les deux courbes est le surapprentissage.",
            "Garde la profondeur 15 et monte le minimum par feuille à 10 : l'arbre passe de 123 à 41 feuilles et les deux courbes se rapprochent.",
        ]}],
        "plus": ["Se lit et s'explique sans mathématiques", "Pas besoin de mettre les variables à l'échelle", "Capte seul les seuils et les effets croisés"],
        "moins": ["Surapprend très vite si on ne le limite pas", "Instable : quelques lignes changées peuvent donner un autre arbre", "Moins précis qu'une forêt sur la plupart des tableaux de données"],
        "limites": "Ses frontières sont en escalier, parallèles aux axes : une relation en diagonale lui demande beaucoup de questions. En régression, il ne peut pas prédire au-delà des valeurs déjà vues.",
        "usages": ["Règles d'octroi de crédit à justifier", "Aide au diagnostic ou au dépannage", "Explorer un jeu de données avant un modèle plus puissant"],
        "variantes": "L'<strong>élagage</strong> (<code>ccp_alpha</code>) coupe après coup les branches peu utiles. Les arbres sont la brique de base des forêts et du boosting.",
        "quiz": [
            ("Quel signe montre que l'arbre est trop profond ?",
             ["Les deux scores sont bas", "L'entraînement progresse, le test recule", "Le calcul est lent"], 1, "C'est la signature du surapprentissage."),
            ("Faut-il standardiser les variables pour un arbre ?",
             ["Oui, toujours", "Non, il compare chaque variable à un seuil", "Seulement l'âge"], 1,
             "Changer l'unité change le seuil, pas la question posée."),
        ],
    },
    {
        "cle": "foret", "titre": "Les forêts aléatoires", "jeux": ["vin"], "famille": "Supervisé, nombre ou catégorie",
        "resume": "Faire voter des centaines d'arbres différents.",
        "idee": [
            "Un arbre seul est instable. Une forêt en entraîne des centaines et les fait voter : les erreurs de chacun se compensent.",
            "Pour que le vote soit utile, il faut des arbres différents. Chacun apprend donc sur un tirage au hasard des lignes (<strong>bagging</strong>), "
            "et chaque question n'est choisie que parmi quelques variables tirées au sort.",
            "Pour savoir quelles variables comptent, on mélange les valeurs de l'une d'elles et on regarde combien le score baisse : c'est l'<strong>importance par permutation</strong>.",
        ],
        "labos": [{"nom": "foret", "titre": "Reconnaître un bon vin", "essais": [
            "Les arbres pris un par un ont raison 65,9 % du temps en moyenne.",
            "Avec 10 arbres, la forêt atteint 73,5 % ; avec 100, 77,1 %. Aucun arbre n'est devenu meilleur : c'est le vote qui progresse.",
            "Va jusqu'à 200 : 75,9 %. La courbe ondule autour d'un plateau ; au-delà d'une centaine d'arbres, on paie du calcul pour presque rien.",
            "L'entraînement affiche 100 % : pour une forêt c'est courant. Seul le score de test compte.",
            "L'alcool est de loin la variable la plus importante, devant les sulfates.",
        ]}],
        "plus": ["Très bons résultats presque sans réglage", "Beaucoup plus stable qu'un arbre seul", "Ajouter des arbres n'augmente pas le surapprentissage"],
        "moins": ["On ne peut plus lire la décision d'un coup d'œil", "Plus lourde en mémoire et plus lente à prédire", "Souvent battue de peu par le boosting sur les tableaux de données"],
        "limites": "Ne prédit jamais au-delà des valeurs vues, donc mal adaptée à une tendance qui monte sans cesse. L'importance d'une variable n'est pas une preuve de cause, "
                   "et elle se dilue entre variables corrélées.",
        "usages": ["Score de crédit ou de départ client", "Prévision de pannes", "Tout tableau de données où l'on veut un bon résultat rapidement"],
        "variantes": "Le <strong>gradient boosting</strong> (XGBoost, LightGBM, <code>HistGradientBoostingClassifier</code>) construit les arbres l'un après l'autre, chacun corrigeant les erreurs des précédents.",
        "quiz": [
            ("Pourquoi tirer au sort lignes et variables pour chaque arbre ?",
             ["Pour aller plus vite", "Pour que les arbres fassent des erreurs différentes", "Pour avoir moins de données"], 1,
             "Cent arbres identiques voteraient tous pareil : le vote n'apporterait rien."),
            ("Ce fichier de vins contient des lignes en double. Que risque-t-on à les garder ?",
             ["Un score de test trop optimiste", "Une erreur de calcul", "Rien"], 0,
             "Un même vin pourrait être à la fois dans l'entraînement et dans le test : le modèle serait noté sur du déjà-vu."),
        ],
    },
    {
        "cle": "svm", "titre": "Les machines à vecteurs de support", "jeux": ["cancer"], "famille": "Supervisé, nombre ou catégorie",
        "resume": "Tracer la frontière qui laisse la plus grande marge.",
        "idee": [
            "Entre deux classes, plusieurs droites sont souvent possibles. Le SVM choisit celle qui passe le plus loin possible des points des deux côtés : il maximise la <strong>marge</strong>.",
            "Seuls les points proches de la frontière, ou du mauvais côté, la déterminent. Ce sont les <strong>vecteurs de support</strong> ; on pourrait retirer les autres sans rien changer.",
            "Pour une frontière courbe, on utilise un <strong>noyau</strong>. Il fait comme si les données étaient projetées dans un espace plus grand, où une séparation droite redevient possible.",
        ],
        "labos": [{"nom": "svm", "titre": "Tumeur bénigne ou maligne ?", "essais": [
            "Noyau linéaire, C = 1 : 88,1 % au test avec deux variables. Les points cerclés sont les vecteurs de support.",
            "Passe au noyau RBF avec gamma = 0,5 : la frontière s'arrondit et le test monte à 90,9 %.",
            "Mets gamma à 50 et C à 100 : la frontière se referme autour des points. 100 % à l'entraînement, 81,1 % au test.",
            "Compare avec la dernière mesure : avec les 30 variables, le noyau RBF (C = 1) atteint 97,2 %. De bonnes variables comptent plus qu'un noyau bien réglé.",
        ]}],
        "plus": ["Très efficace avec beaucoup de variables et peu de lignes", "Le noyau permet des frontières très souples", "La marge limite le surapprentissage quand C est bien choisi"],
        "moins": ["Lent à entraîner au-delà de quelques dizaines de milliers de lignes (avec un noyau)", "C et gamma demandent un réglage soigné", "Mise à l'échelle obligatoire",
                  "Pas de probabilité directe, et décision difficile à expliquer avec un noyau"],
        "limites": "Quand les classes se chevauchent beaucoup, une grande partie des points deviennent vecteurs de support : le modèle est alors lourd et peu avantageux. "
                   "Cette leçon est un exercice, pas un outil de diagnostic.",
        "usages": ["Classer des textes", "Bio-informatique : milliers de gènes, peu de patients", "Reconnaissance d'images de petite taille"],
        "variantes": "<strong>SVR</strong> adapte l'idée à la régression. <code>LinearSVC</code> est bien plus rapide sur de gros volumes. "
                     "<strong>One-Class SVM</strong> repère les anomalies.",
        "quiz": [
            ("Que fait un C très grand ?",
             ["Il tolère beaucoup d'erreurs", "Il punit fortement les erreurs d'entraînement", "Il supprime des variables"], 1,
             "Le modèle essaie alors de classer chaque point, quitte à suivre le bruit."),
            ("Un point très loin de la frontière, du bon côté, est retiré. Que devient le modèle ?",
             ["Il change beaucoup", "Il ne change pas", "Il ne fonctionne plus"], 1,
             "Seuls les vecteurs de support fixent la frontière."),
        ],
    },
    {
        "cle": "reduction", "titre": "La réduction de dimension", "jeux": ["cancer", "iris", "vin"], "famille": "Non supervisé, simplifier les données",
        "resume": "Résumer des dizaines de colonnes en quelques axes.",
        "idee": [
            "Trente colonnes ne se dessinent pas, et beaucoup se répètent : le rayon, le périmètre et la surface d'une cellule disent presque la même chose. La réduction de dimension garde l'essentiel en moins de colonnes.",
            "L'<strong>ACP</strong> (analyse en composantes principales) cherche la direction où les données s'étalent le plus, puis la suivante, perpendiculaire, et ainsi de suite. "
            "La <strong>variance expliquée</strong> dit quelle part de cet étalement chaque axe conserve.",
            "Le <strong>t-SNE</strong> ne cherche pas d'axes : il place les points sur une carte en gardant proches ceux qui l'étaient. C'est un outil pour regarder, pas pour prédire.",
        ],
        "labos": [{"nom": "reduction", "titre": "De 30 dimensions à 2", "essais": [
            "Cancer du sein, ACP : deux axes gardent 63,2 % de la variance et séparent déjà bien les tumeurs. La régression logistique y obtient 94,0 %, contre 97,4 % avec les 30 colonnes.",
            "Mets « Standardiser » sur « Non ». La variance gardée bondit à 99,8 %, mais c'est un piège : le premier axe n'est presque plus que la surface, car ses valeurs sont les plus grandes.",
            "Passe à Iris : deux axes suffisent pour 95,8 % de la variance.",
            "Passe au vin : deux axes n'en gardent que 45,6 % et l'exactitude tombe de 73,8 % à 65,4 %. Quand les variables se répètent peu, réduire coûte cher.",
            "Compare ACP et t-SNE sur Iris : une espèce se détache nettement, les deux autres restent voisines.",
        ]}],
        "plus": ["Permet de visualiser des données à nombreuses colonnes", "Enlève redondance et bruit, accélère les modèles suivants", "L'ACP est rapide et donne toujours le même résultat (au signe près)"],
        "moins": ["Les nouveaux axes sont des mélanges, difficiles à nommer", "On perd toujours un peu d'information", "L'ACP ne voit que les relations linéaires"],
        "limites": "L'ACP garde ce qui varie le plus, pas ce qui aide le plus à prédire. Sur une carte t-SNE, la taille des groupes et la distance entre eux ne s'interprètent pas, "
                   "et la carte change avec ses réglages.",
        "usages": ["Visualiser avant de modéliser", "Compresser des images ou des signaux", "Préparer des k-moyennes ou un SVM quand il y a trop de colonnes"],
        "variantes": "<strong>UMAP</strong> ressemble au t-SNE et passe mieux à l'échelle. L'<strong>analyse discriminante (LDA)</strong> utilise les étiquettes pour choisir les axes. "
                     "La <strong>sélection de variables</strong> garde de vraies colonnes, donc reste lisible.",
        "quiz": [
            ("Deux axes d'ACP gardent 99,8 % de la variance sans standardisation. Bonne nouvelle ?",
             ["Oui, presque rien n'est perdu", "Pas forcément : une variable à grande échelle peut tout dominer", "Non, c'est une erreur de calcul"], 1,
             "Une seule colonne aux grandes valeurs crée presque toute la variance. Les autres sont ignorées."),
            ("Sur une carte t-SNE, deux groupes sont très éloignés. Que peut-on conclure ?",
             ["Ils sont très différents", "Pas grand-chose sur leur distance réelle", "Il faut les fusionner"], 1,
             "Le t-SNE respecte le voisinage proche, pas les grandes distances."),
        ],
    },
]

PAR_CLE = {l["cle"]: l for l in LECONS}

# Page « Comparer » : (leçon, méthode, type, échelle requise, lisible, volume, à choisir quand, à éviter quand)
COMPARATIF = [
    ("regression", "Régression linéaire", "Nombre", "Conseillée", "Oui", "Très grand",
     "L'effet des variables est à peu près proportionnel", "Les relations sont courbes ou pleines de seuils"),
    ("regression", "Ridge et Lasso", "Nombre", "Obligatoire", "Oui", "Très grand",
     "Il y a beaucoup de colonnes, dont des inutiles ou très corrélées", "Il y a peu de colonnes et beaucoup de lignes : le gain est faible"),
    ("classification", "Régression logistique", "Catégorie", "Conseillée", "Oui", "Très grand",
     "On veut une probabilité et une explication", "Aucune droite ne sépare les classes"),
    ("arbre", "Arbre de décision", "Nombre ou catégorie", "Inutile", "Oui, s'il est petit", "Grand",
     "Il faut montrer les règles", "On cherche le meilleur score"),
    ("foret", "Forêt aléatoire", "Nombre ou catégorie", "Inutile", "En partie", "Grand",
     "On veut un bon score avec peu de réglages", "Il faut justifier chaque décision ou extrapoler"),
    ("svm", "SVM à noyau", "Nombre ou catégorie", "Obligatoire", "Non", "Petit à moyen",
     "Peu de lignes, beaucoup de colonnes", "Il y a des centaines de milliers de lignes"),
    ("kmoyennes", "K-moyennes", "Groupes, sans étiquette", "Obligatoire", "Oui", "Très grand",
     "On cherche des profils types", "Les groupes sont allongés ou de densités très différentes"),
    ("reduction", "ACP", "Moins de colonnes", "Presque toujours", "En partie", "Grand",
     "Les colonnes se répètent", "On doit garder le sens de chaque colonne"),
    ("reduction", "t-SNE", "Carte en 2D", "Presque toujours", "Non", "Petit à moyen",
     "On veut regarder des données complexes", "On veut préparer un modèle de prédiction"),
]

# Page « Outils » : (nom, spécialité, plus, moins, à choisir quand, prise en main)
BIBLIOTHEQUES = [
    ("scikit-learn", "Machine learning classique sur des tableaux",
     "Même mode d'emploi pour tous les modèles, documentation excellente",
     "Pas faite pour le deep learning, peu de calcul sur carte graphique",
     "On débute, ou on travaille sur un tableau qui tient en mémoire", "Facile"),
    ("XGBoost, LightGBM, CatBoost", "Gradient boosting (arbres qui se corrigent)",
     "Souvent les meilleurs scores sur des tableaux, rapides",
     "Une seule famille de modèles, beaucoup de réglages",
     "On veut gagner quelques points après une forêt aléatoire", "Moyenne"),
    ("PyTorch", "Deep learning (réseaux de neurones)",
     "Très souple, très utilisée en recherche, calcul sur carte graphique",
     "Plus de code à écrire, gourmande en données et en calcul",
     "Images, son, texte, modèles sur mesure", "Difficile"),
    ("TensorFlow et Keras", "Deep learning (réseaux de neurones)",
     "Keras est simple à lire, outils pour mobile et navigateur",
     "Installation lourde, peu utile sur de petits tableaux",
     "On veut un réseau de neurones avec peu de code", "Moyenne"),
    ("statsmodels", "Statistiques et séries temporelles",
     "Donne les marges d'erreur et les tests de chaque coefficient",
     "Peu d'algorithmes de prédiction",
     "On veut expliquer et prouver plutôt que prédire", "Moyenne"),
    ("Spark MLlib", "Données réparties sur plusieurs machines",
     "Traite des volumes qui ne tiennent pas sur un ordinateur",
     "Infrastructure à gérer, moins d'algorithmes, lente sur de petits fichiers",
     "Le jeu de données dépasse une seule machine", "Difficile"),
]
