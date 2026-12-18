# Tennis Coach pour Codex

[English](../../README.md) · [简体中文](../zh-CN/README.md) · **Français** · [Español](../es/README.md)

Le coup droit dans la bande à 5-4, balle de set, vous vous en souvenez. De vos deux derniers pas avant la frappe, un peu moins.

Avec Tennis Coach, demandez à Codex de retrouver vos attaques sur balle courte dans la vidéo du match. Comparez vos appuis d’un point à l’autre, image par image, puis montrez les extraits à votre prof au prochain entraînement.

## Que demander à Codex ?

Adaptez le nom des fichiers et précisez comment vous reconnaître sur le court.

**Revoir vos coups droits sur balle courte**

> $tennis-coach Dans practice.mp4, je joue en bleu. Quand j’attaque une balle courte en coup droit, j’ai l’impression de me précipiter. Tu peux me ressortir deux points, un où je suis bien sur mes appuis et un où je me jette sur la balle ? Garde-moi les deux extraits et donne-moi deux exos pour travailler ça.

**Préparer la revanche**

> $tennis-coach Mon adversaire, c’est celui en blanc dans practice.mp4. J’ai l’impression qu’il joue presque toujours croisé côté revers. Tu peux vérifier en retour de service, puis dans l’échange ? Mets l’échauffement et les gammes à part. Qu’est-ce que je peux tenter la prochaine fois qu’on se joue ?

**Faire un premier montage avec deux caméras**

> $tennis-coach J’ai filmé le même match de côté (side.mp4) et depuis le fond du court (baseline.mp4). Je suis en bleu. Garde les points où je frappe au moins deux fois, surtout ceux où je couvre bien le terrain ou ceux où je finis bien mon geste. Fais-moi un montage d’environ 90 secondes avec des ralentis et une page où je pourrai choisir les extraits.

**Une fois les extraits choisis**

> $tennis-coach Je garde le 04, le 02 et le 09, dans cet ordre. À la fin, repasse le 09 à vitesse réelle, vu de l’autre caméra. Ajoute une musique originale et cale le rythme sur mes frappes.

## Revoir le match ou monter vos meilleurs points

- **Pour retrouver un point**, ouvrez le lecteur local. Les échanges sont numérotés, avec un repère en minutes et secondes. Vous pouvez les retrouver par numéro ou par minute de jeu, ou les regarder à la suite.
- **Pour travailler un coup**, demandez un bilan technique avec des arrêts sur image, une note indicative par type de coup et des exercices. Si vous avez filmé sous deux angles, vous pouvez aussi synchroniser les deux vues et les regarder côte à côte.
- **Pour garder vos meilleurs points**, partez du montage proposé par Codex. Chaque extrait a sa vignette et son propre MP4 avec les ralentis. Dans votre navigateur, même hors ligne, filtrez les extraits, essayez plusieurs ordres et envoyez votre sélection à Codex. Chaque extrait devient un chapitre du MP4 final, dans l’ordre choisi.

Vous pouvez changer d’angle en plein échange ou revoir le point en entier depuis l’autre caméra. Gardez simplement le son du court ou ajoutez une musique instrumentale composée au rythme de vos frappes. Si vous préférez un morceau de votre bibliothèque, son volume baisse à chaque impact.

## Installer Tennis Coach

Pour ajouter [Tennis Coach](../../skills/tennis-coach) à Codex, envoyez-lui ce message.

> Utilise $skill-installer pour installer tennis-coach depuis https://github.com/YongkangLi/tennis-coach/tree/main/skills/tennis-coach

Si vous préférez l’installer vous-même, clonez le dépôt et copiez `skills/tennis-coach` avec tous ses sous-dossiers dans le répertoire des compétences de Codex. **Redémarrez Codex** pour charger Tennis Coach.

### Préparer votre ordinateur

Il vous faut Python 3.11 ou une version plus récente, ainsi que FFmpeg et ffprobe dans votre `PATH`. Vérifiez que FFmpeg peut encoder la vidéo en H.264 avec libx264 et le son en AAC.

Si vous avez installé uniquement Tennis Coach, demandez à Codex de créer un environnement Python à partir du fichier `requirements.txt` fourni.

Pour essayer la démo, il vous faut aussi le dossier `examples/`. Si vous n’avez pas encore le dépôt complet, ouvrez un terminal sous macOS ou Linux et lancez les commandes suivantes.

```sh
git clone https://github.com/YongkangLi/tennis-coach.git
cd tennis-coach
```

