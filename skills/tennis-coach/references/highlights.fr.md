# Faire un montage de vos plus beaux points

[English](highlights.md) · [简体中文](highlights.zh-CN.md) · **Français** · [Español](highlights.es.md)

Service extérieur, puis coup droit dans le court ouvert. Si vous ne gardez que le coup droit, on se demande où est passé le relanceur. En remontant jusqu’au lancer de balle, on voit tout de suite comment vous l’avez déporté.

Une seule caméra suffit. Vous allez d’abord choisir où couper chaque échange et placer les ralentis dans `plan.json`. Vous déciderez ensuite dans votre navigateur quels extraits garder et dans quel ordre. Si vous avez déjà le fichier `Pick your clips.html`, passez à l’étape 4 après avoir défini `S`, `D` et `H` ci-dessous.

## Avant de commencer

Sous macOS ou Linux, ouvrez un terminal, activez votre environnement Python et placez-vous dans le dossier qui contient `side.mp4`, en dehors du dossier de Tennis Coach. La vidéo d’origine reste à sa place.

Remplacez `20250412` par la date de la séance, dans l’ordre année, mois, jour. Si vous avez déjà un bilan de cette séance, indiquez dans `D` le chemin du dossier daté qui le contient. Vous retrouverez votre sélection dans `highlights/` (`H`).

Gardez le même terminal ouvert pour la suite. La dernière commande affiche le chemin du plan de montage dans le dossier temporaire `T`.

```sh
S="${CODEX_HOME:-$HOME/.codex}/skills/tennis-coach"
D=20250412
H="$D/highlights"
T=$(mktemp -d)
python "$S/scripts/workspace.py" "$D" --prepare highlights
printf '%s\n' "$T/plan.json"
```

## 1. Repérer les points à garder

**Vous avez déjà vérifié les frappes dans l’index de la séance ou du bilan ?** Demandez une première sélection de 18 extraits au maximum.

```sh
python "$S/scripts/highlights.py" suggest "$D/reports/player/index.json" \
  "$T/plan.json" --limit 18 --min-hits 2 --max-hits 4
```

Vous obtenez au plus un extrait par échange. La commande `suggest` s’appuie sur les types de coups indiqués dans l’index pour varier les enchaînements. Elle ne sait pas si vous avez bien frappé la balle ni si le coup est gagnant. Revoyez chaque passage et supprimez les frappes repérées à tort.

**Vous avez seulement la vidéo ou un index des mouvements ?** Repérez à l’image les moments où la balle touche votre cordage, puis créez `plan.json` à partir de l’exemple de l’étape 2.

Visez **deux à quatre de vos frappes à la suite dans le même échange**. Si vous montez sur un revers et interceptez le passing à la volée, notez le revers et la volée. Au panier, ne comptez pas les balles envoyées par votre prof. Ne raccordez pas deux échanges pour en faire un seul.

Laissez le temps de voir la préparation, puis le replacement ou la réception au sol après le dernier coup. Ouvrez sur l’un de vos plus beaux points. Variez les déplacements, d’une défense en bout de course à une montée au filet, puis terminez sur un point dont on voit l’issue. Pour les titres, tenez-vous à ce que montre l’image. Si la balle sort du cadre avant le rebond, « Revers long de ligne » suffit.

## 2. Choisir où couper et où ralentir

Ouvrez `plan.json` à l’emplacement indiqué plus haut ou créez-le à cet endroit sur le modèle ci-dessous. L’exemple fonctionne avec une seule caméra.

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

Chaque extrait est en 720p à 60 images par seconde. Au ralenti, les images filmées restent plus longtemps à l’écran.

### Avec une deuxième caméra

Prenons le service de l’extrait 2. Vous avez repéré le même début de séquence à 41,1 s sur la vidéo principale et à 55,1 s sur la seconde. Vérifiez que les deux caméras ont filmé l’extrait en entier, puis choisissez l’une des deux valeurs pour `angle`.

| Ce que vous voulez voir | Valeur du champ `angle` |
| --- | --- |
| Changer d’angle juste après le coup droit, à 46,5 s sur la vidéo principale | `{"start": 55.1, "switch": 46.5}` |
| Revoir tout l’extrait à vitesse réelle sous l’autre angle, à la suite du premier passage | `{"start": 55.1, "replay": true}` |

