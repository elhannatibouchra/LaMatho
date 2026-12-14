# Matrice de couverture pédagogique

Les lignes associent les évaluations, diagnostics et défis à leur compétence et à un exemple de leçon. Les trois niveaux sont à vérifier pour tous les cours. Les leçons pilotes ont une couverture implémentée. Les mentions « à revoir » concernent les contenus dont la révision individuelle attend le jalon C ou une intégration ultérieure.

## V0.2.2 — Sept cours raccordés

| Cours | Couverture vérifiée sur les trois niveaux | Manipulation ou représentation principale |
| --- | --- | --- |
| N01 | Lire, repérer la valeur d’un chiffre, décomposer, composer, trouver le plus petit, le plus grand ou l’intermédiaire | Maisons des nombres, cartes à ordonner et droite graduée |
| N02 | Addition avec ou sans retenue, soustraction avec ou sans échange | Colonnes, reports et échanges successifs |
| N03 | Produit, division exacte, quotient et reste | Groupes égaux, tableaux et produits partiels posés |
| N04 | Comparer, ajouter, retrancher, dépassement de 1 entier | Bandes de même taille subdivisées en parts égales |
| N05 | Comparer, ajouter et soustraire des décimaux | Grille de 100, colonnes alignées et retenues ou échanges |
| G01 | Identifier le carré, vérifier côtés, sommets et angles, calculer son périmètre | Rotation et tracé du contour |
| M01 | Toutes les paires d’unités prévues par niveau, dans leur sens autorisé | Échelle des sept unités et facteurs de conversion |

Le moteur charge 106 cartes, 103 entrées de couverture et 15 fiches. Les exercices sont filtrés sur la variante du niveau. La préparation du défi suit les opérations réellement tirées au niveau 3. La matrice exhaustive liée aux cartes se trouve dans [les données de couverture](../content/premium/v1/coverage.json). La formulation et la pertinence pédagogique restent à valider par l’équipe.

## Couverture contrôlée dans les pilotes V0.2.1

| Cours | Couverture par niveau | Défi | Vérifications de référence |
| --- | --- | --- | --- |
| N02 | Addition avec ou sans retenue et soustraction avec ou sans échange | Variantes de niveau 3 | Retenue dans 27 + 15, échange dans 84 − 68, échange en chaîne dans 502 − 187 |
| G01 | Carré, rectangle et losange, côtés, sommets et angles droits, puis périmètre du carré | Identification de figures et périmètre | Rotation du carré, 4 angles droits et comptage des côtés du contour |
| M01 | Toutes les paires d’unités autorisées par le moteur à chaque niveau | Paires de niveau 3 | km, hm, dam, m, dm, cm et mm, avec le sens et le facteur de chaque déplacement |

Le démarrage d’une évaluation utilise les cartes correspondant à ses propres variantes. L’adaptateur valide aussi cette correspondance pour les exercices locaux et les propositions Groq. Les 49 cartes pilotes et leurs corrigés privés sont inventoriés dans [la couverture importée](../content/premium/v1/coverage.json). Les lignes ci-dessous décrivent la couverture de l’ensemble du catalogue. La généralisation du parcours Premium aux autres cours attend la revue des pilotes.

## Ensemble du catalogue

