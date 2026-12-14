# Architecture technique proposée — v1

## Objectifs connus
LaMatho, 8–10 ans, programme de 4e année primaire marocain (alignement à confirmer par l'enseignant), trois mondes librement accessibles et missions progressives. FR/EN/AR avec RTL. Missions 5–10 min, sans chronomètre ni pénalités. Compagnon proactif guidé sans chat libre ; voix pour consignes, correction et réponses courtes. 15 cours, 15 défis bonus facultatifs, récompenses uniques, avatars et évolution visuelle. Web responsive/PWA, compte pseudonyme et synchronisation. Pas de publicité ni achats.

## Stack
React, Vite, JavaScript, Tailwind CSS, React Router, i18next ; moteur 2D SVG/CSS commun. Python 3.12, FastAPI, Pydantic, SQLite, Groq SDK côté serveur. Vitest, pytest, Playwright. Git/GitHub. Ne pas imposer de version arbitraire : vérifier les versions disponibles sur les 4 postes, choisir celles compatibles, enregistrer les versions exactes et committer les lockfiles. Windows PowerShell : `npm.cmd` et `npx.cmd`. Pas de Docker obligatoire, pas de framework multi-agent ni de moteur physique.

## Organisation cible (hors pack)
```
LaMatho/
  AGENTS.md                 # bref, liens vers documents pertinents
  README.md
  docs/                     # SPECIFICATION.md intégral + PROGRESS.md + décisions
  frontend/
    src/
      app/                  # routes, providers, i18n
      features/{world,lesson,avatar,tutor,progress,auth,voice,bonus}/
      components/           # UI et accessibilité
      services/             # client API, état réseau, adaptateur speech
    public/assets/          # SVG, PNG publics, pas de secrets
    public/locales/         # fr, en, ar
  backend/
    app/
      api/                  # routers FastAPI
      domain/               # calculs exacts, progression, récompenses
      services/             # tutorat, génération, validation, fallback
      repositories/         # SQLite et transactions
      settings.py
    tests/
    .env.example
  content/                  # cours, mondes, défis validés (source serveur)
  scripts/                  # setup/start/test/build.ps1
  lamatho_pack6/            # référence immuable de ce pack
```
Un seul moteur de cours, un seul moteur 2D, une seule API, un seul moteur de défis. Les données varient par identifiant ; ne pas créer 15 pages React spécifiques.

## Flux d'apprentissage
1. Frontend récupère catalogue public et progression utilisateur.
2. Serveur vérifie le déblocage du cours, démarre une session et sélectionne un exercice validé.
3. Client affiche la question localisée sans correction ni réponse attendue ; soumet choix ou texte court.
4. Serveur valide exactement, écrit la tentative et calcule feedback, indice/diagnostic et prochaine action.
5. Après erreurs répétées sur une compétence, diagnostic guidé, remédiation et nouvel exercice.
6. Serveur calcule maîtrise, XP et récompenses dans une transaction. Le client ne choisit jamais ces valeurs.
7. Pour les sessions authentifiées, la progression est persistante et partagée entre appareils ; le prototype invité est local/démonstration sans promesse de synchronisation.

## Moteur 2D
Scène horizontale partagée : coordonnées monde x/y, caméra clampée aux limites, avatar contrôlé par clavier et boutons tactiles. Décors en calques, points d'intérêt avec course_id, sélection accessible aussi par menu. Pas de collision physique complexe ; déplacement réduit si préférence utilisateur. Les 4 stades visuels proposés sont calculés sur le taux de cours terminés du monde (0–24, 25–49, 50–74, 75–100 %). La sélection du monde n'est jamais bloquée.

## Stockage proposé
- users(id, pseudonym_normalized UNIQUE, password_hash, created_at)
- sessions(id_hash, user_id FK, expires_at, revoked_at)
- course_progress(user_id, course_id, level, status, mastery, updated_at; PK user_id/course_id)
- learning_sessions(id, user_id, course_id, level, status, created_at)
- exercise_instances(id, session_id, content_hash, payload_private, source, created_at)
- attempts(id, session_id, exercise_id, client_attempt_id, response_normalized, correct, skill_id, created_at; UNIQUE session_id/client_attempt_id)
- reward_grants(user_id, reward_id, earned_at; PK user_id/reward_id)
- avatar_preferences(user_id PK, config_json, updated_at)
- xp_events(id, user_id, event_key UNIQUE, delta, created_at)
- generated_pool(id, course_id, level, content_hash UNIQUE, payload_private, source, validated_at)
SQLite : FK activées, transactions courtes, migrations versionnées ; fichier DB hors Git et hors dossier public. Ne pas partager une DB de dev avec une version stable. Ne pas stocker d'audio brut.

## Jalons
V0.1 : accueil + carte + trois scènes de base + avatar + compagnon + N01, G01 et M01 complets + trois défis + correction serveur + voix compatible/fallback + progression démo + responsive. Les missions non produites affichent un statut honnête « bientôt disponible ».
V0.1 comprend aussi le pipeline de génération IA, le pool et le secours local pour les 3 cours. Appels réels Groq en démo adulte/authoring uniquement si autorisés et clé disponible ; sinon critère IA non validé.
V0.2 : approfondissement de l’agent IA, des diagnostics, du renouvellement et de la voix.
V0.3 : art, animation et personnalisation complète.
V0.4 : les 15 cours, 15 défis et FR/EN/AR complets.
V0.5 : comptes, sessions, synchronisation, PWA, persistance.
V1.0 : vérification globale, sécurité, tests multi-appareils, documentation. L'utilisation par de vrais enfants reste bloquée jusqu'à validation pédagogique/confidentialité.
Chaque jalon : tests ciblés, suite complète avant tag, journal d'avancement et instructions de démarrage. Version de démo séparée (worktree/copie, ports et DB distincts).
