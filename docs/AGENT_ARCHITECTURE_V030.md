# LaMatho V0.3.0 · Compagnon pédagogique 4A et 4B

## Étape 5 · Profil commun des 15 cours

Intégration validée par le responsable après essais humains. Les titres longs restent dans la largeur du plateau sur mobile et le panneau du compagnon permet d’atteindre les commandes sur les écrans de faible hauteur.

`scripts/import-premium-extension.py` reprend les leçons du Pack 3 V2 et les fiches du Pack 5 dans le manifeste Premium. Le moteur recalcule les contrôles importés au chargement. Le catalogue expose ces cours en démo avec `LAMATHO_PACK15_DEMO=1`. L’API de leçon conserve les mêmes identifiants et les mêmes règles de progression pour les comptes existants.

`backend/app/extended_math.py` porte les domaines géométriques et de mesure. Les modèles sortants et les étapes animées utilisent `frontend/src/extended-visual.jsx`. Les propositions Groq contiennent des paramètres fermés par compétence et opération. Le serveur vérifie le domaine, le calcul, la couverture et la déduplication avant d’enregistrer une proposition. Les mesures inconnues n’apparaissent pas dans la représentation publique des exercices. Une intervention du compagnon peut utiliser une fiche, un exemple validé et une vérification hors score dans le cours ou les exercices.

La transcription reste dans le navigateur. Le classifieur local gère les formulations courtes, hésitations et variantes FR/EN/AR. Il transmet uniquement l’intention confirmée et les identifiants autorisés de l’activité. Une demande ambiguë peut recevoir une clarification orale locale. Si le navigateur quitte un exercice ou une scène, il annule l’attente de la réponse et invalide sa révision. Une requête déjà acceptée chez Groq peut toujours consommer des tokens.

L’agent distant choisit parmi les stratégies et activités compatibles à partir d’un contexte compact qui omet le profil, le transcript, les sessions et les identifiants personnels. Le cache LRU en mémoire conserve pendant 15 minutes jusqu’à 128 sélections vérifiées. Une demande identique simultanée utilise le secours. La limitation du fournisseur et les plafonds journaliers et par minute restent appliqués. Les commandes d’animation, les indices simples et le calcul déterministe n’appellent pas le fournisseur. [Mesures et recette détaillée](COURSES_COMPLETION_V030.md)

