# Meilleurs moments et montages personnalisés

[English](highlights.md) · [简体中文](highlights.zh-CN.md) · **Français** · [Español](highlights.es.md)

Une seule caméra suffit. Conservez les vidéos et le plan de montage dans un dossier local en dehors de la compétence. Dans un terminal sous macOS ou Linux, activez votre environnement Python et ouvrez le dossier contenant `side.mp4`. Définissez `S` comme le chemin de la compétence installée et `H` comme celui d’un nouveau dossier de sortie. Adaptez les chemins si nécessaire.

```sh
S="${CODEX_HOME:-$HOME/.codex}/skills/tennis-coach"
H=highlights-output
```

## 1. Repérer les extraits à proposer

Si l’index de la séance ou du bilan contient des instants de frappe vérifiés, commencez par cette commande.

```sh
python "$S/scripts/highlights.py" suggest index.json plan.json --limit 18 --min-hits 2 --max-hits 4
```

Cette première sélection privilégie les enchaînements qui varient les types de coups et retient une séquence par échange. Le script s’appuie sur les étiquettes attribuées aux frappes. Il ne peut ni juger la qualité du geste ni confirmer qu’un coup est gagnant. Visionnez chaque séquence, écartez les frappes détectées à tort et réorganisez la liste selon le montage souhaité. Si l’index repose uniquement sur la détection de mouvement, examinez les passages repérés et rédigez directement le plan. Ne comptez pas les balles de mise en jeu de l’entraîneur parmi les frappes du joueur. Ne réunissez pas des coups issus d’échanges distincts pour créer un enchaînement.

Sauf préférence particulière, choisissez des extraits qui montrent chacun deux à quatre frappes consécutives du joueur suivi. Laissez assez de temps avant la première frappe pour voir la préparation et après la dernière pour voir le replacement ou la réception au sol. Ouvrez le montage sur un beau coup, variez les déplacements et terminez sur une action dont on voit bien l’issue. Décrivez ce qui est visible à l’écran. Une fois le sélecteur présenté à l’utilisateur, conservez les numéros des extraits.

## 2. Modifier le plan de montage

Les valeurs de `start`, `end`, `hits` et `poster` sont exprimées en secondes depuis le début de l’enregistrement principal. Dans `hits`, indiquez les instants de contact entre la balle et la raquette du joueur suivi, dans l’ordre chronologique. Voici un exemple complet avec une seule caméra.

Enregistrez vos modifications dans `plan.json`. Si vous n’avez pas d’index des frappes, adaptez l’exemple ci-dessous à votre vidéo.

```json
{
  "title": "Entraînement en fond de court",
  "clips": [
    {
      "number": 1,
      "title": "Revers en bout de course",
      "category": "Déplacements",
      "detail": "Deux revers avec un changement de direction.",
      "start": 12.5,
      "end": 19.1,
      "hits": [13.8, 17.6],
      "poster": 17.7
    },
    {
      "number": 2,
      "title": "Service et coup droit",
      "category": "Service",
      "start": 41.1,
      "end": 47.8,
      "hits": [43.0, 46.2]
    }
  ]
}
```

Les champs obligatoires de chaque extrait sont `number` (un entier strictement positif et unique), `start`, `end` et `hits`. Un extrait peut couvrir jusqu’à 180 secondes. Pour les échanges plus longs, utilisez `trim.py`. Vous pouvez aussi régler les paramètres suivants pour chaque extrait.