Vous pouvez ajouter le champ `crop` dans `angle` pour recadrer la seconde vue indépendamment de la première. Le son vient toujours de la caméra principale, même quand le point repasse sous l’autre angle. Vérifiez sur chaque extrait que le bruit de la frappe coïncide avec le contact balle-raquette. Si vous avez filmé sous plus de deux angles, préparez plusieurs plans de montage ou utilisez l’outil d’analyse côte à côte.

## 3. Créer les extraits et un premier montage

Vérifiez que le dossier désigné par `H` est vide. Si vous avez renseigné `angle` dans au moins un extrait, ajoutez `--angle court.mp4` à la fin de la première commande.

```sh
python "$S/scripts/highlights.py" build side.mp4 "$T/plan.json" "$H" --target 90
python "$S/scripts/workspace.py" "$D"
```

La commande `build` crée tous les extraits. Pour le premier montage, elle les prend dans l’ordre de la liste et s’arrête au plus près de la durée visée avec `--target`, ici 90 secondes. Avec nos deux points, vous obtiendrez environ 16 secondes de vidéo. Envie de commencer par le service ? Ajoutez `--ids 2,1` pour placer le 02 avant le 01.

La seconde commande crée deux raccourcis dans le dossier de la séance. Vous accédez aux extraits par `clips/` et aux vignettes par `frames/`, sans dupliquer les fichiers. Si votre système ne permet pas de créer ces raccourcis, ouvrez le lien dans `highlights.html` dans chacun de ces dossiers.

## 4. Faire votre sélection dans le navigateur

Dans `highlights/`, ouvrez `Pick your clips.html`. La page fonctionne hors ligne. Laissez-la dans le même dossier que `Clips/`, `Previews/`, `Selection.json` et `Highlights.mp4`.

1. Regardez le premier montage avec **First cut** et vérifiez les vignettes. Le filtre **Alternates** vous montre les extraits laissés de côté.
2. Pour partir du premier montage, cliquez sur **Use first cut**. Pour repartir de zéro, choisissez **Clear**.
3. Ajoutez les extraits avec `+` et changez l’ordre avec les flèches sous **Your picks**. **Play picks** enchaîne les extraits entiers avec le son du court. Le compteur indique leur durée cumulée, avant les éventuelles coupes à l’export.
4. Dans **Export style**, gardez **Original (landscape)** ou choisissez une plateforme. Pour le format d’origine, **Copy numbers** copie les numéros. Pour les réseaux sociaux, **Copy request** copie la demande complète, plateforme comprise. Collez le résultat dans Codex.

Le navigateur ne mémorise pas toujours vos choix. Avant de fermer la page, cliquez sur **Save picks** pour télécharger `picks.json`. Vous y retrouverez les numéros dans l’ordre, sans doublons. Pour commencer par le service, puis montrer les deux revers, vous aurez `[2,1]` en format d’origine ou `{"ids":[2,1],"platform":"instagram"}` si vous avez choisi Instagram.

## 5. Exporter le MP4

Utilisez le dossier `H` qui correspond à votre sélection. Le format choisi, l’habillage et la musique s’appliquent à l’export. Les deux commandes ci-dessous enregistrent le montage horizontal dans `videos/`. Si vous avez choisi une plateforme, enregistrez plutôt le MP4 et sa couverture dans `social/platform-edits/`, comme dans l’exemple TikTok plus bas. Rien n’est publié en ligne.

- La première commande crée `final.mp4` avec votre sélection et une musique originale. Placez le fichier `picks.json` téléchargé dans `highlights/` ou indiquez son chemin complet.
- La seconde crée `court-only.mp4` avec les extraits 02 et 01, dans cet ordre, et le son du court seul.

```sh
python "$S/scripts/highlights.py" reel "$H" --picks "$H/picks.json" \
  --music auto -o "$D/videos/final.mp4"
python "$S/scripts/highlights.py" reel "$H" --ids 02,01 -o "$D/videos/court-only.mp4"
```

Avec `reel`, vous gardez tous les extraits dans l’ordre choisi, quelle que soit la durée visée au départ. Seul le format d’origine permet de les assembler sans réencoder la vidéo.

### Adapter le montage aux réseaux sociaux

