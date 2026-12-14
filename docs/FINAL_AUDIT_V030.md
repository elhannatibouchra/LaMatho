# LaMatho V0.3.0 · Audit final

Recette de la branche `development-v0.3.0`, démarrée sur `3b8e2f3`. Les essais humains antérieurs ont validé l’intégration des quinze cours et le maintien de Web Speech. Cette recette utilise des invités ou comptes fictifs, des bases SQLite dédiées, et des doubles de test pour la voix et le fournisseur IA.

## Contrôle par cours

Les contrôles déterministes recoupent exemples, réponses de pratique, domaines des exercices, variantes effectivement enseignées et fiches du compagnon. Les 285 cartes fournissent des textes non vides en FR, EN et AR et des chiffres occidentaux. La matrice navigateur ouvre le choix Cours / Exercices, la première scène et les niveaux des exercices pour chaque cours dans chaque langue. Elle contrôle RTL, chiffres, débordement et présence de l’avatar. Les scénarios interactifs détaillés couvrent en plus les manipulations, le guidage et la progression. La recette ne constitue pas une relecture ligne à ligne de toutes les traductions.

| Cours | Cartes | Points contrôlés et points d’attention pédagogiques |
| --- | ---: | --- | --- | --- | --- |
| N01 · Nombres | 24 | OK | OK | OK | Lecture, valeur de position, composition et ordre. Les cartes et paquets représentent les valeurs manipulées. |
| N02 · Addition et soustraction | 12 | OK | OK | OK | Retenue et échange, alignement des colonnes, étapes intermédiaires. Vérification guidée après erreur. |
| N03 · Multiplication et division | 12 | OK | OK | OK | Groupes, produit, partage et reste. Le reste se distingue du quotient dans les variantes. |
| N04 · Fractions | 12 | OK | OK | OK | Comparaison, addition, soustraction et représentation par parts. Vérifier avec l’enseignant la progression précise des dénominateurs. |
| N05 · Décimaux | 9 | OK | OK | OK | Alignement des rangs, centièmes, comparaison et calcul. La virgule et le point sont pris en charge selon l’interface. |
| G01 · Carré | 18 | OK | OK | OK | Propriétés invariantes par rotation, distracteurs de reconnaissance, contour et périmètre. |
| G02 · Rectangle | 24 | OK | OK | OK | Angles droits, côtés opposés et inclusion du carré. Deux dimensions et longueur du contour. |
| G03 · Losange et parallélogramme | 36 | OK | OK | OK | Figures déformables à propriétés conservées, comparaison et périmètres. |
| G04 · Cercle et disque | 27 | OK | OK | OK | Centre, contour, surface remplie et relation rayon–diamètre. Pratique numérique avec valeur inconnue masquée. |
| G05 · Cube et pyramide | 30 | OK | OK | OK | Dénombrement des faces, arêtes et sommets, rotation et patrons. Le pliage bascule entre deux états. |
| M01 · Longueurs | 19 | OK | OK | OK | Règle, changement d’unité et conversions exactes par facteur. |
| M02 · Masses | 12 | OK | OK | OK | Balance et sens du changement d’unité. Confirmer la place du milligramme avec l’enseignant. |
| M03 · Capacités | 29 | OK | OK | OK | Transvasement et équivalences exactes. Confirmer les unités intermédiaires selon la progression retenue. |
| M04 · Temps et durées | 15 | OK | OK | OK | Aiguilles, passage de l’heure ronde, durée sur une journée et conversions en base 60. |
| M05 · Aires | 6 | OK | OK | OK | Pavage, rangées, carré et rectangle. Remédiation pour la confusion intérieur/contour. |

