# LaMatho — Pack 6 v3 : fondations techniques
Version 0.3.0 — 4 décembre 2026. Remplace entièrement le Pack 6 précédent.

Ce pack fournit le Master Prompt complet révisé, le catalogue de 15 cours, les références trilingues N01/G01/M01 (3 niveaux par cours, 3 bonus au total), les contrats, schémas et tests. Ce n’est pas une application exécutable. Les 12 autres cours restent à produire. Les exercices de référence sont des fixtures de test/secours ; les exercices de production sont renouvelés par IA dans les modes autorisés et contrôlés avant diffusion.

## Windows
Conserver une sauvegarde de l’ancien pack hors du dossier de travail et copier le nouveau dossier lamatho_pack6 à la racine de LaMatho. Si Codex a déjà développé des fichiers, ne supprimer ni frontend, ni backend, ni Git : lui demander une migration selon docs/DECISIONS.md. Coller PROMPT_CODEX.md dans Codex ; il doit lire MASTER_PROMPT.md intégralement, le copier vers docs/SPECIFICATION.md et l’exécuter.

Tests hors ligne : depuis LaMatho, `python -m unittest discover -s lamatho_pack6/tests -v` (jsonschema requis, environnement virtuel recommandé). Lire docs/VALIDATION_REPORT.md pour les limites.

Les contrats sont proposés, pas une API implémentée. Les illustrations finales, les contenus restants, la voix et Groq seront intégrés au développement. Aucun secret ni clé API ne figure dans ce pack.
