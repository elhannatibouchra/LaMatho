# LaMatho V0.3.0 sous Windows

Ouvrir [LaMatho sur ce PC](http://localhost:8000/). Choisir **Mode invité** ou **Se connecter** avec le formulaire habituel. Dans un cours, ouvrir le compagnon et cliquer sur **Voir un exemple**.

## Démarrage et récupération

La tâche `LaMatho-8000` lance FastAPI et Uvicorn avec `pythonw.exe` à l’ouverture de la session Windows. Uvicorn écoute sur `127.0.0.1:8000` et accepte uniquement les noms d’hôte `localhost` et `127.0.0.1`. Le verrou du lanceur et le réglage Windows `IgnoreNew` empêchent les instances en double. La tâche prévoit cinq relances après échec et un déclencheur chaque minute qui reprend également après un arrêt forcé. L’ancienne tâche `LaMatho-8047` reste désactivée.

Depuis la racine du projet, utiliser PowerShell.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\windows-server.ps1 Install
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\windows-server.ps1 Start
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\windows-server.ps1 Stop
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\windows-server.ps1 Restart
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\windows-server.ps1 Status
.\.venv\Scripts\python.exe -B scripts\windows_server_check.py --groq
```

`Stop` suspend aussi la relance automatique jusqu’au prochain `Start` ou `Restart`. Le vérificateur contrôle le catalogue, la compilation servie et les compteurs de génération. Il ne déclenche aucun appel Groq. Le journal `.cache/windows-server/server.log` est limité à 1 Mio par fichier avec trois rotations. Il indique le modèle, la validation des lots et les catégories d’erreurs du fournisseur.

## Compagnon et confidentialité

Les conditions GroqCloud réservent l’accès au service aux personnes de 18 ans et plus. La tâche utilise Groq comme fournisseur de contenus génériques validés, en dehors des requêtes des joueurs. Les invités et les comptes ordinaires bénéficient des mêmes ressources via l’interface native. [Groq Services Agreement, section 2](https://console.groq.com/docs/legal/services-agreement#2-age-requirement).

Le serveur actualise quotidiennement les choix pédagogiques à partir des titres publics des cours. Il renouvelle les lots d’exercices par créneaux de 30 minutes à partir des paramètres mathématiques du programme. Les réponses de Groq sont structurées et validées avant mise en cache. Le compagnon applique ces choix aux méthodes, représentations et exemples disponibles localement. Les diagnostics individuels, les questions libres, la voix, les réponses, la correction, les XP et la progression restent traités localement. Les opérations sans contenu partagé disponible utilisent le moteur local. Les limites internes restent à 200 appels et 180 000 tokens par jour au maximum, avec la prise en compte des limites renvoyées par le fournisseur.

La clé reste dans `backend/.env`. La base active `.cache/agent-validation-v030/final/local.sqlite3` conserve les comptes habituels de cette instance, les sessions et la progression. Les anciennes bases restent à leur emplacement. La base dédiée à l’ancienne démo conserve son rôle de registre du quota Groq. Le lanceur du port 8000 ne consulte pas le fichier des identifiants de cette démo.

## Vérifications

Chrome a affiché un exemple de N02 en quatre étapes en mode invité et un exemple de M01 avec un compte ordinaire fictif. Les deux réponses ont porté la provenance `groq_validated` dans l’API après lecture des ressources communes. Le premier rafraîchissement a enregistré quatre appels réels HTTP 200 et 2 946 tokens. Trois appels ont renseigné les 15 cours pour le compagnon et un appel a fourni 10 exercices validés. Les deux parcours Chrome ont réutilisé le cache commun sans nouvel appel.

Le catalogue et les 45 niveaux pédagogiques ont répondu via le serveur. Le contrôle des hôtes et des origines a rejeté les valeurs externes. Le second essai d’arrêt forcé a rétabli HTTP en 18 secondes avec un nouveau processus. Le déclencheur de connexion est actif dans le Planificateur. La recette de récupération s’est déroulée sans redémarrage complet de Windows.
