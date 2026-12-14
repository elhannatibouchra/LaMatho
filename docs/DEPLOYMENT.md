# Déploiement de la démo privée LaMatho

## Architecture

En développement, les scripts Windows continuent d’utiliser React, FastAPI et SQLite. `DATABASE_URL` est vide par défaut. Le fichier local `backend/.env` et les bases SQLite restent sur le poste.

En ligne, un seul service web Render Free construit le frontend avec Node.js 24, puis exécute FastAPI avec Python 3.12 sous Linux. FastAPI sert le jeu, ses ressources compilées, les liens directs de React et les routes `/api/v1` sur la même origine HTTPS. Neon héberge PostgreSQL 17. Les comptes, les sessions, les XP, les récompenses, la progression, les exercices validés, les caches pédagogiques et les compteurs Groq sont stockés dans PostgreSQL. Le dépôt privé fournit exclusivement le code et les ressources du jeu. [FastAPI sur Render](https://render.com/docs/deploy-fastapi) · [Services web Render et TLS](https://render.com/docs/web-services)

Au démarrage, FastAPI vérifie la connexion PostgreSQL et applique les migrations numérotées de `backend/migrations/postgresql/` dans une transaction. La table `lamatho_schema_version` enregistre les versions appliquées. Un verrou PostgreSQL sérialise les écritures et les migrations entre instances. Le pool utilise jusqu’à quatre connexions par processus, ouvertes à la demande. En cas d’échec de connexion ou de migration au démarrage, le service reste indisponible. Une panne de connexion en cours de fonctionnement renvoie `503` sur les routes API autorisées. SQLite reste réservé au mode local.

`GET /healthz` et `HEAD /healthz` servent de vérification de vie à Render. Ils retournent un `200` vide après le démarrage de l’application et évitent de réveiller Neon. `/api/v1/health` reste réservé à l’équipe et passe par PostgreSQL.

## Préparer Neon lors de l’ouverture de la démo

1. Choisir le plan **Free**. Créer un projet dédié à la démo, de préférence dans la région AWS Europe (Frankfurt), avec PostgreSQL 17.
2. Créer une base vide `lamatho_demo` et choisir son rôle propriétaire. Ce rôle doit pouvoir créer les tables et index du schéma `public` pour que les migrations puissent s’exécuter.
3. Dans **Connect**, sélectionner cette base et ce rôle. Désactiver **Connection pooling** pour copier l’URL **Direct**. Conserver `sslmode=require` et `channel_binding=require` sur l’URL fournie par Neon. Stocker l’URL uniquement dans le gestionnaire de secrets de l’équipe et dans la variable `DATABASE_URL` de Render.
4. Laisser l’application créer les tables. Utiliser uniquement des identités et des réponses fictives pour la démo. Les sauvegardes SQLite locales restent sur le poste.

[Connexions Neon](https://neon.com/docs/connect/connect-from-any-app) · [Régions Neon](https://neon.com/docs/introduction/regions)

## Configurer Render lors de l’ouverture de la démo

Dans **New → Blueprint**, autoriser Render à lire le dépôt privé `zaidtamsamani-bit/LaMAtho`. Sélectionner `main` et `render.yaml` à la racine. Le Blueprint définit les paramètres ci-dessous. En création manuelle, utiliser les mêmes valeurs.

| Paramètre | Valeur |
| --- | --- |
| Type et offre | Web Service, **Free** |
| Nom | `lamatho-demo` ou un nom disponible |
| Région | Frankfurt |
| Branche | `main` |
| Runtime et contexte Docker | Docker, racine du dépôt |
| Dockerfile | `./Dockerfile` |
| Commande Docker personnalisée | Champ vide, utilise le `CMD` du Dockerfile |
| Contrôle de santé | `/healthz` |
| Déploiement automatique | Off |
| Disque, base ou service supplémentaire sur Render | Aucun |

Le Blueprint demande les deux secrets indispensables. La première publication ne doit être lancée qu’une fois ces deux valeurs renseignées. Render redirige les requêtes HTTP vers HTTPS et termine TLS avant de transmettre à FastAPI. [Référence du Blueprint](https://render.com/docs/blueprint-spec) · [Services web Render](https://render.com/docs/web-services)

| Variable | Configuration |
| --- | --- |
| `DATABASE_URL` | Secret. URL PostgreSQL directe de la base de démo avec TLS. |
| `LAMATHO_TEAM_ACCESS` | Secret. Objet JSON sur une ligne associant quatre identifiants distincts à leurs empreintes SHA-256. |
| `LAMATHO_ENV` | `cloud` |
| `LAMATHO_PACK3_DEMO` | `1`, ouvre les sept cours existants en démo. Les parcours en brouillon gardent leur statut éditorial. |
| `LAMATHO_MODE` | `local_demo` au premier démarrage. Passer à `adult_demo` uniquement pour un essai de l’équipe avec des données fictives. |
| `LAMATHO_ALLOW_GROQ` | `0` au premier démarrage, `1` pour autoriser Groq pendant l’essai adulte. |
| `GROQ_API_KEY` | Secret facultatif. À ajouter côté serveur dans Render au moment d’activer Groq. |
| `GROQ_MODEL` | `openai/gpt-oss-20b` |
| `LAMATHO_GROQ_DAILY_LIMIT` | `200` appels maximum par jour UTC. |
| `LAMATHO_GROQ_DAILY_TOKEN_LIMIT` | `180000` tokens maximum dans le budget interne journalier UTC. |
| `LAMATHO_GROQ_MINUTE_LIMIT`, `LAMATHO_GROQ_MINUTE_TOKEN_LIMIT` | Valeurs par défaut `30` et `8000`. Des valeurs plus basses peuvent être fixées selon les limites du fournisseur. |
| `LAMATHO_ORIGINS` | Facultatif sur Render. L’origine autorisée reprend par défaut `RENDER_EXTERNAL_URL`. En cas de domaine personnalisé, indiquer les origines HTTPS exactes, séparées par des virgules. |
| `PORT`, `RENDER_EXTERNAL_URL` | Variables fournies par Render. |

Garder `LAMATHO_DB` et `LAMATHO_GROQ_BUDGET_DB` absentes dans Render. Le cloud accepte les deux modes de démonstration et applique le modèle indiqué ci-dessus pour Groq. Les plafonds applicatifs s’appliquent à l’ensemble de l’équipe et persistent après redémarrage. Le budget réserve une estimation avant appel, puis utilise les métriques du fournisseur quand elles sont disponibles. Le moteur et les validateurs existants se chargent de la provenance des contenus et du secours algorithmique. L’activation de Groq doit rester limitée aux adultes de l’équipe utilisant des données fictives. [Variables par défaut de Render](https://render.com/docs/environment-variables)

### Compiler et démarrer

Le `Dockerfile` exécute ces commandes depuis la racine du projet dans les étapes de construction appropriées.

```sh
npm ci --prefix frontend --no-audit --no-fund
npm run build --prefix frontend
pip install --no-cache-dir -r backend/requirements.txt
```

Le conteneur final démarre en utilisateur système sans droits administrateur avec la commande suivante.

```sh
exec python -m uvicorn backend.app.main:app --host 0.0.0.0 --port "${PORT:-8000}" --no-access-log --limit-concurrency 48 --timeout-keep-alive 5
```

Le build n’utilise aucune variable de connexion ou clé API. `.dockerignore` sélectionne le code et les ressources nécessaires. Le conteneur final contient le backend, les migrations, les contenus pédagogiques et le React compilé. Pour construire l’image sur un poste équipé de Docker, exécuter `docker build -t lamatho:local .`.

## Accès aux quatre membres

Dans un terminal privé, à la racine du projet, utiliser quatre identifiants d’équipe sans prénom ou adresse électronique.

```sh
python -m backend.app.team membre1 membre2 membre3 membre4
```

Le terminal affiche quatre jetons aléatoires individuels. Remettre chaque identifiant et son jeton à son titulaire via un canal privé. Coller uniquement l’objet JSON d’empreintes dans `LAMATHO_TEAM_ACCESS`. En cas de perte d’un jeton, remplacer son empreinte par une empreinte nouvelle et transmettre le jeton correspondant. Le service invalide les sessions de jeu associées à l’ancien jeton.

À l’ouverture de l’URL HTTPS, le navigateur commence par afficher sa boîte d’identification. Le membre peut ensuite créer son propre compte de jeu fictif. Le serveur exige l’identification d’équipe pour toutes les pages, ressources et API du jeu. `/healthz` garde uniquement son état anonyme. Le schéma OpenAPI et le service worker de la démo sont désactivés en cloud. Les réponses protégées interdisent leur mise en cache. Sur un poste partagé, fermer la session du jeu et la fenêtre privée pour effacer aussi l’authentification mémorisée par le navigateur.

Le cookie de jeu utilise `Secure`, `HttpOnly` et `SameSite=Lax`. La session associe le membre d’équipe à un jeton de jeu enregistré sous forme d’empreinte. Les écritures API contrôlent strictement l’origine HTTPS et limitent la taille du corps. Le serveur limite à 300 requêtes API par membre et par fenêtre de cinq minutes, en complément des plafonds d’inscription et de connexion. Ce compteur est partagé via PostgreSQL. Le serveur rejette les accès sans jeton valide avant tout accès à la base.

## Mettre à jour et restaurer

1. Avant de modifier le schéma, sauvegarder la base, noter le commit déployé et vérifier la restauration sur une base vide. Numéroter les migrations supplémentaires dans l’ordre sans réécrire les migrations déjà appliquées.
2. Après vérification de `main`, choisir **Manual Deploy → Deploy a specific commit** dans Render et sélectionner le SHA testé. Vérifier `/healthz`, le refus d’accès hors équipe, puis un essai authentifié incluant la reprise d’un compte fictif et de sa progression.
3. Pour rétablir une version compatible avec le schéma courant, redéployer son commit. Si le schéma est incompatible, suspendre les écritures, restaurer la sauvegarde correspondant à l’ancienne version dans une **nouvelle base vide**, mettre à jour `DATABASE_URL`, puis redéployer le commit correspondant. Garder l’ancienne base jusqu’à validation. Une restauration reprend l’état à la date de sauvegarde.

Pour sauvegarder, renseigner `PGHOST`, `PGPORT`, `PGDATABASE` et `PGUSER` avec les paramètres de connexion directe, puis `PGSSLMODE=require` et `PGCHANNELBINDING=require`. Le client PostgreSQL demande le mot de passe de manière interactive. Les archives doivent rester dans un emplacement privé exclu de Git. Un client PostgreSQL 17 convient à une base PostgreSQL 17.

```sh
pg_dump -W --format=custom --no-owner --no-acl --file=lamatho-demo.dump
pg_restore --list lamatho-demo.dump
```

Pour restaurer, renseigner les mêmes variables pour la **base vide de destination** avant d’exécuter les commandes suivantes. Vérifier ensuite au démarrage de LaMatho que la version du schéma et les données fictives attendues correspondent.

```sh
pg_restore -W --dbname="$PGDATABASE" --no-owner --no-acl --exit-on-error --single-transaction lamatho-demo.dump
psql -W -c 'SELECT version, applied_at FROM lamatho_schema_version ORDER BY version;'
```

Le rapport agrégé des compteurs Groq est disponible côté opérateur via `python -m backend.app.groq_metrics` dans un environnement autorisé et configuré. Il utilise une transaction PostgreSQL en lecture seule. [Déploiements manuels Render](https://render.com/docs/deploys) · [Sauvegardes avec `pg_dump`](https://www.postgresql.org/docs/17/app-pgdump.html) · [Restauration avec `pg_restore`](https://www.postgresql.org/docs/17/app-pgrestore.html)

## Limites du gratuit et objectif de 0 DH

- **Render Free**. Le service s’endort après 15 minutes sans trafic, se réveille en environ une minute et utilise un disque éphémère. Les 750 heures d’instance gratuites par mois sont partagées dans l’espace de travail. Le trafic sortant et les minutes de compilation ont leurs propres quotas. Garder l’espace de travail sans moyen de paiement pour que les dépassements de ces quotas suspendent le service ou les nouvelles compilations au lieu de générer des frais. [Render Free](https://render.com/docs/free)
- **Neon Free**. Allocation de 1 Go de stockage, 100 heures de CU et 5 Go de transfert public par projet, selon les modalités du plan. Le calcul s’endort après cinq minutes d’inactivité. La fenêtre de restauration instantanée est de six heures, dans la limite de 1 Go de modifications par projet. Prévoir une sauvegarde indépendante avant les changements et laisser les deux services se mettre en veille. [Offres Neon](https://neon.com/docs/introduction/plans)
- **Groq**. Les limites du compte fournisseur peuvent intervenir avant les plafonds internes. Le modèle, les deux plafonds quotidiens, la validation et le secours local sont conservés. Garder l’offre gratuite du fournisseur.

## Vérifications

La validation de cette préparation est locale et utilise uniquement des données fictives. Les appels Groq sont désactivés ou simulés selon la suite.

| Test | Résultat |
| --- | --- |
| SQLite sous Windows, ressources et suite Python | 11 tests du Pack 6, validation des ressources et 96 tests backend réussis. |
| React et navigation | Compilation réussie, 23 tests Vitest et 9 tests Playwright réussis sur Chrome et Edge. Les scénarios couvraient les sept cours Premium et l’arabe RTL. |
| PostgreSQL 17.12 avec TLS, sur Docker local | 4 tests d’intégration réussis. Les sept cours ont été résolus au premier niveau, N01 aux trois niveaux avec son bonus. Persistance après redémarrage des comptes, sessions, XP, récompenses, progression, exercices validés et compteurs. Contrôle des écritures concurrentes, de la déduplication et de l’annulation de transaction. Groq simulé pour les exercices et les compteurs. |
| Service Linux compilé | Image construite avec Node.js 24.23.0 et Python 3.12.16. Pages React, ressources WebP, routes API et contrôle d’accès vérifiés. Refus du démarrage sans PostgreSQL configuré et `503` contrôlé lors de l’arrêt de la base. Un compte et sa session ont été récupérés après redémarrage, puis après restauration dans une autre base via `pg_dump` et `pg_restore`. |

Pour exécuter à nouveau la suite PostgreSQL, utiliser une instance de test jetable sur l’interface loopback. Créer une base de contrôle nommée `lamatho_test` et fournir sa chaîne de connexion à `LAMATHO_TEST_POSTGRES_URL`. Le rôle fictif doit pouvoir créer et supprimer les bases de test isolées que la suite génère. Avec `LAMATHO_PACK3_DEMO=1`, lancer `python -m pytest backend/tests/test_postgres.py -q`. Sans cette URL, la suite SQLite ignore ces tests PostgreSQL.

Lors de la première ouverture autorisée, valider le Blueprint dans Render, l’URL et les permissions Neon, le réveil à froid, l’HTTPS et les cookies dans le navigateur, la reprise du compte fictif après un redéploiement, ainsi que la restauration sur une base Neon de test. Une fois Groq ajouté par l’équipe, tester une intervention avec une situation fictive et vérifier sa provenance.
