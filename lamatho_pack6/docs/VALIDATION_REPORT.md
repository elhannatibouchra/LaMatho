# Rapport de validation — Pack 6 v0.3.0
Contrôles hors ligne sur les ressources, le 4 décembre 2026.

`python scripts/validate_resources.py` : 3 mondes (5/5/5), 15 entrées catalogue, 3 cours de référence N01/G01/M01, 60 exercices (N01 : 27 pratique + 1 bonus ; G01 : 15 + 1 ; M01 : 15 + 1), 15 opérations API.

`python -m unittest discover -s tests -v` : 11 tests. Catalogue et références ; présence des 3 cours initiaux ; traduction manquante rejetée ; niveau invalide ; réponse choix invalide ; absence de solutions dans schéma public ; chiffres non ASCII rejetés ; réponses numériques fausses rejetées ; unité incompatible rejetée ; comparaison erronée rejetée ; 3 niveaux d'au moins 5 exercices et bonus. Validation exacte des paramètres de composition, position, comparaison, périmètre et conversions entières, référentiel du carré. Lecture de nombres : contrôle numérique et concordance textuelle, pas preuve linguistique automatique.

Limites : aucune application, aucun test Groq réel, aucun test navigateur/voix, aucune vérification officielle du programme marocain ni validation par enseignant/traducteur. Les références ne sont pas des exercices générés par Groq et ne remplacent pas la génération dynamique. Les tests portent sur les fixtures et les références OpenAPI, pas sur la conformité intégrale ni la sécurité de l'API en exécution. Les 12 autres cours restent des entrées draft ; illustrations et contenus visuels, activités interactives et traductions UI à produire. Les règles et contrats doivent être implémentés et testés par Codex.
