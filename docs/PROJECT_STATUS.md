# État de LaMatho V0.2.2

Le 10 décembre 2026, l’équipe a confirmé la réussite de la présentation devant le professeur et le bon fonctionnement de la nouvelle clé Groq.

- Les sept cours Premium N01 à N05, G01 et M01 sont accessibles depuis le lanceur courant. Le moteur conserve les parcours FR, EN et AR RTL.
- Démo adulte sur `http://localhost:8000` avec Groq et `openai/gpt-oss-20b`. Une intervention réelle sur N02 a été validée et affichée avec la mention « Accompagnement Groq vérifié ».
- La reconnaissance vocale indique la capture effective et propose le secours distant après consentement en démo adulte. Les parcours STT ont été testés automatiquement dans Chrome. La transcription au microphone physique reste à confirmer séparément.
- SQLite conserve les données locales. La préparation Render et Neon figure dans le [guide de déploiement](DEPLOYMENT.md). L’essai sur les services hébergés reste à faire.

Pour relancer la démo adulte depuis PowerShell à la racine du projet, exécuter `& '.\Lancer LaMatho.cmd' -AdultDemo`. La clé reste dans la configuration privée du poste.