- **Vitesse et durée du ralenti.** Réglez `speed` entre 0,5 et 1 et `window` entre 0 et 5 secondes. Par défaut, la vidéo passe à mi-vitesse pendant 0,48 seconde autour de chaque frappe, avec une transition progressive à l’entrée et à la sortie du ralenti. Réglez `speed` sur `1` pour conserver la vitesse réelle. Si deux ralentis se chevauchent, leurs effets ne se cumulent pas. Le son ralentit avec l’image. Le rendu est en 720p à 60 images par seconde. Le ralenti prolonge l’affichage des images d’origine.
- **Recadrage.** Indiquez `crop` sous la forme `[width,height,x,y]` en utilisant des nombres pairs de pixels. Gardez dans le cadre le joueur en entier, y compris ses pieds, sa raquette et la balle lors du lancer de service. Sans recadrage, l’image entière tient dans le cadre de sortie.
- **Changement de caméra.** Pour l’extrait 2, vous pouvez donner à `angle` la valeur `{"start": 55.1, "switch": 46.5}`. Dans cet exemple, l’instant 55,1 s du second enregistrement correspond à l’instant 41,1 s de la vidéo principale. Le montage passe à la seconde caméra à 46,5 s sur la vidéo principale. Les deux caméras doivent avoir filmé toute la séquence.
- **Reprise sous un autre angle.** Donnez à `angle` la valeur `{"start": 55.1, "replay": true}` pour ajouter à la suite de l’extrait l’intégralité de l’échange à vitesse normale, filmée par la seconde caméra. Dans les deux modes, vous pouvez définir un recadrage distinct en ajoutant `crop` dans `angle`. Le son du court provient toujours de l’enregistrement principal, y compris pendant la reprise. Vérifiez la synchronisation de chaque extrait. Pour inclure d’autres angles, créez des plans distincts ou utilisez l’outil d’analyse à deux vues.

## 3. Générer les extraits et le sélecteur

```sh
python "$S/scripts/highlights.py" build side.mp4 plan.json "$H" --target 90
```

Ajoutez `--angle court.mp4` si un extrait comporte le champ `angle`. La durée visée avec `--target` est exprimée en secondes. Pour le premier montage, le script part du début de la liste et retient le nombre d’extraits qui permet de s’approcher le plus de cette durée. Vous pouvez aussi imposer un ordre avec `--ids 2,1`. Choisissez un dossier de sortie vide. Vérifiez le montage exporté et chaque vignette avant de présenter le résultat.

Ouvrez `Pick your clips.html` dans un navigateur. Conservez ce fichier dans le même dossier que `Clips/`, `Previews/`, `Selection.json` et `Highlights.mp4`. La page fonctionne hors ligne. Ajoutez les extraits avec `+`, changez leur ordre avec les flèches et cliquez sur **Play picks** pour les regarder à la suite avec le son du court.

Cliquez sur **Save picks** pour télécharger `picks.json` ou sur **Copy numbers** pour copier les numéros et les coller dans Codex. Le stockage dans le navigateur est facultatif et peut être indisponible pour les fichiers locaux. Une sélection enregistrée est un simple tableau JSON de numéros entiers sans doublons, par exemple `[2,1]`.

## 4. Générer le montage à partir de la sélection de l’utilisateur

La première commande utilise le fichier `picks.json` téléchargé. Placez-le dans votre dossier de travail ou indiquez son chemin complet. La seconde commande utilise directement les numéros des extraits.

```sh
python "$S/scripts/highlights.py" reel "$H" --picks picks.json --music auto -o final.mp4
python "$S/scripts/highlights.py" reel "$H" --ids 02,01 -o court-only.mp4
```

Utilisez la sélection avec le dossier dont elle provient. Respectez l’ordre choisi même si la durée finale diffère de la durée visée. Pour modifier le moment d’un changement de caméra ou la durée d’un ralenti, corrigez le plan d’origine et relancez `build` dans un nouveau dossier en conservant les mêmes numéros. La commande `reel` réutilise les extraits numérotés sans réencoder la vidéo. Elle accepte aussi l’ancien format de `Selection.json` sous forme de liste, avec les fichiers `Clips/NN.mp4` à 60 images par seconde et les repères temporels relatifs au début de chaque extrait.

Les commandes `build` et `reel` acceptent trois options pour la musique.

- `--music none` conserve uniquement le son du court. C’est le réglage par défaut.
- `--music auto` crée une musique instrumentale originale dont les accents rythmiques coïncident avec les frappes vérifiées, y compris lors des reprises.
- `--music "/path/to/a song.wav"` utilise un morceau de votre choix. Le morceau garde son tempo et passe en boucle ou est raccourci pour s’adapter à la durée du montage. Son volume baisse à chaque impact, qu’un accent de percussion vient souligner. Vérifiez que l’utilisateur dispose des droits nécessaires sur le morceau.

Réglez `--volume` entre 0 et 4. La valeur par défaut est 1. Écoutez le mixage autour de la première et de la dernière frappe ainsi qu’à chaque changement de caméra. Vérifiez que le son et l’image se terminent ensemble et que les chapitres correspondent à la sélection.
