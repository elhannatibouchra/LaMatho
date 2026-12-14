# Décisions d’implémentation

1. L’inspection a trouvé uniquement le Pack 6 V3. Le dépôt Git local est créé pour ce projet. Aucun catalogue ancien ni aucune donnée à migrer n’a été identifié.
2. Les scènes, l’avatar et le compagnon emploient des SVG originaux provisoires. Les Packs 1 à 5 restent attendus. Le catalogue regroupe 15 cours. Les 12 entrées `draft` ne peuvent pas démarrer de session.
3. Les exercices de pratique viennent d’un générateur contrôlé ou du pool. Les références du pack restent des fixtures et des exemples pédagogiques. Les défis demandent plusieurs étapes contrôlées à partir du scénario de référence.
4. La démo utilise des comptes fictifs et une instance de boucle locale. Les tests sur appareils physiques et les validations pédagogiques, linguistiques et de confidentialité sont des critères distincts du jalon logiciel.
5. Les rôles d’équipe peuvent travailler sur `feat/worlds`, `feat/content`, `feat/tutor` et `feat/backend` depuis le jalon initial avec DB et ports distincts. Publication et accès restent des choix de l’équipe.
