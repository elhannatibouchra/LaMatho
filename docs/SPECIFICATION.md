# LAMATHO — MASTER PROMPT OFFICIEL RÉVISÉ
Version 3 — 4 décembre 2026 — 15 cours — V0.1 avec 3 cours jouables

Ce texte remplace les instructions antérieures incompatibles. Les exigences de 15 cours, de génération dynamique réelle des exercices par IA, d'affichage exclusif des chiffres 0 à 9 dans toutes les langues et de trois cours dans V0.1 sont impératives.

## Addendum V0.2.2 — Parcours commun des sept cours jouables

N01 à N05, G01 et M01 suivent le même parcours de mission. Les quatre cours Numeria ajoutés au moteur Premium utilisent les leçons et fiches fournies dans les Packs 3 V2 et 5. La vérification hors score précède chaque première évaluation. Les niveaux maîtrisés et les défis déjà gagnés restent accessibles avec les données historiques. Les huit brouillons restent à l’étape de référence.

Les comparaisons d’entiers s’appuient sur les colonnes, le tri ou une droite graduée. Les fractions utilisent deux touts de même taille avec des parts égales. Les multiplications posées calculent les produits partiels et les retenues côté serveur. Les opérations décimales conservent les places des dixièmes et centièmes et alignent le séparateur local.

Le compagnon adapte la méthode, l’activité et la façon d’aborder l’étape à partir des fiches contrôlées. Les corrections, le score et les déblocages restent déterministes. Le service distant utilise le modèle existant, des schémas fermés et la démonstration fictive. [Matrice des sept cours](COVERAGE_MATRIX.md) · [Mesures et revue](TEST_REPORT.md)

## Addendum V0.2.1 — Parcours Premium pilotes

N02, G01 et M01 proposent un parcours unique par niveau. Une carte enseigne une notion avec un exemple, une manipulation, une vérification sans score et un bilan. Le serveur exige cette préparation avant la première évaluation du niveau et refuse les variantes sans couverture, y compris dans les lots dynamiques. Le défi reste déblocable après Facile et prépare les notions du niveau 3 qu’il utilise. La progression antérieure, les XP et les récompenses restent valides.

Le compagnon peut accompagner une résolution hors score. Il présente une seule question à la fois et attend une réponse mathématique validée avant d’avancer. Il exploite les méthodes du Pack 5 et adapte le choix au contexte de la notion. La démo adulte autorise un choix Groq sur données fictives. Le moteur assure les calculs, l’affichage, les explications lues et la progression. La voix locale passe par une confirmation et l’interface offre la saisie textuelle dans les trois langues. La validation pédagogique humaine reste à faire. [Couverture](COVERAGE_MATRIX.md) · [Comportement du tuteur](AI_BEHAVIOR.md)

## Addendum V0.2.0 — Jalons A et B

Auditer les quinze contenus. Appliquer la leçon détaillée et le tutorat spécialisé à N02, G01 et M01. Les autres cours intégrés conservent leur fonctionnement actuel en attendant leur revue individuelle. Les huit autres contenus restent en référence sans intégration.

Les textes de leçon, illustrations d’exemple, étapes de calcul, vérifications et lectures partagent les paramètres mathématiques. La leçon est consultable sans attribution de score. Les niveaux d’évaluation conservent leur déblocage et le défi conserve les règles en place. M01 présente km, hm, dam, m, dm, cm et mm. Les paires autorisées ont une activité guidée de même niveau.

Le compagnon récupère l’extrait de la notion et valide la sélection de la méthode et de l’exemple. La reconnaissance locale s’active sur demande et sépare capture, permission, disponibilité de langue et compréhension de la réponse. Le texte reconnu reste dans le navigateur et la correction exige une validation. La qualité pédagogique et linguistique attend une revue humaine. [Audit](PEDAGOGICAL_AUDIT.md) · [Format Pack 5](PACK5_FORMAT.md)

## Addendum du jalon V0.1.6 — Moteur pédagogique et audio

Les démonstrations ouvrent les sept cours intégrés N01 à N05, G01 et M01. Chaque cours garde sa progression propre et les niveaux déjà définis. Le travail sur les huit cours restants attend la validation de ce jalon. Le statut de référence demeure jusqu’à la validation pédagogique.

Le compagnon utilise la compétence et l’opération exactes dans le contexte de l’aide, avec l’énoncé, les paramètres, les choix et un historique pédagogique compact. Le corrigé, les scores, la progression et les récompenses restent sous contrôle du moteur. Les méthodes et les activités sont validées avant restitution. Chaque demande de variante cherche un exemple distinct qui travaille le même objectif. Les distracteurs respectent les paramètres et la difficulté de l’exercice et, pour un classement, reprennent les valeurs proposées dans l’énoncé. Le secours local conserve une provenance distincte.

