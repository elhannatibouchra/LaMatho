# LaMatho — Pack 2 Premium Lite (1.0)
Ressources graphiques originales SVG, sans dépendance externe. Pour Master Prompt V3, Pack 6 V3 et Pack 1 Premium Lite. 5 formes, 6 palettes, 3 styles d'yeux, 6 accessoires, 3 compagnons avec 5 expressions, 15 médaillons de récompense. Les SVG statiques sont des exemples ; le module `src/characters.mjs` compose les variantes à la demande. Le CSS propose marche, flottement, parole, joie et repos (animation du sprite entier, pas un rig articulé). Les 3 maquettes visuelles précédentes sont incluses sous `references/` pour guider la refonte, pas pour servir d'écran cliquable.

## Vérification
`node lamatho_pack2/scripts/validate.mjs` depuis LaMatho ; `python lamatho_pack2/scripts/validate.py` pour vérifier XML et fichiers. `preview.html` s'ouvre directement dans un navigateur. `node lamatho_pack2/scripts/generate.mjs` régénère uniquement les exemples de personnages, si nécessaire.

## Intégration
Lire `PROMPT_CODEX.md`, `docs/INTEGRATION.md`, `config/characters.json`, `config/rewards.json`. Le Pack 2 ne remplace ni l'application, ni le Pack 6, ni le backend. Les récompenses restent attribuées exclusivement par le serveur. Les 12 IDs de récompenses futurs sont proposés ; les 3 existants correspondent exactement au Pack 6. Aucune attribution automatique par simple présence de fichier. Les illustrations vectorielles sont volontairement modulaires ; elles ne reproduisent pas pixel par pixel les maquettes détaillées. Les tests sont des tests de ressources, pas des tests d'intégration de LaMatho.
