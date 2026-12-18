# Tennis Coach para Codex

[English](../../README.md) · [简体中文](../zh-CN/README.md) · [Français](../fr/README.md) · **Español**

En el calentamiento metes diez derechas cruzadas seguidas. En cuanto jugáis puntos, llegas tarde a la segunda. Si has grabado el entreno, puedes pedirle a Codex que te ayude a ver qué cambia.

> $tennis-coach Soy el de azul en practice.mp4. Compara una derecha que pegue bien plantado en el calentamiento con otra en la que vaya con prisas durante un punto. ¿Cuándo empiezo a preparar el golpe en cada una? Déjame los dos vídeos y un par de ejercicios para el próximo día.

Puedes estudiar el gesto fotograma a fotograma o volver al peloteo para ver qué bola te venía. Si hay suficientes ejemplos, Codex puede darte una valoración técnica orientativa de cada golpe.

## Qué más puedes pedirle a Codex

### Ver los puntos seguidos

> $tennis-coach En practice.mp4 quita los ratos que pasamos recogiendo bolas. Deja el saque entero, desde que empiezo a botar la pelota. Quiero ver todos los puntos seguidos y también por separado.

En el visor del navegador puedes buscar cada peloteo por su número y ver en qué momento empieza en la grabación original.

### Estudiar a tu rival

> $tennis-coach En practice.mp4 soy el de azul. Cuando le saco al revés a mi rival, ¿suele restar cruzado o paralelo? ¿Y qué hace con el revés cuando ya estamos peloteando? Mira por separado el calentamiento, los ejercicios y los puntos que jugamos sin consignas. Enséñame ejemplos y dime qué probarías en el próximo partido.

Ten en cuenta cuántos restos has visto, qué estabais entrenando y qué bolas recibió tu rival. A lo mejor restó tantas veces cruzado porque ese día solo le sacaste abierto.

### Montar un resumen con tus mejores puntos

> $tennis-coach Grabé el mismo partido con dos cámaras, una en el lateral (side.mp4) y otra detrás de la línea de fondo (baseline.mp4). Soy el de azul. Busca puntos en los que pegue al menos dos bolas, sobre todo si llego a una bola corta y cierro el punto en la red. Monta unos 90 segundos y déjame elegir los clips.

Para el resumen basta una cámara. Con dos puedes ver el mismo golpe desde ambos ángulos a la vez, cambiar de plano en mitad del punto o repetirlo entero a velocidad normal.

De cada jugada tendrás un MP4 a cámara lenta y una miniatura. El selector se abre en el navegador y funciona sin conexión. Ahí puedes ver los clips, filtrarlos y ordenarlos. Guarda tu selección o pega los números en Codex.

> $tennis-coach Me quedo con el 04, el 02 y el 09, en ese orden. Repite el último desde el fondo a velocidad normal. Ponle música instrumental original al ritmo de los golpes.

El MP4 final lleva un capítulo por clip. También puedes dejar solo el sonido de la pista o elegir una canción de tu ordenador. En ese caso, la música baja de volumen con cada golpe.

## Cómo instalar Tennis Coach

Copia este mensaje en Codex para instalar [Tennis Coach](../../skills/tennis-coach).

> Usa $skill-installer para instalar tennis-coach desde https://github.com/YongkangLi/tennis-coach/tree/main/skills/tennis-coach

Si prefieres hacerlo a mano, clona el repositorio y copia `skills/tennis-coach` con todas sus subcarpetas en la carpeta de habilidades de Codex. Reinicia Codex al terminar.

Necesitas Python 3.11 o posterior y los programas FFmpeg y ffprobe en tu `PATH`. FFmpeg debe poder codificar vídeo H.264 con libx264 y audio AAC. Si solo has instalado Tennis Coach, pide a Codex que prepare un entorno de Python con el archivo `requirements.txt` de la propia carpeta.

### Cómo preparar la prueba

La prueba usa la carpeta `examples/` del repositorio completo. Si ya lo tienes, sáltate este paso.

```sh
git clone https://github.com/YongkangLi/tennis-coach.git
cd tennis-coach
```