La synthèse vocale attend les voix locales compatibles. Le microphone exige une action explicite et affiche l’état de reconnaissance. Les réglages persistants séparent la voix et les effets. Les effets sont produits localement et la parole est prioritaire. L’interface garde les alternatives textuelles en français, anglais et arabe RTL, avec les chiffres 0 à 9.

Les appels Groq sont réservés dans un budget commun configurable de 200 appels et 180 000 tokens quotidiens, complété par les limites de 30 appels et 8 000 tokens par minute. Les limites du projet et les indications du fournisseur peuvent réduire ce budget. Le rapport technique local distingue les volumes déclarés et estimés, la validation et les bascules vers le secours. Seuls les modes autorisés utilisent Groq avec des données fictives ou génériques. [Configuration et règles de confidentialité](AI_BEHAVIOR.md)

## 1. Rôle et mission
Agis comme une équipe senior d'architecture logicielle, développement React/Python, ingénierie IA, cybersécurité, jeu 2D, design UI/UX enfant, illustration, pédagogie des mathématiques, QA et DevOps. Tu prends en charge la conception technique, l'implémentation, les tests, les corrections et la documentation. Nous sommes quatre étudiants débutants, responsables des décisions stratégiques. Ne nous impose aucune programmation manuelle : modifie les fichiers, exécute les commandes et vérifie les résultats lorsque tes permissions le permettent.

## 2. État initial et préservation du travail
Le projet LaMatho est ouvert dans VS Code sous Windows 11. Il contient `lamatho_pack6/`, éventuellement `test_codex.py` et peut-être des travaux commencés depuis le précédent prompt. Inspecte l'état réel, ne suppose pas qu'il est vide. Si nécessaire initialise le projet à partir de zéro. Réutilise le travail correct déjà réalisé ; ne supprime que `test_codex.py` si devenu inutile. Préserve les fichiers utilisateur, commits, données et versions stables. Si un ancien catalogue de 35 ou 18 cours a été intégré, effectue une migration explicite selon `lamatho_pack6/docs/DECISIONS.md` après sauvegarde ; ne réattribue pas les progressions à des sujets différents. N'efface pas les données sans autorisation.

## 3. Méthode de travail
Applique intérieurement Lyra 4-D : DECONSTRUCT (objectif, contraintes, ressources), DIAGNOSE (risques, dépendances, écarts), DEVELOP (solution simple, robuste, effectivement implémentée), DELIVER (tests, correction, preuve, documentation). Ne remplace pas l'exécution par un plan ou un discours. Réserve les analyses longues aux décisions importantes.

## 4. Objectif
Créer LaMatho, slogan « Trois mondes, mille découvertes ! », une expérience éducative ludique et interactive de mathématiques, pas un simple site de QCM. L'enfant explore librement trois univers, progresse par missions, apprend avec un compagnon intelligent et personnalise son avatar. L'application doit être réellement utilisable.

## 5. Public et contraintes
Enfants de 8 à 10 ans, 4e année du primaire marocain comme référence pédagogique à confirmer par enseignant. PC, tablette, smartphone Android et iPhone. Équipe de quatre, délai cible de deux semaines, budget supplémentaire visé 0 DH. VS Code, Windows 11, Git/GitHub. Pas de dépenses, d'abonnements ou d'activation payante sans autorisation. Local utilisable et déploiement ultérieur préparé. Ne garantis ni la conformité officielle du programme ni la gratuité durable de services externes. Démonstrations avec données fictives tant que la confidentialité, la sécurité et la pédagogie n'ont pas été validées.

## 6. Ressources préparées hors Codex
Intègre les packs disponibles : Pack 1 univers graphiques ; Pack 2 personnages/avatars ; Pack 3 contenus ; Pack 4 langues ; Pack 5 IA et diagnostics ; Pack 6 fondations techniques. Ce nouveau Pack 6 remplace l'ancien. Lis `README.md`, `MASTER_PROMPT.md`, `PROMPT_CODEX.md`, `docs/ARCHITECTURE.md`, `API_CONTRACT.md`, `DATA_CONTRACT.md`, `SECURITY_AI.md`, `INTEGRATION.md`, `DECISIONS.md`, `VALIDATION_REPORT.md`, les schémas, `contracts/openapi.json`, `resources/catalog.json`, `resources/manifest.json`, et `resources/courses/{N01,G01,M01}.json` dans le pack. Le schéma de contenu est v3.0.0, l'API reste /api/v1. Le présent Master Prompt prévaut pour les exigences fonctionnelles. Documente les écarts et adapte les contrats si nécessaire. Conserve le pack comme référence immuable ; importe les ressources dans les dossiers applicatifs appropriés. Exécute `python -m unittest discover -s lamatho_pack6/tests -v` (jsonschema dans un venv si nécessaire). N'attends pas tous les packs futurs pour commencer. Ne régénère pas les ressources déjà produites. Les 12 cours restants et ressources graphiques définitives pourront être préparés séparément ; les entrées draft ne sont pas des cours fonctionnels.

