# Intégration des packs suivants

## Convention de ressources
Les futurs packs se placent dans des dossiers `lamatho_pack1`, etc. Les manifests déclarent version, type, chemin relatif, licence/provenance, dépendances et statut. Les futurs packs ne doivent pas modifier le code existant à l'insu de Codex. L'intégrateur importe dans les répertoires finaux seulement après validation. Pour les ressources visuelles, privilégier SVG original, viewBox cohérente, transparence pour personnages, PNG si nécessaire ; pas de scripts, liens distants, polices non autorisées. Fournir IDs stables, alt trilingue et emplacement par monde.

- Graphismes : `assets/worlds/{numeria,geometria,matheoria}/`, `assets/shared/` ; configs de scène avec coordonnées normalisées à convertir dans le moteur commun.
- Personnages : `assets/avatars/`, `assets/companions/`, expressions et accessoires par ID ; droits originaux/documentés.
- Pédagogie : `content/courses/N01.json` etc., un fichier par cours, schéma commun ; réponses privées hors public.
- Langues : `locales/{fr,en,ar}/ui.json`, clés identiques ; contenu de cours trilingue dans fichiers de cours.
- IA : `prompts/`, `diagnostics/`, `fixtures/`, jamais de données d'enfant réelles ni clé.

## Git et travail à quatre
Un agent principal initialise Git, verrouille les contrats et livre V0.1. Ensuite branches distinctes `feat/worlds`, `feat/content`, `feat/tutor`, `feat/backend` ; pas d'édition concurrente des mêmes fichiers structurants. Pull requests, revue et tests avant fusion. Un compte et accès autorisé par membre ; pas de partage de clé Groq. Conserver des tags stables et worktrees séparés (DB/ports séparés). `.gitignore` exclut `.env`, DB, logs, node_modules, .venv, caches. Ne pas pousser de dépôt public contenant des données, secrets ou contenus non autorisés. Aucun achat.

## Critères de réception
1. Schémas et données valides, IDs uniques, dépendances sans cycle, langues présentes.
2. Tests mathématiques exacts et tests de cohérence des questions (pas seulement schéma).
3. UI responsive et navigation clavier/tactile, RTL réel, textes lisibles.
4. Correction serveur, tentative idempotente, absence de fuite des réponses avant correction.
5. Mode local sans appels externes, mode Groq adulte correctement étiqueté et testé si clé disponible.
6. Après chaque jalon : README avec commandes réelles, PROGRESS.md, liste des tests exécutés/non exécutés et limites.

## Consommation du quota
Préférer un moteur commun, des tests paramétrés, des modifications ciblées, des scripts répétitifs et des documents spécialisés. Ne pas réanalyser systématiquement toute la spécification ; consulter les sections pertinentes. High initial, Medium pour tâches courantes, Extra High si analyse critique justifiée (choix utilisateur, non automatisé). Aucun budget de quota garanti. Les 12 cours restants seront préparés hors Codex ; ne pas générer inutilement les mêmes contenus pendant V0.1.
