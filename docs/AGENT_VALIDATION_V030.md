# V0.3.0 · Recette des étapes 4C, 4D et 4E

La recette finale de l’étape 7, les formulations vocales corrigées et les deux nouvelles prévisualisations sont décrites dans le [rapport final](FINAL_AUDIT_V030.md). Aucun appel Groq réel n’a été ajouté pendant cet audit.

## Étape 5 · Quinze cours

Le responsable du projet a validé l’intégration des 15 cours après les essais humains. La clôture a repris uniquement M04. Le premier passage avait été bloqué avant transmission par `provider_tokens`.

| Recette GPT-OSS 20B | Appels réels | Tokens entrée / sortie | Exercices validés | Interventions validées | Rejets |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Première matrice | 7 | 4056 / 1417 | 36 | 4 | 0 |
| Clôture M04, données fictives | 1 | 820 / 331 | 10 | 0 | 0 |
| Total de la recette automatisée réelle | 8 | 4876 / 1748 | 46 | 4 | 0 |

M04 a répondu en HTTP 200. Les 10 propositions ont été validées et enregistrées. La sélection de LaMatho a renvoyé `groq_validated` pour les créneaux de conversion et de durée. Le total de 6624 tokens correspond à la recette automatisée. Le compteur de la démonstration inclut aussi 3 appels effectués entre les deux passages, totalisant 1666 tokens.