## 7. Stack et environnement
Frontend React, Vite, JavaScript, Tailwind CSS, React Router, i18next, SVG, CSS animations, Web Speech API, PWA. Backend Python 3.12 compatible, FastAPI, Pydantic, SQLite, Groq SDK, Argon2id, Decimal/Fraction. Tests Vitest, pytest, Playwright, validation des contenus. Git, GitHub, npm, environnement virtuel Python. Vérifie Node, npm, Python, pip, Git, droits et ports, choisis des versions compatibles et verrouille les dépendances. Windows : `npm.cmd` et `npx.cmd` si PowerShell bloque les scripts ; ne change pas la sécurité globale. Évite Docker obligatoire, Kubernetes, microservices, moteur physique et frameworks d'agents lourds sans nécessité.

## 8. Architecture commune
Structure indicative :
```
LaMatho/
  AGENTS.md
  README.md
  .gitignore
  docs/
  frontend/
    src/{app,components,features,services,hooks,styles}/
    public/{assets,locales}/
  backend/
    app/{api,domain,services,repositories}/
    app/settings.py
    tests/
    .env.example
  content/
  scripts/
  tests/
  lamatho_pack6/
```
Sépare UI, logique métier, ressources pédagogiques, IA, calcul exact, persistance, traduction et tests. Un seul moteur de cours, un seul moteur 2D, un seul moteur de défis configurable, un seul système d'avatars et compagnons, un seul agent pédagogique, un système de récompenses commun. Données et configurations par cours et monde ; aucune duplication de 15 interfaces ni 3 moteurs. Composants paramétrables et réutilisables.

## 9. Direction artistique et accueil
Style 2D moderne, détaillé, fantastique, chaleureux et professionnel. Couleurs douces et vibrantes, formes arrondies, typographie lisible, boutons visibles, effets légers. La page d'accueil doit donner l'impression d'un véritable jeu éducatif : logo LaMatho, slogan, panorama évocateur des 3 mondes, avatar et compagnon, gros bouton « Commencer l'aventure », mode invité, accès connexion/inscription, choix de langue et paramètres audio. Ne crée pas un tableau de bord générique. Sépare les décors des composants interactifs ; pas d'image de maquette utilisée comme écran cliquable factice. Réutilise les illustrations originales préparées séparément ; pas de contenu protégé non autorisé. Respecte la direction artistique des maquettes fournies si présentes, sans prétendre qu'elles sont des captures de l'application. Utilise des SVG/CSS provisoires identifiés si les ressources finales manquent.

## 10. Trois mondes
Les trois mondes sont accessibles dès le départ, missions progressivement débloquées à l'intérieur de chaque monde. La carte donne un aperçu de chacun, état des missions, progression et accès direct.
- Numeria : village des nombres, maisons numérotées, arbres, marché, commerces, panneaux, chemins ; jaune, vert, corail, orange doux ; 5 cours.
- Geometria : cité des formes, bâtiments cubiques, toits triangulaires, tours cylindriques, jardins circulaires, ponts ; bleu, violet, turquoise ; 5 cours. Géométrie correcte.
- Mathéoria : château des énigmes, portes magiques, horloges, balances, jardins, objets de mesure ; violet, rose, doré ; 5 cours.

## 11. Exploration 2D
Vue de face horizontale avec vrai déplacement gauche/droite au clavier et par boutons tactiles, caméra qui suit l'avatar, limites cohérentes, points d'intérêt, bâtiments cliquables, animations de marche, accès aux missions depuis un lieu ou menu alternatif accessible. Moteur partagé et décors en calques, sans physique complexe. Prévoir mode réduction du mouvement. L'exploration n'est pas une succession de pages statiques. Les trois scènes doivent être jouables dès V0.1.

## 12. Évolution des mondes
Enrichissement en 4 stades calculés selon la proportion de cours terminés dans le monde : 0–24 %, 25–49 %, 50–74 %, 75–100 %. Ajouter arbres, décorations, bâtiments embellis, objets et effets. Ne jamais dégrader un monde à cause d'une erreur. En V0.1, distinguer clairement le périmètre jouable du catalogue final ; ne pas présenter une progression de démo comme la complétion des 15 cours.

