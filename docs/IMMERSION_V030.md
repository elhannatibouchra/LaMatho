# LaMatho V0.3.0 — Recette de l’interface immersive

La prévisualisation locale est disponible sur [localhost:8047](http://localhost:8047/). Le point de sauvegarde avant intervention est le commit local `e0b6bc5` sur `development-v0.3.0`.

## Interface

- Le bouton de calcul d’une colonne affiche « Calcul », « Calculate » ou « احسب ». Les indications pédagogiques et les commandes d’échange gardent leurs libellés propres.
- La barre commune reprend les couleurs de chaque monde. Le parcours rempli et les points distinguent l’étape actuelle, les étapes visitées, les étapes restantes et la notion validée. Les commandes de navigation, lecture, répétition et sous-titrage restent accessibles au clavier.
- Les décors du Pack 1 sont visibles entre les contenus. Les opérations en colonnes, consignes, légendes, choix, champs de réponse et corrections ont leur propre fond lisible. Les figurines du Pack 2 servent de bouton vocal dans le panneau du compagnon.
- Sur PC, le compagnon occupe une colonne de largeur stable. Sur tablette et mobile, il se trouve sous l’activité. La page assure tout le défilement et la barre de progression défile avec elle. Les commandes de lecture et de navigation entre les étapes sont regroupées au-dessus du texte. Les états d’écoute, de réflexion et de lecture changent l’expression et l’animation de la figurine. Les réglages de réduction des mouvements restent pris en compte.

## Échange vocal

Dans un cours ou un exercice, ouvrir le compagnon et toucher sa figurine. Dans Numeria, par exemple, ouvrir la notion « Ajouter avec retenue » et dire « Peux-tu expliquer cette retenue avec des mots simples ? ». La confirmation indique ce que le compagnon a compris. Il utilise la notion et l’étape ouvertes dans un cours, ou la session, le niveau et l’exercice en cours dans les exercices.

Le navigateur reconnaît des formulations pour demander un exemple, une autre méthode, un entraînement, une explication plus simple ou un résumé, et pour signaler une difficulté. Il reformule les demandes ambiguës et ramène les demandes hors sujet vers l’activité. La requête envoyée au tuteur contient la demande pédagogique confirmée et le contexte de l’activité. L’audio et sa transcription restent hors de cette requête.

Le secours vocal distant existant dépend toujours du mode adulte et du consentement. En mode local, les essais parlés dépendent des langues de reconnaissance installées et disponibles dans le navigateur.

## Fichiers

| Domaine | Fichiers |
| --- | --- |
| Scènes, navigation et décors | `detailed-lesson.jsx`, `lesson-narration.jsx`, `lesson-scene.css`, `premium.css` |
| Compagnon et contexte pédagogique | `companion.jsx`, `companion.css`, `coach-dialogue.jsx`, `guides.jsx`, `learning.jsx` |
| Traductions et retours vocaux | `locales.js`, `ui.jsx`, `learning-answer.jsx` |
| Recette automatisée | `companion-intent.test.js`, `adventure.desktop.spec.js`, `premium.extension.spec.js`, `speech.voice.spec.js`, `playwright.config.js` |

## Vérifications

- Frontend. 115 tests réussis. La compilation de production réussit. Vite signale un bundle JavaScript principal de 508,36 kB avant compression HTTP.
- Backend. 142 tests réussis avec SQLite. Les 4 tests PostgreSQL sont hors de cette recette locale.
- Navigateurs. 57 scénarios distincts réussis. Ils couvrent la matrice des cours, les manipulations, les scénarios vocaux ciblés, la navigation tactile et la provenance sur les trois configurations. Des scénarios ont dépassé leur délai lors du passage en parallèle, puis ont réussi en série. Les lanceurs Playwright encore ouverts sous Windows ont été arrêtés après la dernière assertion.
- Voix. Les scénarios FR, EN et AR passent avec Chrome et Edge et une Web Speech API simulée. Ils contrôlent les trois états du compagnon, la confirmation, le rendu de la réponse et le contenu exact de la requête envoyée au backend. Un autre scénario vérifie la conversion de « quarante-deux » en `42` dans un exercice. Le test de l’indice vérifie la légende visible de la réponse après activation des sous-titres.
- Mise en service. La réponse de santé et les 15 entrées du catalogue ont été vérifiées sur le port 8047 en mode `local_demo`. Le JavaScript et la feuille de style servis correspondent à la compilation locale.
- Les essais de provenance utilisent une réponse locale valide dont le marqueur technique est simulé. Aucun appel Groq réel n’a été lancé. La transcription d’une voix humaine et la disponibilité des packs sur l’appareil de l’utilisateur restent à vérifier sur cet appareil.

## Matrice des cours

Chaque ligne couvre l’ouverture du cours en FR, EN et AR, ainsi que l’affichage d’un exercice créé par le moteur local pour chacun des trois niveaux dans chaque langue. Les scénarios utilisent des comptes fictifs. Après contrôle des verrous d’un compte neuf, un profil de progression fictif dans la base Playwright permet d’ouvrir les niveaux 2 et 3.

La matrice passe sur Chrome PC, Chrome mobile émulé en 432 × 768 et Edge en 390 × 844. Cela représente 135 ouvertures de cours et 405 ouvertures d’un premier exercice. Les vérifications de contenu incluent le RTL en arabe, les chiffres 0–9, les fonds des contenus et l’absence de débordement horizontal.

| Cours | Langues vérifiées | Niveaux d’exercice ouverts dans chaque langue |
| --- | --- | --- |
| N01 | FR, EN, AR | 1, 2, 3 |
| N02 | FR, EN, AR | 1, 2, 3 |
| N03 | FR, EN, AR | 1, 2, 3 |
| N04 | FR, EN, AR | 1, 2, 3 |
| N05 | FR, EN, AR | 1, 2, 3 |
| G01 | FR, EN, AR | 1, 2, 3 |
| G02 | FR, EN, AR | 1, 2, 3 |
| G03 | FR, EN, AR | 1, 2, 3 |
| G04 | FR, EN, AR | 1, 2, 3 |
| G05 | FR, EN, AR | 1, 2, 3 |
| M01 | FR, EN, AR | 1, 2, 3 |
| M02 | FR, EN, AR | 1, 2, 3 |
| M03 | FR, EN, AR | 1, 2, 3 |
| M04 | FR, EN, AR | 1, 2, 3 |
| M05 | FR, EN, AR | 1, 2, 3 |

Le contrôle de lisibilité par captures inclut une scène de chaque monde. Le bouton de calcul et son indication ont aussi été contrôlés dans les trois langues sur PC, tablette 820 × 1180 et mobile 432 × 768.