| Compétence | Exercices, diagnostic ou défi | Notion enseignée et exemple | Couverture |
| --- | --- | --- | --- |
| N01 lecture | Lire, transcrire, bonus lecture | Lire un entier et reconnaître ses chiffres | À revoir sur les grands nombres |
| N01 place | Valeur, terme manquant, diagnostic de colonne | 342 en 300 + 40 + 2 | À revoir au-delà des centaines |
| N01 composition | Composer, diagnostic de position | Assembler les groupes de la leçon | À revoir pour les zéros internes |
| N01 comparaison | Minimum, maximum, milieu, diagnostic et bonus | Ranger des nombres puis repérer la position demandée | Leçon à étoffer |
| N02 addition | Avec et sans retenue, diagnostic et bonus | 24 + 13, 27 + 15, paquet de 10 et vérification inverse | Pilote 1 à 3 |
| N02 soustraction | Avec et sans échange, diagnostic et bonus | 76 − 32, 84 − 68, ouvrir un paquet et vérifier par addition | Pilote 1 à 3 |
| N03 multiplication | Groupes égaux, diagnostic et bonus | 3 paniers de 4 pains | À revoir aux niveaux supérieurs |
| N03 division | Quotient exact ou quotient/reste, diagnostic et bonus | 14 pains dans 3 paniers, 4 avec 2 qui restent | Partage exact à compléter |
| N04 comparaison | Comparer deux fractions, diagnostic et bonus | 1/2 = 2/4 avec des parts égales | À revoir par niveau |
| N04 calcul | Addition, soustraction, diagnostic et bonus | 1/2 + 1/4 avec parts de même taille | Soustraction à compléter |
| N05 comparaison | Signe, diagnostic et bonus | 2.50 > 2.35, zéro final et valeur de position | À revoir par niveau |
| N05 calcul | Addition, soustraction, diagnostic et bonus | 2.50 + 0.35, aligner les colonnes | Soustraction à compléter |
| G01 propriétés | Identifier, côtés, angles, sommets, côtés égaux, diagnostic et bonus | Reconnaître la dalle et vérifier ses propriétés après rotation | Pilote 1 à 3 |
| G01 périmètre | Calculer le contour, diagnostic et bonus | 5 + 5 + 5 + 5 = 20 cm au niveau 1 | Pilote 1 à 3 |
| G02 propriétés | Angles et côtés opposés, diagnostic et bonus | Colorier les côtés opposés deux à deux | Cas carré/rectangle à revoir |
| G02 périmètre | Addition des côtés, diagnostic et bonus | 6 + 3 + 6 + 3 = 18 cm | À revoir par niveau |
| G03 propriétés | Parallélisme, égalité, diagnostic et bonus | Comparer carré, losange et parallélogramme | Inclusions à vérifier |
| G03 périmètre | Additions et multiplication, diagnostic et bonus | 4 × 4 = 16 cm, puis deux côtés inégaux | Cotation dynamique à vérifier |
| G04 propriétés | Rayon, diamètre, cercle et disque, diagnostic et bonus | Contour et intérieur d’une fontaine | Représentations à revoir |
| G04 mesure | Double et division par 2, diagnostic et bonus | Un rayon de 4 cm donne un diamètre de 8 cm | Calcul inverse à guider |
| G05 cube | Faces, arêtes, sommets, diagnostic et bonus | 6 faces, 12 arêtes, 8 sommets | Vérifier les éléments cachés |
| G05 pyramide | Faces, arêtes, sommets, diagnostic et bonus | 5 faces, 8 arêtes, 5 sommets, base comprise | Vérifier le comptage de la base |
| M01 longueurs | Conversion dirigée, diagnostic, remédiation et bonus | Pour chaque paire et niveau, un exemple et une activité. Au niveau 1, 9 dm = 90 cm et 5 km = 5000 m | Pilote 1 à 3 |
| M02 masses | Convertir mg/g/kg, diagnostic et bonus | 2 kg = 2000 g et retour | Introduire mg et compléter les paires |
| M03 capacités | Convertir mL/cL/dL/L, diagnostic et bonus | 2 L = 200 cL = 2000 mL | Introduire dL et le sens inverse |
| M04 temps | Convertir s/min/h, diagnostic et bonus | 1 h = 60 min, 1 min = 60 s | Sens inverse à détailler |
| M04 durée | Soustraire des horaires, diagnostic et bonus | 9:45 → 10:00 → 10:15, soit 30 min | Franchissement de bornes à vérifier |
| M05 aire du carré | Pavage et calcul, diagnostic et bonus | 4 × 4 = 16 cm² | Unités et dimensions à revoir |
| M05 aire du rectangle | Pavage et calcul, diagnostic et bonus | 5 × 3 = 15 cm² | Grille à vérifier |

Le défi conserve son ouverture après la réussite du niveau 1 et entraîne des exercices de niveau 3. Le moteur et le compagnon des pilotes utilisent les mêmes opérations et les mêmes paramètres validés pour les leçons et les exercices. La couverture ancienne des cours hors pilotes reste à vérifier avant généralisation. [Audit et revue humaine](PEDAGOGICAL_AUDIT.md)
