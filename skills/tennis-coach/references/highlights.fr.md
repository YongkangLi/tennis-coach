# Faire un montage de vos plus beaux points

[English](highlights.md) · [简体中文](highlights.zh-CN.md) · **Français** · [Español](highlights.es.md)

Service extérieur, puis coup droit dans le court ouvert. Si vous ne gardez que le coup droit, on se demande où est passé le relanceur. En remontant jusqu’au lancer de balle, on voit tout de suite comment vous l’avez déporté.

Une seule caméra suffit. Vous allez d’abord choisir où couper chaque échange et placer les ralentis dans `plan.json`. Vous déciderez ensuite dans votre navigateur quels extraits garder et dans quel ordre. Si vous avez déjà le fichier `Pick your clips.html`, passez directement à l’étape 4.

## Avant de commencer

Gardez vos vidéos et votre plan de montage sur votre ordinateur, en dehors du dossier de Tennis Coach. Sous macOS ou Linux, ouvrez un terminal, activez votre environnement Python et placez-vous dans le dossier qui contient `side.mp4`.

Adaptez les deux chemins ci-dessous. `S` désigne le dossier où vous avez installé Tennis Coach et `H` un nouveau dossier pour le montage.

```sh
S="${CODEX_HOME:-$HOME/.codex}/skills/tennis-coach"
H=highlights-output
```

## 1. Repérer les points à garder

**Vous avez déjà vérifié les frappes dans l’index de la séance ou du bilan ?** Demandez une première sélection de 18 extraits au maximum.

```sh
python "$S/scripts/highlights.py" suggest index.json plan.json --limit 18 --min-hits 2 --max-hits 4
```

Vous obtenez au plus un extrait par échange. La commande `suggest` s’appuie sur les types de coups indiqués dans l’index pour varier les enchaînements. Elle ne sait pas si vous avez bien frappé la balle ni si le coup est gagnant. Revoyez chaque passage et supprimez les frappes repérées à tort.

**Vous avez seulement la vidéo ou un index des mouvements ?** Repérez à l’image les moments où la balle touche votre cordage, puis créez `plan.json` à partir de l’exemple de l’étape 2.

Visez **deux à quatre de vos frappes à la suite dans le même échange**. Si vous montez sur un revers et interceptez le passing à la volée, notez le revers et la volée. Au panier, ne comptez pas les balles envoyées par votre prof. Ne raccordez pas deux échanges pour en faire un seul.

Laissez le temps de voir la préparation, puis le replacement ou la réception au sol après le dernier coup. Ouvrez sur l’un de vos plus beaux points. Variez les déplacements, d’une défense en bout de course à une montée au filet, puis terminez sur un point dont on voit l’issue. Pour les titres, tenez-vous à ce que montre l’image. Si la balle sort du cadre avant le rebond, « Revers long de ligne » suffit.

## 2. Choisir où couper et où ralentir

Ouvrez `plan.json` ou créez-le sur ce modèle. L’exemple fonctionne avec une seule caméra.

```json
{
  "title": "Entraînement au club",
  "clips": [
    {
      "number": 1,
      "title": "Revers en bout de course",
      "category": "Déplacements",
      "detail": "Revers croisé, puis long de ligne.",
      "start": 12.5,
      "end": 19.1,
      "hits": [13.8, 17.6],
      "poster": 17.7
    },
    {
      "number": 2,
      "title": "Service extérieur et coup droit dans le court ouvert",
      "category": "Service",
      "start": 41.1,
      "end": 47.8,
      "hits": [43.0, 46.2]
    }
  ]
}
```

**Relevez tous les temps en secondes depuis le début de la vidéo principale.** Pour l’extrait 2, vous lancez la séquence à 41,1 s, servez à 43 s, frappez le coup droit à 46,2 s et coupez à 47,8 s. Dans le fichier JSON, écrivez les décimales avec un point.

| Champ | Que faut-il indiquer ? |
| --- | --- |
| `number` | Un entier strictement positif, différent pour chaque extrait. Gardez ce numéro même si vous déplacez l’extrait dans le montage. |
| `start` et `end` | Le début et la fin de l’extrait. Comptez au maximum 180 secondes de vidéo d’origine. Pour un échange plus long, utilisez `trim.py`. |
| `hits` | Les instants de vos frappes, dans l’ordre, entre le début et la fin de l’extrait. Si vous montez les points de votre partenaire, relevez uniquement ses frappes. |
| `poster` | L’instant à retenir pour la vignette. Si vous ne le précisez pas, la vignette montre la dernière frappe. |

Seuls `number`, `start`, `end` et `hits` sont obligatoires. Vous pouvez affiner les réglages ci-dessous pour chaque extrait. Enregistrez ensuite `plan.json`.

### Ralenti et cadrage

Par défaut, le passage de 0,48 seconde centré sur chaque frappe défile à mi-vitesse. La vidéo ralentit puis reprend sa vitesse progressivement. Le son suit l’image. Deux ralentis qui se chevauchent ne se cumulent pas.

- `speed` règle la vitesse, de 0,5 à 1. Pour voir tout le point à vitesse réelle, choisissez `1`.
- `window` règle la durée du passage à ralentir, de 0 à 5 secondes.
- `crop` permet de recadrer l’image. Indiquez `[width,height,x,y]`, soit la largeur, la hauteur et les coordonnées du coin supérieur gauche, en nombres pairs de pixels. Sans ce réglage, vous gardez toute l’image. Au service, vérifiez que l’on voit à la fois vos pieds, le haut de la raquette et la balle au sommet du lancer.

