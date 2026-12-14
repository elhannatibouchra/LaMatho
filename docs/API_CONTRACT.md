# API LaMatho

L’API implémente les 15 opérations proposées par [le contrat Pack 6](../lamatho_pack6/contracts/openapi.json) sous `/api/v1`. Le schéma de routage FastAPI est disponible localement via `/openapi.json`. Les tests contrôlent les réponses réelles avec les schémas du Pack 6 et les extensions documentées ci-dessous.

| Extension | Fonction |
| --- | --- |
| `GET /courses/{course_id}` | Aperçu, objectifs, exemples guidés, niveaux et défi. Référence privée filtrée côté serveur. |
| `GET /avatar` | Préférences persistantes. Le profil d’avatar ajoute `eyes`, `expression` et `companion`, avec valeurs par défaut. |
| `GET /profile/details` | Niveaux maîtrisés et noms trilingues des récompenses. |
| `GET /journey` et `POST /journey` | Position persistante dans le parcours initial. Le serveur valide l’ordre et rend un envoi répété idempotent. La première étape enregistre la locale. |
| `POST /courses/{course_id}/guide` | Enregistre la fin du parcours guidé pour le joueur connecté. Les résultats de maîtrise continuent de dépendre des exercices corrigés côté serveur. |
| `POST /courses/{course_id}/guide/activity` et `POST /courses/{course_id}/guide/check` | En démo Numeria, valident l’état de la manipulation puis le choix de compréhension. L’état et le choix sont revérifiés avant d’enregistrer la fin du guide. Le catalogue standard conserve ces cours en brouillon. |
| `POST /learning/sessions/{id}/hint` | Indice demandé explicitement. Marque la question comme assistée. |
| `POST /learning/sessions/{id}/coach` | Reçoit `exercise_id` et `kind` (`hint` ou `explain`). Retourne la provenance, l’indice, l’encouragement et, selon le contexte, un exemple guidé et la question du diagnostic. |
| `Coach.source`, `Diagnosis.source`, `DiagnosisResult.source` et `Finish.coach_summary` | La provenance du compagnon est distincte de celle des exercices. Valeurs `local` et `groq_validated`. Le bilan peut reprendre une piste de travail issue du plan validé. |
| `POST /courses/{course_id}/companion` et `POST /courses/{course_id}/companion/answer` | Les échanges guident l’élève dans le cours ou la session. Le serveur interprète une action autorisée et corrige les réponses d’entraînement hors score. |
| `Finish.assessment` | Donne les exercices résolus, autonomes et assistés, les compétences essentielles à consolider et le niveau maîtrisé enregistré côté serveur. |
| `PublicExercise.visuals` | Optionnel en reconnaissance géométrique. Décrit les figures visibles par choix sans indiquer le choix attendu. |
| `PublicExercise.interaction` | Présentation optionnelle de données visibles dans l’énoncé, comme les choix numériques, les chiffres d’un nombre, le côté du carré et les unités de mesure. |

Le contrat avatar accepte les variantes et accessoires de base du Pack 2 et reconnaît encore les anciennes valeurs. L’équipement d’un médaillon bonus reste conditionné à son attribution par le serveur. Le champ `completed_guides` complète `GET /profile/details`.

Les appels mutatifs en navigateur transmettent `Origin`. Une session possède un propriétaire et un exercice en attente. Un identifiant de tentative envoyé à nouveau avec les mêmes données normalisées rend le résultat d’origine. Un contenu différent avec le même identifiant rend 409. Une réponse non valide ne fait pas avancer la session.
