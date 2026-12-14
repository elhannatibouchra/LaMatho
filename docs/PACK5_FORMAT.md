# Formats pédagogiques des leçons et du Pack 5

## Format actif pour les trois pilotes V0.2.1

Le format d’édition est défini par les schémas [leçon](../content/premium/v1/formats/lesson-premium.schema.json) et [connaissances](../content/premium/v1/formats/knowledge-premium.schema.json). Le dossier serveur `content/premium/v1` contient 9 leçons, 5 fiches, le protocole du tuteur et les tables privées de vérification et de couverture. Le serveur contrôle les empreintes du manifeste, valide les schémas et recalcule les corrigés au démarrage. Il vérifie chaque couple exemple–pratique et l’appartenance de chaque variante au bon niveau. Les fichiers d’édition fournis restent disponibles à part.

| Surface | Contrat |
| --- | --- |
| `GET /api/v1/courses/{course}/pedagogy/{level}` | `format: premium-1`, cartes, états de préparation et exemples rendus. La pratique publique omet la réponse attendue et les paramètres privés |
| `POST /api/v1/courses/{course}/pedagogy/{concept}/check` | Réponse courte ou choix, vérifiés par le moteur. Le contrôle réussi enregistre une préparation hors score |
| `POST /api/v1/courses/{course}/companion` | Identifiant de concept de la forme niveau.index en cours de leçon. Une intervention guidée expose l’étape visible, la question active, la méthode et sa provenance |
| `POST /api/v1/courses/{course}/companion/answer` | Réponse validée avec l’identifiant de question. Une réponse correcte déverrouille l’étape suivante |

Le tutorat récupère des méthodes par variante puis génère un exemple contrôlé. Les dialogues éditoriaux des fiches servent à la revue. Les cartes et vérifications fournies restent des supports de leçon. Les évaluations continuent à tirer leurs paramètres des générateurs local et Groq. Le référentiel actuel est en attente de validation humaine.

## Contrat historique V0.2.0

La V0.2.0 fournit un format de leçon et une récupération ciblée sans vecteurs ni entraînement. L’implémentation pilote se trouve dans `backend/app/pilot_lessons.py` et `backend/app/knowledge.py`. Le futur Pack 5 pourra fournir des fiches de connaissances trilingues avec le contrat proposé ci-dessous. Aucun import automatique de fiches externes n’est activé.

## Leçon détaillée

| Champ | Type et contrainte |
| --- | --- |
| level | Entier de 1 à 3 |
| concepts | Liste ordonnée des cartes du niveau |
| concepts[].id | Identifiant local stable de la forme niveau.index |
| concepts[].title et introduction | Objets fr/en/ar, introduction concrète avant le terme mathématique |
| concepts[].problem | Situation facultative trilingue rendue à partir des paramètres de l’exemple |
| concepts[].label | Libellé facultatif pour distinguer une paire d’unités, en ordre LTR |
| concepts[].stages | Liste non vide. Chaque étape porte un texte trilingue, une représentation contrôlée et, si utile, une équation et une vérification calculées |
| concepts[].practice | Énoncé et interaction d’une tâche de vérification distincte. Le corrigé demeure côté serveur |
| units | Dictionnaire facultatif des définitions d’unités trilingues |

L’entrée mathématique est un candidat fermé avec compétence, opération, paramètres entiers et contexte connu. Le serveur rend l’exemple et l’activité avec les validateurs du cours. Le navigateur dessine des vues établies à partir des paramètres validés et lit les mêmes textes. Le résultat de la pratique détaillée ne confère ni XP, ni récompense, ni déblocage.

Les représentations actuelles comprennent les colonnes de calcul avec colonne active et échange de jetons, le carré tournant, le carré coté et la ligne de sept unités. Une étape d’échange porte les compteurs avant/après dérivés du calcul. Une étape de conversion marque une unique paire de cases voisines. Les libellés mathématiques emploient les chiffres ASCII et utilisent une direction LTR à l’intérieur de l’interface arabe.

## Fiche proposée pour le Pack 5

Chaque fiche appartient à un seul couple cours–compétence. Les opérations sont des identifiants du moteur, même pour les variantes de niveau. Chaque texte affichable utilise exactement les clés fr, en et ar. Les exemples restent auditables avec les candidats et les étapes déterministes. La fiche peut conserver un dialogue éditorial trilingue comme référence de revue, sans statut d’instruction d’exécution.

| Champ | Contenu |
| --- | --- |
| schema_version, id, review_status | Version de format, identifiant stable, état draft ou reference tant que la revue humaine n’est pas faite |
| course_id, skill_id, operations, levels | Clés de récupération du moteur, liste des opérations couvertes et niveaux de 1 à 3 |
| prerequisite_ids | Notions à revoir avant cette fiche sans restreindre l’accès au cours |
| definition, vocabulary | Définition concrète courte et termes définis en langage enfant |
| methods | Liste d’identifiants stables avec explication trilingue, représentation, conditions d’emploi et étape de vérification |
| examples | Candidats validables avec niveau, méthode, contexte pédagogique et représentation autorisée |
| misconceptions, diagnostics, remediation | Erreur mathématique structurée, question ciblée et activité de retour à la notion |
| reference_dialogues | Échanges fictifs éditoriaux avec l’intention, la méthode et les vérifications attendues |
| reviewer | Référence interne d’approbation et date si validée. Ce champ reste hors du contexte Groq |

L’import devra refuser les identifiants inconnus, les trous de traduction, les chiffres non ASCII, les candidats hors niveau, les explications qui changent de compétence et les représentations incompatibles. La récupération choisit les faits utiles par cours, compétence, opération, niveau et langue, puis ne transmet qu’un extrait compact aux appels autorisés. Aucun profil, audio, texte libre, identifiant d’utilisateur ni corrigé de l’exercice courant n’entre dans l’extrait. L’historique compact mémorise la méthode et l’empreinte de l’exemple.
