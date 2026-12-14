# LaMatho

La V0.2.2 propose le parcours Premium et le tutorat guidé dans les sept cours jouables des démonstrations, sous statut de référence. Chaque cours garde ses 3 niveaux et son défi bonus qui débloque un accessoire. [Vérifications](docs/TEST_REPORT.md)

La démo locale Numeria permet de jouer N02 à N05 sous statut de référence. Elle utilise le port 8013 et une base distincte. Tous les cours actifs sont accessibles dès le départ. La réussite d’un niveau ouvre le suivant dans le même cours, et la réussite du niveau 1 ouvre son défi.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\start.ps1 -NumeriaDemo
```

## Jouer sous Windows

Double-cliquer sur **Lancer LaMatho.cmd** et ouvrir [LaMatho](http://localhost:8000). Créer un compte ou se connecter. Le bouton « Mode invité » permet de tester avec une session de démonstration. Au premier accès, choisir la langue, personnaliser l’avatar, choisir le compagnon et jouer au tutoriel. Une reconnexion reprend le parcours enregistré. La progression reste sur ce serveur SQLite.

Dans PowerShell, à la racine du projet, les commandes équivalentes sont les suivantes.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\setup.ps1
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\build.ps1
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\start.ps1
```

Prérequis testés sous Windows 11 avec Python 3.12.6, Node 26.14.0, npm 11.21.3, Chrome et Edge. Pour compiler, utiliser Node compatible Vite 7 (22.12 ou supérieur recommandé). La copie stable déjà compilée a seulement besoin de Python 3.12. Le lanceur installe les dépendances s’il ne trouve aucun environnement virtuel. `-ExecutionPolicy Bypass` s’applique au processus de lancement uniquement.

Pour développer, démarrer le backend puis lancer `npm.cmd --prefix frontend run dev` sur [le port 5173](http://127.0.0.1:5173). Vite transmet l’API au port 8000. Les modifications du backend demandent un redémarrage. Les tests navigateur créent leur propre base et serveur sur 8017.

## Démo stable

Le jalon **v0.1.0** rassemble les cours jouables, le serveur, le frontend compilé et les dépendances Python pour Windows 64 bits. Ouvrir la copie `releases/v0.1.0` et double-cliquer sur son propre **Lancer LaMatho.cmd**. Elle se lance sur [le port 8010](http://127.0.0.1:8010) avec sa base `backend/stable.sqlite3`. Le dossier courant de développement utilise le port 8000 et sa propre base. L’archive `releases/LaMatho-v0.1.0.zip` contient une copie transportable. La première installation depuis cette archive utilise les paquets Python fournis et un Python 3.12 déjà installé.

## Modes et contenu

- `local_demo` génère les exercices localement et s’affiche par défaut. Les références privées du Pack 6 servent à vérifier les ressources et à enseigner via les exemples guidés du cours.
- `adult_demo` permet la génération distante d’exercices et de plans pédagogiques avec des adultes et des données fictives lorsque la clé, le modèle et l’activation explicite sont configurés sur le serveur. L’interface indique la provenance de l’exercice et du compagnon.
- `authoring` sert les exercices et plans génériques déjà validés. Un adulte peut les préparer via l’outil CLI, sans envoyer les réponses ni l’historique des élèves. [Comportement IA et procédure privée](docs/AI_BEHAVIOR.md)

La voix dépend des capacités du navigateur et des langues installées. Le mode local exige une voix ou une reconnaissance explicitement locale. Les réponses textuelles et les choix restent disponibles. La PWA conserve ses éléments publics. Le serveur est nécessaire pour démarrer un exercice et enregistrer une réponse.

Dans le cours, l’exercice ou le bilan, clique sur **Compagnon**. Demande une autre explication ou ouvre **Autres demandes** pour obtenir un nouvel exemple, une question ou un résumé. En démo adulte fictive, le badge dans la bulle distingue la sélection de Groq et l’aide locale. Une question d’entraînement ne change pas le score.

## Vérifier et poursuivre

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\test.ps1 -Browser
```

Omettre `-Browser` pour les suites hors navigateur. Les rapports, modèles et procédures sont dans [docs](docs/). Consulter [le cahier des charges](docs/SPECIFICATION.md), [le suivi](docs/PROGRESS.md) et [le rapport des tests](docs/TEST_REPORT.md). Les Packs 1 et 2 Premium Lite fournissent l’art actuel. Les Packs 3 à 5 pourront compléter la pédagogie et les traductions selon les conventions du [Pack 6](lamatho_pack6/docs/INTEGRATION.md).
