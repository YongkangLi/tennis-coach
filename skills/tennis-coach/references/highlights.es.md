# Cómo montar un vídeo con tus mejores puntos

[English](highlights.md) · [简体中文](highlights.zh-CN.md) · [Français](highlights.fr.md) · **Español**

Sacas abierto y cierras el punto de derecha. ¿Por dónde cortas el vídeo? Si empiezas justo en el impacto, te pierdes el lanzamiento. Si cortas en cuanto pegas la derecha, ni siquiera se ve dónde bota.

Para montar esa jugada y un intercambio de reveses basta una cámara. Si también grabaste desde el fondo, podrás repetir el punto desde allí o cambiar de plano a mitad del peloteo.

En una terminal de macOS o Linux, activa tu entorno de Python y entra en la carpeta de `side.mp4`, fuera de la de Tennis Coach. El vídeo original se queda donde está.

Cambia `20250412` por la fecha del partido, con el año, el mes y el día seguidos. Si ya tienes un informe de ese partido, pon en `D` la ruta de la misma carpeta con fecha. En `highlights/` (`H`) tendrás el selector y los clips.

Usa la misma terminal para todos los pasos. El último comando te muestra la ruta del plan de montaje en la carpeta temporal `T`.

```sh
S="${CODEX_HOME:-$HOME/.codex}/skills/tennis-coach"
D=20250412
H="$D/highlights"
T=$(mktemp -d)
python "$S/scripts/workspace.py" "$D" --prepare highlights
printf '%s\n' "$T/plan.json"
```

## 1. Escoge los peloteos

Empieza por jugadas de dos a cuatro golpes tuyos. En la del saque y la derecha, cuenta esos dos y deja sin marcar el resto del rival. Tampoco cuentes las bolas que te echan para empezar un ejercicio ni juntes golpes de peloteos distintos.

¿Ya tienes un archivo `index.json` del entrenamiento y has comprobado cuándo golpeaste cada bola? Con este comando puedes hacer una primera selección.

```sh
python "$S/scripts/highlights.py" suggest "$D/reports/player/index.json" \
  "$T/plan.json" --limit 18 --min-hits 2 --max-hits 4
```

El comando propone hasta 18 jugadas, una por peloteo. Busca variedad de golpes según las etiquetas del índice. Para saber si le pegaste bien o si ganaste el punto con ese golpe, tendrás que ver el vídeo. Aprovecha para borrar los golpes marcados por error.

Si el índice solo recoge movimiento, revisa esos tramos y prepara `plan.json` a mano. Si no tienes índice, parte del ejemplo siguiente.

## 2. Marca el principio, los golpes y el final

Toma los tiempos en segundos desde el inicio de la grabación principal. Fíjate en el clip 2. Sacas en el segundo 43 y pegas la derecha en el 46,2. Para ver la jugada completa, corta del 41,1 al 47,8. En JSON los decimales se escriben con punto.

Adapta el ejemplo a tu vídeo y guárdalo como `plan.json` en la ruta que te mostró la terminal. Si ya tienes un borrador, edítalo ahí mismo.

```json
{
  "title": "Peloteos desde el fondo y puntos con saque",
  "clips": [
    {
      "number": 1,
      "title": "Revés en carrera",
      "category": "Juego de pies",
      "detail": "Un revés cruzado y otro paralelo.",
      "start": 12.5,
      "end": 19.1,
      "hits": [13.8, 17.6],
      "poster": 17.7
    },
    {
      "number": 2,
      "title": "Saque abierto y derecha",
      "category": "Saque",
      "start": 41.1,
      "end": 47.8,
      "hits": [43.0, 46.2]
    }
  ]
}
```

| Campo obligatorio | Qué anotar |
| --- | --- |
| `number` | Un entero positivo distinto para cada clip. Conserva los números una vez que abras el selector. |
| `start` | El inicio del corte. Deja que se vea la preparación del primer golpe. |
| `hits` | Los contactos de tu raqueta con la bola, en orden y dentro del corte. Si sigues a otro jugador, marca solo sus golpes. |
| `end` | El final del corte. Deja margen para ver cómo recuperas la posición o caes tras un salto. |

Cada corte puede abarcar hasta 180 segundos de la grabación. Para peloteos más largos, usa `trim.py`.

Con `poster` eliges el fotograma de la miniatura en segundos del vídeo principal. Si lo omites, se toma el último golpe. Describe solo lo que se ve. Si la bola sale de plano, mejor «Revés paralelo» que «Revés ganador».