Les familles nombres, géométrie et mesures correspondent aux repères examinés. Les documents permettent de situer ces thèmes, avec des variations de profondeur et de calendrier. La conformité de chaque carte à une édition précise du programme marocain de quatrième année reste à faire confirmer par l’enseignant. [Curriculum primaire de juillet 2021](https://tawdifacademie.ma/resources/r000006/primary-school-curriculum-final-version-2021) · [Ressources de quatrième année](https://apprendre.ma/fr/programme/4aep/imprimer)

## Compagnon, voix et anomalies

- **P1 corrigé.** Certaines demandes parlées pourtant transcrites correctement restaient sans action. Les formulations de guidage, d’explication alternative et de compréhension d’une erreur sont maintenant reconnues en FR, EN et AR. « Un autre exemple » sur une leçon sans intervention précédente utilise l’action d’exemple disponible. La confirmation de la commande et la clarification orale sont conservées.
- **P2 à valider humainement.** À faible hauteur, le panneau peut défiler pour conserver l’accès aux commandes. Les réponses sont découpées et l’interface garde une alternative de sous-titres, avec saisie réservée aux réponses mathématiques. L’absence de défilement pour tous les contenus et tailles d’écran reste à confirmer.
- **P2 restant.** Le diagnostic repose sur des motifs contrôlés et des fiches de remédiation. Il reste partiel face à une formulation libre inhabituelle ou une erreur sans motif connu. Certaines propriétés géométriques ont un ensemble fini d’exemples utiles. Les actions visuelles sont choisies dans le vocabulaire autorisé et rattachées à la scène active.
- **P3.** Le pliage continu des patrons reste un perfectionnement futur. La validation linguistique humaine reste nécessaire pour les variantes régionales et la diction mathématique, particulièrement en arabe.

Les tests Web Speech contrôlent les profils, la narration, la lecture du compagnon, l’interruption, l’installation des packs vocaux, le refus de permission et le secours distant soumis au consentement adulte. Ils injectent des voix et des transcriptions fictives. L’écoute, l’intelligibilité, l’interruption en situation réelle et le microphone physique sur Chrome, Edge et smartphone restent à confirmer.

## Groq, progression et données

**0 appel réel et 0 token pour l’étape 7.** Les essais réels de l’étape 5 sont consignés à part. Les fournisseurs simulés vérifient l’admission par débit et volume, la pause du fournisseur, la priorité aux actions locales simples, le cache, l’absence d’appel redondant et le repli algorithmique. La sélection distante s’appuie sur des options pédagogiques calculées et des paramètres fermés. Les solutions, XP et récompenses sont vérifiés côté serveur. La requête du compagnon porte une intention confirmée, des faits pédagogiques et des choix validables. Elle exclut l’audio, la transcription brute et les identifiants personnels. [Recette de l’agent](AGENT_VALIDATION_V030.md)

La recette backend vérifie les trois niveaux, les bonus, la distinction consultation/maîtrise, les XP, la reprise et l’isolation des comptes. Les tests inspectent aussi les origines, la portée des sessions et les réponses privées. Le PWA met en cache les ressources publiques et laisse les API privées hors cache. La progression dépend d’une connexion au backend.

## Prévisualisations finales et sécurité

- [Mode local, 15 cours](http://localhost:8047/). Depuis la racine, `& .\.venv\Scripts\python.exe scripts/agent-validation-v030.py local --final-preview`.
- [Démo adulte fictive avec Groq](http://localhost:8048/). Identifiant `demo` et code privé dans `.cache/agent-validation-v030/final/adult-access.txt`. Depuis la racine, `& .\.venv\Scripts\python.exe scripts/agent-validation-v030.py adult --final-preview`.

Les deux prévisualisations utilisent des bases distinctes et écoutent sur la boucle locale. Le contrôle HTTP donne 401 sur le catalogue adulte sans authentification et 200 avec le code. Chaque catalogue expose 15 cours. Le contrôle Git a couvert 386 chemins suivis au point de départ. Il n’a trouvé aucun fichier sensible suivi, aucune occurrence de la clé locale dans les fichiers textuels contrôlés et aucune correspondance aux motifs de clés recherchés dans l’historique de la branche. Ces vérifications sont limitées aux chemins et motifs indiqués.

- **P1 corrigé.** Mise à jour de React Router DOM vers `7.18.7` et d’i18next vers `26.3.4` après les avis npm. Les avis sur Vite et Vitest ont entraîné les mises à jour vers `7.3.8` et `4.1.12`. L’audit npm final retourne 0 avis, outils de développement compris. [Avis React Router](https://github.com/advisories/GHSA-2w69-qvjg-hvjx) · [Avis i18next](https://github.com/advisories/GHSA-6jcc-5g8w-32mx)
- **P1 corrigé.** Mise à jour de FastAPI et Starlette vers `0.168.0` et `1.10.0`, de python-dotenv vers `1.2.4` et de pytest vers `9.2.0`. `pip check` réussit et OSV retourne 0 avis sur les 41 versions épinglées après correction. Aucun scénario d’exploitation n’a été exécuté. [Avis Starlette](https://github.com/advisories/GHSA-82w8-qh3p-5jfq) · [Avis python-dotenv](https://github.com/advisories/GHSA-mf9w-mj56-hr94) · [Avis pytest](https://github.com/advisories/GHSA-6w46-j5rx-g56g)

Le catalogue de production a répondu avec des médianes de 7,1 ms en local et 8,3 ms en démo adulte sur sept lectures de la boucle locale après les mises à jour, sans mesure de charge. Le bundle final JavaScript pèse environ 505 ko minifiés et 164 ko compressés, et le panorama d’accueil 438 ko. Vite signale le dépassement de 500 ko. Le découpage du bundle est un perfectionnement P3. Un hébergement gratuit doit encore valider démarrage à froid, latence mobile, persistance, accès à la démo et quotas partagés. Sa configuration devra activer les quinze cours via `LAMATHO_PACK15_DEMO=1`, comme les deux prévisualisations finales.

## Résultats de recette

| Vérification | Nature | Résultat |
| --- | --- | --- |
| Pack 1 | Automatisée | 15 points d’intérêt, 3 scènes et 21 SVG validés |
| Pack 2 | Automatisée | 41 SVG, 15 récompenses et 3 langues validés |
| Pack 3 | Automatisée | 204 réponses de référence recalculées, 22 compétences et diagnostics validés |
| Pack 6 | Automatisée | 11 tests réussis, validateur réussi |
| Pack 3 V2 Premium et chargement des fiches du Pack 5 | Automatisée | 15 cours, 45 niveaux, 285 cartes, 938 étapes, 570 réponses et 282 entrées de couverture vérifiés |
| Backend final | Automatisée et fournisseur simulé | 142 réussis, 4 PostgreSQL ignorés sur la recette SQLite. Avertissement de dépréciation `httpx` dans le client de test Starlette |
| Frontend final | Automatisée et voix simulée | 99 réussis, dont 44 cas d’intention vocale |
| Compilation finale | Exécutée | Vite 7.3.8, compilation de production réussie |
| Prévisualisations finales | HTTP local réel | 401 sans code adulte, deux catalogues de 15 cours, compilation finale servie |
| Navigateurs sur la compilation finale | Automatis?e et voix simul?e | 31 sc?narios de r?gression et 33 sc?narios Premium r?ussis. Les 45 couples cours/langue ont ?t? parcourus sur Chrome PC, Chrome en ?mulation mobile et Edge ? 390 px. |
| Essais physiques | Humains | À répéter sur la compilation finale dans les trois langues, notamment écoute et microphone |

## Conclusion

Le candidat est pr?t pour la validation humaine finale. Les contr?les automatis?s n?ont pas identifi? de P0 restant dans leur p?rim?tre. Avant publication, l??quipe doit essayer la voix et le microphone physiques dans les trois langues, relire les notions indiqu?es et confirmer le confort du panneau sur petit ?cran. Une publication ou un h?bergement n?cessitent l?autorisation du responsable. Le d?p?t distant et le tag stable restent hors de cette ?tape.
