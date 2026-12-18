# Tennis Coach para Codex

[English](../../README.md) · [简体中文](../zh-CN/README.md) · [Français](../fr/README.md) · **Español**

Convierte la grabación de un entrenamiento en una colección de peloteos, un análisis técnico con ejemplos en vídeo o un resumen de tus mejores jugadas que puedes editar en el navegador.

**Tú eliges los clips.** Codex puede proponerte secuencias de golpes consecutivos, mostrar los movimientos a cámara lenta y preparar un primer montaje. Abre el selector local para ver, filtrar, añadir y ordenar los clips. Exporta tu selección o pega los números en Codex. El MP4 final incluye capítulos en el orden que elijas.

| Tarea | Qué obtienes |
| --- | --- |
| Recortar un entrenamiento | Peloteos numerados con marcas de tiempo, un visor local con buscador y la opción de reproducir los clips seguidos |
| Analizar a un jugador o a su rival | Secuencias de fotogramas, observaciones técnicas, una valoración orientativa de cada tipo de golpe y ejercicios |
| Combinar cámaras | Vistas sincronizadas para analizar la técnica, un cambio de ángulo en pleno peloteo o una repetición a velocidad normal |
| Preparar un resumen | Clips MP4 individuales a cámara lenta, imágenes de portada, un primer montaje y un selector que funciona sin conexión |
| Elegir el sonido | Solo el sonido de la pista, música instrumental original sincronizada con los golpes o una pista de música local que baja de volumen en cada impacto |

## Instalación

Pide a Codex que instale la [carpeta de la habilidad](../../skills/tennis-coach) con este mensaje.

> Usa $skill-installer para instalar tennis-coach desde https://github.com/YongkangLi/tennis-coach/tree/main/skills/tennis-coach

Si prefieres instalarla a mano, clona este repositorio y copia `skills/tennis-coach` en el directorio de habilidades de Codex. Conserva la estructura de las subcarpetas. Reinicia Codex para que cargue la habilidad.

Usa Python 3.11 o posterior. Instala FFmpeg y ffprobe y comprueba que estén en tu `PATH`. FFmpeg debe poder codificar vídeo H.264 con libx264 y audio AAC. Si instalaste solo la habilidad, pide a Codex que prepare un entorno de Python con el archivo `requirements.txt` de la habilidad.

Para probar la demo necesitas la carpeta `examples/` del repositorio completo. Si ya tienes una copia, omite este paso.

```sh
git clone https://github.com/YongkangLi/tennis-coach.git
cd tennis-coach
```

Para crear el entorno e instalar las dependencias de Python, abre una terminal de macOS o Linux en la raíz del repositorio y ejecuta estos comandos.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r skills/tennis-coach/requirements.txt
```

Si hace falta, indica a Codex qué entorno de Python debe usar. El análisis de postura con MediaPipe es opcional y requiere un modelo aparte. El análisis visual predeterminado funciona sin él.

## Ejemplos de mensajes para Codex

> $tennis-coach Analiza al jugador de azul en practice.mp4. Compara una derecha ejecutada en equilibrio con otra en la que se precipita. Dame dos ejercicios y clips que pueda volver a ver.

> $tennis-coach Compara las devoluciones de saque de mi rival con sus golpes durante los peloteos. Separa los ejercicios de calentamiento de los puntos de juego libre. Muéstrame qué patrones de juego conviene poner a prueba la próxima vez.

> $tennis-coach Usa side.mp4 y baseline.mp4. Busca peloteos en los que dé al menos dos golpes, sobre todo si me desplazo bien o termino el punto con un golpe limpio. Prepara un primer montaje de 90 segundos y un selector interactivo.

> $tennis-coach Genera un vídeo con los clips 04, 02 y 09, en ese orden. Repite el último peloteo desde la segunda cámara y añade música original sincronizada con los golpes.

## Prueba el selector sin grabaciones

Con el entorno de Python activado, ejecuta el siguiente comando desde la raíz del repositorio para crear la demo en una carpeta nueva.

```sh
python examples/demo.py demo-output
```

Abre `demo-output/Picker/Pick your clips.html`. La demo genera en tu equipo esquemas sencillos de la pista y sonidos de golpes simulados. Añade clips con `+`, ordénalos con las flechas y pulsa **Play picks** para ver la secuencia. Pulsa **Save picks** para descargar `picks.json` o **Copy numbers** para copiar los números y pegarlos en Codex.

Pide a Codex que genere el vídeo con tu selección o prueba este ejemplo con los clips 03 y 01.

```sh
python skills/tennis-coach/scripts/highlights.py reel demo-output/Picker \
  --ids 03,01 --music auto -o demo-output/final.mp4
```

Sustituye `--ids 03,01` por `--picks /path/to/picks.json` para usar la selección exportada. Elige un nombre de archivo distinto para cada montaje. Durante la vista previa oirás el sonido de la pista de cada clip. La música se mezcla al generar el vídeo.

## Cómo trabajar con tus grabaciones

- La [guía de grabación y sincronización de cámaras](../../skills/tennis-coach/references/timing.md) (en inglés) explica la detección de movimiento, los registros locales de golpes, la sincronización de vistas y los recortes.
- La [guía para crear un resumen de tus mejores jugadas](../../skills/tennis-coach/references/highlights.es.md) detalla el formato del plan de montaje y los comandos para marcar los impactos, ajustar la velocidad y el encuadre, combinar ángulos, seleccionar clips y añadir música.
- La [guía de análisis técnico](../../skills/tennis-coach/references/review.md) (en inglés) describe los informes, los capítulos de vídeo y el seguimiento del progreso de cada jugador.

La detección de movimiento señala tramos que podrían contener golpes. Revisa las imágenes para comprobar los golpes antes de valorarlos o sincronizar la música. Usa un registro de golpes compatible o marca en el vídeo los instantes de contacto entre la raqueta y la pelota. La estimación del nivel a partir de un entrenamiento es orientativa. Los patrones que observes en tu rival dependerán de la muestra, de las pelotas que reciba y del tipo de entrenamiento.

Los scripts de procesamiento y los visores HTML funcionan en tu equipo. Usa grabaciones y música que tengas permiso para utilizar. Guarda las grabaciones, los análisis generados y los enlaces a partidos fuera del repositorio. El software no incluye grabaciones, credenciales ni pesos de modelos.

## Pruebas y licencia

Ejecuta `python -m unittest discover -s tests -v` para realizar las pruebas con archivos multimedia sintéticos temporales.

El código nuevo se distribuye bajo la [licencia MIT](../../LICENSE). Los tres componentes de la comunidad incluidos conservan sus propios archivos de licencia y avisos. Consulta los [créditos y detalles del modelo opcional](../../skills/tennis-coach/references/sources.md) (en inglés). Esta habilidad es un proyecto independiente de la comunidad.