| Prévisualisation | Mode | Relance PowerShell depuis le dépôt |
| --- | --- | --- |
| [8038](http://localhost:8038/) | Local avec génération algorithmique | `& .\.venv\Scripts\python.exe scripts/agent-validation-v030.py local --stage5` |
| [8039](http://localhost:8039/) | Adulte fictif protégé | `& .\.venv\Scripts\python.exe scripts/agent-validation-v030.py adult --stage5` |

La démo adulte écoute sur la boucle locale. Elle demande l’identifiant `demo` et le code privé dans `.cache/agent-validation-v030/stage5/adult-access.txt`. La recette HTTP a confirmé 401 sans code, 200 avec code et quinze cours dans chaque catalogue. Les deux bases SQLite de démonstration sont distinctes de la base du lanceur habituel.

Le validateur du Pack Premium a confirmé 45 niveaux, 285 cartes, 938 étapes, 570 réponses recalculées et 282 entrées de couverture. La recette backend vérifie les quinze parcours Premium par l’API, les huit progressions complètes avec bonus et les huit diagnostics avec une remédiation distincte. Les simulations de Groq couvrent des propositions valides et un rejet volontaire dans chacun des huit nouveaux cours. Les 21 cas supplémentaires de compréhension vocale testent des transcriptions fictives en FR, EN et AR. Ils vérifient le classifieur après transcription.

- Pack 6. 11 tests et validation des ressources réussis.
- Backend. 142 tests réussis. Les 4 tests PostgreSQL sont hors de cette recette SQLite.
- Frontend. 76 tests Vitest réussis et compilation de production Vite réussie.
- Navigateurs. 24 scénarios sur les huit cours ajoutés réussis sur Chrome PC, Chrome mobile émulé et Edge à 390 px. La recette historique a réussi 30 de ses 31 scénarios au premier passage. Le dernier, la validation d’une réponse dans le compagnon N02, a réussi après correction du panneau et relance ciblée. Les titres longs ont également été vérifiés après correction du débordement sur les huit nouveaux cours.
- Voix. Synthèse et reconnaissance simulées pour les contrôles navigateur. La diction, les langues effectivement installées et le microphone physique restent à vérifier par l’équipe.

La matrice fictive `matrix --stage5` limite la campagne à 8 appels en lecture des seules ressources pédagogiques et utilise la base adulte isolée. Un appel de génération ou un appel de compagnon est réservé par cours selon le scénario. Le transport ne relance pas une requête. Les plafonds internes de 200 appels et 180 000 tokens, les limites par minute et les indications du fournisseur restent applicables. La démo manuelle est séparée de la limite propre à cette recette et reste soumise aux quotas usuels. [Résultats par cours et mesures A/B](COURSES_COMPLETION_V030.md)

## Prévisualisations locales

- [Mode local](http://localhost:8036/) pour les tests graphiques et le tutorat algorithmique. Depuis la racine, exécuter `& .\.venv\Scripts\python.exe scripts/agent-validation-v030.py local`.
- [Démonstration adulte protégée](http://localhost:8037/) pour des scénarios fictifs. Exécuter `& .\.venv\Scripts\python.exe scripts/agent-validation-v030.py adult`. Utiliser le nom `demo` et le mot de passe de `.cache/agent-validation-v030/adult-access.txt`. La clé Groq reste dans la configuration privée du backend. Les deux serveurs écoutent uniquement sur la boucle locale et utilisent deux bases SQLite distinctes sous `.cache/agent-validation-v030/`.

La démonstration adulte et la matrice partagent la même base et un plafond de 24 appels pour toute la campagne, y compris si celle-ci traverse minuit. Les plafonds de débit et de tokens de l’application continuent de s’appliquer. Le script `matrix` effectue un passage avec des cartes et des demandes fictives. L’option `matrix --resume-budget` reprend uniquement les cours qui n’ont reçu aucun appel, après expiration du créneau de quota. Le transport de la matrice n’effectue aucun nouvel essai automatique.

## Matrice retenue

Les 7 scénarios emploient la première carte de chaque cours. Les requêtes contiennent des intentions normalisées et le contexte canonique, aucun énoncé oral brut. La matrice mesure le sélecteur Groq et l’exploitation par l’API. La lecture, les animations et la transcription sont évaluées séparément dans le navigateur. Les éventuels scénarios bloqués avant transmission par le quota ne sont pas des réponses de Groq.

| Cours | Langue | Scénario |
| --- | --- | --- |
| N01 | FR | Demander un autre exemple de lecture. |
| N02 | EN | Demander une explication guidée sur l’addition. |
| N03 | AR | Construire un exemple illustrable de multiplication. |
| N04 | FR | Poser une question de compréhension sur les fractions. |
| N05 | EN | Choisir un autre exemple de décimaux. |
| G01 | AR | Expliquer une propriété du carré. |
| M01 | FR | Générer un exemple de conversion. |

Pour la recette humaine, ouvrir un cours, demander un exemple, activer les sous-titres et repasser les séquences avec les flèches. Vérifier la correspondance de la phrase et de l’illustration. Dans N02, demander pourquoi on ajoute 1 et demander une autre méthode. Avancer puis revenir en arrière et vérifier que l’avatar suit l’étape. Seule la vérification d’une réponse mathématique peut marquer la notion comme acquise.

## Résultats réels avec `openai/gpt-oss-20b`

| Cours | Langue | Stratégie | Action de LaMatho | Tokens | Durée API |
| --- | --- | --- | --- | ---: | ---: |
| N01 | FR | `place_table` | Exemple | 1069 | 1,458 s |
| N02 | EN | `columns` | Vérification guidée | 743 | 0,591 s |
| N03 | AR | `groups` | Exemple | 984 | 0,831 s |
| N04 | FR | `equal_strips` | Question de compréhension | 1098 | 0,802 s |
| N05 | EN | `decimal_columns` | Exemple | 999 | 0,605 s |
| G01 | AR | `corner` | Vérification guidée | 749 | 1,247 s |
| M01 | FR | `ladder` | Exemple | 1117 | 0,540 s |
| N02, navigateur | FR | `columns` | Exemple affiché avec des illustrations, 9 séquences au total | 1071 | Non mesurée |

**8 appels réels, 8 HTTP 200, 8 sélections validées, 0 rejet côté modèle, 7830 tokens déclarés par Groq.** G01 et M01 ont d’abord reçu une réponse locale parce que la limite minute a bloqué l’envoi. Aucun appel n’a été débité pour ces deux réponses locales. Les deux scénarios ont ensuite été exécutés après la fenêtre de quota. Les paramètres des exemples et les réponses aux questions restent calculés par le moteur déterministe. Seul le scénario N02 supplémentaire a vérifié l’affichage d’un résultat réel dans le navigateur. Les autres lignes valident la chaîne API et la provenance.

La reconnaissance d’une question parlée, le diagnostic local, les refus de demandes hors sujet et les replis restent à distinguer des appels mesurés. Les chemins locaux et simulés ne consomment pas de tokens Groq. La synthèse et la reconnaissance au microphone physique restent à valider humainement.

## Couverture et limites

| Périmètre | Réalisé dans ce jalon | Validation restante |
| --- | --- | --- |
| Réponses longues | Découpage du texte en capsules, rythme lié à la fin de lecture, sous-titres du segment, pause, arrêt, réécoute et navigation manuelle. La liste des nouvelles demandes s’ouvre séparément de la réponse. | Recette sur les téléphones physiques, avec le texte agrandi et le clavier ouvert pour les réponses mathématiques. Les dimensions du panneau peuvent encore varier selon le visuel, les erreurs affichées et la taille de police. |
| Parcours | Avatar configuré et accessoires existants, marqueurs par monde, mouvement avant/arrière, distinction consultation et contrôle de maîtrise. | Les visites du rail sont gardées pendant l’ouverture du cours. La maîtrise reste persistée côté serveur. |
| 4C | Mise en évidence de la scène canonique et des cibles existantes, exemples et questions illustrés par le montage déterministe des étapes Premium. | Les animations d’aide disponibles dépendent des visuels existants. L’effet de mise en évidence ne rejoue pas toutes les manipulations complexes. |
| 4D | Reconnaissance locale de formulations équivalentes contextualisées, redirection des demandes non reconnues, choix d’indices selon 5 motifs déterministes et offre d’aide refusable après répétition. | L’interprétation reste une classification d’intentions. La mauvaise lecture d’une graduation, l’alignement des positions et les erreurs de partage ne disposent pas chacun d’un détecteur distinct. La préférence de stratégie à long terme reste partielle. |
| 4E | Matrice réelle sur les 7 cours et 3 langues, plus un exemple réel affiché. Protection de la démo adulte et plafonnement continu. | Les cas hors sujet et les réponses invalides sont exercés sans fournisseur. La matrice réelle ne couvre pas chaque combinaison de langue, niveau, diagnostic et animation. |

Le contrôle du panneau sur l’exemple long de N02 a parcouru les 9 séquences en FR à 1280 × 720, les 7 en AR RTL à 390 × 780 et les 9 en EN à 360 × 640. Le panneau et les commandes sont restés dans la fenêtre, avec leurs illustrations et sans défilement nécessaire. Un premier essai a révélé le débordement. La séparation entre le menu des demandes et la réponse, ainsi que le regroupement des commandes, ont corrigé ce cas. Le défilement général de la plateforme reste disponible.

La suite complète a validé le Pack 6, 109 tests backend, 55 tests Vitest et 31 scénarios Playwright. Quatre tests PostgreSQL étaient exclus de la recette SQLite. Les contrôles ciblés ont été relancés après les derniers ajustements du panneau. Le test de lecture auparavant limité à une seule phrase vérifie maintenant les segments successifs en plus de la réécoute du premier segment. Le test de retour à l’activité utilise le bouton de fermeture visible du panneau. La protection de la démo adulte a répondu `401` sans authentification et servi le mode `adult_demo` après authentification.