Le MP4 est en 720p à 60 images par seconde. Au ralenti, les images filmées restent plus longtemps à l’écran.

### Avec une deuxième caméra

Prenons le service de l’extrait 2. Vous avez repéré le même début de séquence à 41,1 s sur la vidéo principale et à 55,1 s sur la seconde. Vérifiez que les deux caméras ont filmé l’extrait en entier, puis choisissez l’une des deux valeurs pour `angle`.

| Ce que vous voulez voir | Valeur du champ `angle` |
| --- | --- |
| Changer d’angle juste après le coup droit, à 46,5 s sur la vidéo principale | `{"start": 55.1, "switch": 46.5}` |
| Revoir tout l’extrait à vitesse réelle sous l’autre angle, à la suite du premier passage | `{"start": 55.1, "replay": true}` |

Vous pouvez ajouter le champ `crop` dans `angle` pour recadrer la seconde vue indépendamment de la première. Le son vient toujours de la caméra principale, même quand le point repasse sous l’autre angle. Vérifiez sur chaque extrait que le bruit de la frappe coïncide avec le contact balle-raquette. Si vous avez filmé sous plus de deux angles, préparez plusieurs plans de montage ou utilisez l’outil d’analyse côte à côte.

## 3. Créer les extraits et un premier montage

Vérifiez que le dossier désigné par `H` est vide. S’il n’existe pas, `build` le créera. Si vous avez renseigné `angle` dans au moins un extrait, ajoutez `--angle court.mp4` à la commande.

```sh
python "$S/scripts/highlights.py" build side.mp4 plan.json "$H" --target 90
```

La commande `build` crée tous les extraits. Pour le premier montage, elle les prend dans l’ordre de la liste et s’arrête au plus près de la durée visée avec `--target`, ici 90 secondes. Avec nos deux points, vous obtiendrez environ 16 secondes de vidéo. Envie de commencer par le service ? Ajoutez `--ids 2,1` pour placer le 02 avant le 01.

## 4. Faire votre sélection dans le navigateur

Ouvrez `Pick your clips.html`. La page fonctionne hors ligne. Laissez-la dans le même dossier que `Clips/`, `Previews/`, `Selection.json` et `Highlights.mp4`.

1. Regardez le premier montage avec **First cut** et vérifiez les vignettes. Le filtre **Alternates** vous montre les extraits laissés de côté.
2. Pour partir du premier montage, cliquez sur **Use first cut**. Pour repartir de zéro, choisissez **Clear**.
3. Ajoutez un extrait avec `+`. Sous **Your picks**, changez l’ordre avec les flèches, puis cliquez sur **Play picks** pour voir ce que donne l’enchaînement avec le son du court.
4. Cliquez sur **Copy numbers** pour coller les numéros dans Codex ou sur **Save picks** pour télécharger `picks.json`.

Pensez à sauvegarder votre sélection avant de fermer la page. Selon le navigateur, vos choix ne sont pas toujours mémorisés quand vous ouvrez un fichier local. Le fichier `picks.json` contient simplement les numéros des extraits dans l’ordre, sans doublons. Dans notre exemple, `[2,1]` place le point au service avant les deux revers.

## 5. Exporter le MP4

Utilisez le dossier `H` qui correspond à votre sélection. Vous pouvez donner les numéros à Codex ou lancer vous-même l’une des commandes ci-dessous.

- La première crée `final.mp4` avec votre sélection et une musique originale. Placez le fichier `picks.json` téléchargé dans votre dossier de travail ou indiquez son chemin complet.
- La seconde crée `court-only.mp4` avec les extraits 02 et 01, dans cet ordre, et le son du court seul.

```sh
python "$S/scripts/highlights.py" reel "$H" --picks picks.json --music auto -o final.mp4
python "$S/scripts/highlights.py" reel "$H" --ids 02,01 -o court-only.mp4
```

La commande `reel` assemble les extraits numérotés sans réencoder la vidéo. Elle respecte votre ordre et garde tous les extraits choisis, même si le montage dépasse les 90 secondes prévues. Donnez un nom différent à chaque nouvel export.

### Choisir la bande-son

Les mêmes options s’appliquent à `build` et à `reel`.

| Option | Ce que vous entendrez |
| --- | --- |
| `--music none` | Le son du court seul. C’est le réglage par défaut. |
| `--music auto` | Une musique instrumentale originale dont les temps forts tombent sur les frappes vérifiées, même quand vous revoyez le point sous un autre angle. |
| `--music "/path/to/a song.wav"` | Votre morceau au tempo d’origine, raccourci ou passé en boucle selon la durée du montage. À chaque frappe, le volume baisse et une percussion souligne l’impact. Choisissez un morceau que vous avez le droit d’utiliser. |

Réglez le volume de la musique avec `--volume`, de 0 à 4 (1 par défaut). Écoutez la première et la dernière frappe ainsi que les changements de caméra. Vérifiez que les chapitres suivent votre sélection et que le son et l’image se terminent ensemble.

### Retoucher le montage

Pour changer l’ordre ou la musique, relancez simplement `reel`. Pour décaler un changement de caméra ou prolonger un ralenti, modifiez `plan.json` et relancez `build` dans un nouveau dossier. Conservez les numéros des extraits pour pouvoir réutiliser votre sélection.

Pour vos anciens montages, `reel` accepte aussi les fichiers `Selection.json` sous forme de liste si les extraits `Clips/NN.mp4` sont à 60 images par seconde et que les repères `keytimes` sont comptés depuis le début de chaque extrait.