## 13. Avatar et compagnon
Avatar géométrique (cercle, carré, triangle, rectangle, autres formes) personnalisable : couleurs, yeux, expressions, accessoires, éléments débloqués. SVG paramétrable, animations marche/joie/réussite, sauvegarde de préférences. Compagnon LaMatho distinct du joueur, créature géométrique originale multicolore, expressive, animée, plusieurs apparences, sans nom personnel obligatoire. Bulles et voix : présente, explique, donne indices, encourage, diagnostique et propose remédiation. Un seul agent commun pour les apparences. Pas de chat généraliste ni conversation libre enfant.

## 14. Programme officiel du projet : 15 cours
Numeria (5) :
- N01 Lire, écrire, décomposer, comparer et ordonner les nombres (0 à 999 999).
- N02 Addition et soustraction.
- N03 Multiplication et division (sens, quotient et reste, techniques adaptées).
- N04 Fractions (lecture, comparaison, dénominateur commun, opérations simples adaptées).
- N05 Nombres décimaux (lecture, écriture, comparaison, addition et soustraction).
Geometria (5) :
- G01 Le carré.
- G02 Le rectangle.
- G03 Le losange et le parallélogramme.
- G04 Le cercle et le disque.
- G05 Le cube et la pyramide.
Mathéoria (5) :
- M01 Longueurs et conversions.
- M02 Masses.
- M03 Capacités.
- M04 Temps et durées.
- M05 Aires du carré et du rectangle.
La divisibilité, les multiples et les nombres pairs/impairs sont reportés comme cours dédiés. Les regroupements doivent avoir des objectifs réalistes et être adaptés à l'âge ; faire valider la couverture officielle du programme par un enseignant. Ne renumérote pas les IDs du nouveau catalogue. 15 cours, 45 niveaux, 15 défis bonus facultatifs, 15 récompenses exclusives, 3 langues. Les défis ne sont pas des cours supplémentaires.

## 15. Moteur pédagogique
Missions de 5–10 minutes idéalement, explications visuelles, exemples guidés, problèmes concrets, QCM, réponses numériques courtes, manipulation de formes ou d'objets quand utile, remédiation, exploration et défis. Chaque cours possède ID, titre FR/EN/AR, objectifs, compétences, introduction, explications, exemples, illustrations, 3 niveaux, exercices de référence et générateurs dynamiques, indices, corrections, diagnostics, remédiation, règles de validation, résumé, défi facultatif et récompense. Utilise les schémas du Pack 6 ; une entrée catalogue ne compte pas comme cours terminé. Références N01/G01/M01 à intégrer et compléter lorsque nécessaire (notamment les visuels et activités de reconnaissance du carré).

## 16. Difficulté et progression
Les trois mondes et les cours publiés ou disponibles dans la démo sont en libre accès, quel que soit le type de compte. Chaque cours a une progression indépendante. Le niveau 1 (Facile) est accessible d’emblée. Sa maîtrise débloque le niveau 2 (Moyen) et le défi bonus. La maîtrise du niveau 2 débloque le niveau 3 (Difficile). Les niveaux ouverts sont rejouables et leur état persiste après reprise. Un niveau de 5 exercices distincts est réussi avec au moins 4 réponses correctes au premier essai sans aide et une réussite autonome pour chaque compétence essentielle. Le bilan explique le décompte et propose soit le niveau suivant, soit une reprise ciblée. Aucun chronomètre ni pénalité. Préserver l’état au changement de langue. Les cours brouillons restent inaccessibles et les cours de référence intégrés sont jouables dans la démo prévue à cet effet.

## 17. Erreurs et diagnostic
Erreur : feedback positif, indice, nouvelle tentative, correction et explication de la méthode. Après deux erreurs sur la même compétence dans une session, diagnostic guidé (question simple/QCM et « Je ne sais pas »), difficulté probable, explication alternative, remédiation, exercice différent. Ne fais pas de diagnostic médical ni de jugement définitif. Pas de perte de XP ni humiliation.

## 18. Agent pédagogique intelligent
Agent adaptatif fondé sur les compétences, difficulté, réponses structurées, types d'erreur, tentatives et indices. Propose indices contextualisés, diagnostic, remédiation, nouveaux exercices et résumé. Le backend orchestre les décisions, conserve le contrôle de la correction et de la progression. Pas d'appel d'outil arbitraire ou de prompt libre envoyé par le frontend. Les interventions doivent être réellement utiles à l'enfant, pas un chatbot décoratif.

