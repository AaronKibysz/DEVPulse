# Plan técnico — Spec 008: Paleta sobria

Fuente autorizada: `docs/specs/008-paleta-sobria/spec.md` (aprobada).

## Enfoque

- `theme.py` guarda dos paletas (`NEON_COLORS` y `SOBER_COLORS`) con las mismas claves. Al aplicar el tema se actualiza `COLORS` con la paleta elegida, de modo que los componentes ya usan los colores correctos.
- El tema sobrio usa el azul como acento, ignora el color de acento y el brillo configurados, y no aplica efectos de brillo.
- Los botones principales usan una clave `on_accent` para el texto, de modo que el texto sobre el azul tenga contraste suficiente.
- El tema sobrio pasa a ser el valor por defecto en `Settings`. Las configuraciones guardadas no cambian.

## Archivos a modificar

- `src/devpulse/ui/theme.py`: paletas, `apply_theme`, `chart_colors`.
- `src/devpulse/config/settings.py`: valor por defecto de `theme_mode`.
- `src/devpulse/ui/main_window.py`: opciones del selector de tema, y desactivar acento y brillo con el tema sobrio.
- `tests/test_theme.py`: contraste y selección de tema.

## Restricciones

- No ejecutar operaciones Git.
- No modificar `~/.devpulse/settings.json` del usuario.
