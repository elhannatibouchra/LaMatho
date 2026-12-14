# API v1 proposée
Contrat machine : `contracts/openapi.json`. FastAPI + Pydantic ; générer le schéma réel au développement et le comparer. JSON UTF-8 ; dates ISO 8601 UTC ; erreurs structurées (`code`, `message`, `request_id`). Préfixe `/api/v1` ; route locale de santé sans données privées. Cookies same-origin ; toutes les routes de progression, sessions et avatar nécessitent une session (invité de démonstration isolé ou compte). Le catalogue est public, mais les solutions privées ne le sont pas. Le mode de démonstration doit être clairement identifié.

| Route | Usage |
|---|---|
| GET /health | État du serveur et mode réel |
| GET /catalog | Mondes, cours, titres, statut de disponibilité |
| POST /auth/guest | Session démo isolée |
| POST /auth/register | Compte pseudonyme |
| POST /auth/login | Connexion |
| POST /auth/logout | Révocation |
| GET /me | Profil courant |
| GET /progress | Progression et récompenses |
| PUT /avatar | Personnalisation autorisée |
| POST /learning/sessions | Démarre un cours débloqué |
| GET /learning/sessions/{session_id}/next | Prochain exercice, sans réponse ; retourner le même exercice en attente |
| POST /learning/sessions/{session_id}/attempts | Correction serveur, feedback, progression et action de tutorat |
| POST /learning/sessions/{session_id}/diagnosis | Réponse à un diagnostic guidé |
| POST /learning/sessions/{session_id}/finish | Résumé et validation calculée côté serveur |
| POST /bonus/{course_id}/start | Démarre une session de défi facultatif |

Le défi utilise les mêmes routes de tentative avec session de type bonus. Récompenses calculées exclusivement côté serveur. Une tentative envoyée deux fois avec même `client_attempt_id` et même contenu retourne le résultat précédent ; une réutilisation avec contenu différent donne 409. Une session non détenue ne révèle aucune donnée. Les erreurs 401/403/404/409/422/429/503 sont documentées. Aucun endpoint public d'appel arbitraire à Groq ; génération interne au pool ou script d'authoring adulte.

V0.1 peut n'implémenter que santé, catalogue, invité, progression, session et tentatives, diagnostic simple et bonus N01, G01 et M01. Les routes non implémentées ne doivent pas retourner des succès fictifs. V1.0 exige les routes nécessaires à toutes les fonctionnalités finales.