Pon primero en `plan.json` un golpe que llame la atención. Alterna los desplazamientos laterales con alguna subida a la red y cierra con un punto en el que se vea bien el desenlace.

## 3. Ajusta cada jugada

### Cámara lenta

Por defecto, cada impacto queda en el centro de un tramo de 0,48 segundos a media velocidad. La transición es suave y el sonido se ralentiza con la imagen. Si dos tramos se solapan, la parte común se ralentiza una sola vez.

Ajusta la velocidad con `speed` (de 0,5 a 1) y la duración con `window` (de 0 a 5 segundos). Usa `1` en `speed` para ver el punto a velocidad normal. Cada clip se guarda a 720p y 60 fotogramas por segundo. La cámara lenta mantiene más tiempo en pantalla cada fotograma original.

### Encuadre

Sin `crop` se ve la imagen completa. Para recortarla, usa `crop` con el formato `[width,height,x,y]`. Indica el ancho, el alto y las coordenadas de la esquina superior izquierda, todo en píxeles y con números pares. Comprueba que salgas de cuerpo entero, incluidos los pies, y que no se salgan del plano la raqueta ni la bola al lanzarla para sacar.

### Si tienes otra cámara

Busca el mismo saque en ambas grabaciones. En el clip 2, el segundo 41,1 de la cámara principal coincide con el 55,1 de la segunda. Ambas deben cubrir el tramo entero. Elige una opción para `angle`.

- Con `{"start": 55.1, "switch": 46.5}` cambias de plano en el segundo 46,5 del vídeo principal, justo después de pegar la derecha.
- Con `{"start": 55.1, "replay": true}` añades al final una repetición del punto entero desde la otra cámara a velocidad normal.

En ambos casos puedes encuadrar la segunda toma con un `crop` dentro de `angle`. El sonido siempre procede de la cámara principal, incluso en la repetición. Comprueba la sincronización en cada clip. Si tienes más cámaras, prepara planes separados o compara las tomas de dos en dos con la herramienta de análisis.

## 4. Prueba distintos órdenes en el navegador

Con el plan listo, genera los clips y un primer montaje en la carpeta vacía `$H`. Si has usado `angle`, añade `--angle court.mp4` al final del primer comando con el nombre del vídeo de la segunda cámara.

```sh
python "$S/scripts/highlights.py" build side.mp4 "$T/plan.json" "$H" --target 90
python "$S/scripts/workspace.py" "$D"
```

El segundo comando crea dos accesos directos en la carpeta del partido. Desde `clips/` puedes ver los clips y desde `frames/`, las miniaturas. Si tu sistema no admite estos accesos, abre `highlights.html` en cada carpeta y pulsa el enlace. Los archivos se guardan una sola vez.

Con `--target 90`, el programa añade clips desde el principio de la lista hasta acercarse a los 90 segundos. Tiene en cuenta la duración de cada jugada en el formato elegido. Con los dos puntos del ejemplo, el montaje original dura unos 16 segundos. Para ver primero el saque y después los reveses, usa `--ids 2,1`.

En `highlights/` encontrarás `Pick your clips.html`. Ábrelo en el navegador. Funciona sin conexión. Deja el archivo en la misma carpeta que `Clips/`, `Previews/`, `Selection.json` y `Highlights.mp4`.

1. Pulsa **First cut** para ver el montaje inicial. Revisa las miniaturas y pulsa en ellas para ver cada clip.
2. Pulsa **Use first cut** para retocar ese montaje o **Clear** para empezar de cero. Añade jugadas con `+`.
3. Cambia el orden con las flechas y elige el formato en **Export style**. **Play picks** reproduce los clips originales seguidos, con el sonido de la pista. El contador suma su duración completa. Los recortes, los rótulos y la música se aplican al exportar.
4. Para pasarle tu selección a Codex, pulsa **Copy numbers** si mantienes el formato original o **Copy request** si has elegido una red social. Pega el resultado en Codex.

También puedes descargar `picks.json` con **Save picks**. Si pones el saque antes que los reveses, se guarda `[2,1]` en el formato original o `{"ids":[2,1],"platform":"instagram"}` si eliges Instagram. Usa cada número una sola vez y conserva la selección con su carpeta de origen. Algunos navegadores la olvidan al cerrar la página.

## 5. Guarda el vídeo final

El primer comando usa el orden y el formato de `picks.json` y añade música. Guarda el archivo descargado en `highlights/` o indica su ruta completa. El segundo monta los dos puntos en horizontal con el sonido de la pista. Los dos guardan el vídeo en `videos/`. Si elegiste una red social, guarda el vídeo y la portada en `social/platform-edits/` como en el ejemplo de TikTok de más abajo. Elige nombres nuevos para cada vídeo y cada portada.