Pour TikTok, essayez d’ouvrir sur le service avec un titre court. Vous retrouverez la vidéo et sa couverture, prise au moment de la première frappe, dans `social/platform-edits/`. Choisissez de nouveaux noms pour le MP4 et le JPEG à chaque export.

```sh
python "$S/scripts/highlights.py" reel "$H" --ids 02,01 --platform tiktok \
  --headline 'Service extérieur, court ouvert' --music auto \
  --cover "$D/social/platform-edits/tiktok.jpg" -o "$D/social/platform-edits/tiktok.mp4"
```

Les options de montage fonctionnent avec `build` et `reel`. Si vous précisez `--platform`, votre choix l’emporte sur celui de `picks.json`. Voici quelques idées de montage selon le format.

| `--platform` | Format | Montage |
| --- | --- | --- |
| `original` | 16:9 | Extraits entiers, tels que vous les avez vus dans **Play picks**. C’est le réglage par défaut. |
| `instagram` | 9:16 | Début et fin d’extrait raccourcis. Sans zoom, trois vignettes sous la vue d’ensemble décomposent la première frappe. |
| `tiktok` | 9:16 | Coupes franches au plus près des frappes. Des repères colorés s’allument au rythme des impacts. |
| `facebook` | 9:16 | Points entiers pour les Reels, avec le titre et la légende (`detail`) si vous l’avez renseignée. |
| `facebook-feed` | 4:5 | Même montage pour le fil d’actualité Facebook. |
| `rednote` | 3:4 | Carnet d’entraînement pour Xiaohongshu, avec les points entiers, leur titre et la légende éventuelle. |

- **Pour garder le lancer de balle et le replacement**, ajoutez `--keep-timing` à votre commande pour Instagram ou TikTok. Vous conserverez le début et la fin de chaque extrait.
- **Pour les titres**, `--headline` change celui du premier extrait. Précisez le chemin d’une police locale avec `--font`. Pour enlever tout l’habillage, remplacez `--headline` et son texte par `--no-text`.
- **Pour resserrer le cadre**, essayez `--zoom 1.4`. Par défaut, vous gardez toute la largeur du court. Avec `--focus-x 0.5` seul, un cadrage fixe au centre remplit l’écran. Revoyez chaque point en entier pour vérifier que la balle, la raquette et les deux joueurs restent visibles, y compris en bout de course.

Sur les extraits à deux caméras, le montage garde la fin du point pour laisser voir le rebond. Avec `--zoom` seul, ces extraits restent en plan large. Pour les recadrer aussi, précisez `--focus-x`.

Si votre ancien sélecteur ne propose pas ces formats, lancez `python "$S/scripts/highlights.py" picker "$H"` et ouvrez `Choose export style.html`. La page d’origine reste en place.

### Choisir la bande-son

La musique reste facultative dans tous les formats, avec `build` comme avec `reel`.

| Option | Ce que vous entendrez |
| --- | --- |
| `--music none` | Le son du court seul. C’est le réglage par défaut. |
| `--music auto` | Une musique instrumentale originale dont les temps forts tombent sur les frappes vérifiées, même quand vous revoyez le point sous un autre angle. |
| `--music "/path/to/a song.wav"` | Votre morceau au tempo d’origine, raccourci ou passé en boucle selon la durée du montage. À chaque frappe, le volume baisse et une percussion souligne l’impact. Choisissez un morceau que vous avez le droit d’utiliser. |

Réglez le volume de la musique avec `--volume`, de 0 à 4 (1 par défaut). Écoutez la première et la dernière frappe ainsi que les changements de caméra. Vérifiez que les chapitres suivent votre sélection et que le son et l’image se terminent ensemble.

### Retoucher le montage

Pour changer l’ordre ou la musique, relancez simplement `reel`. Pour décaler un changement de caméra ou prolonger un ralenti, modifiez `plan.json` et relancez `build` dans un nouveau dossier. Conservez les numéros des extraits pour pouvoir réutiliser votre sélection.

Pour vos anciens montages, `reel` accepte aussi les fichiers `Selection.json` sous forme de liste si les extraits `Clips/NN.mp4` sont à 60 images par seconde et que les repères `keytimes` sont comptés depuis le début de chaque extrait.
