# Tennis Coach pour Codex

[English](../../README.md) · [简体中文](../zh-CN/README.md) · **Français** · [Español](../es/README.md)

À partir d’une vidéo d’entraînement, créez une bibliothèque d’échanges, faites le point sur votre jeu à l’aide d’extraits précis ou préparez un montage de vos meilleurs moments dans votre navigateur.

**Choisissez vous-même les extraits.** Codex peut repérer des enchaînements de plusieurs frappes, ralentir les gestes et proposer un premier montage. Ouvrez le sélecteur local pour visionner les extraits, les filtrer, les ajouter à votre sélection et les réorganiser. Exportez votre sélection ou collez les numéros dans Codex. Les chapitres du MP4 final suivront l’ordre choisi.

| Objectif | Résultat |
| --- | --- |
| Découper une séance | Échanges numérotés, repères temporels et lecteur local avec recherche et lecture en continu en option |
| Analyser votre jeu ou celui d’un adversaire | Décomposition des gestes image par image, observations techniques, évaluation indicative par type de coup et exercices |
| Combiner plusieurs angles | Vues synchronisées côte à côte pour l’analyse, changement de caméra en cours d’échange ou reprise à vitesse réelle |
| Monter les meilleurs moments | Extraits individuels au ralenti en MP4, vignettes, premier montage et sélecteur hors ligne |
| Sonoriser le montage | Son du court seul, musique instrumentale originale rythmée par les frappes ou morceau de votre bibliothèque en fond sonore pour laisser entendre les impacts |

## Installation

Pour installer le [dossier de la compétence](../../skills/tennis-coach), envoyez cette demande à Codex.

> Utilise $skill-installer pour installer tennis-coach depuis https://github.com/YongkangLi/tennis-coach/tree/main/skills/tennis-coach

Pour une installation manuelle, clonez ce dépôt et copiez `skills/tennis-coach` dans le répertoire des compétences de Codex en conservant tous les sous-dossiers. Redémarrez Codex pour charger la compétence.

Utilisez Python 3.11 ou une version ultérieure. Installez FFmpeg et ffprobe et vérifiez que les deux commandes figurent dans votre `PATH`. FFmpeg doit prendre en charge l’encodage vidéo H.264 avec libx264 et l’encodage audio AAC. Si vous avez installé uniquement la compétence, demandez à Codex de créer un environnement Python à partir de son fichier `requirements.txt`.

Pour essayer la démo, clonez le dépôt complet afin d’obtenir le dossier `examples/`. Si vous avez déjà une copie du dépôt, passez cette étape.

```sh
git clone https://github.com/YongkangLi/tennis-coach.git
cd tennis-coach
```

Pour créer l’environnement et installer les dépendances Python, exécutez ces commandes à la racine du dépôt dans un terminal sous macOS ou Linux.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r skills/tennis-coach/requirements.txt
```

Si nécessaire, précisez à Codex quel environnement Python utiliser. L’analyse de la posture avec MediaPipe est facultative et nécessite un modèle distinct. L’analyse visuelle par défaut fonctionne sans ce modèle.

## Exemples de demandes à envoyer à Codex

> $tennis-coach Analyse le joueur en bleu dans practice.mp4. Compare un coup droit joué en équilibre à un coup droit précipité. Propose-moi deux exercices et des extraits que je pourrai revoir.

> $tennis-coach Compare les retours de service de mon adversaire à ses coups en cours d’échange. Distingue les exercices d’échauffement du jeu libre. Quelles tactiques me conseilles-tu de tester lors de notre prochaine rencontre ?

> $tennis-coach Utilise side.mp4 et baseline.mp4. Repère les échanges où je frappe au moins deux fois la balle. Privilégie les beaux déplacements et les fins de geste fluides. Prépare un premier montage de 90 secondes et un sélecteur interactif.

> $tennis-coach Monte les extraits 04, 02, 09 dans cet ordre. Ajoute une reprise du dernier échange filmé par la deuxième caméra et ajoute une musique originale synchronisée avec les frappes.

## Essayer le sélecteur sans vidéo

Une fois l’environnement Python activé, exécutez cette commande à la racine du dépôt pour créer la démo dans un nouveau dossier.

```sh
python examples/demo.py demo-output
```

Ouvrez `demo-output/Picker/Pick your clips.html`. La démo génère localement des schémas de court et des sons de frappe synthétiques. Ajoutez des extraits avec `+`, modifiez leur ordre avec les flèches et cliquez sur **Play picks** pour visionner l’enchaînement. Cliquez sur **Save picks** pour télécharger `picks.json` ou sur **Copy numbers** pour copier les numéros et les coller dans Codex.

Demandez à Codex de créer la vidéo à partir de votre sélection ou essayez cet exemple avec les extraits 03 et 01.

```sh
python skills/tennis-coach/scripts/highlights.py reel demo-output/Picker \
  --ids 03,01 --music auto -o demo-output/final.mp4
```

Pour utiliser une sélection exportée, remplacez `--ids 03,01` par `--picks /path/to/picks.json`. Choisissez un nouveau nom de fichier pour chaque montage. L’aperçu enchaîne les extraits avec le son du court. La musique est mixée au moment du rendu.

## Travailler avec vos propres vidéos

- Le guide sur [l’enregistrement et la synchronisation des caméras](../../skills/tennis-coach/references/timing.md) (en anglais) présente la détection de mouvement, les relevés de frappes enregistrés localement, les vues synchronisées et le découpage.
- Le guide du [plan de montage et des commandes](../../skills/tennis-coach/references/highlights.fr.md) explique comment repérer les instants de frappe, régler la vitesse, recadrer l’image, changer d’angle, choisir les extraits et ajouter de la musique.
- Le guide du [bilan technique](../../skills/tennis-coach/references/review.md) (en anglais) décrit les rapports, les chapitres vidéo et le suivi des progrès.

La détection de mouvement permet de repérer des passages à examiner. Vérifiez les gestes à l’image avant de les évaluer ou de synchroniser la musique. Utilisez un relevé de frappes compatible ou marquez les instants de contact entre la balle et la raquette dans la vidéo. Une estimation du niveau à l’entraînement reste indicative. Les tendances observées chez un adversaire dépendent des échanges filmés, des balles reçues et du type d’exercice.

Les scripts de traitement et les lecteurs HTML fonctionnent en local. Vérifiez que vous avez le droit d’utiliser les vidéos et la musique choisies. Conservez les enregistrements, les bilans générés et les liens vers les matchs en dehors du dépôt. Le logiciel ne contient ni enregistrements, ni identifiants de connexion, ni poids de modèles.

## Tests et licence

Exécutez `python -m unittest discover -s tests -v` pour lancer les tests sur des fichiers multimédias de synthèse créés temporairement.

Le nouveau code est distribué sous [licence MIT](../../LICENSE). Les trois composants communautaires intégrés conservent leurs propres fichiers de licence et mentions légales. Consultez les [crédits et les détails sur le modèle facultatif](../../skills/tennis-coach/references/sources.md) (en anglais). Cette compétence est un projet communautaire indépendant.
