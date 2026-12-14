# LaMatho V0.3.0 — Correction ciblée après le travail sur le défilement

La comparaison part du commit `1d35a94`. Le commit local `c58b528` sauvegarde l’état après l’intervention sur le défilement. La correction proposée reste sur `development-v0.3.0`, en attente de la vérification humaine.

## Régressions et corrections

| Constat | Correction |
| --- | --- |
| Le voile ajouté atténuait de 24 % les panoramas. | Le WebP continu est affiché directement. |
| Le décor prenait fin à la hauteur de la zone prévue pour le panorama, avec un fondu déjà présent dans la référence. | Le même panorama couvre maintenant toute la hauteur de la leçon ou de l’exercice pendant le défilement. |
| Le fond du panneau du compagnon et celui de son en-tête masquaient le décor. | Les grands fonds sont transparents. Les légendes, calculs, boutons et cases nécessaires à la lecture conservent leur propre surface. |
| Les fonds des bandeaux de sélection et de fin de leçon couvraient les espaces entre les contrôles. | Les commandes et définitions gardent leurs encadrés individuels. Le panorama est visible entre eux. |

Le défilement de la page, la largeur stable des activités et l’ordre des commandes issus de la correction précédente sont conservés. Le panorama reste unique et sans répétition.

## Comparaison pédagogique

Le moteur du compagnon, le découpage de ses explications, les représentations, les animations et les données de cours sont identiques à `1d35a94`. Le test navigateur a utilisé le même premier exercice et la même réponse locale du compagnon pour chacune des trois versions comparées. Il a contrôlé le texte et les représentations rendues des 15 cours, soit 30 scènes de leçon, 15 exercices de niveau 1 et 97 pages de compagnon, dont 56 avec une illustration.

La recette de manipulation couvre séparément la retenue, les échanges successifs, la narration et les scènes interactives. La matrice des exercices vérifie le premier exercice des niveaux 1, 2 et 3 dans les trois langues, sur un profil de test préparé. La comparaison des interventions concerne un exemple contextuel par cours.

La compilation de production, les 115 tests frontend et les 20 scénarios navigateur ciblés ont réussi. Les trois scénarios de défilement ont été rejoués sur la compilation finale, avec vérification de la hauteur du panorama, du panneau transparent et de l’absence de recouvrement.

Les [captures des trois versions](../.cache/restore-comparaison/index.html) reproduisent les mêmes exemples sur PC, tablette et en 432 × 768. Les [résultats par cours](../.cache/restore-comparaison/parite.json) indiquent le nombre de pages comparées. Les tests du compagnon utilisent le mode local et une synthèse vocale simulée. Aucun appel Groq réel n’a été lancé.