En macOS o Linux, abre una terminal en la raíz del repositorio. Crea el entorno de Python e instala las dependencias.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r skills/tennis-coach/requirements.txt
```

Indica a Codex qué entorno usar si hace falta. El análisis visual funciona sin MediaPipe. La estimación de postura con MediaPipe es opcional y requiere un modelo aparte.

## Prueba a montar dos puntos

Con el entorno activo, ejecuta este comando desde la raíz del repositorio. Creará en tu equipo tres peloteos con dibujos de la pista y sonidos simulados. La carpeta `demo-output` debe ser nueva.

```sh
python examples/demo.py demo-output
```

1. Abre `demo-output/Picker/Pick your clips.html`. Pulsa **First cut** para ver el montaje inicial.
2. Añade el 01 y el 03 con `+`. Usa las flechas para poner el 03 primero.
3. Elige la plataforma en **Export style**. **Play picks** reproduce los clips seguidos con el sonido de la pista. El formato y la música se aplican al exportar.
4. Usa **Copy numbers** para pegar los números en Codex o **Copy request** para copiar el encargo si has elegido una plataforma. **Save picks** descarga `picks.json` con los números en orden y, si la has elegido, la plataforma.

Pídele a Codex que monte el vídeo o une el 03 y el 01 en la terminal.

```sh
python skills/tennis-coach/scripts/highlights.py reel demo-output/Picker \
  --ids 03,01 --music auto -o demo-output/final.mp4
```

Para usar tu selección, sustituye `--ids 03,01` por `--picks /path/to/picks.json` con la ruta del archivo que acabas de descargar. Dale un nombre distinto a cada MP4 que exportes.

## Monta un reel con esos mismos puntos

> $tennis-coach Con los clips de demo-output/Picker, móntame un reel para Instagram. Pon primero el 03 y luego el 01. Titula el primero «De lado a lado» y cuadra la música con los golpes.

```sh
python skills/tennis-coach/scripts/highlights.py reel demo-output/Picker \
  --ids 03,01 --platform instagram --headline "De lado a lado" \
  --music auto -o demo-output/instagram.mp4
```

| `--platform` | Formato | Montaje |
| --- | --- | --- |
| `instagram` | 9:16 | Rótulos sencillos y ritmo ágil |
| `facebook` | 9:16 | Puntos enteros con título para Reels |
| `facebook-feed` | 4:5 | Los mismos puntos y títulos para el feed |
| `tiktok` | 9:16 | Cortes rápidos y énfasis en cada golpe |
| `rednote` | 3:4 | Diario de entreno para Xiaohongshu |

Por defecto se conserva el montaje en 16:9. Para quitar los rótulos, cambia `--headline "De lado a lado"` por `--no-text`. Añade `--keep-timing` para dejar los clips enteros. Quita `--music auto` para oír solo el sonido de la pista. El MP4 se guarda en tu equipo sin publicarse en redes.

## Cuando uses tus propias grabaciones

Para retomar el partido del 12 de abril de 2025, abre `20250412/`. El original sigue en su sitio. En `reports/player/` tienes tu informe y en `reports/opponent/`, el de tu rival. Para cambiar la selección, abre `highlights/`. Los montajes finales van a `videos/`, los vídeos para redes y sus portadas a `social/platform-edits/` y los textos e imágenes para Xiaohongshu a `social/rednote/`.

La detección de movimiento da pistas sobre dónde buscar los peloteos. Antes de valorar un golpe o cuadrarlo con la música, comprueba en el vídeo cuándo toca tu raqueta la pelota. Puedes partir de un registro de golpes compatible o marcar los impactos a mano. Un entrenamiento solo da una idea aproximada de tu nivel.

- [Cómo recortar los peloteos y sincronizar las cámaras](../../skills/tennis-coach/references/timing.md) (en inglés). Incluye la detección de movimiento y el uso de registros de golpes guardados en tu equipo.
- [Cómo montar tus mejores puntos](../../skills/tennis-coach/references/highlights.es.md). Aprende a marcar los golpes, ajustar el encuadre y la cámara lenta, cambiar de plano y añadir música a tu selección.
- [Cómo revisar tu técnica](../../skills/tennis-coach/references/review.md) (en inglés). Explica los informes, los capítulos de vídeo y cómo seguir la evolución de cada jugador.

Los scripts y los visores HTML funcionan en tu equipo. Usa solo vídeos y música que tengas permiso para utilizar. Guarda las grabaciones, los informes y los enlaces a partidos fuera del repositorio. El proyecto no incluye grabaciones, credenciales ni pesos de modelos.

## Pruebas y licencia

Para ejecutar las pruebas, usa `python -m unittest discover -s tests -v`. El programa genera sus propios archivos temporales de audio y vídeo.

Tennis Coach es un proyecto independiente de la comunidad. El código nuevo se distribuye bajo la [licencia MIT](../../LICENSE). Los tres componentes de terceros conservan sus propios archivos de licencia y avisos. Consulta los [créditos y detalles del modelo opcional](../../skills/tennis-coach/references/sources.md) (en inglés).