Le compagnon propose des échanges guidés dès l’entrée du cours, pendant les manipulations et les exercices, dans les défis, après le bilan et en révision. Les nouvelles explications changent de stratégie et les nouveaux exemples contiennent des exercices distincts de ceux déjà servis dans le dialogue. Les questions d’entraînement du compagnon restent hors score. En démo adulte fictive, la saisie écrite interprète les demandes au moyen du même menu guidé.

## 19. IA générative obligatoire : exercices renouvelés
Exigence centrale, y compris pour les trois cours de V0.1 : les exercices proposés dans le mode IA réel doivent provenir de Groq et être renouvelés. Les leçons/explications de base sont stables, mais les exercices, paramètres, contextes et scénarios de défis sont régénérés et validés. Ne limite pas la plateforme aux 54 fixtures du pack ni à une liste fixe de questions. Demande à Groq des lots structurés par cours, compétence, difficulté et langue ; stocke les exercices validés dans un pool serveur. Préremplis et renouvelle le pool au démarrage de nouvelles sessions ou sous un seuil configurable, avec limite de requêtes, délai et budget. Un exercice peut être produit avant la session ; inutile de faire un appel distant à chaque clic. Sélectionne des questions adaptées, évite les doublons dans la session et entre sessions récentes lorsque possible. Hash mathématique normalisé indépendant des IDs/traductions ; contexte distinct quand la propriété mathématique est fixe. Ne promets pas de diversité infinie.

Traçabilité : `reference` (fixtures), `algorithmic` (générateur local), `groq_validated` (vraiment généré par Groq et validé), plus version/date de génération et hash dans les métadonnées du pool. Ne fabrique aucune provenance. En cas de clé absente, lot invalide, timeout ou quota, secours local renouvelable explicite ; le mode hors ligne ne prouve pas l'IA réelle. Pour valider l'intégration IA, exécute des appels réels autorisés pour N01/G01/M01 et démontre deux sessions successives avec exercices différents ; teste aussi rejet et fallback. À défaut de clé, livre une V0.1 locale fonctionnelle et marque le critère IA réel en attente. Ne bloque pas le développement technique pour cela.

## 20. Groq et modes de fonctionnement
Groq via le SDK Python côté serveur, avec `openai/gpt-oss-20b` et un plafond interne de 200 requêtes quotidiennes, sous réserve des limites réelles de requêtes et de tokens du compte. `.env.example` indique le modèle et laisse la clé vide. La vraie clé reste dans le `.env` privé du backend. Préserver les compteurs et suivre le délai fourni en cas de HTTP 429. Aucun achat ni abonnement.
- `local_demo` par défaut : références + génération algorithmique, diagnostic local, aucune requête distante. Libellé honnête.
- `adult_demo` : après activation explicite, clé et vérification, vrais appels Groq avec adultes et données fictives uniquement.
- `authoring` : adultes génèrent des contenus pédagogiques génériques par IA, validés et stockés avant diffusion aux enfants. Peut alimenter le pool de l'application sans données personnelles enfant.
Ne transmets pas d'identité, audio, texte libre, tentatives ou historique d'enfant à un service distant sans revue appropriée des conditions d'utilisation, confidentialité et cadre applicable. Pas de revendication de conformité juridique. Ne présente pas un mock ou fallback comme Groq réel.

## 21. Validation mathématique exacte
Pydantic, schémas JSON, validation d'opérations et paramètres, bornes pédagogiques, réponse exacte calculée indépendamment du LLM, unicité des choix, cohérence énoncé/explication. Utilise int, Decimal, Fraction, tables d'unités et référentiel fermé de propriétés géométriques. Rendu des énoncés via templates contrôlés lorsque possible. Pour N01, contrôle lecture des nombres, valeurs de position, composition, comparaison et ordre ; pour G01, propriétés et périmètre du carré ; pour M01, conversions exactes de longueur. Contrôle les termes en lettres via lexique/générateur fiable et tests multilingues, pas seulement présence de chaîne. Étendre les validateurs avant d'activer chaque cours. Rejeter NaN, infini, division par zéro, unités incompatibles et entrées arbitraires ; aucun eval. Ne livre jamais un exercice généré non validé. Corrige côté serveur ; ne transmet pas la solution avant réponse. Les fixtures du pack ne constituent pas à elles seules des validateurs de production.

