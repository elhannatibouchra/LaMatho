# LaMatho V0.3.0 · Intégration des 15 cours

Le jalon `56c4700` intègre les huit nouveaux cours sur `development-v0.3.0`. Les quinze cours sont jouables sur les prévisualisations de l’étape 5. Le responsable du projet a validé leur intégration après les essais humains. L’essai final M04 a validé 10 exercices en 1 appel réel de 1151 tokens. [Rapport de validation](AGENT_VALIDATION_V030.md)

## Parcours et tutorat

| Cours | Représentations et manipulations | Aide du compagnon |
| --- | --- | --- |
| N01 · Nombres entiers | Colonnes, paquets, cartes et droite numérique | Lecture, position, composition et ordre |
| N02 · Addition et soustraction | Retenues, échanges, paquets et sauts | Guidage par colonne, regroupement et écart |
| N03 · Multiplication et division | Groupes, grilles, calcul posé et partage | Écriture, partage et opération inverse |
| N04 · Fractions | Bandes, parts égales et droite graduée | Comparaison, parts communes et calcul |
| N05 · Décimaux | Colonnes, grille des centièmes et droite | Alignement, comparaison et décomposition |
| G01 · Carré | Rotation, marquage et tracé du périmètre | Angles droits, égalité des côtés et périmètre |
| G02 · Rectangle | Dimensions réglables, angles marqués, carré de comparaison, contour et ruban | Coins, côtés opposés et inclusion du carré |
| G03 · Losange et parallélogramme | Sommets liés par un modèle paramétrique, paires de côtés, contour et ruban | Parallélisme, égalité des longueurs et périmètre |
| G04 · Cercle et disque | Compas, rayon réglable, segments du centre et comparaison du contour avec le disque rempli | Centre, rayon, diamètre et distinction cercle/disque |
| G05 · Cube et pyramide | Solides SVG rotatifs, repérage, modèles séparés et patrons à deux états | Faces visibles et cachées, arêtes et sommets |
| M01 · Longueurs | Règle, segments et échelle de conversion | Sens du changement d’unité, groupements et facteur |
| M02 · Masses | Balance, déplacement de poids et équivalence d’unités | Balance, facteur et retour inverse |
| M03 · Capacités | Transvasement, récipients et relations entre unités | Transvasement, échelle et équivalence |
| M04 · Temps et durées | Aiguilles, repères aux heures entières et conversions | Lecture, sauts et conversions exactes |
| M05 · Aires | Grille à remplir par rangée et partage en zones | Pavage, produit longueur × largeur et confusion aire/périmètre |

Les quinze cours partagent l’accès indépendant Cours / Exercices, les niveaux progressifs, les XP et les défis avec récompenses. Le tuteur mobilise les fiches Premium pour les indices, les exemples, les diagnostics et remédiations, les vérifications hors score et la mémoire locale. Les faits sont proposés en rappel si un exemple identique dévoilerait la réponse. En remédiation, le moteur privilégie la variante active, puis une variante enseignée de la même compétence si le domaine est épuisé.

## Ressources et programme

- Packs 1 et 2. Panoramas existants de 2400 × 720, bâtiments de 320 × 320, avatars, compagnons et récompenses. Les modèles mathématiques sont des SVG et ne demandent aucun décor supplémentaire.
- Pack 3 et Pack 3 V2 Premium. Huit métadonnées, 24 niveaux et 179 cartes ajoutés. L’ensemble comporte 45 niveaux, 285 cartes, 938 étapes éditoriales et 570 réponses d’exemple et de pratique vérifiées. Les références numériques servent aux démonstrations et aux contrôles. Les exercices évalués utilisent des candidats générés dans des domaines exacts.
- Pack 5 Premium. 14 fiches supplémentaires, soit 29 fiches et 282 plans guidés référencés. Le manifeste SHA-256 contrôle l’import. Les solutions restent côté serveur.
- Les thèmes ont été rapprochés des répartitions marocaines de quatrième année. L’équipe pédagogique doit confirmer le niveau de détail des conversions, notamment `mg`, ainsi que les notations. La conversion `dL` vers `mL` est présente dans les cartes Premium de niveau 2 et admise à cette difficulté. Le cercle et le disque sont abordés par leurs propriétés et la relation rayon–diamètre. [Synthèse de quatrième année](https://apprendre.ma/fr/programme/4aep/imprimer) · [Répartition des leçons de quatrième année](https://leadingeducation.ma/%D8%AF%D8%B1%D9%88%D8%B3-%D9%85%D8%A7%D8%AF%D8%A9-%D8%A7%D9%84%D8%B1%D9%8A%D8%A7%D8%B6%D9%8A%D8%A7%D8%AA-%D9%85%D8%B3%D8%AA%D9%88%D9%89-%D8%A7%D9%84%D8%B1%D8%A7%D8%A8%D8%B9-%D8%A7%D8%A8%D8%AA%D8%AF/)

## Voix et budget

Plusieurs refus ont été reproduits dans le classifieur après une transcription correcte. La normalisation gère les hésitations et la ponctuation et reconnaît plus d’expressions FR, EN et AR. « Pourquoi ? » ouvre une courte clarification locale avec choix illustrés. Les questions ouvertes sont ramenées à une action pédagogique compatible avec la scène. Le moteur vocal et les autorisations existantes continuent de s’appliquer. [Architecture de l’agent](AGENT_ARCHITECTURE_V030.md)

Le comparatif à fournisseur simulé soumet deux demandes identiques sur N02, G01 et M01. Le ticket estimé de la première demande passe respectivement de 1263 à 884, de 1203 à 820 et de 1325 à 906. Sur les six demandes, la réservation estimée passe de 7582 à 2610, soit 65,6 % de baisse, avec 6 appels contre 3. Le plafond de sortie du planificateur passe de 380 à 300 tokens. Le cache de 15 minutes réutilise une sélection validée pour la même demande, tout en laissant le moteur varier les exemples lorsque le contexte change. Les essais de fournisseur et de navigateur figurent dans le [rapport de validation](AGENT_VALIDATION_V030.md).

## Validation par l’équipe

- [Prévisualisation locale](http://localhost:8038/) avec les 15 cours en `local_demo`.
- [Prévisualisation adulte fictive](http://localhost:8039/) protégée. Utiliser `demo` comme identifiant et lire le code dans `.cache/agent-validation-v030/stage5/adult-access.txt`.
- Dans un cours, avancer avec la flèche, écouter et terminer la manipulation. Activer les sous-titres pour comparer le calcul, le dessin et la lecture. Revenir au choix et lancer les exercices directement.
- Pendant un cours puis un exercice, ouvrir le compagnon. Dire « Tu peux me montrer autrement ? », confirmer la commande et vérifier la provenance. Tester aussi « Pourquoi ? » et la clarification.
- Faire relire les contenus à un enseignant et tester l’écoute et le microphone physique en FR, EN et AR. La synthèse et la reconnaissance sont simulées en recette automatisée. Les patrons basculent entre deux états. La transition continue du pliage et le réalisme du transvasement restent à évaluer.
