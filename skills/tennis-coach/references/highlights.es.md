# Mejores jugadas y montajes personalizados

[English](highlights.md) · [简体中文](highlights.zh-CN.md) · [Français](highlights.fr.md) · **Español**

Basta con una sola cámara. Guarda los vídeos y el plan de montaje en una carpeta local fuera de la carpeta de la habilidad. En una terminal de macOS o Linux, activa tu entorno de Python y entra en la carpeta que contiene `side.mp4`. Asigna a `S` la ruta de la habilidad instalada y a `H` la de una carpeta de salida nueva. Ajusta las rutas si es necesario.

```sh
S="${CODEX_HOME:-$HOME/.codex}/skills/tennis-coach"
H=highlights-output
```

## 1. Elige las jugadas candidatas

Si el índice de la sesión o del análisis incluye tiempos de golpe verificados, empieza con este comando.

```sh
python "$S/scripts/highlights.py" suggest index.json plan.json --limit 18 --min-hits 2 --max-hits 4
```

El borrador da prioridad a las secuencias con golpes variados e incluye una por peloteo. Se basa en las etiquetas de los golpes. No puede evaluar la calidad del gesto técnico ni confirmar si un golpe fue ganador. Revisa cada secuencia, elimina los impactos detectados por error y ordena la lista según el montaje que tengas en mente. Si el índice solo indica cuándo hubo movimiento, revisa los tramos propuestos y escribe el plan directamente. No cuentes como golpes las pelotas que se lanzan para iniciar un ejercicio ni juntes golpes de peloteos distintos como si fueran consecutivos.

Salvo que el usuario indique otra preferencia, busca secuencias de dos a cuatro golpes consecutivos del jugador elegido. Deja tiempo al principio para ver la preparación y al final para ver cómo recupera la posición o cómo aterriza tras un salto. Abre con un golpe llamativo, combina distintos tipos de desplazamiento y cierra con un final claro. Describe lo que se ve. Conserva la numeración de los clips una vez que el usuario haya visto el selector.

## 2. Edita el plan

Los tiempos de `start`, `end`, `hits` y `poster` se expresan en segundos desde el inicio de la grabación principal. En `hits`, anota en orden cronológico los instantes en que la raqueta del jugador elegido entra en contacto con la pelota. Este ejemplo muestra un plan completo con una sola cámara.

Guarda los cambios en `plan.json`. Si no tienes un índice de golpes, adapta este ejemplo a tu grabación.

```json
{
  "title": "Entrenamiento desde el fondo de la pista",
  "clips": [
    {
      "number": 1,
      "title": "Revés en carrera",
      "category": "Desplazamiento",
      "detail": "Dos reveses con un cambio de dirección.",
      "start": 12.5,
      "end": 19.1,
      "hits": [13.8, 17.6],
      "poster": 17.7
    },
    {
      "number": 2,
      "title": "Saque y derecha",
      "category": "Saque",
      "start": 41.1,
      "end": 47.8,
      "hits": [43.0, 46.2]
    }
  ]
}
```

Los campos obligatorios de cada clip son `number` (un entero positivo que no se repita), `start`, `end` y `hits`. Cada clip puede abarcar hasta 180 segundos. Para peloteos más largos, usa `trim.py`. También puedes ajustar estas opciones en cada clip.