```sh
python "$S/scripts/highlights.py" reel "$H" --picks "$H/picks.json" \
  --music auto -o "$D/videos/final.mp4"
python "$S/scripts/highlights.py" reel "$H" --ids 02,01 -o "$D/videos/court-only.mp4"
```

`reel` respeta tu selección y crea un capítulo por clip, sin ajustar el montaje a los 90 segundos. En el formato original une los clips sin volver a codificar el vídeo. Para redes, los vuelve a codificar con el nuevo encuadre. Todo se guarda en tu equipo, sin publicar nada.

Para cambiar de plano antes o alargar la cámara lenta, modifica `plan.json` y ejecuta `build` en otra carpeta sin cambiar los números. `reel` también admite el antiguo `Selection.json` en forma de lista, con archivos `Clips/NN.mp4` a 60 fotogramas por segundo y tiempos de impacto (`keytimes`) medidos desde el inicio de cada clip.

### El mismo punto en vertical

¿Quieres que se vea toda tu rutina de saque o prefieres empezar justo antes del golpe? Prueba estos montajes con `build` o `reel`. Si indicas `--platform`, se usa ese formato aunque hayas guardado otro en `picks.json`.

| `--platform` | Formato | Cómo queda la jugada |
| --- | --- | --- |
| `original` | 16:9 | Clips enteros en horizontal. Es la opción predeterminada. |
| `instagram` | 9:16 | Menos tiempo antes y después de los golpes. Con la pista entera se añade una tira de fotogramas. |
| `tiktok` | 9:16 | Cortes directos, aún más cerca del primer y del último golpe, y una marca de color en cada impacto. |
| `facebook` | 9:16 | Reels con puntos enteros, título y, si lo has escrito, el comentario de `detail`. |
| `facebook-feed` | 4:5 | El mismo montaje de Facebook Reels, adaptado al feed. |
| `rednote` | 3:4 | Diario de entreno con cada punto entero, su título y el comentario opcional de `detail`. |

Para TikTok, prueba a abrir con el saque. Este ejemplo cambia el título del primer clip y guarda en `social/platform-edits/` el vídeo y una portada del momento en que golpeas la bola.

```sh
python "$S/scripts/highlights.py" reel "$H" --ids 02,01 --platform tiktok \
  --headline 'Saque abierto y derecha al hueco' --music auto \
  --cover "$D/social/platform-edits/tiktok.jpg" -o "$D/social/platform-edits/tiktok.mp4"
```

- Si se pierde el lanzamiento del saque, añade `--keep-timing` para conservar el principio y el final de cada clip.
- Para quitar los rótulos y los gráficos, sustituye `--headline` y su texto por `--no-text`. Para cambiar la letra, indica la ruta de una fuente local con `--font`.
- Por defecto se ve toda la pista que sale en el clip. Prueba `--zoom 1.4` para acercarte un poco o usa `--focus-x 0.5` sin zoom para llenar la pantalla con un recorte fijo centrado. Revisa el punto entero, sobre todo si corres a por una bola abierta. Comprueba que se vean la pelota, los pies y la raqueta en todo momento.

En las jugadas con dos cámaras se conserva el final del clip para que se vea el bote. Si usas solo `--zoom`, esas jugadas mantienen el plano entero. Añade `--focus-x` si también quieres recortarlas.

Si tu selector aún no tiene estos formatos, ejecuta `python "$S/scripts/highlights.py" picker "$H"` y abre `Choose export style.html`. La página original se conserva.

### Sonido de pista o música

Elige el sonido en cada exportación, tanto con `build` como con `reel`. La mezcla se ajusta a los cortes del montaje final.

| Opción | Resultado |
| --- | --- |
| `--music none` | Solo el sonido de la pista. Es la opción predeterminada. |
| `--music auto` | Música instrumental original al ritmo de tus golpes. Los tiempos que marcaste en `hits` indican dónde van los acentos, también en las repeticiones. |
| `--music "/path/to/a song.wav"` | Una canción de tu ordenador que tengas permiso para usar. Se recorta o se repite sin cambiar el tempo. Con cada impacto baja el volumen de la música y suena un golpe de percusión. |

Ajusta el volumen de la música con `--volume`, de 0 a 4. El valor inicial es 1.

Escucha el primer golpe, el último y cada cambio de plano. Comprueba que el audio y la imagen terminen a la vez y que los capítulos sigan el orden que elegiste.
