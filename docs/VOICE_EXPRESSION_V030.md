# V0.3.0 · Étape 6A · Comparateur vocal

## Décision de clôture

Après écoute comparative, le responsable du projet a retenu Web Speech pour la narration des cours et les interventions du compagnon. Piper, Chatterbox et l’architecture hybride décrite dans ce rapport restent des pistes évaluées. Les clips, modèles et dépendances de l’essai restent dans `.cache/voice-6a/`, hors du code de production. Le script d’audition reste un outil expérimental local.

[Écouter sur ce poste](http://localhost:8046/). Le comparateur reprend l’interface d’audition de l’étape 3C. Il présente quatre situations en français, en anglais et en arabe avec les mêmes textes. Web Speech utilise les voix locales du navigateur. Les fichiers Piper et Chatterbox sont générés hors ligne. Les chiffres des énoncés sont écrits en toutes lettres pour isoler la prononciation des accents et des termes « rayon », « diamètre » et « centimètre ».

## Moteurs et contraintes

| Moteur | Langues et contrôle | Ressources et droits |
| --- | --- | --- |
| Web Speech | FR, EN, AR selon le navigateur. Trois profils existants ajustent débit et hauteur. | Voix locales de Windows si disponibles. Lecture à la demande, sans modèle Python. Les voix installées gardent leurs conditions de distribution. [API navigateur](https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesisUtterance) |
| Piper 1.4.2 | FR / SIWIS, EN / LJ Speech, AR / Kareem. Profil standard dans le comparateur. | Environ 155 Mo de poids. Moteur GPL-3.0. Voir les licences de chaque voix dans le [rapport 3C](VOICE_GRAPHICS_V030.md). Kareem reste réservé à l’essai local. |
| Chatterbox Multilingual V3 | FR, EN, AR inclus. Comparaison à `exaggeration=0.50` et `0.85`, avec `cfg_weight=0.50` et la même graine. | Code et modèle annoncés sous MIT. Voix intégrée du modèle, sans fichier de référence ni clonage individuel. La fiche ne documente pas une licence séparée pour une voix de référence externe. [Dépôt](https://github.com/resemble-ai/chatterbox) · [Fiche et poids](https://huggingface.co/ResembleAI/chatterbox) · [Démonstration](https://resemble-ai.github.io/chatterbox_demopage/) |

Windows x64, Python 3.12.6, Intel Core i7-1165G7 et 15,73 Gio de RAM sur ce poste. L’environnement de référence de l’éditeur est Debian 11 avec Python 3.11. Les roues CPU de PyTorch et Torchaudio pour Windows évitent le téléchargement des bibliothèques CUDA. Une installation PyTorch CUDA sur un ordinateur NVIDIA compatible permettrait de mesurer séparément le temps et la VRAM. Ce poste ne fournit pas ce banc d’essai. Les minima de RAM et de VRAM ne sont pas déduits de la taille des téléchargements.

Le téléchargement sélectionne le modèle de texte V3 (2,14 Go), le vocodeur chargé par l’implémentation officielle (1,06 Go) et leurs fichiers requis. Les autres variantes du dépôt ne sont pas nécessaires. Les roues Windows CPU de PyTorch et Torchaudio utilisées pèsent respectivement 206,5 et 2,4 Mo. [Chargeur officiel](https://github.com/resemble-ai/chatterbox/blob/master/src/chatterbox/mtl_tts.py) · [Catalogue des poids](https://huggingface.co/ResembleAI/chatterbox/tree/main)

Le paquet Windows utilisé est `chatterbox-tts 0.1.7`. Il impose le nom du checkpoint V2 dans son chargeur. L’essai adapte uniquement la sélection du fichier dans le paquet isolé pour ouvrir le checkpoint V3 officiel de la révision `5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18`. Le chargement des poids utilise `weights_only`. Le script accepte aussi l’API officielle qui expose `t3_model='v3'`.

Poids et fichiers de modèle sur disque : 3,21 Go. Environnement Python expérimental : 2,16 Go installés, hors cache de téléchargement. Au premier chargement, le tokenizer a aussi téléchargé automatiquement 34,6 Mo de données génériques de segmentation chinoise dans son cache utilisateur. La synthèse des textes s’est exécutée sur le poste. Le script dirige désormais le cache du tokenizer dans le dossier de l’expérience s’il est relancé.

Piper a produit 12 WAV totalisant 57,62 secondes d’audio en 7,15 secondes de synthèse (chargement des modèles exclu). Les douze fichiers sont servis par le comparateur. Chrome à 390 px affiche les quatre situations dans chacune des trois langues sans débordement horizontal. Le Chrome automatisé détecte les voix locales, mais signale une erreur au démarrage de leur lecture en mode sans fenêtre. Cette comparaison Web Speech reste à effectuer dans le navigateur interactif.

## Mesures Chatterbox sur CPU

| Langue | WAV | Temps de synthèse | Audio produit |
| --- | ---: | ---: | ---: |
| FR | 8 | 294,98 s | 37,64 s |
| EN | 8 | 299,61 s | 32,60 s |
| AR | 8 | 398,19 s | 46,84 s |
| Total | 24 | 992,78 s | 117,08 s |

Le chargement initial a pris 28,11 s, dont l’initialisation du tokenizer. La médiane est de 38,32 s par clip, avec des temps de 27,14 à 107,02 s. Le calcul prend en moyenne 8,48 secondes par seconde d’audio. Le pic de mémoire résidente mesuré est de 6970 Mio. Le CPU seul a servi à la génération. La VRAM n’a pas été mesurée.

Les 36 WAV sont distincts et contiennent du signal. Chrome a décodé les 12 fichiers de chaque langue et la lecture d’un extrait Chatterbox a avancé dans les trois langues à 390 px. L’encouragement arabe à `0.50` dure 13,84 s contre 4,24 s à `0.85`, et le détecteur du modèle a signalé des répétitions. Cet extrait reste dans le comparateur comme cas à examiner. Écouter en priorité l’intégralité de cet encouragement, puis vérifier les nombres et les termes mathématiques dans les trois explications. Le décodage et les métriques ne suffisent pas à confirmer leur prononciation.

## Scénario d’intégration étudié pendant l’essai

1. Pour une étape fixe, stocker un clip par langue et version de narration. Une clé dérivée du texte normalisé, du moteur, du modèle et des réglages permet de réutiliser les clips et de régénérer uniquement ceux qui ont changé.
2. Brancher le lecteur audio sur le contrat actuel de début, pause, reprise, fin et annulation. Conserver un clip par étape et utiliser les événements du lecteur pour synchroniser les animations. La durée d’un clip ne détermine pas le déblocage d’une manipulation.
3. Pour le compagnon, servir en priorité les phrases approuvées du cache, puis tester la génération personnalisée sur un moteur local préchargé. Invalider une demande lorsqu’on quitte une étape. Utiliser Web Speech local lorsque le clip ou le moteur ne répond pas assez vite. La reconnaissance vocale reste indépendante.
4. Pour un hébergement gratuit, servir les clips compressés comme des ressources statiques. Garder la génération des clips hors du service web. Le poids des modèles et la concurrence des requêtes excluent la promesse d’un tutorat Chatterbox réactif sur une petite instance gratuite sans mesure. [Offre Render](https://render.com/pricing)

À titre de dimensionnement, 938 étapes dans trois langues représenteraient environ 84 Mo à 24 kbit/s si chaque clip durait en moyenne 10 secondes. La taille réelle dépendra des explications conservées, du codec et du nombre de versions. Télécharger les clips par étape limite le transfert initial.

Aucun audio des quinze cours n’est généré en masse. L’écoute humaine doit comparer la diction mathématique, le naturel, l’énergie et le confort sur une série de phrases. Les accents de référence diffèrent selon le moteur. L’arabe du corpus est standard et vocalisé.

## Relance du comparateur

```powershell
& .\.venv\Scripts\python.exe -m http.server 8046 --bind 127.0.0.1 --directory .cache/voice-6a/audition
```

Les poids, les dépendances expérimentales et les fichiers audio sont sous `.cache/voice-6a/`. Le script `scripts/voice-audition-v030.py` reconstruit le lecteur à partir de l’audition 3C. Le mode `piper` réutilise ses modèles et ses dépendances. Le mode `chatterbox` utilise l’environnement isolé et le checkpoint V3 seul.
