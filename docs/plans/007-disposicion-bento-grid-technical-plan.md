# Plan técnico — Spec 007: Disposición bento grid

Fuente autorizada: `docs/specs/007-disposicion-bento-grid/spec.md` (aprobada).

## Alcance

Sustituir la disposición vertical del panel expandido por una cuadrícula bento y reorganizar el modo compacto en bloques. No se modifican la integración con OpenCode, los cálculos, el almacenamiento ni la paleta.

## Disposición del panel expandido

Cuadrícula de 3 columnas y 3 filas:

| Fila | Columnas 0–1 | Columna 2 |
|---|---|---|
| 0 | Contexto y cuota (contexto y cuota dentro de un único bloque) | Costo |
| 1 | Tendencia temporal (vistas Contexto/Tokens/Actividad) | Tokens (total y desglose) |
| 2 | Sesión y proyecto | Recomendaciones |

Debajo de la cuadrícula: fila de controles «Historial global» y «Diagnóstico». Ambas secciones están ocultas por defecto y se muestran al activar su control (RF-5 a RF-7).

## Modo compacto

Bloques apilados verticalmente: gráfico de contexto, tokens, cuota y estado de conexión (RF-11).

## Archivos a modificar

- `src/devpulse/ui/main_window.py`: construcción de la cuadrícula, bloques ocultos bajo demanda y bloque compacto.
- `src/devpulse/ui/components.py`: solo si hace falta ajustar tamaños mínimos de componentes.
- `tests/test_bento_layout.py` (nuevo): pruebas de la disposición.

## Validación

- `python -m pytest` tras cada fase (línea base: 40 pasando, 1 omitida).
- Captura de la vista expandida con renderizado offscreen para comprobar que los seis bloques caben en el tamaño por defecto (RF-3).
- Revisión de la ventana en tamaño reducido (RF-4, casos límite).

## Restricciones

- No ejecutar operaciones Git.
- No cambiar valores por defecto de ventana sin documentarlo en la spec.