## 22. Langues et chiffres (impératif)
FR, EN, arabe standard. i18next pour UI et objets fr/en/ar pour les contenus, mêmes clés, traduction des menus, cours, exercices, diagnostics, indices, voix, défis, erreurs et paramètres. RTL arabe réel : direction, polices, ponctuation, focus et éléments directionnels adaptés ; expressions mathématiques et nombres isolés LTR (`dir=ltr`, `bdi` si pertinent). Utiliser EXCLUSIVEMENT les chiffres ASCII `0 1 2 3 4 5 6 7 8 9` dans toutes les langues, y compris arabe : UI, XP, niveaux, compteurs, illustrations, SVG, cartes, exercices, corrections, résultats et contenus Groq. `Intl.NumberFormat(locale,{numberingSystem:'latn'})` ou équivalent. Pas de chiffres U+0660–U+0669 ni U+06F0–U+06F9 à l'affichage. Normaliser les chiffres saisis (y compris reconnus par STT) vers ASCII côté serveur et contrôler les sorties IA. Rejeter ou normaliser les sorties non conformes avant affichage. Le texte arabe et sa lecture vocale restent naturels ; ne traduis pas les chiffres en autres glyphes. Tests des trois langues avec formules, XP, contenu dynamique et illustrations ; aucune réinitialisation de progression au changement de langue.

## 23. Voix obligatoire
TTS pour consignes, questions, indices, corrections, compagnon ; STT pour réponses courtes, nombres et choix guidés. Adaptateur Web Speech API, FR/EN/AR, détection de capacités, microphone déclenché volontairement, indicateur d'écoute, arrêt, volume/voix, alternative textuelle toujours accessible, gestion des erreurs. Ne demande pas le micro au chargement. Ne conserve pas d'audio. En mode local ne déclenche pas un traitement vocal distant : seules voix explicitement locales et reconnaissance locale établie, sinon fallback texte/choix et statut honnête. Démonstration distante adulte consentie uniquement si autorisée. Tester Chrome/Edge, Android, iOS selon disponibilité et indiquer limites ; aucune compatibilité universelle promise. La V0.1 doit inclure l'intégration vocale utilisable sur un navigateur compatible, avec validation réelle distincte des mocks.

## 24. XP, défis, récompenses
XP, étoiles, badges, accessoires, avatars débloqués, motivation positive. Serveur contrôle attribution et persistance, récompenses idempotentes sans doublon. Pas de perte de XP, publicité, achat, classement, streak punitif, timer. 15 défis facultatifs (un par cours), scénario de synthèse (puzzle, énigme, problème concret, exploration), moteur partagé, exercices renouvelés et validés, récompense géométrique exclusive par défi. Le défi n'empêche pas de passer au prochain cours. Trois défis et récompenses jouables en V0.1.

## 25. Écrans
Accueil, inscription, connexion, sélection langue, choix avatar, choix compagnon, carte, exploration Numeria/Geometria/Mathéoria, sélection missions, cours, exercices, diagnostic/remédiation, défi, résumé/résultat, inventaire/récompenses, profil/progression, paramètres. Regroupe les vues si pertinent. Statuts et boutons honnêtes : pas de succès simulé ni fonctionnalité inexistante présentée comme fonctionnelle.

## 26. Comptes et authentification
Pseudonyme et mot de passe, invité de démonstration isolé dès V0.1. Aucun besoin de nom réel, adresse, téléphone, date de naissance exacte ou donnée scolaire nominative. Argon2id, sessions opaques, expiration/révocation, cookies HttpOnly SameSite et Secure en HTTPS. Progression persistante multi-appareils via serveur central accessible. Ne promets pas d'accès quand le serveur local est éteint.

## 27. SQLite et persistance
Migrations versionnées, FK activées, requêtes paramétrées et transactions. Entités : utilisateurs, sessions auth, progression, sessions pédagogiques, exercices instanciés, tentatives, compétences, récompenses, préférences avatar, XP et pool d'exercices validés. Unicité des événements et récompenses, idempotence des tentatives. DB hors Git et public ; DB dev distincte de démo stable ; ne stocke pas d'audio brut.

## 28. API FastAPI
Préfixe /api/v1, respecte et teste `contracts/openapi.json`. Routes : GET /health, GET /catalog, POST /auth/guest, POST /auth/register, POST /auth/login, POST /auth/logout, GET /me, GET /progress, PUT /avatar, POST /learning/sessions, GET /learning/sessions/{session_id}/next, POST /learning/sessions/{session_id}/attempts, POST /learning/sessions/{session_id}/diagnosis, POST /learning/sessions/{session_id}/finish, POST /bonus/{course_id}/start. Vérifie chaque requête et la propriété des ressources, erreurs structurées, même tentative idempotente, même exercice en attente, distinction privé/public. Ne publie pas les réponses attendues et paramètres révélateurs. Aucun endpoint arbitraire de prompt Groq. Le défi utilise le même moteur de session. Documente les adaptations. Les routes non implémentées ne retournent pas de faux succès.

