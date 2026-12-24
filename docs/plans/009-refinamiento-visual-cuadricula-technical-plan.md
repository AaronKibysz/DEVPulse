# Plan técnico — Spec 009: Refinamiento visual de la cuadrícula

Fuente autorizada: `docs/specs/009-refinamiento-visual-cuadricula/spec.md` (aprobada).

## Enfoque

- Un único componente de cabecera (`SectionHeader`) con icono, título y acción opcional, usado en todos los bloques.
- Constantes de espaciado y radio compartidas (`theme.py`: `CARD_MARGINS`, `RADIUS`, `SPACING`) para todas las tarjetas.
- Un solo estilo de botón secundario para acciones de bloque; el acento queda para la acción principal de la barra superior.
- Las gráficas reciben el espacio sobrante de su bloque con un tamaño mínimo menor y leyenda visible.
- Historial y diagnóstico se colocan en una barra alineada con la cuadrícula.
- El modo compacto reutiliza las mismas constantes de color y tipografía.

## Archivos a modificar

- `src/devpulse/ui/components.py`: `SectionHeader` con acción opcional.
- `src/devpulse/ui/theme.py`: constantes y estilos compartidos.
- `src/devpulse/ui/main_window.py`: barra superior, cabeceras, barra de historial y diagnóstico, compacto.
- `src/devpulse/ui/context_chart.py`: leyenda y tamaño de ejes.
- `tests/test_bento_layout.py` y nuevas pruebas de uniformidad.

## Restricciones

- No ejecutar operaciones Git.
- No modificar `~/.devpulse/settings.json` del usuario.
- No usar reemplazos por lotes sin verificar el número de coincidencias.