À la racine du dépôt, créez l’environnement et installez les dépendances Python.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r skills/tennis-coach/requirements.txt
```

Au besoin, indiquez à Codex quel environnement utiliser. Pour analyser votre posture avec MediaPipe, il vous faudra un modèle à part. Vous pouvez vous en passer pour l’analyse image par image.

## Essayer le montage sans avoir filmé de match

À la racine du dépôt, avec l’environnement Python activé, lancez la démo dans un nouveau dossier.

```sh
python examples/demo.py demo-output
```

Ouvrez `demo-output/Picker/Pick your clips.html`. La démo crée sur votre ordinateur trois échanges simulés sur un schéma de court, son des frappes compris.

1. Cliquez sur les vignettes pour regarder les extraits. Ajoutez le 03 et le 01 avec `+`.
2. Essayez les deux ordres avec les flèches et choisissez la plateforme dans **Export style**. **Play picks** enchaîne les extraits avec le son du court. L’habillage et la musique s’ajoutent à l’export.
3. Copiez les numéros avec **Copy numbers** ou la demande complète avec **Copy request**, puis collez le tout dans Codex. **Save picks** télécharge `picks.json` avec les numéros dans l’ordre et la plateforme si vous en avez choisi une.

Vous pouvez aussi créer le MP4 vous-même. Cette commande enchaîne le 03 et le 01 sur une musique originale.

```sh
python skills/tennis-coach/scripts/highlights.py reel demo-output/Picker \
  --ids 03,01 --music auto -o demo-output/final.mp4
```

Pour reprendre votre sélection, remplacez `--ids 03,01` par `--picks /path/to/picks.json`. Donnez un nouveau nom au fichier MP4 à chaque export.

## Faire un reel avec ces deux points

> $tennis-coach Tu peux me faire un reel Instagram avec les extraits de demo-output/Picker ? Mets d’abord le 03, puis le 01. Sur le premier, écris « D’un côté à l’autre » et cale la musique sur les frappes.

```sh
python skills/tennis-coach/scripts/highlights.py reel demo-output/Picker \
  --ids 03,01 --platform instagram --headline "D’un côté à l’autre" \
  --music auto -o demo-output/instagram.mp4
```

| `--platform` | Format | Montage |
| --- | --- | --- |
| `instagram` | 9:16 | Titres sobres et rythme plus soutenu |
| `facebook` | 9:16 | Points entiers avec titres pour les Reels |
| `facebook-feed` | 4:5 | Mêmes points et titres pour le fil d’actualité |
| `tiktok` | 9:16 | Enchaînements rapides et frappes mises en valeur |
| `rednote` | 3:4 | Carnet d’entraînement pour Xiaohongshu |

Par défaut, le montage reste en 16:9. Pour enlever les titres, remplacez `--headline "D’un côté à l’autre"` par `--no-text`. Ajoutez `--keep-timing` pour garder les extraits en entier. Retirez `--music auto` pour ne garder que le son du court. Le MP4 reste sur votre ordinateur. Rien n’est publié en ligne.

## Passer à vos propres vidéos

Pour reprendre le match du 12 avril 2025, rouvrez `20250412/`. La vidéo d’origine reste à sa place. Vous y trouverez votre bilan dans `reports/player/`, celui de votre adversaire dans `reports/opponent/`, la sélection dans `highlights/` et le montage final dans `videos/`. Les vidéos pour les réseaux sociaux et leurs couvertures vont dans `social/platform-edits/`, les textes et images pour Xiaohongshu dans `social/rednote/`.

- [Préparer les vidéos et synchroniser les caméras](../../skills/tennis-coach/references/timing.md) (en anglais) explique comment découper les échanges à partir des mouvements ou d’un relevé de frappes enregistré sur votre ordinateur.
- [Faire un montage de vos plus beaux points](../../skills/tennis-coach/references/highlights.fr.md) vous guide pour repérer les frappes, régler les ralentis, recadrer l’image, changer d’angle et choisir les extraits et la musique.
- [Faire un bilan technique](../../skills/tennis-coach/references/review.md) (en anglais) détaille le contenu du bilan, les chapitres vidéo et le suivi des progrès.

**Vérifiez les frappes à l’image.** La détection des mouvements aide à retrouver les passages à revoir. Avant de noter un geste ou de caler la musique, vérifiez quand la balle touche le cordage. Partez d’un relevé de frappes compatible ou marquez vous-même les contacts sur la vidéo.

**Tenez compte des conditions de jeu.** Une estimation de niveau à l’entraînement reste indicative. Dix revers croisés pendant un exercice en diagonale ne disent pas grand-chose des choix de votre adversaire en match. Tenez compte du nombre de points filmés, des balles reçues et de la consigne donnée.

Les scripts et les lecteurs HTML fonctionnent en local. Vérifiez que vous avez le droit d’utiliser les vidéos et la musique. Gardez vos enregistrements, vos bilans et les liens vers vos matchs en dehors du dépôt. Celui-ci ne contient ni enregistrements, ni identifiants de connexion, ni poids de modèles.

## Tests et licence

La commande `python -m unittest discover -s tests -v` lance les tests sur des fichiers audio et vidéo de synthèse créés pour l’occasion.

Tennis Coach est un projet communautaire indépendant. Le code propre au projet est sous [licence MIT](../../LICENSE). Les trois composants communautaires intégrés conservent leurs licences et mentions légales. Les [crédits et les informations sur le modèle facultatif](../../skills/tennis-coach/references/sources.md) sont en anglais.