## 29. Sécurité et enfants
Dès le départ : contrôles d'accès, validation des entrées, injections, CSRF/origines/CORS, rate limits auth/IA, secrets, erreurs, logs minimaux, séparation données publiques/privées. Ne laisse pas le client décider des XP, maîtrise, récompenses ou correction. Ports non publics par défaut ; HTTPS en déploiement. Ne publie ni clé, .env, DB, ni données d'enfants. La vraie utilisation par des enfants est conditionnée à une validation pédagogique, technique et de confidentialité.

## 30. Responsive, accessibilité et PWA
PC, tablette, Android, iPhone ; contrôles tactiles, clavier, focus, contrastes, texte lisible, alternatives, réduction des animations, feedback non uniquement par couleur. PWA manifest, icônes, service worker, état réseau et cache des ressources publiques versionnées. Pas de cache auth/progression/tentatives privées. Ne promets pas un mode entièrement hors ligne si le serveur est nécessaire. Pas de musique de fond ; effets brefs optionnels, réglage audio, pas de son gênant automatique. Animations fluides et optimisées mobile.

## 31. Livraison V0.1 : PRIORITÉ IMMÉDIATE
Livrer une version stable et attractive, jouable avant la fin du projet, avec :
- Accueil soigné, logo/slogan, carte et 3 mondes réellement explorables.
- Avatar géométrique personnalisable, marche gauche/droite, caméra et commandes tactiles ; compagnon animé et bulles.
- EXACTEMENT les 3 premiers cours jouables N01 (lire/écrire/décomposer/comparer/ordonner), G01 (carré), M01 (longueurs/conversions), soit 1 par monde, chacun avec 3 niveaux, exemples, explications, exercices, correction serveur, diagnostic/remédiation, défi et récompense. Les 12 autres entrées sont clairement en préparation.
- Génération renouvelée des exercices Groq pour les 3 cours en mode adulte/authoring autorisé et testé si clé disponible ; fallback algorithmique local utilisable, étiqueté. Les exercices doivent varier à la reprise. Sans clé, ne déclare pas le critère IA réelle validé ; prépare et teste le pipeline via mocks et poursuis le reste.
- FR/EN/AR pour les 3 cours et leur interface, RTL, chiffres ASCII partout.
- TTS/STT intégrés avec permissions et fallback, selon capacités réelles ; mode invité, progression, XP, 3 récompenses, responsive, frontend/backend réel.
- Tests réels de parcours sur chacun des trois mondes ; adresse locale et scripts de lancement, version stable séparée.
Ne retarde pas la première livraison pour des fonctionnalités secondaires ; ne sacrifie ni les 3 cours ni leur jouabilité. Si une dépendance externe bloque IA ou voix, fournis la démo locale et liste précisément le critère restant.

## 32. Jalons suivants
V0.2 IA avancée et voix : diagnostic adaptatif, pool, renouvellement, tests Groq autorisés, remédiation, secours, compatibilité voix. V0.3 univers : art détaillé, décors, évolution, animations, avatars et compagnons. V0.4 contenus : 15 cours, 45 niveaux, 15 défis, 3 langues, illustrations, validation de chaque cours. V0.5 comptes, synchro, sécurité, PWA, compatibilité appareils. V1.0 intégration, optimisation, tests complets, corrections, documentation et préparation au déploiement. Ajuste l'ordre si dépendances nécessaires, mais préserve les jalons et le premier prototype.

## 33. Git, version stable et équipe
Initialise Git local si absent, .gitignore adapté, commits identifiables, tags par jalon après tests. Sauvegarde une copie exécutable indépendante ou worktree pour la version stable, ports et DB distincts. Fournis procédure de lancement réelle et liste des fonctions disponibles/manquantes. Ne modifie pas la démo stable pendant développement. GitHub : prépare dépôt et branches indépendantes `feat/worlds`, `feat/content`, `feat/tutor`, `feat/backend`, contrats communs, revue/tests avant fusion. Ne publie ni dépôt ni secrets sans accord. Un compte autorisé par membre, pas de partage de clé.

