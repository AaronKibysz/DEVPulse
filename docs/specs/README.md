# Especificaciones — DevPulse

## Organización

```
docs/specs/
├── README.md
└── NNN-nombre-funcionalidad/
    ├── spec.md
    └── tasks.md
```

## Convenciones

- Cada especificación utiliza un identificador numérico de tres dígitos: `001`, `002`, etc.
- Toda funcionalidad nueva debe tener una especificación aprobada antes de implementarse.
- Las especificaciones se redactan usando `skills/spec-generator/spec-template.md`.
- Los requisitos funcionales se numeran como `RF-1`, `RF-2`, etc.
- Los requisitos no funcionales se numeran como `RNF-1`, `RNF-2`, etc.
- Los criterios de aceptación utilizan notación EARS.
- Las dudas abiertas se marcan como `[NECESITA ACLARACIÓN: pregunta concreta]`.

## Flujo de trabajo

1. El usuario propone una funcionalidad.
2. Se crea una carpeta bajo `docs/specs/` con el siguiente número libre.
3. Se redacta `spec.md`.
4. Se revisa y aprueba la especificación.
5. Se genera `tasks.md`.
6. Se implementa tarea por tarea.
7. Se actualiza la documentación y `MEMORY.md`.

## Estado actual

- Spec 001: Integración con OpenCode y métricas básicas — aprobada (ver `docs/plans/001-opencode-integration-technical-plan.md`).
- Spec 002: Visualización avanzada — implementada.
- Spec 003: Formato discreto, tamaño reducido y gráficos modernos — aprobada (`003-formato-discreto-widget/`).
- Spec 004: Refinamiento visual y mejora de UI/UX — aprobada (`004-refinamiento-visual/`).
- Spec 005: Rediseño visual integral Dark Premium + Neon Accents — borrador (`005-rediseño-visual-dark-premium/`), pendiente de aprobación.
- Spec 006: Centro de monitorización de sesiones de programación con IA — aprobada (`006-centro-monitorizacion-sesiones/`).
- Spec 007: Disposición bento grid del panel principal — aprobada, en implementación (`007-disposicion-bento-grid/`). Sustituye la disposición del panel expandido de la Spec 005.
- Spec 008: Paleta sobria (gris azulado, beige y azul) — aprobada, implementada (`008-paleta-sobria/`). Complementa la Spec 005 sin sustituir los temas neon y clásico.
- Spec 009: Refinamiento visual de la cuadrícula, barra superior y componentes — aprobada, en implementación (`009-refinamiento-visual-cuadricula/`). Refina la presentación de la Spec 007 sin cambiar su concepto.
- Spec 010: Gráfico de evolución y métricas principales — aprobada, implementada (`010-grafico-evolucion-metricas-principales/`). Eje temporal con fechas reales, estadísticas del periodo, tooltip, estado vacío, anillo con umbrales 70 % / 85 % y textos «No disponible».