[Prévisualisation isolée](http://localhost:8035/) en `local_demo`, avec une base SQLite de démonstration et Groq désactivé. Les 7 cours Premium jouables restent N01 à N05, G01 et M01.

## Interface et lecture

- Le compagnon reprend les personnages du Pack 2. Les états disponible, écoute, réflexion, parole, encouragement, réussite et erreur changent le visage ou la mise en valeur du personnage. Sur PC, le panneau ouvert partage la largeur avec la démonstration. Fermé, le déclencheur dispose de sa propre ligne et le plateau garde toute la largeur. Sur smartphone, le panneau se replie et peut être fermé sans quitter la scène.
- Une demande se fait au microphone ou avec une commande illustrée. La reconnaissance démarre sur action explicite. L’enfant peut arrêter ou annuler l’écoute, confirmer l’intention reconnue, interrompre une réponse ou la réécouter. Les commandes illustrées restent activables au clavier pour l’accessibilité. Les champs de réponse mathématique sont maintenus. Les sous-titres sont facultatifs et servent aussi de secours si la synthèse échoue.
- Web Speech et la priorité audio existante restent en service. Un changement d’activité ou une fermeture libère la lecture du compagnon. **Réessayer** met fin à la lecture de l’essai précédent et remet l’encouragement au premier plan. L’indice reste disponible à la demande. Piper reste dans le [comparatif expérimental](VOICE_GRAPHICS_V030.md).
- Les décors natifs du Pack 1 restent bornés en hauteur et gardent leurs proportions. La couleur de fond reprend chaque monde. L’accueil, la carte et les parcours Cours / Exercices continuent de partager les ressources existantes.

## Du contexte à la réponse

1. `useCoachDialogue` envoie une intention fermée. Dans un cours, la demande peut contenir l’identifiant d’une carte Premium et la position de la scène avec un indicateur de manipulation effectuée. Dans un exercice, la session authentifiée identifie le niveau, la question et les essais enregistrés. Une réponse d’un ancien écran est écartée côté client lors d’un changement de contexte.
2. `coach_context.py`, `dialogue.py` et `premium_tutor.py` résolvent le monde, la compétence, le niveau, la carte, l’étape et la langue. Les définitions, objectifs, méthodes, vérifications et dessins proviennent des leçons et fiches validées par le contrat Premium. Un petit registre relie les prérequis entre compétences. Le serveur vérifie que la scène et l’action correspondent à la carte. L’indicateur de manipulation est un signal d’interface et ne donne aucun acquis.
3. L’aide sur l’étape affichée, l’indice immédiat et la révision d’un prérequis sont locaux. Pour les autres demandes, l’orchestrateur choisit des candidats compatibles avec l’opération et le niveau. Il privilégie une autre représentation quand elle existe, écarte les empreintes déjà proposées et peut simplifier les nombres après des erreurs observées. La validation d’une question guidée débloque l’étape suivante hors score, sans révéler la réponse privée à l’avance.
4. En `adult_demo` autorisé, GPT-OSS 20B peut sélectionner une option fermée et un style d’accompagnement. Le serveur vérifie la réponse structurée. Une option invalide, une abstention ou une indisponibilité basculent vers le moteur local. Le transport conserve les budgets de 200 appels et 180 000 tokens quotidiens et les protections existantes. Les textes libres, transcriptions, enregistrements, réponses d’élèves et la mémoire locale sont exclus du choix distant. Cette recette a utilisé des réponses Groq simulées.

| Cours | Méthodes des fiches réutilisées |
| --- | --- |
| N01 | Tableau de positions, paquets et décomposition, dictée, comparaison par les chiffres, droite et cartes. |
| N02 | Colonnes avec retenue ou échange, paquets de 10, bonds ou comptage de l’écart. |
| N03 | Groupes égaux, quadrillage et produits partiels, partage et opération inverse. |
| N04 | Bandes de fractions, dénominateur commun et droite graduée. |
| N05 | Colonnes décimales, grille des centièmes, droite graduée et situation monétaire. |
| G01 | Repérage des angles, rotation et comparaison des figures, tracé du périmètre, paires de côtés et ruban. |
| M01 | Tableau d’unités, segments et facteur de conversion. |

Les 106 cartes actives sont reliées au même moteur. Les règles, exemples, contrôles et diagnostics déjà importés restent dans `content/premium/v1/`. Le validateur du Pack 3 V2 a vérifié les 15 cours du pack, avec 285 cartes et 570 réponses recalculées. Les ressources des 8 cours futurs ont été examinées via le catalogue, la couverture et le protocole du Pack 5 Premium. Elles restent hors du catalogue jouable de cette version et leur validation d’intégration reste à faire.

## Mémoire et contrat d’actions

La mémoire réutilise `tutor_dialogues`, les essais des sessions et la progression du compte. Par utilisateur et activité, elle garde jusqu’à 32 cartes récemment abordées, 256 entrées de stratégie et d’empreinte et 6 résultats récents de vérification. Les dialogues expirent au bout de 24 heures. Une question active conserve son corrigé côté serveur. La mémoire ne conserve ni audio ni historique conversationnel brut. Aucun changement de schéma SQLite n’est requis.

Le contrat `CompanionTurn.action` permet au serveur de signaler `highlight`, `show_animation` et `recommend_manipulation` pour une scène validée, ou `explain_strategy`, `show_example`, `check_understanding` et `review_prerequisite` pour une carte connue. Les paramètres sont des références de cours, de carte, d’étape ou de méthode déjà présentes dans le moteur. L’interface utilise les visuels et questions existants. Elle n’exécute aucun code issu du modèle. L’exécution avancée des commandes visuelles est réservée à 4C et le diagnostic approfondi des causes d’erreur à 4D.

## Points à valider humainement

Tester une demande en FR, EN et AR dans le cours, puis en exercice. Comparer « Explique cette étape » avant et après une manipulation, demander une autre méthode, essayer une question guidée et réécouter une intervention. Dans M01 sur PC, fermer le compagnon, déplacer la règle et cliquer sur `mm`. Dans N01, G01 ou M01, répondre faux puis cliquer sur **Réessayer** pendant la lecture. Vérifier l’arrêt de la parole, le retour de l’encouragement et la réécoute volontaire de l’indice. Sur smartphone, ouvrir et replier le panneau sans changer d’activité.

La reconnaissance traite des intentions pédagogiques prévues, y compris quelques formulations équivalentes. Les demandes hors sujet sont redirigées vers ces commandes. Une reconnaissance de formulation libre liée à une notion, l’adaptation aux préférences sur le long terme et la validation au microphone physique restent partielles. L’intelligibilité et le rythme doivent être appréciés à l’écoute. Une campagne Groq réelle constitue une validation séparée.

## Résultats de recette

- Les 4 scénarios initialement en échec passent sur la compilation finale avec leurs assertions métier d’origine. Les 31 scénarios Playwright passent sur Chrome, Chrome mobile et Edge. Les 53 tests Vitest et les 102 tests backend applicables passent. Les 4 tests PostgreSQL sont ignorés dans la recette SQLite. Les validateurs des packs 1, 2 et 3 V2 Premium ont également réussi.
- Chrome a vérifié géométriquement que le compagnon fermé ne recouvre ni la scène ni la carte d’exercice des 7 cours, en français à 1280 px, en anglais à 1024 px et en arabe à 390 px. Le bouton `mm` a été activé dans les trois configurations. La prévisualisation sert les fichiers de la compilation finale.
- Les essais dédiés de lecture, de transcription et de réponses Groq reposent sur des simulations. La recette valide les transitions et les contrats, sans évaluer le naturel de la voix ni la reconnaissance d’une personne au microphone. Aucun appel Groq réel n’a été effectué.

Les fichiers principaux sont `frontend/src/companion.jsx`, `companion.css`, `coach-dialogue.jsx`, `detailed-lesson.jsx`, `learning.jsx` et `locales.js`, côté serveur `backend/app/coach_context.py`, `dialogue.py`, `premium_tutor.py`, `contracts.py` et `main.py`. Les tests concernés sont dans `backend/tests/test_api.py` et `frontend/e2e/`.

## Extension 4C à 4E

- `coach-sequence.js` segmente le texte et conserve l’association entre la phrase et l’étape illustrée, en utilisant les visuels contrôlés du moteur Premium. Les flèches permettent de parcourir la réponse et la fin naturelle d’un extrait avance vers le suivant. La commande d’arrêt empêche cet avancement. La réponse courante remplace la précédente.
- Le cours vérifie la concordance exacte du cours, de la carte et de l’étape avant de mettre en évidence son plateau ou une cible de manipulation. Les démonstrations alternatives s’affichent dans le compagnon. L’exercice et la scène d’origine restent intacts. La surbrillance peut être animée, avec prise en compte de la préférence de réduction des animations. Le compagnon n’exécute pas de code issu du modèle.
- Le parcours dans `lesson-narration.jsx` reprend l’avatar et ses accessoires. La position et les visites sont des états de consultation. La maîtrise reste issue de la vérification serveur. Le rail inverse son orientation en arabe.
- La transcription est classée localement dans des intentions limitées. Les formulations équivalentes peuvent déclencher une explication, une demande de méthode ou un nouvel exemple sans transmettre les mots prononcés. Une formulation hors sujet ou ambiguë renvoie vers les actions illustrées. Le moteur `coach_diagnosis.py` détecte des motifs plausibles dans les dernières réponses fausses et propose un indice ciblé. Un résultat numérique compatible ne prouve pas le raisonnement de l’enfant. L’offre d’aide après des erreurs répétées peut être ignorée ou refusée et ne commande jamais le microphone.
- La recette réelle utilise une base distincte, une authentification locale et un plafond total. Les détails et les limites sont consignés dans le [rapport de validation](AGENT_VALIDATION_V030.md).
