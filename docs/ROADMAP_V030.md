# LaMatho V0.3.0 — Feuille de route

## Étape 7 — Audit final et validation humaine

Le [rapport d’audit](FINAL_AUDIT_V030.md) présente la matrice des quinze cours en FR, EN et AR, les corrections du compagnon et les mises à jour de dépendances. Les prévisualisations finales utilisent des bases distinctes sur les ports [8047](http://localhost:8047/) et [8048](http://localhost:8048/). Le feu vert à la publication dépend de la recette humaine finale et de l’autorisation du responsable du projet.

## Étape 6 — Clôturée · Web Speech retenu

Après écoute comparative en FR, EN et AR, le responsable du projet conserve Web Speech pour les cours et le compagnon. Les échantillons Piper et Chatterbox et le comparateur restent dans l’environnement expérimental local. [Décision et résultats de l’essai](VOICE_EXPRESSION_V030.md)

## Étape 5 — Prévisualisation des quinze cours

Le jalon `56c4700` intègre G02 à G05 et M02 à M05 sur `development-v0.3.0`. Les 179 nouvelles cartes utilisent le parcours Premium partagé, des manipulations SVG et les 14 fiches de tutorat supplémentaires. Les deux démonstrations activent `LAMATHO_PACK15_DEMO=1`. La [recette des cours](COURSES_COMPLETION_V030.md) documente l’import, les domaines et les vérifications encore attendues de l’équipe pédagogique.

Étape 5 clôturée après les essais humains et la validation de l’intégration des 15 cours par le responsable du projet. Les corrections de largeur à 390 px et d’accès au bouton de validation du compagnon font partie du jalon. Le dernier essai Groq sur M04 a validé 10 exercices en un appel. Le détail figure dans le [rapport de validation](AGENT_VALIDATION_V030.md).

## Point de départ

La présentation a été validée par l’équipe. Le tag `v0.2.2-stable`, `main` et `origin/main` pointaient au 11 décembre 2026 vers `1da7dcc1899b4cb42b5234a2698f9bf1a2e46ae4`. La branche locale `development-v0.3.0` a été créée depuis ce tag. Les sept cours jouables sont N01 à N05, G01 et M01. La transcription avec un microphone physique reste à confirmer séparément des tests automatisés. [État du projet](PROJECT_STATUS.md) · [Résultats historiques](TEST_REPORT.md)

## Ressources à réutiliser

| Source | Réutilisation prévue |
| --- | --- |
| `lamatho_pack1/` et `lamatho_pack2/` | Décors, carte, bâtiments, avatars, compagnons, expressions et récompenses. Les actifs actuels servent de référence visuelle. |
| `content/courses/`, `content/numeria-pack3.json`, `content/geometry.json`, `content/premium/v1/` | Base des sept cours, des scènes pédagogiques, des contrôles privés et des fiches déjà intégrées. Préserver les identifiants et les acquis des joueurs. |
| `lamatho_pack3/` | Fichiers de cours des huit brouillons, objectifs, exercices de référence et schémas à rapprocher du moteur actuel. |
| `LaMatho_Pack_3_V2_Premium/lamatho_pack3_v2/` | Leçons et cartes des trois niveaux des huit cours restants, proposition de composants, schéma et contrôles privés. Le rapport `QA.md` documente les vérifications de préparation et leurs limites. |
| `LaMatho_Pack_5_Premium/lamatho_pack5_premium/` | Fiches, stratégies et scénarios guidés des huit cours. Vérifier leur compatibilité avec la sélection, les représentations et les corrections du moteur actuel. |
| `lamatho_pack6/` | Référence immuable des contrats et schémas. Valider tout import et conserver les corrigés et contrôles privés côté serveur. |
| `frontend/src/locales.js` et contenus `fr/en/ar` | Source actuelle pour les libellés, sous-titres et narrations. Aucun dossier Pack 4 distinct n’a été repéré à la racine. |

Les packs de travail contiennent déjà des fichiers pour G02 à G05 et M02 à M05. Leur présence et leur QA de préparation précèdent la validation d’intégration dans LaMatho et la revue pédagogique humaine. Les exercices de référence servent à vérifier la couverture et les validateurs. La génération dynamique et le secours algorithmique restent les sources d’exercices en jeu. [Programme des cours](CURRICULUM.md) · [Couverture actuelle](COVERAGE_MATRIX.md)

## Programme de développement

| Étape | Travail prévu | Composants et fichiers à examiner |
| --- | --- | --- |
| 1. Séparer les parcours | Ajouter deux entrées explicites, **Cours** et **Exercices**. Conserver l’orientation par monde et par mission. Définir les liens directs, la reprise, le retour et la transition cours → exercice. Garder les contrôles Premium et le déblocage des niveaux côté serveur dans les deux parcours. | `frontend/src/main.jsx`, `ui.jsx`, `worlds.jsx`, `learning.jsx`, `detailed-lesson.jsx`, `locales.js`. Catalogue et endpoints dans `backend/app/content.py`, `main.py` et `learning.py`. |
| 2. Piloter la leçon narrée | Prototyper sur N02, G01 et M01 pour couvrir les retenues ou échanges, une manipulation géométrique et une conversion. Rendre la narration complète en segments liés aux états visuels et aux actions. Prévoir lecture volontaire, rejouer, interrompre, précédent et suivant. Garder des sous-titres et la transcription complète à la demande, utilisables sans audio ou quand une voix manque. | `detailed-lesson.jsx`, `exercise-visual.jsx` et son `LessonStage`, `premium-visual.jsx`, `premium-numeria.jsx`, `numeria-activities.jsx`, `voice.js`, `audio.js`, `premium.css`, `styles.css`. Structure des cartes dans `backend/app/premium.py` et `content/premium/v1/`. |
| 3. Repenser le compagnon | Garder une intervention et une action principale visibles, avec l’historique accessible séparément. Réserver un espace lisible pour les étapes et les schémas. Employer des flèches et icônes nommées, compatibles clavier, tactile et RTL. Renforcer l’aide à partir de la notion, de l’erreur et des étapes déjà tentées. Prévoir indice ciblé, question diagnostique courte, exemple différent et exercice de transfert, avec progression contrôlée. | `companion.jsx`, `coach-dialogue.jsx`, `learning-answer.jsx`, `ui.jsx`. `backend/app/dialogue.py`, `premium_tutor.py`, `tutor.py`, `premium.py`, `learning.py`, `contracts.py`, `groq_pool.py`. |
| 4. Adapter les sept cours | Étendre le parcours pilote à N01, N03, N04 et N05. Rejouer ensuite les sept cours, leurs trois niveaux et leurs défis. Vérifier la cohérence des explications, des animations, des contrôles et des récompenses. | Ressources importées, `backend/app/numeria.py`, `premium_numeria.py`, `math_engine.py`, composants pédagogiques et tests existants. |
| 5. Intégrer les huit cours | Piloter G02 et M02, puis généraliser à G03–G05 et M03–M05. Pour chaque cours, relier objectifs, compétences, variantes, visuels, tutorat, diagnostic, remédiation, générateurs et bonus. Ouvrir l’entrée du catalogue une fois son parcours validé. | `content/catalog.json`, `content/courses/`, `content/premium/v1/`, `content/geometry.json`, `backend/app/premium.py`, `math_engine.py`, `learning.py`, `groq_pool.py`, représentations frontend et schémas. |

### Points à trancher avant intégration

- Pour les huit brouillons, inventorier les types de représentations et opérations déjà couverts puis combler les écarts. Vérifier en priorité les solides de G05, les durées de M04 et les aires de M05. Harmoniser le domaine de M03 autour du cas `dL → mL` de niveau 2 signalé dans le QA.
- Dans une séquence narrée, associer chaque segment à un état visuel stable et suspendre l’avancement quand une manipulation est attendue. Vérifier que rejouer, changer de langue, quitter la page et démarrer le microphone arrêtent ou réinitialisent proprement la narration. Prévoir un mode à mouvement réduit.
- Pour le compagnon, définir des scénarios comparables sur les erreurs fréquentes avant de mesurer l’adaptation. Vérifier que la nouvelle aide tient compte de l’étape et des indices déjà donnés, que les variantes ne se répètent pas inutilement et que la validation mathématique reste déterministe. Conserver GPT-OSS 20B (`openai/gpt-oss-20b`), les quotas, le secours local et la provenance affichée. Garder les réponses, secrets et données privées côté serveur et réserver les appels distants aux modes autorisés avec des données fictives. [Comportement du tuteur](AI_BEHAVIOR.md)

## Critères de recette

- Les deux entrées du menu fonctionnent dans les trois mondes et en FR, EN et AR. L’arabe garde le RTL et les formules restent lisibles avec les seuls chiffres ASCII `0–9`. Vérifier les flèches, le focus clavier, les lecteurs d’écran et les écrans mobiles.
- L’élève peut suivre les explications complètes avec ou sans son. La narration suit l’étape visible et laisse le temps d’agir. Tester la voix et le micro sur appareils réels, en distinguant les résultats des simulations.
- Pour chaque cours, contrôler les trois niveaux, la génération et le renouvellement des exercices, la correction, le bonus et la non-régression de la progression, des XP et des récompenses. Valider schémas, calculs, traductions et couverture avant publication du contenu. Réserver la mention d’approbation à la revue pédagogique humaine.
- Étendre les tests dans `backend/tests/`, `frontend/src/*.test.js` et `frontend/e2e/`. Utiliser une base de test dédiée et `scripts/test.ps1 -Browser` avant un futur tag stable. Les essais Groq réels feront l’objet d’une campagne séparée après autorisation.

## Avancement de la V0.3.0

La séparation **Cours / Exercices** a été validée par le responsable du projet. La navigation ouvre librement les leçons et permet de démarrer les exercices dès le niveau facile. L’accès aux niveaux suivants dépend toujours de la maîtrise.

L’étape graphique et pédagogique couvre les sept cours jouables. `lessonFrames` construit une séquence adressable à partir des étapes du contrat Premium. Les 106 cartes publiques conservent leurs introductions, problèmes, textes, équations, vérifications et retours pédagogiques. Les 381 étapes publiques, dont les trois étapes de multiplication posée ajoutées par le moteur lors du rendu, passent par la même scène. Le lecteur Web Speech associe la narration à la scène active et à ses manipulations. Il permet de suspendre, reprendre et rejouer une étape. Les sous-titres sont facultatifs et masqués au départ. Le compagnon conserve ses actions et suit l’état de parole existant.

| Cours | Représentations et manipulations |
| --- | --- |
| N01 | Position et valeur des chiffres, groupes de même valeur, décomposition, classement par cartes et droite numérique. |
| N02 | Colonnes, retenues et échanges, avec représentation des dizaines et unités pour les traces à deux chiffres. L’exemple `27 + 15` passe par `3` dizaines et `12` unités, puis `4` dizaines et `2` unités. |
| N03 | Groupes égaux, distribution, reste, quadrillages et étapes des produits partiels. |
| N04 | Bandes fractionnées, parts colorées, recoupage à dénominateur commun et représentation du résultat. |
| N05 | Unités, dixièmes, centièmes, grille colorée et droite graduée pour les comparaisons. Les calculs gardent leurs traces posées. |
| G01 | Construction visuelle du carré, repérage des éléments, rotation et tracé du périmètre. |
| M01 | Règle à curseur, mesure d’une bande, échelle des unités et conversions adjacentes animées. |

La recette humaine reste à effectuer sur la lisibilité des démonstrations et la prononciation des voix FR, EN et AR sur appareils physiques. Les tests audio automatisés simulent les événements du navigateur. La refonte conversationnelle du compagnon, l’intégration des huit autres cours et l’hébergement restent hors de cette étape.

Prévisualisation de ce jalon sur [localhost:8031](http://localhost:8031/) avec une base SQLite dédiée et Groq désactivé. En mode invité, ouvrir **Cours** sur N02, choisir l’addition avec retenue puis tester le son, la pause, la reprise et le regroupement de `27 + 15`. Sur smartphone, vérifier aussi la règle de M01 et les contrôles en arabe RTL. Les sous-titres permettent de comparer la narration aux explications Premium.

### Étape 3B — Voix et scène de jeu

Le moteur de synthèse commun aux leçons et au compagnon applique trois profils FR, EN et AR. **Chaleureux** est le réglage initial, **Enjoué** est plus dynamique et **Posé** laisse davantage de temps. Chaque profil s’écoute indépendamment avant d’être choisi. La sélection automatique privilégie les voix locales compatibles, avec un indice de qualité lorsque le nom système l’indique. La ponctuation de lecture est normalisée et les confirmations positives varient selon l’activité. Le rendu exact de la voix dépend des voix installées et du moteur de l’appareil. La disponibilité, l’intonation et les pauses s’apprécient à l’écoute réelle.

Les sept cours partagent un plateau aux couleurs de leur monde, une barre de commandes compacte, des modèles agrandis et une réaction brève au succès. Les sons de réussite utilisent les effets locaux existants et la priorité audio de LaMatho. Le carré se tourne par un appui sur la figure, la règle se manipule directement au doigt ou au clavier et l’échange à deux chiffres se déclenche sur les objets. Les équations de groupes omettent `+ 0` quand tous les objets sont répartis. Les formats, les textes Premium et la séquence de 106 cartes et 381 étapes restent les sources du moteur commun. Le réglage de réduction des animations s’applique au plateau.

La [prévisualisation 3B](http://localhost:8032/) utilise une base SQLite de démonstration dédiée. Pour la recette, comparer les trois profils sous **Paramètres → Profils de narration**, puis tester le regroupement dans Numeria, la rotation dans Geometria et la règle dans Mathéoria. Rejouer une scène en FR, EN et AR et vérifier l’intelligibilité, la correspondance image/voix, le confort sur smartphone et les sous-titres. Ouvrir le compagnon et utiliser **Écouter** sur une intervention pour comparer son rendu à la narration du cours. L’écoute humaine reste distincte des tests automatisés de synthèse.

Validation isolée avec Groq désactivé. Le Pack 6 et son validateur passent, ainsi que les 96 tests backend applicables et les 53 tests frontend. Les 4 tests PostgreSQL sont ignorés dans cette recette SQLite. Sur les 30 scénarios navigateur, 29 passent au premier passage et le scénario PWA passe après adaptation de son sélecteur aux trois boutons d’écoute. Les 5 scénarios ciblés repassent sur la compilation finale avec Chrome et Edge. La vérification Chrome a couvert l’échange de Numeria en français, la rotation de Geometria en anglais et la règle tactile de Mathéoria en arabe RTL à 360 px avec animations réduites. Chrome a signalé le début et la fin d’un aperçu utilisant une voix locale dans chacune des trois langues. L’appréciation du caractère naturel des voix et de la qualité des effets sonores reste à faire à l’oreille.

### Étape 3C — Qualité de la voix et des décors

Le contrôle sur Chrome confirme les paramètres des trois profils en FR, EN et AR dans la narration et le compagnon. Les profils d’une même langue conservent le timbre de la voix système. Six extraits Piper ont été générés sur Windows et Python 3.12, sur les mêmes textes que la voix de référence. Écouter et comparer les deux moteurs dans le [lecteur local](http://localhost:8034/) avant de retenir une voix. Le moteur en jeu reste Web Speech.

Les bandeaux, cartes de choix et plateaux des 7 cours réutilisent les calques natifs du Pack 1 en 2400 × 720. La hauteur du décor est découplée de celle des contenus. Les paysages des exercices gardent leurs proportions et leurs bâtiments sont dimensionnés à partir de la résolution des sprites. Le contrôle sur 14 parcours PC et mobile, le validateur du Pack 1, les 53 tests frontend et les 8 scénarios Playwright ciblés passent. Ouvrir la [prévisualisation isolée 3C](http://localhost:8033/) et consulter le [rapport et les standards des décors](VOICE_GRAPHICS_V030.md) pour la recette humaine.

### Étapes 4A et 4B — Compagnon vocal et tutorat contextualisé

Le compagnon accepte les commandes vocales confirmées et les commandes illustrées. Les sous-titres restent facultatifs et les réponses mathématiques gardent leurs champs. Fermé, le personnage dispose d’une ligne dédiée pour éviter tout recouvrement avec les manipulations. **Réessayer** arrête la lecture de l’essai précédent et laisse l’indice à réécouter.

Le tuteur rapproche la carte, l’étape active et les exercices des fiches Premium. Il alterne les stratégies disponibles, propose des vérifications hors score et conserve une mémoire locale limitée. Les références d’actions visuelles sont validées côté serveur. Leur exécution avancée et le diagnostic approfondi restent prévus pour 4C et 4D. Le moteur vocal reste Web Speech et les huit cours futurs restent hors du catalogue jouable.

Les 31 scénarios navigateur passent sur la compilation finale, dont les 4 scénarios initialement en échec. Les 53 tests frontend et 102 tests backend applicables passent. La [prévisualisation isolée](http://localhost:8035/) et le [rapport d’architecture et de recette](AGENT_ARCHITECTURE_V030.md) servent à la validation humaine. Les tests de transcription sont simulés. Groq est désactivé sur cette prévisualisation.

### Étapes 4C à 4E — Séquences, avatar, diagnostic et recette Groq

Le jalon 4A/4B est sauvegardé localement dans `91622d2`. Les réponses sont séquencées, le parcours représente l’avatar personnalisé et les actions autorisées peuvent mettre en évidence la scène ou montrer un exemple distinct. Le diagnostic local de quelques motifs récurrents et la compréhension des variantes de commandes complètent les fiches Premium. Les questions ouvertes arbitraires, la modélisation fine des causes et la vérification sur microphone physique restent des limites. Le [rapport de validation](AGENT_VALIDATION_V030.md) décrit les prévisualisations 8036 et 8037 et les essais réels de GPT-OSS 20B.
