# V0.3.0 · Recette vocale et graphique de l’étape 3C

La [prévisualisation des 7 cours](http://localhost:8033/) tourne en `local_demo` sur une base SQLite dédiée. La [comparaison vocale](http://localhost:8034/) sert uniquement des extraits fictifs, depuis un serveur distinct limité à la boucle locale. Les WAV et les modèles d’essai sont dans `.cache/v030-3c-tts/`. Le moteur de synthèse de LaMatho n’a pas été remplacé.

## Voix actuelle

L’audit a observé les arguments envoyés au vrai `speechSynthesis.speak()` de Chrome, dans la narration de N02, G01 et M01 et dans les interventions de leur compagnon local. Les 18 lectures contrôlées couvrent les 3 langues, les 3 profils et les 2 contextes. Les valeurs ci-dessous ont été observées dans chaque contexte.

| Langue | Voix locale choisie sur ce PC | Chaleureux débit / hauteur | Enjoué débit / hauteur | Posé débit / hauteur |
| --- | --- | ---: | ---: | ---: |
| FR | Microsoft Hortense, France | 0,92 / 1,06 | 0,99 / 1,12 | 0,83 / 1,01 |
| EN | Microsoft George, Royaume-Uni | 0,94 / 1,05 | 1,00 / 1,11 | 0,85 / 1,00 |
| AR | Microsoft Naayf, Arabie saoudite | 0,89 / 1,04 | 0,96 / 1,09 | 0,81 / 1,00 |

Pour une langue donnée, les profils gardent le même timbre système. Le débit et la hauteur sont bien transmis, mais la voix installée reste responsable de l’intonation, du rythme fin et de la prononciation. L’API du navigateur ne fournit pas de commande standard pour interpréter une émotion ou une intention de jeu. Le rendu audio, les voix disponibles et le traitement de la ponctuation peuvent varier d’un appareil à l’autre. [Web Speech sur MDN](https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesisUtterance)

## Pistes comparées

| Solution | Langues et environnement | Licence et poids | Résultat pour LaMatho |
| --- | --- | --- | --- |
| Web Speech | FR, EN et AR sur le Chrome de ce poste Windows. Aucun Python requis. | Voix fournies par le système ou le navigateur. Aucun modèle embarqué dans LaMatho. | Conserve la disponibilité actuelle, les événements de lecture et le secours local. Faible contrôle de l’interprétation. [API](https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesisUtterance) |
| Piper 1.4.2 | FR, EN et AR synthétisés ici sous Windows x64, Python 3.12.6 et ONNX Runtime CPU. Des roues Linux existent aussi. | Moteur GPL-3.0, modèles distincts. Roue Windows de 13,8 Mo pour cette version, environ 154,9 Mo au total pour les trois modèles choisis. | Léger et rapide sur ce PC. Le modèle et la ponctuation déterminent une grande partie du style. Les conditions de chaque voix doivent être vérifiées avant diffusion. [Moteur](https://github.com/OHF-Voice/piper1-gpl) · [Roue Python](https://pypi.org/project/piper-tts/1.4.2/) · [Licences des voix](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/LICENSING.md) |
| KittenTTS 2 Pico | FR et EN. L’arabe ne figure pas dans la gamme Pico/Nano. Compatibilité de l’inférence ONNX sous Windows envisageable, à tester sur Python 3.12 avec le frontal linguistique. | Apache 2.0. Environ 4 Mo par langue en INT4, 8 Mo en INT8. Le paquet Python général déclare aussi des dépendances PyTorch. | Bon candidat à un essai léger FR/EN si le chemin ONNX peut être installé seul. Les profils de voix existent, la prononciation des nombres reste à éprouver. [Modèle Pico](https://huggingface.co/KittenML/kitten-tts-2-pico) · [Dépendances](https://github.com/KittenML/KittenTTS/blob/main/pyproject.toml) |
| Kokoro-82M | FR et EN. L’arabe est absent des langues publiées. Python utilise PyTorch et un frontal phonétique selon la langue. Windows et Python 3.12 restent à éprouver ici. | Apache 2.0. Poids de référence d’environ 327 Mo. | À comparer à l’écoute si FR/EN suffisent pour une expérimentation séparée. Plus lourd que Piper et Kitten Pico. [Modèle](https://huggingface.co/hexgrad/Kokoro-82M) · [Fichiers](https://huggingface.co/hexgrad/Kokoro-82M/tree/main) |
| Chatterbox Multilingual V3 | FR, EN et AR. L’éditeur documente un environnement Debian avec Python 3.11. Le projet déclare Python ≥3.10 et des dépendances PyTorch, sans essai Windows ici. | MIT. Les poids multilingues V3 et ceux du vocodeur totalisent environ 3,2 Go à eux seuls. | Le réglage d’expressivité en fait une piste pour une voix de personnage originale. À étudier pour fabriquer des clips hors ligne sur une machine adaptée. [Moteur et démos de l’éditeur](https://github.com/resemble-ai/chatterbox) · [Poids](https://huggingface.co/ResembleAI/chatterbox/tree/main) |
| Meta MMS Arabic | AR. Python et Transformers/PyTorch selon la fiche. Windows et Python 3.12 restent à éprouver ici. | CC BY-NC 4.0. 36,3 millions de paramètres FP32, soit environ 145 Mo de poids. | Piste supplémentaire pour comparer la prononciation en arabe dans un usage compatible avec sa licence. [Fiche du modèle](https://huggingface.co/facebook/mms-tts-ara) |

### Échantillons Piper générés sur CPU

Le lecteur compare deux passages identiques par langue, l’addition avec retenue `27 + 15 = 42` et une question du compagnon sur le périmètre du carré. Les modèles ont été téléchargés depuis le tag `v1.0.0` du catalogue Piper puis ont produit du WAV PCM mono localement. L’arabe du test est vocalisé dans le texte de référence et le diacritiseur supplémentaire a été désactivé. L’interface fait entendre les trois profils Web Speech du code actuel et un rendu Piper par passage. Avec un appareil audio, privilégier l’écoute comparative à volume comparable et noter la clarté des nombres, la chaleur, l’expressivité et la fatigue à l’écoute.

| Modèle | Taille | Chargement | Génération des 2 clips | Durée des 2 clips | Corpus et points à écouter |
| --- | ---: | ---: | ---: | ---: | --- |
| `fr_FR-siwis-low` | 28,13 Mo | 0,63 s | 2,86 s / 0,45 s | 14,29 s / 10,35 s | Corpus SIWIS CC BY 4.0. Ce modèle prévient que la marque phonétique du tilde nasal manque dans cette combinaison avec eSpeak. Écouter les voyelles nasales avant toute adoption. [Fiche SIWIS](https://huggingface.co/rhasspy/piper-voices/blob/main/fr/fr_FR/siwis/low/MODEL_CARD) |
| `en_US-ljspeech-medium` | 63,53 Mo | 0,87 s | 0,92 s / 0,76 s | 12,16 s / 11,09 s | Corpus LJ Speech, domaine public d’après la fiche. Accent américain, alors que la référence Windows est britannique. [Fiche LJ Speech](https://huggingface.co/rhasspy/piper-voices/blob/main/en/en_US/ljspeech/medium/MODEL_CARD) |
| `ar_JO-kareem-low` | 63,20 Mo | 1,02 s | 2,37 s / 1,79 s | 21,68 s / 16,32 s | Voix jordanienne. La fiche renvoie au corpus sans expliciter ses droits et mentionne un entraînement à partir de Lessac. Extrait d’évaluation locale uniquement. [Fiche Kareem](https://huggingface.co/rhasspy/piper-voices/blob/main/ar/ar_JO/kareem/low/MODEL_CARD) · [Conditions des corpus Piper](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/LICENSING.md) |

Les temps mesurent le chargement et la génération de clips sur le PC de travail. La synthèse a pris environ 0,04 à 0,20 seconde par seconde d’audio. Ces mesures ne sont ni un test de charge ni une preuve de qualité vocale. Le lecteur a décodé et lu les 6 WAV sans requête externe. La validation du ton et de la prononciation reste humaine.

### Suite après écoute

Pour un hébergement gratuit, l’option la plus légère à vérifier d’abord est de générer hors ligne les narrations fixes approuvées, de les répartir par étape pédagogique et de servir uniquement les fichiers audio. Le lecteur pourrait garder ses événements de début, pause, reprise et fin pour synchroniser les animations. La synthèse du navigateur peut continuer à lire le texte dynamique du compagnon tant qu’une autre solution locale n’est pas validée. Un Piper dynamique côté serveur demanderait un essai Linux avec la mémoire, les démarrages à froid et plusieurs requêtes en parallèle. Les 512 Mo annoncés par Render Free ne permettent pas de conclure à partir de ce test Windows. Aucun fournisseur n’a reçu de données utilisateur pendant l’essai. [Tarifs Render](https://render.com/pricing) · [Limites du service gratuit](https://render.com/docs/free)

## Audit graphique

Comparaison réelle par Chrome sur les 7 cours, avec une fenêtre PC de `1280 × 800` à DPR 1 et un smartphone émulé de `360 × 780` à DPR 2,625, en arabe RTL. Le coefficient d’affichage ci-dessous est le maximum calculé en pixels physiques avant recadrage. Une valeur supérieure à 1 indique qu’une dimension affichée dépasse la résolution native. Les dimensions d’affichage sont les boîtes CSS mesurées. La comparaison couvre les entrées Cours/Exercices, les bandeaux, les leçons et les exercices en jeu. Les captures et mesures brutes sont dans `.cache/v030-3c-*`.

| Usage et source | Boîte PC avant → après | Coeff. PC max | Boîte mobile avant → après | Coeff. mobile max | Recadrage et netteté |
| --- | --- | --- | --- | --- | --- |
| Décor des cartes Cours/Exercices, vignette → calques | 611 × 144 → 611 × 144 | 1,20 → 0,25 | 340 × 144 → 340 × 144 | 1,75 → 0,53 | Recadrage centré sur le secteur du cours, même taille de carte. |
| Bandeau, vignette → calques | 1246 × 98–141 → identique | 2,44 → 0,52 | 344 × 84–142 → identique | 1,77 → 0,52 | Recadrage horizontal au format bandeau, voile orienté selon LTR/RTL. |
| Plateau de cours, vignette → calques | 1246 × 442–746 → 1244 × 352 | 2,44 → 0,52 | 344 × 491–735 → 342 × 227 | 5,36 → 0,83 | Décor borné et fondu dans la couleur du monde. Les sous-titres et l’ouverture du compagnon peuvent agrandir le panneau sans agrandir le décor. |
| Décor d’exercice, calques natifs | 1242 × 585–681 → identique | 0,95 → 0,95 | 340 × 573–706 → 340 × 227 | 2,57 → 0,83 | Le recadrage conserve le ratio 2400:720, là où le panorama était étiré sur la boîte. En portrait, fondu sous la zone haute. |
| Bâtiment de l’exercice, sprite 320 × 320 | 380–443 × 380–443 → 272 × 272 | 1,38 → 0,85 | 340 × 372–459 → 112 × 112 | 3,76 → 0,92 | Sprite carré ramené à une taille adaptée, sans redimensionnement du fichier. |
| Bâtiment du bandeau, sprite 320 × 320 | 64 × 64 → 64 × 64 | 0,20 → 0,20 | 83 × 64 → 83 × 64 | 0,68 → 0,53 | Le mobile conserve maintenant le ratio du sprite dans la boîte. |
| Bâtiment de la carte Cours, sprite 320 × 320 | 428 × 124 → identique | 0,39 → 0,39 | 238 × 124 → identique | 1,02 → 1,02 | `contain`, hauteur effective 124 px. La légère différence au DPR du test ne justifie pas un nouvel export à ce stade. |

### Inventaire des fichiers

Les chemins ci-dessous sont relatifs à `lamatho_pack1/assets/worlds/`. Les poids sont en ko décimaux, arrondis. Les WebP utilisent du VP8 avec pertes. Les calques et sprites incluent un canal alpha. La compression est donc celle des sources et les fichiers restent bit à bit identiques. Les petits défauts de détourage et de joint visibles dans les illustrations d’origine peuvent subsister à haute densité.

| Dossier | `thumbnail.webp` 510 × 360 | `01-sky.webp` 2400 × 720 | `02-distant.webp` 2400 × 720 | `03-ground.webp` 2400 × 720 | `04-foreground.webp` 2400 × 720 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `numeria/` | 48,3 | 30,9 | 194,3 | 88,0 | 19,8 |
| `geometria/` | 49,2 | 27,4 | 194,9 | 87,5 | 19,7 |
| `matheoria/` | 45,4 | 26,7 | 184,0 | 84,3 | 19,6 |

| Fichier bâtiment, 320 × 320 | Poids | Rôle |
| --- | ---: | --- |
| `numeria/buildings/N01.webp` | 17,4 ko | Boulier, nombres |
| `numeria/buildings/N02.webp` | 15,5 ko | Addition et soustraction |
| `numeria/buildings/N03.webp` | 16,0 ko | Multiplication et division |
| `numeria/buildings/N04.webp` | 16,6 ko | Fractions |
| `numeria/buildings/N05.webp` | 15,8 ko | Décimaux |
| `geometria/buildings/G01.webp` | 12,5 ko | Carré |
| `matheoria/buildings/M01.webp` | 17,5 ko | Longueurs et conversions |

Les calques 2400 × 720 sont les exports applicatifs du Pack 1. Les trois composites `lamatho_pack1/previews/*.webp` ont la même résolution et des bâtiments incrustés. Les références Pack 2 de 1279 × 720 sont des maquettes avec interface incrustée. Le jeu pédagogique garde ses propres objets SVG, notamment le carré et la règle, ainsi que ses bandes de fractions, grilles, jetons CSS et nombres rendus en HTML. Les avatars, compagnons et récompenses décoratives du Pack 2 sont vectoriels et ne présentent pas le défaut d’agrandissement des WebP. La carte du monde et l’accueil conservent leurs ressources validées.

### Besoins éventuels et standard pour les 8 prochains cours

Les ressources actuelles suffisent aux dimensions vérifiées. Les demandes suivantes concernent uniquement une éventuelle recette grand écran Retina ou la réutilisation de bâtiments à plus grande taille. Elles désignent de nouveaux exports de l’illustration source ou des redessins conformes à l’original.

| Fichiers concernés | Actuel → cible | Illustration et emplacement |
| --- | --- | --- |
| `numeria/{01-sky,02-distant,03-ground,04-foreground}.webp` | 2400 × 720 → 3840 × 1152 par calque | Panorama du village des nombres, avec moulin, maisons, cascade et chemin. Garder les calques alignés et les raccords transparents. Pour le bandeau, la zone haute des leçons et l’exercice. |
| `geometria/{01-sky,02-distant,03-ground,04-foreground}.webp` | 2400 × 720 → 3840 × 1152 par calque | Cité de cristal, portiques géométriques, château et allée. Mêmes zones d’affichage, avec une zone de détail autour du quartier du carré. |
| `matheoria/{01-sky,02-distant,03-ground,04-foreground}.webp` | 2400 × 720 → 3840 × 1152 par calque | Château des énigmes, horloge, végétation mauve, cascades et chemin. Mêmes zones d’affichage, en gardant la maison aux longueurs reconnaissable via son sprite. |
| Les 7 fichiers `buildings/` du tableau ci-dessus, si une vue future les affiche en grand | 320 × 320 → 640 × 640 avec alpha | Chaque bâtiment validé est repris avec son symbole, son contour et sa base. Destination principale, décor d’exercice en grand écran à DPR 2. La cible de 640 correspond à une taille d’affichage maximale d’environ 320 px CSS dans cet usage. |

Pour les futurs cours, le centre de recadrage vient du point d’intérêt existant. Garder des décors sans labels incrustés, une zone calme derrière les commandes, une composition indépendante de la hauteur du contenu et un ratio d’image constant. Mesurer largeur et hauteur aux tailles cibles en tenant compte du DPR. Garder les figures, graduations, mesures et états interactifs en SVG, HTML ou CSS selon leur nature. Pour une scène à DPR 2 qui utiliserait toute la hauteur actuelle de 44 rem, 1152 px source restent insuffisants à la limite haute. Dans ce cas, limiter la hauteur illustrée à 576 px CSS ou fournir un export natif d’au moins 1440 px de haut et 4800 px de large.

## Vérifications 3C

- Compilation React et validateur du Pack 1 réussis. Les 53 tests Vitest et les 8 scénarios Playwright ciblés passent avec Chrome PC, Chrome mobile et Edge. Ils couvrent les parcours N01, G01 et M01, l’ouverture des 7 cours, les manipulations, la synchronisation simulée de la narration, le cache PWA et la navigation en arabe RTL.
- La comparaison avant et après sur 14 parcours, 7 cours sur 2 tailles d’écran, a chargé les décors et les sprites sans erreur d’image. La prévisualisation sert la compilation 3C. Les tests de voix de ce rapport utilisent les appels réels à Web Speech ou les WAV produits par Piper, selon le contrôle indiqué.
- Les données de test sont des comptes invités fictifs sur des bases séparées. Aucun appel Groq ni changement du moteur de reconnaissance vocale. La sélection finale d’une voix et la recette sur des appareils physiques restent à valider à l’écoute.
