# Vérification LaMatho

## V0.2.2 — Campagne de référence du 7 décembre 2026

**34 appels exploitables sur 35, soit 97,1 %.** Les 35 réponses ont été HTTP 200 et conformes au schéma. Aucun HTTP 400, HTTP 429 ou autre échec de transport n’a été observé. Les 28 interventions ont été validées et 6 lots sur 7 étaient directement exploitables. Les validateurs ont accepté 66 exercices distincts sur 78 et en ont rejeté 12, dont un doublon N03, une fraction hors domaine au niveau 1 et dix propositions aux opérandes hors plage dans le lot N02. Le lot N02 a utilisé le secours local. Aucune proposition rejetée n’a été affichée. Dans les sept évaluations de test, 30 des 35 exercices servis venaient du stock Groq. Les cinq autres étaient locaux.

Les 35 appels ont consommé 33 642 tokens, dont 30 360 en entrée et 3 282 en sortie. La latence moyenne mesurée était de 864 ms, le 95e centile de 1 187 ms et le maximum de 1 250 ms. La mesure de latence part de l’admission de la requête et exclut l’attente du créneau de quota.

| Cours | Requêtes | HTTP 200 | Exploitables | Exercices stockés | Candidats rejetés | Tokens | Latence moyenne |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| N01 | 5 | 5 | 5 | 12 | 0 | 5 039 | 891 ms |
| N02 | 5 | 5 | 4 | 0 | 10 | 4 813 | 875 ms |
| N03 | 5 | 5 | 5 | 9 | 1 | 4 418 | 834 ms |
| N04 | 5 | 5 | 5 | 9 | 1 | 5 252 | 812 ms |
| N05 | 5 | 5 | 5 | 10 | 0 | 5 005 | 790 ms |
| G01 | 5 | 5 | 5 | 16 | 0 | 4 861 | 1 037 ms |
| M01 | 5 | 5 | 5 | 10 | 0 | 4 254 | 810 ms |

| Fonction | Requêtes | HTTP 200 | Exploitables | Secours local | Tokens | Latence moyenne |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Génération d’exercices | 7 | 7 | 6 | 1 | 6 944 | 949 ms |
| Indice | 7 | 7 | 7 | 0 | 7 778 | 830 ms |
| Explication guidée | 7 | 7 | 7 | 0 | 6 960 | 877 ms |
| Autre explication et autre exemple | 7 | 7 | 7 | 0 | 6 397 | 803 ms |
| Diagnostic et remédiation | 7 | 7 | 7 | 0 | 5 563 | 862 ms |

**Reprise N02 après le rejet du lot.** Le contrat mentionnait les trois plages de difficulté. L’appel corrigé ne donne que la plage applicable, de 0 à 99 au niveau 1, ainsi que les règles des deux opérations. Le lot ciblé qui suit la correction a produit 10 exercices distincts validés sur 10, en 1 094 ms et 904 tokens. Le rejet de la campagne de référence reste compté dans le tableau. La génération a ainsi été vérifiée sur le code livré dans chacun des sept cours, dont N02 par cette reprise.

Le bilan de publication comprend 96 tests backend et 10 contrôles ciblés après la dernière modification du contrat N02, ainsi que 11 tests Pack 6, 23 tests Vitest et 9 scénarios navigateur. Au relevé final du registre partagé, 119 appels avaient été réservés dans la journée UTC, laissant 81 appels et 64 395 tokens après réservations. Cette consommation inclut les campagnes et diagnostics de la journée. Le modèle et les plafonds internes de 200 appels et 180 000 tokens par jour ont été conservés.

## V0.2.2 — Diagnostic initial Groq