- **Cámara lenta.** `speed` admite valores de 0,5 a 1 y `window` de 0 a 5 segundos. Por defecto, cada impacto queda en el centro de un tramo de 0,48 segundos a media velocidad, con transiciones suaves a ambos lados. Usa `speed` con valor `1` para reproducir a velocidad normal. Los tramos que se solapan comparten la misma escala de tiempo. El audio se ralentiza junto con la imagen. El vídeo se genera a 720p y 60 fotogramas por segundo. La cámara lenta prolonga la duración de los fotogramas originales.
- **Encuadre.** Especifica `crop` como `[width,height,x,y]` (ancho, alto y coordenadas de origen) con valores pares en píxeles. Asegúrate de que se vean el jugador de cuerpo entero, los pies, la raqueta y el lanzamiento de la pelota en el saque. Si omites `crop`, la imagen completa se ajusta al encuadre.
- **Cambio de cámara.** Para el clip 2, puedes asignar a `angle` el valor `{"start": 55.1, "switch": 46.5}`. En este ejemplo, el segundo 55,1 de la segunda grabación corresponde al 41,1 de la principal. El cambio de ángulo se produce en el segundo 46,5 de la principal. Las dos cámaras deben cubrir el mismo tramo de juego.
- **Repetición desde otra cámara.** También puedes asignar a `angle` el valor `{"start": 55.1, "replay": true}` para añadir al final una repetición de todo el peloteo a velocidad normal desde la segunda cámara. En ambos modos puedes incluir un `crop` independiente dentro de `angle`. El sonido de la pista procede siempre de la grabación principal, incluso durante la repetición. Comprueba la sincronización en cada fragmento. Si tienes más ángulos, usa planes separados o la herramienta de análisis que permite comparar dos vistas.

## 3. Genera los clips candidatos y el selector

```sh
python "$S/scripts/highlights.py" build side.mp4 plan.json "$H" --target 90
```

Añade `--angle court.mp4` si algún clip incluye `angle`. El valor de `--target` es la duración deseada en segundos. Para el primer montaje, el programa toma los clips desde el principio de la lista hasta acercarse lo máximo posible a esa duración. También puedes indicar los clips y el orden con `--ids 2,1`. Usa una carpeta de salida vacía. Revisa el montaje exportado y cada imagen de portada antes de mostrar el resultado.

Abre `Pick your clips.html` en un navegador. Mantén el archivo junto a `Clips/`, `Previews/`, `Selection.json` y `Highlights.mp4`. La página funciona sin conexión. Añade clips con `+`, ordénalos con las flechas y pulsa **Play picks** para verlos en ese orden. La vista previa reproduce cada clip con el sonido de la pista. Pulsa **Save picks** para descargar `picks.json` o **Copy numbers** para copiar los números y pegarlos en Codex. El almacenamiento del navegador es opcional y puede no estar disponible para archivos locales. La selección se guarda como una lista JSON de números enteros sin repetir, por ejemplo `[2,1]`.

## 4. Genera el vídeo con la selección del usuario

El primer comando usa el archivo `picks.json` que descargaste. Muévelo a tu carpeta de trabajo o indica su ruta completa. El segundo comando usa directamente los números de los clips.

```sh
python "$S/scripts/highlights.py" reel "$H" --picks picks.json --music auto -o final.mp4
python "$S/scripts/highlights.py" reel "$H" --ids 02,01 -o court-only.mp4
```

Usa la selección con la carpeta de la que procede. Respeta el orden elegido aunque el montaje dure más o menos de lo previsto. Para ajustar el instante en que cambia la cámara o la duración de la cámara lenta, modifica el plan original y vuelve a generar los clips en otra carpeta con los mismos números. El comando `reel` reutiliza los clips numerados sin volver a codificar el vídeo. También acepta el formato anterior de `Selection.json` en forma de lista, con archivos `Clips/NN.mp4` a 60 fotogramas por segundo y tiempos clave relativos al inicio de cada clip.

Tanto `build` como `reel` admiten `--music none` (sin música, opción predeterminada), `--music auto` o `--music "/path/to/a song.wav"`. El modo `auto` genera música instrumental original y sincroniza los acentos rítmicos con los golpes verificados, incluidas las repeticiones. Si aportas una pista, se conserva su tempo y se repite o se recorta para ajustarla a la duración del montaje. En cada impacto, la música baja de volumen y se añade un acento de percusión. Usa música que el usuario tenga permiso para utilizar. Ajusta `--volume` entre 0 y 4. El valor predeterminado es 1.

Escucha la mezcla alrededor del primer y del último impacto y en cada cambio de cámara. Comprueba que el audio y el vídeo terminen a la vez y que los capítulos coincidan con la selección.