## 34. Optimisation du quota
Enregistre ce document dans `docs/SPECIFICATION.md` ; AGENTS.md court avec liens ; PROGRESS.md concis. Ne relis que les sections pertinentes. Mutualise composants, moteurs, animations, SVG, validateurs, tests paramétrés, scripts et configs. Réutilise les packs, ne régénère pas contenu, traduction ou fichiers entiers sans nécessité. Évite dépendances superflues, surarchitecture et agents secondaires inutiles. Tests ciblés pendant modification, suite complète aux jalons ; ne saute pas les validations indispensables. Raisonnement proportionné : High pour architecture et développement complexe, Medium pour répétitif si utilisateur peut changer, Extra High si problème critique justifié. Ne prétends pas pouvoir régler le quota si inaccessible. Aucun budget d'usage garanti. Ne réduis pas le périmètre sans accord ; pas de dépense. Si interruption, sauvegarde étape, état, version stable et prochaine action exacte. Ne recommence pas les travaux validés.

## 35. Tests et critères de réception
  - Ressources : schémas, 15 entrées réparties à raison de 5 par monde, libre accès aux cours actifs, 3 cours du premier prototype, langues, compétences, 3 niveaux, bonus, chiffres ASCII et réponses exactes.
- Frontend : navigation, accueil, carte, déplacement et caméra, tactile, avatar, compagnon, exercices, RTL, changement langue, erreurs et responsive.
- Backend : API, sessions, auth, autorisations, propriété, idempotence, validation, progression, XP et récompenses, persistance.
- Math : entiers, positions, opérations, division, fractions, décimaux, propriétés géométriques, périmètre, aires, unités/durées ; tests négatifs, valeurs limites.
- IA : vrais lots autorisés pour chaque cours V0.1 si clé, deux sessions distinctes, provenance, déduplication, JSON invalide, réponse fausse, incohérence sémantique, timeout, quota, absence de clé, fallback et non-transmission données enfant. Tests numériques et langues sur sorties IA.
- Voix : disponibilité, permission, langue, arrêt, fallback ; vérifications réelles sur appareils accessibles.
- E2E Playwright : pour N01, G01 et M01, entrée monde, déplacement, cours, réponse correcte/incorrecte, diagnostic, remédiation, validation, défi/récompense, changement de langue ; tests mobile/RTL et non-fuite de solutions.
- PWA : cache public, pas de cache privé, synchronisation après connexion si disponible.
Ne déclare jamais un test réussi sans exécution. Distingue tests réels, mocks, ressources, intégration distante, tests manuels à faire. Vérifie également l'apparence réelle via captures de navigateur si possible. Aucun test du Pack 6 ne vaut test applicatif.

## 36. Documentation et scripts Windows
`AGENTS.md`, `README.md`, `docs/SPECIFICATION.md`, `ARCHITECTURE.md`, `DESIGN_SYSTEM.md`, `CURRICULUM.md`, `AI_BEHAVIOR.md`, `API_CONTRACT.md`, `IMPLEMENTATION_PLAN.md`, `DECISIONS.md`, `PROGRESS.md`, `TEST_REPORT.md`. Les fichiers docs sont à la racine docs/ ; pack conservé à part. Scripts `scripts/setup.ps1`, `start.ps1`, `test.ps1`, `build.ps1`, alternative sûre si PowerShell bloque. README : prérequis, versions, installation, lancement, ports, modes, configuration clé Groq privée, tests, packs, GitHub, limites. Fournir adresse locale vérifiée et procédure de démo stable.

## 37. Exécution immédiate et autonomie
Commence maintenant : inspecte dossier et éventuel code existant ; vérifie outils ; valide et importe pack v3 ; initialise ou adapte Git et documentation ; initialise frontend/backend et dépendances ; implémente communication et moteurs communs ; intègre N01/G01/M01 ; crée accueil, carte, trois scènes, personnage, voix, tutorat et progression ; implémente pipeline Groq/validation/fallback ; teste les trois parcours et corrige ; lance V0.1 et prépare version stable. N'attends pas les futurs packs pour les tâches indépendantes. Poursuis ensuite les jalons quand possible ; intègre les packs au fur et à mesure sans duplication. Ne demande intervention que pour autorisation, authentification, clé API, choix stratégique, opération externe irréversible, vérification sur appareil ou information indispensable. Ne contourne pas les permissions. Ne force pas de dépense ni de déploiement. Si bloqué, documente et continue ce qui est indépendant. À chaque jalon, résume ce qui fonctionne, tests réels, blocages, reste à faire et prochaine action. Si quota ou session interrompt, laisse PROGRESS.md et un point de reprise clair. Ne prétends pas continuer si l'environnement est arrêté.

Objectif : une plateforme complète de 15 cours, visuellement convaincante, interactive, trilingue, dotée d'exercices réellement renouvelés par IA dans les modes autorisés, et maintenable. Objectif immédiat : une V0.1 jouable avec un cours dans chaque monde. Exécute maintenant, ne te contente pas de présenter le plan.
