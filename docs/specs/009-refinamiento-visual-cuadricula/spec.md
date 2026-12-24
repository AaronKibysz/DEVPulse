# Spec 009 — Refinamiento visual de la cuadrícula, barra superior y componentes

## Estado

Aprobada (2026-12-24). Refina la presentación de la Spec 007 sin cambiar su concepto de cuadrícula.

## Contexto y objetivo

La cuadrícula bento de la Spec 007 y la paleta de la Spec 008 funcionan, pero la presentación resulta poco uniforme: la barra superior es estrecha, las cabeceras de sección no siguen un mismo formato, algunos botones destacan más que el resto, las gráficas dejan huecos y los controles inferiores quedan aislados. El objetivo es que la ventana se perciba coherente y profesional.

## Usuarios / actores

- **Usuario de DevPulse:** consulta el estado de OpenCode durante su trabajo.

## Historias de usuario

- H1: Como usuario de DevPulse, quiero una barra superior clara para identificar la sesión y su estado de un vistazo.
- H2: Como usuario de DevPulse, quiero que todos los bloques tengan el mismo aspecto para leer la información sin esfuerzo.

## Requisitos funcionales (criterios de aceptación en EARS)

- RF-1: [Ubicuo] EL SISTEMA mostrará una barra superior con el nombre de la aplicación, la herramienta, el modelo, el estado de conexión y la última actualización, con iconos y espaciado uniformes.
- RF-2: [Ubicuo] EL SISTEMA mostrará todas las cabeceras de sección con el mismo formato: icono, título y, cuando corresponda, una acción a la derecha.
- RF-3: [Ubicuo] EL SISTEMA aplicará el mismo padding, radio de esquina y separación a los seis bloques de la cuadrícula.
- RF-4: [Ubicuo] EL SISTEMA usará el estilo de botón secundario para las acciones de los bloques, y reservará el color de acento solo para la acción principal de la barra superior.
- RF-5: [Ubicuo] EL SISTEMA ocupará todo el espacio útil de cada gráfica, con leyenda y ejes legibles.
- RF-6: [Ubicuo] EL SISTEMA mostrará los botones de historial y diagnóstico como una barra alineada con el ancho de la cuadrícula.
- RF-7: [Estado] MIENTRAS el modo compacto esté activo, EL SISTEMA usará las mismas cabeceras, colores y tipografía que el modo expandido.
- RF-8: [Error] SI un bloque no tiene datos, ENTONCES EL SISTEMA mostrará su estado vacío con el mismo formato que los demás bloques.

## Requisitos no funcionales

- RNF-1: No cambian los datos mostrados, la integración con OpenCode ni el tamaño por defecto de la ventana expandida (820×640).
- RNF-2: Las pruebas existentes siguen pasando. Se añaden pruebas de uniformidad de cabeceras, padding y estilo de botones.

## Casos límite

- Ventana en el tamaño mínimo: el contenido no se superpone ni se corta.
- Textos largos de sesión o proyecto: se truncan sin romper la cuadrícula.
- Tema neon, sobrio y clásico: las cabeceras y botones siguen el mismo formato en los tres.

## Fuera de alcance

- Cambiar el concepto de cuadrícula bento de la Spec 007.
- Añadir métricas, fuentes de datos o pantallas nuevas.
- Modificar la configuración guardada del usuario.

## Criterios de finalización

- RF-1 a RF-8 y RNF-1 y RNF-2 verificados con pruebas automatizadas y una captura revisada.
- La suite de pruebas pasa sin fallos.

## Dependencias y referencias

- Spec 005: paleta y componentes.
- Spec 007: cuadrícula bento.
- Spec 008: tema sobrio.

## Dudas abiertas

Ninguna.
