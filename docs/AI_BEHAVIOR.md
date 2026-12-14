# Exercices, tutorat et voix

## V0.2.2 — Contrats structurés et accompagnement

Le transport partagé utilise Chat Completions avec `openai/gpt-oss-20b`, `reasoning_effort: low` et `include_reasoning: false`. La génération utilise `response_format: json_schema` avec `strict: true`. Le tutorat utilise les arguments d’une fonction au schéma strict, avec `tool_choice` explicite, `parallel_tool_calls: false` et `temperature: 0.1`. L’appel renvoie un plan de données et le serveur vérifie le nom et les arguments reçus. Chaque champ des objets est requis et les propriétés supplémentaires sont interdites. Le serveur soumet le plan aux règles mathématiques et pédagogiques. Un HTTP 400 déclenche le secours local. Une connexion échouée avant l’envoi peut être retentée une fois si le budget l’autorise. Le 429 impose une pause selon les en-têtes reçus. [Structured Outputs Groq](https://console.groq.com/docs/structured-outputs) · [API Groq](https://console.groq.com/docs/api-reference)

La génération reçoit les paramètres entiers de chaque exercice. Les fractions distinguent numérateurs et dénominateurs, les décimaux utilisent les dixièmes au niveau 1 et les centièmes ensuite, les divisions génèrent diviseur, quotient et éventuellement reste. Les conversions utilisent un numéro de paire et une quantité de groupes. Le moteur recalcule les réponses, détermine les distracteurs et vérifie la difficulté, la couverture et les doublons.

Le compagnon des sept cours récupère la notion et les méthodes par variante. La requête fictive peut fournir des paramètres mathématiques, les erreurs filtrées, les méthodes récentes et les notes pédagogiques de la langue d’affichage. Le modèle assemble un choix validé de méthode, d’activité et de soutien. Il peut demander de commencer par le sens de la notion ou de privilégier la manipulation, puis le moteur construit les questions intermédiaires et valide les réponses. Pour le diagnostic, le service propose trois listes d’activités vérifiées et disjointes. Groq choisit les index pour l’exemple, le diagnostic et la pratique, et le moteur revalide le plan avant affichage et mise en cache. Les interventions locales appliquent le même principe de résolution.

La voix utilise la synthèse locale et le traitement local du navigateur pour la reconnaissance. Les commandes et réponses reconnues demandent une confirmation. Les plafonds partagés sont de 200 requêtes et 180 000 tokens par jour, avec contrôle par minute et prise en compte des limites plus basses renvoyées par le fournisseur. Les tests distants utilisent des invités fictifs et une base temporaire pour les parcours. Les réservations restent dans le registre partagé.

## V0.2.1 — Compagnon Premium

Dans N02, G01 et M01, le serveur sélectionne la fiche autorisée par cours, compétence, opération, variante et niveau. La langue sélectionne les textes rendus. **Apprenons ensemble** utilise un exemple contrôlé, pose une question intermédiaire et garde les étapes futures côté serveur. Une erreur maintient la même question. Des erreurs répétées déclenchent une autre représentation. La vérification d’une réponse, la lecture vocale et les animations se font sans appel Groq.

En démo adulte, le dialogue Groq reçoit des candidats fictifs déjà vérifiés, les méthodes éligibles et un historique pédagogique compact. Il renvoie une lettre JSON qui choisit un couple méthode–exemple. Les textes du Pack 5 et les calculs déterministes produisent ensuite l’intervention dans les trois langues. L’interface distingue le choix validé par Groq du secours local. Le moteur alterne les stratégies et les exemples d’une même variante. Les propriétés finies en géométrie peuvent être revues par une autre méthode et sont signalées comme révisions.

Les exercices générés restent validés et dédupliqués. Le plafond partagé demeure à 200 appels et 180 000 tokens par jour, avec réservations, prise en compte des limites du fournisseur et repli en cas de 429, d’échec ou de budget atteint. Aucun audio, profil ni texte libre ne part vers Groq. [Vérifications et résultats](TEST_REPORT.md)

### Reconnaissance vocale hors ligne

La synthèse et le test de capture sont indépendants. La reconnaissance exige une langue installée et le traitement local du navigateur. La fenêtre d’écoute expire avec un message en cas de silence. Les commandes du compagnon demandent une confirmation, comme les réponses. Le traitement local de Web Speech dépend du navigateur et du modèle installé. [Spécification Web Speech API](https://webaudio.github.io/web-speech-api/)

| Solution | Données de distribution | État dans LaMatho |
| --- | --- | --- |
| Web Speech local | Packs de langue fournis par le navigateur | Voie intégrée avec confirmation et alternative texte. Disponibilité contrôlée lors de l’écoute |
| whisper.cpp | Modèle multilingue tiny d’environ 75 MiB, mémoire annoncée d’environ 273 MB | Alternative hors ligne à mesurer sur Windows et smartphone pour les réponses FR, EN et AR |
| Vosk | Petits modèles FR et EN d’environ 40 MB, modèle AR MGB2 de 318 MB | Alternative hors ligne à mesurer avec les nombres et les commandes de LaMatho |

Les tailles sont publiées par les projets. La précision, la latence et la consommation sur les appareils cibles restent à mesurer avant de choisir un autre moteur. [whisper.cpp](https://github.com/ggml-org/whisper.cpp) · [Modèles Vosk](https://alphacephei.com/vosk/models)

## V0.2.0 — Historique

Pour N02, G01 et M01, le compagnon récupère un extrait de la notion active et des méthodes autorisées avant l’appel. Dans la leçon détaillée, le navigateur envoie l’identifiant fermé de la carte. Dans l’exercice, le serveur utilise le candidat validé. Pour M01, le schéma propose au plus 9 conversions prévalidées par étape et favorise la paire travaillée. Les nouveaux lots reçoivent la table complète des sept facteurs de longueur. Les HTTP 400 sont classés par motif connu sans conserver la réponse brute ni les paramètres privés. [Contrat du futur Pack 5](PACK5_FORMAT.md)

Le bouton **Tester le microphone** vérifie que le navigateur peut ouvrir l’entrée et ferme les pistes immédiatement. Pour la reconnaissance locale, l’application distingue navigateur incompatible, langue indisponible, téléchargement possible, permission refusée et absence d’entrée audio. Le téléchargement de langue se déclenche sur demande. La reconnaissance confirme la transcription et préremplit la réponse. Il faut toujours appuyer sur **Valider ma réponse**. Le moteur n’envoie ni audio ni transcription à Groq. [Compatibilité Web Speech](https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API/Using_the_Web_Speech_API)

Sous Windows 11, si la capture est bloquée, vérifier **Paramètres → Confidentialité et sécurité → Microphone**, notamment l’autorisation des applications de bureau. Vérifier ensuite l’autorisation du site dans le navigateur. [Permissions Windows](https://support.microsoft.com/en-us/windows/privacy/turn-on-app-permissions-for-your-microphone-in-windows)

Vosk est une piste gratuite et hors ligne. L’éditeur annonce des modèles légers pour l’anglais et le français, dont un français de 41 Mo. Le modèle arabe MGB-2 fait 318 Mo à télécharger. Le mobile impose de mesurer le temps de chargement, la mémoire, les permissions et l’autonomie. La précision sur les voix d’enfants et l’arabe standard doit être évaluée avant intégration. La V0.2.0 conserve le moteur du navigateur et les commandes textuelles. [Modèles Vosk](https://alphacephei.com/vosk/models)

Le serveur utilise des exercices paramétriques pour les sept cours accessibles en démonstration. Le compagnon propose un indice après erreur. Après 2 erreurs sur une compétence, il présente un diagnostic guidé avec « Je ne sais pas », une explication et un nouvel exercice ciblé. Le calcul de maîtrise ne compte que les premières réponses données sans indice.

En démo adulte, une première erreur ou une demande d’explication peut déclencher un appel Groq. Le contexte utilise le cours, la compétence exacte, le niveau, l’opération et ses paramètres, l’énoncé et les choix dans la langue active, les réponses mathématiques filtrées, les erreurs récentes, le type d’aide et l’historique compact des méthodes. Le serveur conserve le corrigé. L’identité, le texte libre, la voix et les données réelles d’enfants restent hors des appels.

Le plan structuré choisit une méthode, un encouragement et trois activités distinctes pour l’exemple expliqué, le diagnostic et l’entraînement. LaMatho valide les formats, les paramètres, les résultats et l’absence de répétition, puis restitue les interventions en FR, EN et AR. La maîtrise, les réponses, les XP et les récompenses sont calculés côté serveur. L’entraînement de remédiation vérifie la compréhension sans ajouter de score. Le bilan reprend une piste du plan en fonction des compétences travaillées.

Un plan validé sert aux différentes étapes. Un changement de type d’erreur au diagnostic peut justifier un nouvel appel. La correction d’une réponse et les encouragements simples sont locaux. Le cache SQLite associe un hash du contexte pédagogique à un plan validé pour 7 jours. Les appels de génération et de tutorat partagent le plafond quotidien. Un plan indisponible, refusé ou hors quota laisse la place à un accompagnement local explicitement étiqueté.

Le personnage ouvre une bulle à côté de l’activité. La voix utilise la reconnaissance locale pour les commandes du menu ou une réponse courte d’entraînement. Le champ de demande écrit de la démo adulte identifie une action dans le navigateur. Le serveur reçoit uniquement l’action et les réponses mathématiques des questions d’entraînement. L’ouverture, la lecture et la correction restent sans appel à Groq.

Le dialogue à la demande utilise des stratégies approuvées par le moteur et des candidats dont les calculs sont déjà vérifiés. En démo adulte fictive, Groq sélectionne une stratégie et un candidat parmi les options. Le serveur rend le texte et la représentation, par exemple pizza, billes, tablette ou droite graduée pour les fractions. L’historique temporaire par activité exclut les exemples déjà proposés et fait tourner les stratégies. Une demande explicite de variante recalcule ses options. Le cache de 7 jours continue de servir au tutorat automatique. Hors démo adulte, le dialogue s’appuie sur les stratégies et candidats locaux.

Pour un classement, la compétence exclut les méthodes de décomposition. L’exemple conserve l’opération de la question quand elle est disponible. Les choix de diagnostic pour un élément à sélectionner utilisent les valeurs de l’exercice ou les propriétés des figures. Le serveur contrôle les choix exacts, les doublons, les bornes du niveau et l’unicité de la bonne réponse. La position de la réponse est mélangée de façon reproductible au sein du diagnostic.

Pour le tutorat M01, le serveur propose au modèle trois listes de conversions exactes par niveau, une pour chaque étape du plan. Le modèle sélectionne l’activité, son contexte et sa méthode pédagogique. Le serveur vérifie chaque sélection, recalcule la conversion et contrôle que les activités sont distinctes et que l’exemple ne révèle pas la réponse attendue.

Groq reçoit une demande générique par cours, niveau, compétence et langue, avec des formats fermés. Le fournisseur génère paramètres et contextes. La sortie structurée est contrôlée par Pydantic. Le serveur construit l’énoncé trilingue et sa correction avec ses propres calculs entiers, tables d’unités et règles de géométrie. Les propositions incohérentes, ambiguës ou hors bornes sont rejetées. Un hash mathématique exclut les traductions et les identifiants. Le pool enregistre la provenance, la version du générateur et l’horodatage. En démo adulte, il se renouvelle lui-même au fil des sessions sous un délai minimal par cours et un plafond quotidien. Un exercice issu de Groq et validé porte `groq_validated`. Le secours local porte `algorithmic`.

## Configuration réservée à l’adulte responsable

Copier `backend/.env.example` en `backend/.env` et y renseigner la clé du compte et un modèle pris en charge. Garder ce fichier privé. Régler `LAMATHO_MODE=adult_demo` ou `authoring`, puis `LAMATHO_ALLOW_GROQ=1` uniquement pour les usages explicitement autorisés. Les modèles candidats sont `openai/gpt-oss-20b` et `openai/gpt-oss-120b`. Vérifier disponibilité et quota sur le compte avant les appels. [Sorties structurées Groq](https://console.groq.com/docs/structured-outputs)

```dotenv
LAMATHO_MODE=adult_demo
LAMATHO_ALLOW_GROQ=1
GROQ_MODEL=openai/gpt-oss-20b
LAMATHO_GROQ_DAILY_LIMIT=200
LAMATHO_GROQ_DAILY_TOKEN_LIMIT=180000
LAMATHO_GROQ_MINUTE_LIMIT=30
LAMATHO_GROQ_MINUTE_TOKEN_LIMIT=8000
GROQ_API_KEY=
```

Dans ce fichier uniquement, coller la clé à droite de `GROQ_API_KEY=` et enregistrer. Redémarrer la démo après configuration. La clé reste hors de la conversation et du dépôt.

Le compteur commun aux exercices, au tutorat automatique et au dialogue réserve le coût avant l’envoi et utilise les tokens déclarés par le fournisseur au retour. La journée du compteur commence à 00:00 UTC. Les anciens appels sans métadonnées sont estimés à 1 050 tokens chacun. Les limites minute dans l’exemple peuvent être abaissées selon le projet. La réservation et le stockage des résultats sont atomiques, y compris si deux demandes arrivent ensemble. Un HTTP 429 suspend les appels pour la durée indiquée par Groq lorsqu’elle est disponible. Les délais d’attente et erreurs serveur entraînent une pause courte. Le secours local reste disponible. Le compteur couvre cette application, tandis que la consommation totale de l’organisation figure dans Groq Console. [Limites et en-têtes Groq](https://console.groq.com/docs/rate-limits)

Sur cette machine, la démo adulte utilise `.cache/groq-adult-demo.sqlite3`. Si un processus d’édition ou d’audit fonctionne sur une autre base avec le même compte, lui indiquer le chemin absolu de cette base via `LAMATHO_GROQ_BUDGET_DB` pour conserver un budget unique. Le rapport ci-dessous se limite aux personnes ayant accès au système de fichiers. Il n’affiche ni clé, ni énoncé, ni réponse d’un élève.

```powershell
.\.venv\Scripts\python.exe -m backend.app.groq_metrics --database .cache/groq-adult-demo.sqlite3
```

Le rapport fournit les appels quotidiens, les tokens d’entrée et de sortie mesurés, les estimations, le budget restant après réservation, l’acceptation par fonctionnalité, les motifs des refus, les HTTP 429 et les bascules locales.

```powershell
.\.venv\Scripts\python.exe -m backend.app.author --check
.\.venv\Scripts\python.exe -m backend.app.author --verify-renewal --level 1 --locale fr
.\.venv\Scripts\python.exe -m backend.app.author --level 1 --locale fr
.\.venv\Scripts\python.exe -m backend.app.author --course G01 --bonus --locale ar
.\.venv\Scripts\python.exe -m backend.app.author --course G01 --level 1 --tutor
```

La première commande vérifie le modèle. Les commandes de génération utilisent `authoring`. Laisser `LAMATHO_MODE=local_demo` pour la démo sans appels externes. Aucun exercice ne demande une identité, du texte libre ou de l’audio au fournisseur. La voix reste textuelle si le navigateur ne peut pas établir une synthèse ou une reconnaissance locale. L’écoute exige une action explicite. Les réglages autorisent des services distants uniquement dans une démo adulte consentie. Aucun audio n’est conservé.

La vérification du renouvellement fonctionne dans un mode adulte autorisé. Elle demande un lot générique à chaque cours, construit deux sessions fictives par cours dans une base temporaire et vérifie que leurs exercices sont tous issus de Groq, sans doublon commun. Elle respecte le budget quotidien du serveur et échoue si un exercice de secours est nécessaire. Le mode `authoring` prépare des plans génériques par compétence. L’application réutilise ces plans sans transmettre de contexte individuel.

Le tuteur local analyse les erreurs typiques à partir des réponses structurées. Par exemple, un losange déclenche un indice sur les angles, et une conversion inverse déclenche un indice sur le sens du changement d’unité. Ces signaux restent dans l’application.

## Voix et effets sous Windows

Dans **Paramètres**, tester la voix et les effets séparément. La synthèse Web Speech attend le chargement asynchrone des voix et privilégie une voix locale dans la langue active. Pour ajouter une voix sous Windows 11, ouvrir les paramètres du Narrateur avec **Windows + Ctrl + N**, sélectionner **Ajouter des voix héritées**, puis **Gérer les voix** et **Ajouter des voix**. Installer la langue souhaitée et relancer le navigateur. Pour l’arabe, une voix locale compatible comme `ar-SA` peut être utilisée lorsque `ar-MA` est absente. [Ajouter une voix dans Windows](https://support.microsoft.com/fr-fr/accessibility/windows/narrator/appendix-a-supported-languages-and-voices)

La reconnaissance locale dépend du navigateur et du module de langue. L’enfant déclenche explicitement le microphone. En cas d’indisponibilité, les boutons et le clavier assurent les mêmes interactions. Un service externe ne s’active qu’après consentement explicite en démonstration adulte.
