# Suivi

## V0.2.2 — Les sept parcours Premium

Le moteur intègre les 106 cartes de N01 à N05, G01 et M01 et leurs 15 fiches de connaissances. Les dialogues guidés et les manipulations existent sur les sept cours. Le premier jalon Groq est dans le commit `0f103e7` et la migration des sept parcours dans `6defa5e`. La campagne réelle et les vérifications navigateur sont consignées dans le rapport de tests. L’étape de revue humaine porte sur les sept cours jouables. [Résultats](TEST_REPORT.md) · [Couverture](COVERAGE_MATRIX.md)

La campagne de référence a mesuré 34 appels exploitables sur 35, sans HTTP 400 ni HTTP 429. Le lot N02 hors plage a été corrigé et le nouvel essai a validé 10 exercices sur 10. Les démos sont ouvertes en [mode local](http://localhost:8013/) et en [mode adulte Groq](http://localhost:8000/). La revue pédagogique, la reconnaissance d’une voix humaine en FR et EN et la disponibilité d’un modèle local AR restent à vérifier.

## V0.2.1 — Premier jalon Premium

Le moteur commun et les pilotes N02, G01 et M01 sont raccordés aux Packs 3 V2 et 5 Premium. Les trois pilotes utilisent un seul parcours de préparation. Le compagnon guide une résolution par étapes et réutilise les connaissances et les méthodes du Pack 5. Les évaluations et les récompenses conservent leurs règles et leurs données historiques. Les quatre autres cours actifs gardent leur parcours actuel. Les huit brouillons attendent leur tour.

La démo locale est accessible sur [localhost:8013](http://localhost:8013) et la démo adulte Groq sur [localhost:8000](http://localhost:8000). La revue humaine des textes, des explications et de l’usage micro précède la généralisation. [Procédure et résultats des tests](TEST_REPORT.md) · [Couverture des pilotes](COVERAGE_MATRIX.md)

## V0.2.0 — Jalons A et B, trois leçons pilotes

Les quinze contenus ont été audités. N02 propose séparément le calcul posé d’addition et de soustraction, avec et sans échange. G01 relie les côtés, les sommets et les angles droits au carré qu’on peut tourner. M01 enseigne les sept unités et chaque paire autorisée selon le niveau. Le compagnon utilise les méthodes de la notion active et rend des exemples avec les étapes du moteur. La révision des autres cours attend le jalon suivant. [Audit](PEDAGOGICAL_AUDIT.md) · [Couverture](COVERAGE_MATRIX.md)

Les réglages audio permettent de tester la capture du microphone séparément de la synthèse et de demander l’installation d’une langue locale compatible. La démo adulte est sur [localhost:8000](http://localhost:8000) et la démo locale sur [localhost:8013](http://localhost:8013). [Résultats des essais](TEST_REPORT.md)

## V0.1.6 — Pertinence pédagogique, audio et suivi Groq

Le compagnon sélectionne ses méthodes à partir de la compétence et de l’opération de l’exercice courant. Pour un classement, il propose par exemple les positions des chiffres, la droite graduée ou le tri successif. Les demandes de variante renouvellent la méthode et l’exemple dans la session. Les choix numériques du diagnostic proviennent des paramètres vérifiés. Les fractions, les calculs et les conversions utilisent des distracteurs dérivés d’erreurs plausibles.

Les réglages permettent de tester la voix et les effets, de les couper séparément et de régler leurs volumes. La synthèse attend les voix locales de la langue sélectionnée. Pendant la lecture ou une demande au microphone, les effets cèdent la priorité. Le microphone affiche ses étapes et le texte reconnu pour les commandes ou les réponses acceptées.

Le budget commun à la génération et au compagnon passe par SQLite. Il combine 200 appels et 180 000 tokens par jour avec les limites par minute et les en-têtes du fournisseur. Le rapport local distingue les tokens réels, les réservations et les estimations historiques. [Configuration et suivi](AI_BEHAVIOR.md) · [Rapport des tests](TEST_REPORT.md)

Les sept cours accessibles en démo gardent leur progression indépendante. Les huit autres restent en brouillon, en attente du prochain jalon. La démonstration adulte utilise des données fictives sur [localhost:8000](http://localhost:8000). La démonstration locale est sur [localhost:8013](http://localhost:8013).

## V0.1.5 — Libre accès et dialogue pédagogique

Les sept cours intégrés sont ouverts dans les démos locale et adulte. Aucun prérequis entre cours ne conditionne l’accès. Chaque cours conserve sa propre maîtrise et le défi s’ouvre au niveau 1 réussi. Les huit cours restants sont en brouillon.

Une session N01 reproduisait le blocage signalé avec 5 exercices résolus, dont 2 avec aide. Seuls 3 comptaient au premier essai sans aide. Le niveau 2 n’était donc pas débloqué. Le bilan présente maintenant ces compteurs et les compétences à consolider. Après réussite, le niveau suivant est disponible directement, avec mise à jour immédiate et conservation de la progression après actualisation.

Le compagnon répond dans la leçon, la manipulation, l’exercice, le défi, le bilan et la révision. Il varie les stratégies et les exemples au fil des échanges, pose des questions d’entraînement hors score et propose un résumé à partir des résultats. Dans la démo adulte, Groq choisit parmi des contenus contrôlés et ses interventions gardent un badge distinct. Le plafond interne est de 200 appels par jour et le secours local prend en charge les refus. [Rapport des tests](TEST_REPORT.md)

La démo adulte fictive est disponible sur [localhost:8000](http://localhost:8000). La démo locale reste accessible sur [localhost:8013](http://localhost:8013).

## V0.1.4 — Pack 3, jalon Numeria

N02 (addition et soustraction), N03 (multiplication et division), N04 (fractions) et N05 (décimaux) ont chacun un guide en six étapes, trois niveaux, un diagnostic par compétence et un défi à récompense. Les cours importés gardent le statut `reference`. Le catalogue habituel les laisse en `draft`. La démo isolée du port 8013 les ouvre dans l’ordre des prérequis. Aucun cours ne passe au statut `approved`.

Les quatre manipulations du Pack 3 utilisent un rendu commun et des contrôles serveur. Les références sont conservées telles quelles. Les exercices joués utilisent des paramètres renouvelés, une correction exacte, des réponses fractionnaires équivalentes et une déduplication mathématique. Groq et le secours local utilisent les mêmes validateurs.

Le validateur Pack 3 a recalculé les 204 réponses du lot fourni. Sur quatre parcours fictifs de niveau 1 dans Edge, Groq a répondu HTTP 200 aux 8 appels. Les lots ont stocké 39 propositions et rejeté 3 propositions. Parmi les 20 exercices initiaux affichés, 19 étaient issus de Groq et un de N05 venait du secours local. Les quatre plans d’accompagnement, diagnostics et remédiations ont été validés. [Rapport des tests](TEST_REPORT.md)

Démonstration locale isolée sur [localhost:8013](http://localhost:8013). Les huit autres cours du Pack 3, Geometria et Mathéoria, attendent leur jalon. La validation pédagogique et linguistique par un enseignant reste à faire.

## V0.1.3 — Compagnon interactif

Le personnage ouvre sa bulle dans la leçon guidée et à côté de l’exercice. Ses commandes donnent un indice, une autre explication ou un exemple. La lecture utilise la synthèse vocale du navigateur. Les demandes à voix haute se limitent à trois commandes reconnues localement. Les expressions existantes suivent l’attente, l’encouragement, la réussite et la lecture. L’activité reste ouverte pendant ces interactions.

Le format du tuteur M01 propose uniquement des conversions exactes autorisées au niveau courant. Deux appels avec l’ancien format avaient reproduit un diagnostic dans un sens interdit au niveau 1. Le nouveau format garde les contrôles de calcul, de niveau et de déduplication. Les plans validés restent réutilisables.

N01, G01 et M01 ont affiché des interventions Groq dans les exercices fictifs. Le premier indice M01 du parcours navigateur a basculé sur l’aide locale après un refus HTTP. Le diagnostic et la remédiation suivants étaient issus de Groq. Un appel ciblé a ensuite validé l’indice et son exemple pour cette conversion. Les leçons guidées emploient leurs ressources locales. [Rapport des tests](TEST_REPORT.md)

## V0.1.2 — Compagnon pédagogique Groq

N01, G01 et M01 proposent un indice après la première erreur et un diagnostic guidé après des erreurs répétées. L’élève peut demander une autre explication, ouvrir un exemple et écouter les interventions avec la voix du navigateur. Une activité de remédiation vérifie la compréhension et le bilan reprend une piste de travail adaptée à la session.

En démo adulte, Groq construit les plans à partir d’entrées mathématiques fictives filtrées. LaMatho valide les activités, rend les interventions en FR, EN et AR, puis calcule les réponses, les XP et la progression. Les libellés distinguent les plans Groq validés de l’accompagnement local. En `authoring`, les plans génériques préparés en amont sont réutilisables sans transmission de réponses d’élèves.

Le format de G01 distingue les propriétés du carré, sans valeurs numériques, et le périmètre, avec une seule longueur de côté. Les deux lots réels de G01 ont ajouté 22 exercices sans rejet des validateurs. Les trois scénarios fictifs et les sept parcours navigateur sont validés. [Rapport de tests](TEST_REPORT.md)

La démo adulte destinée aux tests fictifs est disponible sur [localhost:8000](http://localhost:8000). La copie stable V0.1.0 garde sa base séparée sur [127.0.0.1:8010](http://127.0.0.1:8010). Les 12 autres cours et la validation de la voix sur les appareils physiques restent en attente.

## V0.1.1 — Correctifs du prototype

Les Packs 1 et 2 Premium Lite fournissent le panorama d’accueil, les trois scènes, les 15 bâtiments et les personnages. Après inscription ou connexion, le parcours initial fait choisir la langue, configurer l’avatar, choisir le compagnon et jouer un tutoriel. Les anciens comptes et les utilisateurs déjà passés par le tutoriel reprennent leur progression.

Les cours N01, G01 et M01 partagent une leçon guidée avec manipulation, vérification et résumé, suivie par trois niveaux d’exercices. La carte, les plaques et le panneau de mission permettent d’accéder aux cours. En G01, les mêmes sommets servent au rendu et à la vérification du carré, quelle que soit son orientation.

Ce jalon a précédé la vérification de Groq en mode adulte.

## V0.1

Accueil, carte, exploration des 3 mondes et 9 niveaux jouables. 3 défis et accessoires exclusifs. FR, EN et arabe RTL. Exercices générés localement et diagnostic contextualisé. Les comptes, la progression et l’inventaire s’enregistrent dans SQLite. Groq et l’authoring sont intégrés côté serveur. Les scénarios d’erreur et de diversité sont couverts par simulation du fournisseur.

Jalon local identifié par le tag `v0.1.0`. Copie exécutable séparée dans `releases/v0.1.0`, archive `releases/LaMatho-v0.1.0.zip` et base stable sur le port 8010. 11 tests de ressources, 25 cas pytest, 4 tests Vitest et 6 parcours Playwright ont réussi.

Le développement indépendant des autres ressources a commencé avec les contrats d’import, la PWA, la préparation de la démo stable, les comptes, l’adaptateur de voix et le pool. Le critère Groq réel attend une configuration privée et son activation explicite. Les 12 cours en préparation et les visuels définitifs attendent les ressources produites séparément.

Prochain jalon après réception des dépendances | vérifier le modèle dans le compte, exécuter des lots autorisés pour N01, G01 et M01, comparer 2 sessions successives, puis intégrer et valider les premiers éléments des futurs packs.
