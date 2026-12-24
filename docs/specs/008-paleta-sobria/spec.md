# Spec 008 — Paleta sobria (gris azulado, beige y azul)

## Estado

Aprobada (2026-12-24). Complementa la Spec 005 con una nueva paleta. No sustituye los temas neon ni clásico.

## Contexto y objetivo

El estilo neon actual, con brillos y acentos magenta, resulta recargado y poco uniforme. El usuario quiere una interfaz sobria, con colores tranquilos y coherencia entre bloques, manteniendo la legibilidad de los datos.

## Usuarios / actores

- **Usuario de DevPulse:** consulta el estado de OpenCode durante su trabajo.

## Historias de usuario

- H1: Como usuario de DevPulse, quiero una paleta sobria para trabajar sin distracciones visuales.
- H2: Como usuario de DevPulse, quiero seguir pudiendo elegir el tema neon o clásico.

## Requisitos funcionales (criterios de aceptación en EARS)

- RF-1: [Ubicuo] EL SISTEMA ofrecerá un tema sobrio en la configuración.
- RF-2: [Opcional] DONDE se instale DevPulse por primera vez, EL SISTEMA usará el tema sobrio por defecto.
- RF-3: [Ubicuo] EL SISTEMA mostrará fondo gris azulado oscuro, tarjetas gris pizarra, texto beige claro y acentos azules, sin brillo neon.
- RF-4: [Ubicuo] EL SISTEMA mostrará los estados de conexión y de cuota con verde, ámbar y rojo apagados, distinguibles entre sí.
- RF-5: [Ubicuo] EL SISTEMA usará azul y beige en gráficas, barras y anillos de todos los bloques.
- RF-6: [Estado] MIENTRAS el tema sobrio esté activo, EL SISTEMA ignorará el color de acento y la intensidad del brillo configurados.
- RF-7: [Ubicuo] EL SISTEMA mantendrá disponibles los temas neon y clásico.

## Requisitos no funcionales

- RNF-1: El texto normal cumple un contraste mínimo de 4.5:1 sobre su fondo, según WCAG AA.
- RNF-2: El cambio de tema no modifica datos, configuración guardada ni la disposición de los bloques.

## Casos límite

- Configuración guardada con tema neon: se mantiene neon hasta que el usuario cambie el tema.
- Cambio de tema con la ventana abierta: los iconos ya creados pueden conservar el color anterior hasta reiniciar.

## Fuera de alcance

- Cambios de disposición o de contenido de los bloques.
- Migración automática de configuraciones guardadas.
- Nuevos temas distintos del sobrio.

## Criterios de finalización

- RF-1 a RF-7 y RNF-1 y RNF-2 verificados mediante pruebas automatizadas o revisión documentada.
- La suite de pruebas pasa sin fallos nuevos.
- Captura de la vista expandida con el tema sobrio.

## Dependencias y referencias

- Spec 005: paleta centralizada, componentes y tipografía.
- Spec 007: disposición bento grid.

## Dudas abiertas

Ninguna.
