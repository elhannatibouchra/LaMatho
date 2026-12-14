# IA, confidentialité et voix

## Modes explicites
- `local_demo` par défaut : exercices de référence + générateur algorithmique, règles de diagnostic locales ; aucun appel externe ; libellé « mode démonstration local ».
- `adult_demo` : test Groq avec adultes et données fictives, uniquement après activation explicite et disponibilité de la clé ; pas d'identité, texte libre ni audio d'enfant transmis.
- `authoring` : génération de contenus génériques par adultes, validation et stockage avant diffusion.
Ne pas activer le traitement distant des données des enfants sans validation des conditions du fournisseur, du cadre applicable et des mesures de confidentialité. Ne pas prétendre que le produit est juridiquement conforme. Le modèle candidat `openai/gpt-oss-20b` et éventuel `openai/gpt-oss-120b` doivent être vérifiés dans la liste accessible au compte Groq avant intégration. Groq n'est pas Grok. Le budget gratuit n'est pas garanti ; ne pas acheter de crédits sans accord.

## Règles du tuteur
Pas de chatbot libre ni conversation ouverte. Le compagnon reçoit des signaux structurés de progression (compétence, erreur, niveau, nombre d'essais) ; il propose une question QCM de diagnostic, un indice, une explication et une activité ciblée. Les textes doivent être adaptés aux 8–10 ans, encourageants sans comparaison ni sanction. Le backend contrôle le choix des actions et l'ordre des étapes ; pas d'appel outil arbitraire par le modèle. Un résultat IA invalide déclenche un fallback, journal technique minimal et compteur d'erreur, sans afficher de secret.

## Sécurité applicative
Pseudonyme non identifiant, hash Argon2id, cookie de session opaque HttpOnly, SameSite, Secure en HTTPS ; expiration, révocation, protection CSRF/Origin des mutations, CORS allowlist si nécessaire, rate limit auth et génération. Les clés et mots de passe ne sont jamais inclus dans les JSON publics, logs, Git ni frontend. `.env.example` ne contient que des valeurs fictives. Valider schémas, longueur, autorisations et propriété des sessions sur chaque requête. Utiliser requêtes SQLite paramétrées. En production HTTPS, même origine frontend/API de préférence. Les ports locaux ne sont pas exposés au réseau public par défaut.

## Voix
Web Speech API via adaptateur unique : détection des capacités, langue fr/ en/ ar, écoute courte déclenchée explicitement, arrêt visible, texte/choix toujours disponibles. La synthèse peut dépendre du navigateur/OS et de services distants ; ne pas promettre traitement local. Mode `local_demo` ne déclenche aucun traitement vocal distant : autoriser seulement voix explicitement localService et reconnaissance explicitement locale si disponibles, sinon texte/choix. Pas d'audio conservé. Démonstration distante réservée aux adultes avec consentement et information claire. Vérifier sur Chrome/Edge/Android/iOS et documenter les limites. Ne pas demander de permission micro au chargement.

## PWA
Service worker cache seulement ressources publiques versionnées (art, fichiers statiques, interface). Ne pas mettre en cache réponses auth/progression/tentatives, secrets ou données d'enfant. Indiquer l'état hors ligne. Le serveur reste source de vérité. La synchronisation sur plusieurs appareils nécessite une instance serveur accessible et un stockage persistant ; localhost ne fonctionne pas avec PC éteint.

V0.1 : proposer une génération Groq réelle pour N01, G01 et M01 en adult_demo si la clé et l’autorisation sont disponibles ; authoring adulte pour approvisionner un pool générique. Aucun texte libre, audio, identité ou historique enfant transmis. Le mode local reste utilisable sans clé et clairement étiqueté. Ne pas afficher les chiffres orientaux dans les sorties générées.