La V0.2.1 envoyait déjà `response_format.type = json_schema` et `strict = true`, avec `reasoning_effort = low` sur `openai/gpt-oss-20b`. La requête minimale fermée a réussi en 797 ms. Une reproduction N02 en tutorat a renvoyé HTTP 400, code `output_parse_failed`, avec le message « Parsing failed. The model generated output that could not be parsed. » Le champ `failed_generation` contenait 120 caractères et échouait dès le premier caractère au décodage JSON. Les données du champ ont été examinées en mémoire. Elles ne sont pas journalisées. Les anciens refus d’exercices N02 et M01 sont classés `json_validate_failed`. Les corps historiques sont indisponibles pour identifier un champ précis. Les deux contrats historiques ont aussi fourni des HTTP 200 lors de la reproduction. Aucun indice n’établit une troncature pour ces anciens refus. [Structured Outputs](https://console.groq.com/docs/structured-outputs) · [API Groq](https://console.groq.com/docs/api-reference) · [GPT-OSS 20B](https://console.groq.com/docs/model/openai/gpt-oss-20b)

Le transport valide désormais localement le schéma reçu et distingue notamment authentification, quota, arrêt de génération par longueur, sortie illisible et rejet mathématique. Une connexion échouée avant envoi peut être retentée une fois si le budget l’autorise. Un HTTP 400 n’est jamais rejoué. Le lot compact fixe les opérations côté serveur. Sur M01, l’analyse a observé un tableau de deux entiers par exercice, alors qu’un premier adaptateur en attendait trois avec l’index de scène. Le contrat corrigé attend l’index de paire et le nombre de groupes entiers. La scène et la quantité compatible sont dérivées côté serveur, puis le validateur existant vérifie la conversion.

Les premiers lots fictifs du format compact ont stocké 9 exercices N02, 16 G01 et 10 M01. Une soustraction N02 négative a été rejetée. L’essai intermédiaire incomplet M01 a rejeté 10 tableaux de longueur inattendue avant la correction. La suite locale de ce jalon a réussi les 82 tests backend.

### Campagne de référence avant la correction du tutorat

Le 6 décembre 2026, les sept cours ont produit 49 appels fictifs. Le fournisseur a répondu 35 fois HTTP 200 et 14 fois HTTP 400, dont 12 `output_parse_failed` et 2 `json_validate_failed`. Sur les 35 réponses structurées, un lot N04 entier a été rejeté à la vérification des paramètres et un plan N01 a été rejeté pour exercice répété. Le résultat exploitable était de 33 sur 49, soit 67,3 %. Les 16 autres scénarios ont utilisé le secours local. Usage mesuré de 33 247 tokens sur les réponses ayant déclaré leur consommation, avec une latence moyenne de 852 ms et un maximum de 1 312 ms.

| Cours | Appels exploitables / envoyés | HTTP 400 | Exercices distincts stockés |
| --- | ---: | ---: | ---: |
| N01 | 5 / 7 | 1 | 9 |
| N02 | 5 / 7 | 2 | 10 |
| N03 | 6 / 7 | 1 | 4 |
| N04 | 4 / 7 | 2 | 0 |
| N05 | 5 / 7 | 2 | 1 |
| G01 | 4 / 7 | 3 | 16 |
| M01 | 4 / 7 | 3 | 10 |

Dans une reproduction G01, un refus contenait 946 caractères et le début était alphabétique avant un objet contenant les noms de champs attendus. Une autre réponse refusée contenait 170 caractères, sans objet JSON. Le problème constaté était la présence de texte en dehors de la structure attendue. La température réduite à elle seule et le passage à un effort moyen n’ont pas éliminé les refus du point d’accès Chat Completions dans ces essais. Les deux requêtes d’essai de Responses et les deux requêtes avec fonction structurée ont réussi. La campagne intermédiaire Responses a reproduit `output_parse_failed`. Les 6 essais ciblés de tutorat sur N05 et G01 par arguments de fonction stricte ont tous donné des interventions validées. Le moteur utilise ce format pour le tutorat et conserve les contrôles locaux. Aucun corps d’échec brut n’a été conservé.

L’essai intermédiaire avec Responses pour le tutorat a été arrêté après 23 appels. Il a donné 18 résultats exploitables, 19 HTTP 200 et 4 HTTP 400, dont 3 refus de lecture et 1 rejet de schéma. Les 5 scénarios non exploitables ont utilisé le secours local. Usage mesuré de 17 942 tokens, avec une latence moyenne de 910 ms.

Pour les exercices, l’audit a séparé le format du calcul. N04 avait renvoyé des tableaux de longueur incompatible, et 9 décimaux N05 ne respectaient pas le niveau 1. Les nouvelles réponses portent des champs entiers nommés pour les fractions, les décimaux et le partage. Les dixièmes du niveau 1 sont convertis exactement en centièmes avant validation, sans arrondi. Les options du diagnostic sont préparées par étape avec des empreintes disjointes, ce qui évite le doublon rejeté dans N01. [Configuration](AI_BEHAVIOR.md)

### Vérification du tutorat par arguments stricts

La campagne élargie a obtenu 49 HTTP 200 sur 49, dont 42 interventions de tutorat validées. Les sept cours ont fourni un indice, une explication, une méthode différente, un exemple, une résolution guidée et un diagnostic avec remédiation. Les vérifications guidées ont attendu les réponses et validé 44 étapes au total. Les lots N01, N02 et G01 de cette exécution ont échoué au décodage des paramètres après un HTTP 200. Cela donne 46 appels exploitables sur 49, soit 93,9 %. Les 3 lots ont utilisé le générateur local. La campagne a mesuré 45 640 tokens et une latence moyenne de 885 ms, avec un 95e centile de 1 344 ms.

Les lots de ces trois cours ont été corrigés avec des champs nommés et obligatoires. Le modèle donne les opérandes et, pour une propriété du carré, l’index de la scène. La reprise ciblée a produit 12 exercices N01 et 10 exercices N02. Les deux évaluations correspondantes ont chacune affiché 5 exercices Groq et un diagnostic avec remédiation de provenance Groq.

### Régression locale et navigateur

La suite `scripts/test.ps1 -Browser` a réussi les 11 tests du Pack 6, 92 tests backend, 23 tests Vitest et 9 scénarios Playwright. Le dernier contrôle backend, après les corrections ciblées des paramètres, a réussi 96 tests. Les tests couvrent les 21 parcours cours–niveau, l’accès et la préparation avant évaluation, la correction et les choix de diagnostic, l’attribution des XP, les défis et les récompenses, les comptes, les quotas simulés et la provenance. Le navigateur a vérifié les manipulations des sept cours et l’arabe RTL avec chiffres ASCII sur Chrome et Edge à 360 et 390 px.

### Reproduire les vérifications

En démonstration adulte avec la configuration autorisée, exécuter `.venv/Scripts/python.exe -B -m scripts.audit_groq_premium --budget-db .cache/groq-adult-demo.sqlite3 --report .cache/v022-audit.json`. Le script utilise le registre existant et une base temporaire d’invités fictifs. Il vérifie les lots du niveau 1 et les interventions dans les sept cours en français, anglais et arabe, puis enregistre des codes et mesures agrégés. Utiliser `--course` et `--feature` pour une reprise ciblée. Les tests locaux vérifient les trois niveaux.

Ouvrir une [démo locale](http://localhost:8013/) en invité. Dans les sept cours, la préparation d’une notion est consultable avant de maîtriser le niveau. Après une manipulation, faire la vérification hors score, puis ouvrir le compagnon et choisir **Apprenons ensemble**. Donner une réponse fausse, puis une juste, et demander **Une autre explication**. Dans la [démo adulte](http://localhost:8000/), reproduire le parcours avec des valeurs fictives et vérifier la provenance de chaque intervention.

| Cours | Manipulation à vérifier |
| --- | --- |
| N01 | Choisir « Trouver le nombre du milieu », ordonner 104, 120 et 131, puis vérifier leur placement sur la droite. |
| N02 | Révéler le petit 1 de 27 + 15, puis suivre les deux échanges de 502 − 187. |
| N03 | En Difficile, construire des groupes de 13, puis calculer 24 × 13 par colonnes. |
| N04 | En Difficile, recouper les deux bandes pour comparer 10/15 et 9/15. |
| N05 | En Moyen, aligner 4,25 et 1,36, puis suivre la retenue des centièmes aux dixièmes. |
| G01 | Tourner le carré, vérifier ses 4 angles droits et tracer ses 4 côtés dans la notion de périmètre. |
| M01 | Dans « km → m », passer successivement par hm, dam et m. |

Pour l’audio, ouvrir les [réglages locaux](http://localhost:8013/settings), tester le microphone, puis essayer une commande comme **Un indice**. Sous Chrome, installer le modèle FR ou EN lorsqu’il est proposé, relancer l’écoute, puis vérifier et confirmer la transcription. Refaire le parcours en saisie texte. En FR, EN et AR, écouter une explication et comparer les valeurs prononcées aux valeurs affichées. La synthèse locale a démarré dans les sept cours et correspondait aux textes affichés. Les phrases courtes des réglages ont atteint la fin de lecture dans Chrome et Edge pour les trois langues. La reconnaissance d’une voix humaine en FR et EN reste à confirmer. Les variantes arabes locales testées étaient indisponibles sur ces navigateurs.

## V0.2.1 — Premier jalon Premium

### Validation des ressources et parcours

Le validateur des deux packs a réussi avant l’intégration. Le contrôle avec l’export V0.2.0 a aussi relié 264 entrées de référence à une variante enseignée. Le validateur a contrôlé 15 cours, 45 niveaux, 285 cartes, 938 étapes, 570 corrigés recalculés, 18 traces de calcul, 282 liens de couverture, 29 fiches de connaissances, 87 méthodes, 147 dialogues éditoriaux et 282 plans guidés. Le moteur a importé les 49 cartes des trois pilotes.

Le passage à l’évaluation est testé avant et après préparation. Le tutorat attend une réponse, conserve la question après une erreur et révèle l’étape suivante après validation, hors score. Les traces contrôlées comprennent `27 + 15`, `84 − 68`, `502 − 187` et `99 + 1`. Les essais vérifient les paires de conversion par niveau, les choix de figures, le RTL avec chiffres ASCII, le compagnon repliable et la navigation tactile à 360 et 390 px.

La commande `scripts/test.ps1 -Browser` a terminé avec le code 0. Résultats du jalon : 11 tests Pack 6, 82 tests backend, 23 tests Vitest et 8 scénarios Playwright réussis. Sous Windows, le processus du serveur Playwright dédié a nécessité un arrêt ciblé après les 8 scénarios pour que le rapport se termine. Les démos utilisent des serveurs et des bases distincts.

### Appels réels à Groq sur données fictives

| Cours | Dialogue guidé | Provenance et résultat |
| --- | --- | --- |
| N02 | 4 appels, 1 HTTP 200 validé, 3 HTTP 400 | Méthode des colonnes choisie par Groq et première réponse validée. Les refus ont basculé sur le tuteur local |
| G01 | 2 appels, 1 HTTP 200 validé, 1 HTTP 400 | Méthode du carré choisie par Groq et première réponse validée. Le refus de schéma a basculé sur le tuteur local |
| M01 | 2 appels, 2 HTTP 200 validés | Méthode de conversion choisie par Groq et première réponse validée |

Les 4 succès représentent 3 773 tokens mesurés, dont 3 599 en entrée et 174 en sortie. Le format compact d’une lettre validée a fonctionné pour les trois cours. Un HTTP 400 de tutorat a été classé comme rejet de validation JSON. Les trois autres n’ont pas de cause détaillée conservée. Aucune de ces interventions de secours n’est attribuée à Groq. Les textes et contrôles mathématiques sont rendus par le moteur à partir des contenus et des paramètres validés.

Trois appels distincts ont vérifié la génération d’exercices. G01 a reçu 10 exercices, tous validés et stockés, pour 1 004 tokens mesurés. Les lots N02 et M01 ont reçu des HTTP 400 de validation JSON côté Groq. Aucun candidat de ces deux lots n’a atteint les validateurs mathématiques. Le générateur local assure les exercices lorsque le stock distant est vide. Le plafond par minute a aussi différé deux tentatives avant envoi. Les trois requêtes effectivement envoyées ont respecté le budget partagé. Aucun HTTP 429 n’a été observé pendant ces essais. Les tests simulés couvrent le 429 et les plafonds de requêtes et de tokens.

### Voix et revue humaine

Chrome et Edge ont ouvert un microphone réel avec l’autorisation du site. Le test a fermé les pistes immédiatement, sans enregistrement. Les deux navigateurs ont signalé le début et la fin de la synthèse locale en fr-FR, en-GB et ar-SA. Dans Chrome, les modèles de commande fr-FR et en-GB étaient téléchargeables. Dans Edge, ils étaient indisponibles. Les trois variantes arabes testées (MA, SA et EG) étaient indisponibles pour la reconnaissance locale dans les deux navigateurs. L’audibilité, la transcription d’une voix humaine, les formulations pour les 8 à 10 ans et la pertinence pédagogique restent à valider par l’équipe.

### Parcours de revue

1. Ouvrir la démo comme invité. Dans Numeria, ouvrir **Addition et soustraction** (N02). Révéler la colonne des unités de `27 + 15`, puis repérer le petit `1`. Essayer ensuite les échanges de `84 − 68` et `502 − 187`.
2. Dans Geometria, ouvrir **Le carré** (G01). Faire tourner le carré, repérer ses 4 angles droits, puis tracer les 4 côtés pour préparer le périmètre au niveau concerné.
3. Dans Mathéoria, ouvrir **Longueurs et conversions** (M01). Choisir le cas `km → m`, puis cliquer sur `hm`, `dam` et `m` dans l’ordre. Vérifier que la lecture et le calcul affiché correspondent à l’étape active.
4. Dans chaque cours, cliquer sur le compagnon, puis sur **Apprenons ensemble**. Essayer une réponse incorrecte, puis une correcte. Dans **Autres demandes**, demander une autre méthode ou un autre exemple et écouter l’intervention. Comparer l’indication IA ou aide locale entre les deux démos.
5. Dans **Paramètres**, utiliser **Tester le microphone** pour isoler la capture. Dans le compagnon, activer la commande vocale et confirmer la transcription proposée si la langue est disponible. Rejouer ensuite au clavier pour vérifier l’alternative.

## V0.2.0 — Leçons pilotes et reconnaissance locale

### Pédagogie et progression

- Le validateur Pack 3 confirme 15 entrées, 12 contenus fournis, 204 corrigés recalculés et l’intégrité du manifeste.
- Les tests des leçons vérifient les 3 niveaux de chacun des 3 pilotes. Pour N02, les 12 unités de 27 + 15 se transforment en 1 dizaine et 2 unités. Pour 84 − 68, l’échange donne 14 unités, et les étapes aboutissent à 16. Un test couvre également un échange à travers des zéros.
- Dans Edge, des invités fictifs ont ouvert N02, G01 et M01. Le parcours a contrôlé les jetons de l’addition et de la soustraction, le carré tournant, le tableau qui donne 5 km = 5000 m et 9 dm = 90 cm, ainsi que la bulle d’aide et le RTL arabe. Il a vérifié une réponse fausse et une réponse juste dans chaque leçon, sans déblocage de niveau ni attribution de score.
- La suite finale a passé les 11 tests du Pack 6, 77 tests pytest, 23 tests Vitest et 7 parcours Playwright. Elle vérifie notamment les parcours d’exercice et les défis, les comptes, les guides, les préférences et la navigation mobile.
- Les critères de vocabulaire, de développement de l’explication et d’utilité pédagogique sont à valider avec l’équipe et un enseignant. [Audit et grille de revue](PEDAGOGICAL_AUDIT.md)

### Groq, compte gratuit et données fictives

Le dialogue réel a produit 3 réponses validées sur 3. N02 en français a sélectionné le calcul par colonnes, G01 en anglais a sélectionné le coin de feuille et M01 en arabe a choisi le tableau de conversion. Chaque réponse a inclus un exemple dont les étapes ont été calculées et validées par LaMatho. Les 3 réponses ont utilisé 2 047 tokens mesurés.

Les comparaisons de tutorat automatique ont compté 5 appels réels, dont 4 plans validés et 1 HTTP 400 pendant un essai comparatif. Deux lots M01 au niveau 2 ont utilisé 2 012 tokens. Le premier a accepté 6 propositions et rejeté 7 paires d’unités non autorisées. Le schéma final impose une paire dirigée du niveau. Le second lot a accepté 12 propositions et rejeté 1 conversion dont le résultat n’était pas entier. Les 9 réponses HTTP 200 mesurables totalisent **8 090 tokens**. Le relevé du 6 décembre indique **10 requêtes** avec les essais comparatifs. Le limiteur a conservé ses plafonds de 200 requêtes et 180 000 tokens par jour et ses limites par minute.

Les quatre HTTP 400 du jalon V0.1.6 n’ont conservé ni corps fournisseur ni identifiant de requête. Leurs messages exacts et leurs causes individuelles ne peuvent donc être attribués à partir du journal local. Un refus a reparu dans la comparaison M01 avec l’ancien format. Les essais suivants ont accepté un plan ancien et un plan compact, ce qui ne permet pas de conclure à un défaut systématique. La V0.2.0 réduit les listes du tutorat, ferme les paires de génération, classe les erreurs de structure, de sortie ou de paramètres lorsqu’un motif connu est fourni et conserve le secours local. [Sorties structurées Groq](https://console.groq.com/docs/structured-outputs)

### Synthèse, capture et reconnaissance sous Windows 11

Edge 158 et Chrome 158 ont ouvert un microphone réel avec autorisation du site dans le profil de test. La capture a été fermée immédiatement. Cela établit que les deux navigateurs pouvaient ouvrir un périphérique dans cette session. Les trois lectures locales fr-FR, en-GB et ar-SA ont chacune émis le début et la fin de synthèse dans les deux navigateurs.

Dans Edge, la reconnaissance locale a annoncé les langues testées indisponibles. Dans Chrome, le français et l’anglais étaient téléchargeables. L’arabe testé en variantes MA, SA et EG était indisponible dans les deux navigateurs. Le français s’est installé dans un profil Chrome isolé après réactivation de la mise à jour des composants du navigateur de test. Le moteur réel a démarré et reçu une piste de test locale créée par synthèse. Les essais sur cette piste n’ont pas donné de transcription. Aucun enregistrement humain n’a été utilisé. Les tests du convertisseur de texte passent sur les nombres prononcés, les choix désignés par lettre et le refus des formulations non reconnues. La reconnaissance d’une voix d’enfant et l’audibilité restent à confirmer sur l’appareil.

## V0.1.6 — Pertinence pédagogique, audio et quotas

### Moteur et compagnon

- Dans le cas `145 / 302 / 478`, l’ancien dialogue prenait ses méthodes dans le répertoire du cours. Une analogie de décomposition restait donc éligible même pour une compétence de classement. Le test injecte cette ancienne méthode comme réponse du fournisseur simulé et vérifie son rejet, suivi d’une réponse locale pertinente.
- Dans le cas `100 / 250 / 400`, le diagnostic distant construisait ses distracteurs autour du corrigé en ajoutant ou retirant quelques unités. Le test vérifie que le diagnostic ne propose que `100`, `250`, `400` et « Je ne sais pas », avec une seule bonne réponse (`250`) et des positions variables sur des graines différentes.
- Dans Edge, la session fictive de N01 a affiché trois méthodes de classement distinctes et six exemples différents portant sur le nombre du milieu. Les six interventions affichées ont été comparées à leur provenance. Cinq étaient validées après appel Groq. Deux réponses fausses ont déclenché un diagnostic, puis une remédiation et un nouvel exercice. Le diagnostic et la remédiation de ce scénario étaient locaux.
- Les parcours automatisés N01, G01 et M01 couvrent le compagnon pendant le guide et l’exercice, les diagnostics, les remédiations et la progression. Les tests de régression couvrent les sept cours accessibles en démo, les huit brouillons, les niveaux indépendants, les XP, les défis, la reconnexion, le profil et l’arabe RTL avec chiffres ASCII.
- La suite finale `scripts/test.ps1 -Browser` a réussi les 11 tests du Pack 6, les 65 tests pytest, les 8 tests Vitest et les 7 parcours Playwright.

### Groq réel et simulé

| Fonction | Appels réels | HTTP 200 validés | HTTP 400 | Entrée mesurée | Sortie mesurée |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dialogue | 9 | 6 | 3 | 3 221 | 589 |
| Exercices | 1 | 0 | 1 | — | — |
| **Total** | **10** | **6** | **4** | **3 221** | **589** |

Les appels utilisent le modèle `openai/gpt-oss-20b` et des données exclusivement fictives. Le total de **3 810 tokens** correspond aux six réponses dont Groq a fourni l’usage. Les quatre refus HTTP 400 ne contenaient aucune mesure de tokens exploitable. Les traces n’identifient aucun motif de rejet fournisseur plus précis. Aucune des six réponses HTTP 200 de cette phase n’a été rejetée par les validateurs. Cinq demandes de dialogue ont été servies localement sans envoi, car elles dépassaient la réserve minute. Un rejet pédagogique distinct ainsi que les HTTP 429, les limites 200 et 180 000, les en-têtes, les appels simultanés et la temporisation ont été testés par simulation.

Les en-têtes observés annonçaient 1 000 requêtes par jour et 8 000 tokens par minute. Les plafonds de 30 requêtes par minute et 200 000 tokens par jour sont ceux communiqués depuis Groq Console par le responsable. L’accès à un réglage propre au projet dans la console n’a pas été vérifié. Le compteur LaMatho contenait 76 requêtes sur 200 après les essais, dont 66 appels historiques sans mesure de tokens. Le budget interne restant après estimations et réservations était de 96 837 tokens. Ces chiffres décrivent le compteur local. Aucun réglage de facturation n’a été modifié.

### Voix, microphone et sons

Le chargement asynchrone des voix et une annulation au démontage d’un contrôle de microphone pouvaient faire apparaître l’indisponibilité ou couper la lecture. La synthèse attend maintenant les voix compatibles, conserve sa propre session et donne la priorité à la lecture sur les effets. L’audit final a observé un début et une fin après changement de langue en `fr-FR`, `en-GB` et `ar-SA` sur une même page dans Edge, puis dans Chrome. Des interruptions de l’arabe ont subsisté lors des tests exécutés en parallèle dans les deux navigateurs. Une explication issue de Groq a déclenché les événements de début et de fin en français dans Edge. L’audibilité et le confort sur les haut-parleurs ou le casque restent à confirmer à l’oreille.

La reconnaissance locale réelle était indisponible pour les trois langues testées dans Edge. Chrome indiquait que les modèles français et anglais étaient téléchargeables et que le modèle arabe testé était indisponible. Les commandes guidées ont utilisé une reconnaissance simulée en FR, EN et AR. Le test des réglages vérifie les volumes, leurs valeurs conservées après actualisation et la désactivation de la voix et des effets. Les tests unitaires Web Audio distinguent les sept sons et vérifient la priorité de la synthèse et du microphone. Un parcours N04 dans Edge a observé les oscillateurs de la bonne réponse, de la série de trois, de la réussite du niveau, des XP et du niveau suivant débloqué.

Pour confirmer le rendu sur l’appareil, ouvrir les paramètres, tester la voix et les effets, changer la langue, puis utiliser le bouton « Écouter » dans un guide, un exercice et la bulle du compagnon. La validation pédagogique des cours de référence par un enseignant reste à effectuer.

## V0.1.5 — Progression et compagnon

L’analyse anonymisée de la démo précédente a trouvé une session N01 terminée avec 5 exercices résolus, 3 au premier essai sans aide et 2 réussis avec aide. Son résultat SQLite était incomplet. Une reproduction contrôlée confirme qu’un bilan à 4/5 peut également échouer si une compétence essentielle n’a aucune réussite autonome. Les deux critères de maîtrise sont conservés.

Les contrôles de progression couvrent les 7 accès directs, le maintien des brouillons hors jeu, le niveau 2 bloqué au départ, l’ouverture des niveaux 2 et 3 ainsi que du bonus, la reprise des niveaux antérieurs, l’indépendance entre cours et la persistance pour invité et compte authentifié.

Le parcours réel de la version finale dans Edge a testé N04 avant toute réponse. Les trois explications ont utilisé des approches distinctes, avec une pizza et des billes sélectionnées par Groq puis une tablette rendue localement. Trois nouvelles demandes d’exemple ont fourni trois activités différentes, toutes issues de Groq. Sur N02, le compagnon a posé une question numérique hors QCM avec une réponse de Groq. Le serveur a distingué la réponse fausse de la réponse exacte. Dans un exercice noté de N04, la première erreur a déclenché un indice, puis la deuxième erreur a ouvert un diagnostic. Le diagnostic, la remédiation et son exercice ciblé provenaient de Groq. Le bouton de réussite a lancé le niveau 2, retrouvé après actualisation.

Sur les 10 appels réels du parcours final, 8 ont répondu HTTP 200 et 2 ont été refusés HTTP 400, avec recours au mode local. Les 8 succès comprenaient 6 sélections de dialogue, 1 plan automatique et 1 lot d’exercices. Un essai initial du format précédent comptait 6 appels, 3 réponses HTTP 200 et 3 refus HTTP 400. Le total de la phase est donc de 16 appels réels, 11 succès HTTP et 5 refus. Le scénario HTTP 429 et la temporisation ont été vérifiés par simulation. Les en-têtes reçus annonçaient 1 000 requêtes par jour et 8 000 tokens par minute. La limite interne reste à 200, avec conservation du compteur.

La synthèse locale a démarré dans Edge en `fr-FR`, `en-GB` et `ar-SA`. Le rendu à 390 px a été vérifié, avec arabe RTL et chiffres ASCII. Les commandes vocales guidées ont été testées en simulant la reconnaissance locale dans ces trois langues. La reconnaissance réelle locale était indisponible dans les trois langues testées sur ce navigateur.

Un second scénario dans la démo locale a réussi N04 Facile comme invité, puis N04 Moyen avec le même compte devenu authentifié. Après actualisation, le niveau Difficile restait accessible et les autres cours gardaient leur propre rang. La suite finale a passé 11 tests Pack 6, 61 cas pytest, 4 tests Vitest et 7 parcours Playwright. Le compteur quotidien partagé valait 53 sur 200 à la fin des tests.

## V0.1.4 — Pack 3, Numeria

Le validateur fourni vérifie le manifeste, les 12 cours du lot, les schémas, les 204 réponses de référence, la couverture et les chiffres ASCII. Seuls N02 à N05 sont raccordés à ce jalon. En local, les tests vérifient les 12 niveaux et les 4 défis de ces cours, le déblocage par prérequis, la récompense unique, les choix publics sans corrigé privé, les réponses équivalentes et le rejet de paramètres invalides.

| Cours | Propositions stockées | Propositions rejetées | Exercices initiaux Groq dans Edge | Plan du compagnon |
| --- | ---: | ---: | ---: | --- |
| N02 | 16 | 0 | 5/5 | Groq vérifié |
| N03 | 5 | 0 | 5/5 | Groq vérifié |
| N04 | 14 | 2 | 5/5 | Groq vérifié |
| N05 | 4 | 1 | 4/5 | Groq vérifié |

Les 8 appels réels ont utilisé une démo adulte isolée dans Edge, avec données fictives et niveau 1. Chaque scénario a manipulé le guide, soumis une erreur, affiché un indice et un exemple, puis validé le diagnostic, la remédiation et un exercice ciblé. Le N01 de l’invité fictif a été initialisé comme prérequis du scénario. N02, N03, N04 et N05 ont ensuite été débloqués et maîtrisés en ordre. La génération de N05 a complété son lot avec un exercice local explicitement identifié. Les niveaux supérieurs et les bonus ont été validés avec le moteur local et les tests API.

La démo finale locale a rejoué les quatre guides au clavier et vérifié le refus avant manipulation correcte, l’annulation, le contrôle serveur et la maîtrise des quatre niveaux 1. N05 a conservé la session lors du passage du français à l’arabe RTL, à l’anglais, puis au français. Les chiffres sont restés ASCII. Les régressions ont réussi avec 11 tests Pack 6, 56 cas pytest, 4 tests Vitest et 7 parcours Playwright.

## V0.1.3

Le scénario réel en démo adulte a utilisé Edge et des données fictives. Dans les 3 cours, le compagnon s’est ouvert dans la leçon et sur l’écran d’exercice. Le test vérifie l’activation au clavier, le maintien de l’URL, la réouverture automatique après erreur et la présence du bouton près du haut à 390 px. L’ouverture, la lecture et l’affichage d’un exemple du plan validé n’ont déclenché aucun appel de tutorat. L’aide de la leçon guidée portait le badge local.

| Cours | Appels de tutorat dans le navigateur | Interventions affichées |
| --- | --- | --- |
| N01 | 1 HTTP 200 | Indice, exemple, diagnostic, remédiation et exercice ciblé issus de Groq |
| G01 | 1 HTTP 200 | Indice, exemple, diagnostic, remédiation et exercice ciblé issus de Groq |
| M01 | 1 HTTP 400, puis 1 HTTP 200 | Indice et exemple locaux, puis diagnostic, remédiation et exercice ciblé issus de Groq |

Les 3 appels de génération d’exercices dans ce parcours ont renvoyé HTTP 200. Avant correction, deux appels de tutorat M01 sont revenus HTTP 200 mais ont été refusés pour un diagnostic utilisant un sens de conversion interdit au niveau 1. Après correction, un essai ciblé supplémentaire sur la conversion fictive du test M01 a renvoyé HTTP 200 et validé le contenu de l’indice et de l’exemple. Sur l’ensemble de la phase, 10 appels réels ont été mesurés, dont 9 réponses HTTP 200 et un HTTP 400.

La voix française locale a démarré pour les exemples, les questions guidées et les remédiations dans les 3 cours. L’expression de parole s’est affichée. La commande « exemple » a été testée avec une reconnaissance locale simulée. La reconnaissance via le microphone et la sortie sur appareils physiques restent à vérifier.

La suite locale a réussi avec 11 tests du Pack 6, 40 cas pytest, 4 tests Vitest et 7 parcours Playwright. Les tests couvrent la sélection des conversions M01 aux 3 niveaux, le secours local, l’arabe RTL, les chiffres ASCII et les récompenses.

## V0.1.2

Les tests réels ont utilisé Groq en mode `adult_demo`, une base SQLite fictive séparée, des sessions de niveau 1 et Edge. Dans les trois cours, le premier exercice affiché provenait du nouveau lot Groq. Deux tentatives incorrectes ont déclenché un indice, une explication avec exemple, une question guidée et la remédiation. Après le choix « Je ne sais pas », le navigateur a affiché un exercice Groq différent de la même compétence. Sa réponse a été vérifiée par LaMatho. Le bilan et chacune de ces interventions portaient le libellé Groq validé.

| Cours | Nouveaux exercices des lots stockés | Rejets mathématiques dans les lots | Plans validés |
| --- | ---: | ---: | ---: |
| N01 | 17 | 5 | 1 |
| G01 | 22 sur deux lots | 0 | 1 |
| M01 | 2 | 3 | 1 |

Le compteur partagé a réservé 11 appels de génération et de tutorat pendant la phase. Les journaux établissent 8 réponses HTTP 200 (4 lots et 4 plans), 2 refus HTTP 400 du schéma initial et 1 tentative initiale dont le statut n’a pas été conservé. Parmi les 4 plans reçus, 3 ont été validés. Le premier plan de G01 a été rejeté par la validation et a déclenché le secours local. Le scénario suivant a réussi avec le format resserré. Les 3 vérifications de disponibilité du modèle via `GET /models` ont réussi indépendamment.

Lors de l’audit précédent, les 6 rejets de G01 provenaient du nombre de paramètres. Le nouveau format interdit les valeurs numériques pour les propriétés du carré et limite le périmètre à une longueur de côté admissible. Le calcul et les contrôles mathématiques côté serveur ont été conservés.

Edge a détecté 3 voix françaises locales. La synthèse d’un exemple a émis l’événement de démarrage pour N01, G01 et M01. La sortie sur haut-parleurs et les appareils physiques restent à vérifier.

Les contrôles locaux ont réussi avec 11 tests Pack 6, 37 cas pytest, 4 tests Vitest et 7 parcours Playwright sur Chrome et Edge. Les simulations couvrent le fournisseur indisponible, les refus, le plafond, l’absence d’appel en mode local, la réutilisation en `authoring` et la validation des activités. Le parcours navigateur vérifie les récompenses, l’arabe RTL, les chiffres ASCII et le cache PWA. [Spécification](SPECIFICATION.md)

## V0.1.1

- Packs Premium Lite | Les trois validateurs passent. Le Pack 1 confirme 15 bâtiments et trois scènes. Les validateurs du Pack 2 contrôlent 471 configurations et 41 SVG.
- Application | 11 tests du Pack 6, 30 cas pytest et 4 tests Vitest. Migration sans perte de progression, persistance du parcours initial ainsi que des leçons guidées, figure unique correcte malgré la rotation et indices adaptés aux erreurs.
- Navigateurs | 7 parcours Playwright sur Chrome et Edge. Les 3 mondes et leurs sprites chargent. Le tutoriel, les manipulations, les diagnostics, les exercices et les récompenses sont testés. La reconnexion et la personnalisation sauvegardée sont vérifiées. Les tests couvrent aussi le toucher, le RTL et le cache PWA sans données privées.
- Groq | Le SDK réel est testé avec des réponses HTTP simulées pour la liste de modèles, le lot structuré et le rejet mathématique. Le test distant attend la configuration privée.
- Voix | Edge détecte des voix locales FR, EN et AR. La reconnaissance locale FR, EN et AR est indisponible dans la session de test. Le navigateur n’a pas reçu de demande d’accès au microphone. La reconnaissance sur des appareils équipés et l’écoute sur des appareils physiques restent à vérifier.

La revue graphique s’appuie sur les captures comparées aux maquettes du Pack 2. [Revue visuelle](../design-qa.md)

## V0.1

Les résultats distinguent les contrôles exécutés localement, les simulations d’appels Groq et les validations externes à réaliser. Les scripts de lancement et de test sont décrits dans [README](../README.md).

- Pack 6 | 11 tests réussis. Le validateur compte 3 mondes, 15 entrées catalogue, 3 cours de référence, 60 exercices et 15 opérations API.
- API | 25 cas pytest exécutés avec SQLite temporaire. Parcours de chaque cours aux 3 niveaux, bonus, XP et récompenses idempotents, aide et maîtrise, isolation des utilisateurs, réponses ASCII et limites mathématiques.
- Groq simulé | Sorties structurées, déduplication sur 2 sessions, attribution de provenance et secours explicite sur quota, expiration et sortie invalide. L’intégration réelle attend une clé configurée et une activation adulte.
- Frontend | 4 tests Vitest exécutés. Parité des clés de traduction, normalisation des chiffres orientaux et pleine largeur, sélection des voix locales et consentement du mode adulte simulés.
- Navigateur | 6 cas Playwright réussis avec le frontend compilé. Chrome exécute les parcours complets de N01, G01 et M01 jusqu’à l’inventaire, et vérifie le cache PWA public, les réglages et la reconnexion. Chrome en fenêtre mobile et Edge avec émulation tactile vérifient l’affichage arabe RTL, les chiffres ASCII et le déplacement.
- Contrôle visuel | Accueil sur Chrome de bureau et accueil mobile RTL inspectés à partir de captures d’exécution.
- Voix | Intégration Web Speech et retour texte. Microphone et voix réels, Android et iPhone physiques restent à vérifier. La démo utilise des données fictives en attente de revue pédagogique et de confidentialité.
