# Le théorème de la frontière d’autonomie

[English](README.md) · **Français** · [Nederlands](README.nl.md) · [Tiếng Việt](README.vi.md)

**Kim Phuc Tran** · GEMTEX, ENSAIT, Université de Lille  
[Human-Centered Learning Mechanics](https://arxiv.org/abs/2605.22940) · [Logiciel HCLM](https://github.com/kimphuctran/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE)

À un carrefour sans visibilité, une voiture autonome doit parfois s’avancer et s’exposer davantage pour voir la suite de la route. De combien cette nouvelle vue améliore-t-elle sa décision et qui prend en compte le risque encouru pour l’obtenir ?

![Un bâtiment masque la circulation transversale. Dans la deuxième simulation, le déplacement porte la visibilité de 10 à 39 mètres.](figures/sight.png)

*Une des quatre configurations simulées. Le trait brun indique la vue initiale et le vert la seconde. Les distances concernent uniquement cet exemple géométrique.*

## Enjeu pour les systèmes d’IA

Un agent qui choisit ses observations peut en modifier la distribution. Un modèle de perception bien calibré sur un jeu de test représentatif peut mal estimer son erreur sur les seuls cas retenus pour un second examen. Cela concerne les véhicules autonomes, les robots d’inspection et les systèmes qui choisissent leurs expériences.

Si l’IA peut demander une mesure, il faut consigner chaque décision d’agir, de mesurer ou d’attendre. La mesure compte même si l’agent renonce ensuite à agir. Un journal limité aux manœuvres achevées perd cette information.

En regroupant les observations des différents angles, un modèle attribue un coût de 0.0500 aux deux carrefours simulés. Les vues retenues coûtent en réalité 0.00951 dans le premier et 0.12554 dans le second. Le regroupement surestime donc le coût d’un facteur 5.26 ou le sous-estime d’un facteur 2.51. L’unité est le coût d’une décision d’agir erronée. Ce modèle statique ne simule aucune collision.

## Que garantit une borne sur l’erreur moyenne ?

Considérons un nombre fini de signaux initiaux. En l’absence de conflit, la probabilité d’un signal favorable vaut au moins a dans chaque strate. Pour une fausse indication de voie libre, on connaît seulement une borne supérieure u sur la probabilité moyenne. Les vecteurs d et j donnent les probabilités d’agir directement et de demander une mesure à chaque signal. P et Q sont les distributions dans les deux états. Le programme linéaire suivant donne l’optimum au pire cas.

    maximiser    P·d + a P·j
    sous         Q·d + k Q·j + u max(j) ≤ eta
                 P·j ≤ b0, Q·j ≤ b1
                 d ≥ 0, j ≥ 0, d + j ≤ 1

Le terme de maximum peut surestimer le coût d’une politique donnée. L’optimum reste exact, car le contrôleur peut plafonner les probabilités de mesure et remplacer l’excédent par des décisions directes aléatoires. Il faut pouvoir randomiser et observer sans modifier l’état cible. Le [contrôle indépendant](robust.py) énumère les sommets du canal sur de petits exemples et conserve tous les choix après mesure. Sur 104 problèmes, l’écart maximal entre les deux optimums reste inférieur à 3 × 10⁻¹⁴.

## Dépendance entre les deux observations

On fixe la politique ajustée, puis on l’évalue sur les paires d’origine et après permutation de la seconde mesure au sein de chaque état. Le produit des deux marginales empiriques donne la moyenne exacte sur les permutations.

![Coûts sur des profils chimiques et des images de chiffres manuscrits appariés, sous deux plafonds d’acquisition.](figures/observations.png)

Pour une limite de coût de 0.05, la règle groupée coûte 0.0509 sur les profils chimiques permutés et 0.1066 sur les paires observées. Sur les chiffres, elle coûte respectivement 0.0491 et 0.0447. Les cercles indiquent les moyennes et les barres les étendues sur 20 répétitions du découpage en cinq plis. Les données sont mesurées. L’ordre, le masquage et les budgets sont expérimentaux. Aucune tâche n’évalue la sécurité routière réelle.

## IA industrielle et autorisation d’inspecter

| Système | Information accessible après action | À consigner |
| --- | --- | --- |
| Robot mobile en entrepôt | Vue d’une allée masquée par un rayonnage | Entrées en zone exposée, même lors d’un mouvement interrompu |
| Cellule robotisée d’inspection | Vue d’une surface cachée après reprise de la pièce | Dommages ou désalignement pendant l’inspection |
| Surveillance d’état | Signature vibratoire sous charge de diagnostic | Fréquence d’application de cette charge à une machine déjà dégradée |

Ce sont des applications envisagées. L’expérience du carrefour simule la visibilité. Les exploitants doivent définir l’état à protéger, les actions permises et des mesures de référence indépendantes. Si la sécurité physique dépend d’un verrouillage matériel du mouvement, celui-ci reste indispensable.

## Théorème de la frontière d’autonomie pour une mesure binaire

R(s) est la probabilité maximale d’agir sans conflit quand la probabilité d’agir en présence d’un conflit est limitée à s. Les probabilités d’une seconde observation favorable valent a sans conflit et c avec conflit. En cas de conflit, la mesure coûte k de plus. Pour un quota de mesure t dans l’état 1, la masse de décision directe sur la frontière pertinente vaut x = eta − (c + k)t.

    V = max sur les t admissibles de R(x) + a × min{ b0, R(x+t) − R(x) }

Cette formule vaut si a > c + k et si les taux d’erreur de la seconde observation sont constants dans chaque état. Si a ≤ c + k, l’optimum vaut R(eta). Quand la qualité dépend du signal initial, utiliser le programme linéaire conditionnel de [frontier.py](frontier.py). L’[expérience du carrefour](intersection.py) illustre cette distinction.

![Courbes ROC initiales et zones de décision directe, de mesure et d’attente.](figures/prefix.png)

*La pente de la courbe ROC donne le gain de probabilité sans conflit pour une unité de probabilité supplémentaire avec conflit. Une mesure parfaite peut justifier l’action dans l’intervalle central.*

## Le classement de deux capteurs peut s’inverser deux fois

Les deux instruments ont une distance en variation totale de 0.40. Si l’action erronée est plafonnée à 0.05 et la mesure sans conflit à 0.50, avec une mesure bruitée A surpasse B uniquement pour un plafond de mesure avec conflit compris entre 19/128 et 19/72. Tester seulement 0.10 et 0.30 masque cet intervalle.

![Deux inversions du classement avec des observations complémentaires parfaites et imparfaites.](figures/crossings.png)

*La zone ombrée favorise A. Dans l’expérience bruitée, les probabilités favorables sont 0.9 et 0.1.*

![Écart de probabilité d’action utile selon les deux budgets conditionnels dans trois expériences.](figures/regions.png)

*Chaque volet fait varier les deux plafonds. Le trait discontinu indique la coupe précédente. L’exposition autorisée peut déterminer le meilleur instrument.*

En [apprentissage de représentations](https://github.com/kimphuctran/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE), il convient donc d’évaluer les mises à jour aux points de fonctionnement autorisés. L’[audit avec étiquettes](audit.py) compare fréquences empiriques directes et marges de confiance simultanées. Sur de petits échantillons, ces marges peuvent réduire fortement les décisions utiles.

## Comparaisons avec des travaux récents

[Hua et al.](https://arxiv.org/abs/2507.15886) associent coûts de surveillance et d’intervention. Avec un seul contrôle facultatif, on retrouve leur contrainte normalisée en population si les deux plafonds conditionnels valent un. Pour un coût de 0.02 et une limite globale de 0.05, A l’emporte (0.6375 contre 0.5961). Avec des plafonds de 0.50 et 0.30, B l’emporte (0.5552 contre 0.5400).

[Rava et Gang](https://arxiv.org/abs/2610.04233) optimisent deux seuils de rapport de vraisemblance avec une zone indécise. Si un test bruité tranche ces cas, pour une erreur sélective r et une fraction indécise j en situation de conflit, le coût final vaut (1−j)r + (c+k)j.

[Calibrate-Then-Delegate](https://arxiv.org/abs/2604.14251) inspire un score d’orientation fondé sur la variation de probabilité de la classe correcte. [Bingham](https://arxiv.org/abs/2610.21919) étudie le gain d’information et le coût d’acquisition. Nous testons ces classements en population et celui par incertitude sur 200 expériences synthétiques appariées dans quatre configurations. Chaque méthode bénéficie du meilleur seuil admissible, d’une randomisation à la frontière et d’une décision directe optimisée. La solution exacte à deux seuils utilise les mêmes lois et coûts.

![Actions utiles selon la valeur, le prix, une borne fractionnaire libre et l’optimum exact.](figures/comparison.png)

Le pointillé indique la moyenne sans mesure. Avec 5% de conflits et un canal symétrique, recentrer le classement sur le prix de décision directe comble 85.8% de l’écart moyen à l’optimum. Valeur, incertitude et information donnent le même ordre. Un seul seuil fractionnaire atteint 0.5920. Deux atteignent 0.6095, comme le programme linéaire sans restriction. Le [tableau complet](comparison_summary.csv) compare les décisions à lois connues. L’entraînement et le calibrage des modèles cités sortent de ce cadre.

## Audit d’un capteur estimé

Le [calibrage conjoint](joint_audit.py) associe une bande de confiance simultanée sur les seuils de score et des bornes binomiales exactes pour une mesure binaire homogène. La décision directe seule reste possible. Avec 10,000 scores et 1,000 mesures de calibrage par état, sans coût de mesure et à 95% de confiance nominale, la méthode par substitution dépasse une limite de population dans 238 audits gaussiens sur 500. La méthode conjointe en dépasse zéro sur 500, avec une probabilité moyenne d’action utile de 0.5064. Dans 21 audits, au moins un intervalle de la grille manque la cible. Les échantillons doivent être représentatifs et le canal bien spécifié.

## Reproduire les résultats

Exécuter les commandes ici dans une copie accessible en écriture avec Python 3.12. Pour les figures, autoriser aussi l’écriture dans le dossier parent.

    python -m pip install -r requirements.txt
    python verify.py
    python audit.py
    python intersection.py
    python figures.py
    python compare.py
    python robust.py
    python joint_audit.py
    python paired.py
    python observations.py
    python -m unittest -v

Les scripts créent six PDF dans le dossier parent et six PNG dans figures/. Aucun téléchargement de données à prévoir. Les deux exemples empiriques utilisent scikit-learn, les autres des données synthétiques. Les étiquettes latentes sont fixes, les lignes de visibilité statiques et les erreurs hypothétiques. Le modèle ne permet pas de décider de déplacer un véhicule sur une vraie route. Aucun budget ni aucune distance ne constitue une règle de conduite.

## Sources des données

- S. Aeberhard and M. Forina (1992), [Wine](https://doi.org/10.24432/C5PC7J), UCI Machine Learning Repository. Le script discrétise les phénols totaux et applique un seuil aux flavonoïdes sur 178 profils.
- E. Alpaydin and C. Kaynak (1998), [Optical Recognition of Handwritten Digits](https://doi.org/10.24432/C50P49), UCI Machine Learning Repository. Le script sépare les moitiés gauche et droite de 1,797 images et ajuste des classifieurs pair/impair.
- Les deux sources sont sous [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Le dépôt fournit des synthèses dérivées et scikit-learn les observations.

## Code et résultats

- robust.py résout le problème à borne groupée, le vérifie par énumération des sommets et crée robust.csv.
- joint_audit.py crée joint_audit.csv pour les deux coûts et quatre plans de calibrage.
- paired.py crée paired.csv et digits.csv. observations.py trace moyennes, étendues et moyennes après permutation par état.

- compare.py produit comparison_summary.csv et ranking.csv pour des expériences appariées à six issues. Synthèses et figures sont incluses. Les journaux détaillés sont régénérés localement.
- frontier.py optimise les préfixes des rapports de vraisemblance et fournit un modèle creux HiGHS indépendant et une recherche scalaire vectorisée pour les figures et expériences continues. solve renvoie valeur, masse directe dans l’état 1 et masse de mesure dans l’état 1. lp renvoie l’action utile, les masses de mesure dans les états 0 et 1 et l’action erronée avant frais.
- verify.py recrée results.csv, gaussian.csv, comparison.csv et timing.csv. Il compare 900 optimums dans trois familles, vérifie les cas extrêmes, lois singulières et deux inversions. Le tableau couvre sept paires de budgets. Les temps locaux varient. run.txt conserve les contrôles numériques.
- audit.py crée audit.csv et compare deux politiques sur 500 répétitions par taille, avec les mêmes échantillons étiquetés et une grille fixée à l’avance. Les lois génératrices connues servent à vérifier la faisabilité après sélection. audit.txt résume les résultats.
- intersection.py crée intersection.csv et sight.pdf. Les deux configurations partagent la loi de la vue initiale. La seconde dépend de l’angle, donc l’erreur groupée peut fausser le coût après sélection. I et II désignent des populations distinctes, sans décrire des états latents de circulation.
- figures.py crée prefix.pdf, crossings.pdf et regions.pdf. L’échelle de couleurs est limitée à ±0.12. Dans comparison.csv, 0, 1 et 2 désignent une mesure parfaite, bruitée et bruitée payante. Dans tous les scripts, un signal favorable indique une voie libre.
