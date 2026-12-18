# Cómo montar un vídeo con tus mejores puntos

[English](highlights.md) · [简体中文](highlights.zh-CN.md) · [Français](highlights.fr.md) · **Español**

Sacas abierto y cierras el punto de derecha. ¿Por dónde cortas el vídeo? Si empiezas justo en el impacto, te pierdes el lanzamiento. Si cortas en cuanto pegas la derecha, ni siquiera se ve dónde bota.

Para montar esa jugada y un intercambio de reveses basta una cámara. Si también grabaste desde el fondo, podrás repetir el punto desde allí o cambiar de plano a mitad del peloteo.

Guarda los vídeos y el plan de montaje en tu equipo, fuera de la carpeta de Tennis Coach. En una terminal de macOS o Linux, activa tu entorno de Python y entra en la carpeta de `side.mp4`. Ajusta `S` a la ruta de instalación de Tennis Coach y `H` a una carpeta nueva para el montaje.

```sh
S="${CODEX_HOME:-$HOME/.codex}/skills/tennis-coach"
H=highlights-output
```

## 1. Escoge los peloteos

Empieza por jugadas de dos a cuatro golpes tuyos. En la del saque y la derecha, cuenta esos dos y deja sin marcar el resto del rival. Tampoco cuentes las bolas que te echan para empezar un ejercicio ni juntes golpes de peloteos distintos.

¿Ya tienes un archivo `index.json` del entrenamiento y has comprobado cuándo golpeaste cada bola? Con este comando puedes hacer una primera selección.

```sh
python "$S/scripts/highlights.py" suggest index.json plan.json --limit 18 --min-hits 2 --max-hits 4
```

El comando propone hasta 18 jugadas, una por peloteo. Busca variedad de golpes según las etiquetas del índice. Para saber si le pegaste bien o si ganaste el punto con ese golpe, tendrás que ver el vídeo. Aprovecha para borrar los golpes marcados por error.

Si el índice solo recoge movimiento, revisa esos tramos y prepara `plan.json` a mano. Si no tienes índice, parte del ejemplo siguiente.

## 2. Marca el principio, los golpes y el final

Toma los tiempos en segundos desde el inicio de la grabación principal. Fíjate en el clip 2. Sacas en el segundo 43 y pegas la derecha en el 46,2. Para ver la jugada completa, corta del 41,1 al 47,8. En JSON los decimales se escriben con punto.

Adapta el ejemplo a tu vídeo y guárdalo como `plan.json` o edita el borrador que ya tienes.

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

Ajusta la velocidad con `speed` (de 0,5 a 1) y la duración con `window` (de 0 a 5 segundos). Usa `1` en `speed` para ver el punto a velocidad normal. El vídeo se guarda a 720p y 60 fotogramas por segundo. La cámara lenta mantiene más tiempo en pantalla cada fotograma original.

### Encuadre

Sin `crop` se ve la imagen completa. Para recortarla, usa `crop` con el formato `[width,height,x,y]`. Indica el ancho, el alto y las coordenadas de la esquina superior izquierda, todo en píxeles y con números pares. Comprueba que salgas de cuerpo entero, incluidos los pies, y que no se salgan del plano la raqueta ni la bola al lanzarla para sacar.

### Si tienes otra cámara

Busca el mismo saque en ambas grabaciones. En el clip 2, el segundo 41,1 de la cámara principal coincide con el 55,1 de la segunda. Ambas deben cubrir el tramo entero. Elige una opción para `angle`.

- Con `{"start": 55.1, "switch": 46.5}` cambias de plano en el segundo 46,5 del vídeo principal, justo después de pegar la derecha.
- Con `{"start": 55.1, "replay": true}` añades al final una repetición del punto entero desde la otra cámara a velocidad normal.

En ambos casos puedes encuadrar la segunda toma con un `crop` dentro de `angle`. El sonido siempre procede de la cámara principal, incluso en la repetición. Comprueba la sincronización en cada clip. Si tienes más cámaras, prepara planes separados o compara las tomas de dos en dos con la herramienta de análisis.

## 4. Prueba distintos órdenes en el navegador

Con el plan listo, genera los clips y un primer montaje en la carpeta vacía `$H`.

```sh
python "$S/scripts/highlights.py" build side.mp4 plan.json "$H" --target 90
```

Si has usado `angle`, añade `--angle court.mp4` con el nombre del vídeo de la segunda cámara.

Con `--target 90`, el programa va añadiendo clips enteros desde el principio de la lista para acercarse a los 90 segundos. Con los dos puntos del ejemplo te quedará un vídeo de unos 16 segundos. Si prefieres ver primero el saque y después los reveses, usa `--ids 2,1`.

Abre `Pick your clips.html` en el navegador. Funciona sin conexión. Deja el archivo en la misma carpeta que `Clips/`, `Previews/`, `Selection.json` y `Highlights.mp4`.

1. Pulsa **First cut** para ver el montaje inicial. Revisa las miniaturas y pulsa en ellas para ver cada clip.
2. Pulsa **Use first cut** para retocar ese montaje o **Clear** para empezar de cero. Añade jugadas con `+`.
3. Cambia el orden con las flechas y pulsa **Play picks** para ver los clips seguidos con el sonido de la pista.
4. Pulsa **Save picks** para descargar `picks.json` o **Copy numbers** para pegar los números en Codex. Algunos navegadores olvidan la selección al cerrar archivos locales.

`picks.json` guarda una lista de enteros sin repetir. Por ejemplo, `[2,1]` pone el saque antes que los reveses. Usa la lista con su carpeta de origen.

## 5. Guarda el vídeo final

Para el primer comando, mueve `picks.json` a tu carpeta de trabajo o indica su ruta completa. El segundo usa los números directamente. Elige un nombre de archivo nuevo para cada montaje.

```sh
python "$S/scripts/highlights.py" reel "$H" --picks picks.json --music auto -o final.mp4
python "$S/scripts/highlights.py" reel "$H" --ids 02,01 -o court-only.mp4
```

`reel` une los clips numerados sin volver a codificar el vídeo. Tendrás un capítulo por clip en el orden elegido, aunque el montaje dure más o menos de 90 segundos. Para cambiar de plano antes o alargar la cámara lenta, modifica `plan.json` y ejecuta `build` en otra carpeta sin cambiar los números.

`reel` también admite el formato antiguo de `Selection.json` en forma de lista, con archivos `Clips/NN.mp4` a 60 fotogramas por segundo y tiempos de impacto (`keytimes`) medidos desde el inicio de cada clip.

### Sonido de pista o música

Puedes elegir el sonido tanto en `build` como en `reel`.

| Opción | Resultado |
| --- | --- |
| `--music none` | Solo el sonido de la pista. Es la opción predeterminada. |
| `--music auto` | Música instrumental original al ritmo de tus golpes. Los tiempos que marcaste en `hits` indican dónde van los acentos, también en las repeticiones. |
| `--music "/path/to/a song.wav"` | Una canción de tu ordenador que tengas permiso para usar. Se recorta o se repite sin cambiar el tempo. Con cada impacto baja el volumen de la música y suena un golpe de percusión. |

Ajusta el volumen de la música con `--volume`, de 0 a 4. El valor inicial es 1.

Escucha el primer golpe, el último y cada cambio de plano. Comprueba que el audio y la imagen terminen a la vez y que los capítulos sigan el orden que elegiste.
