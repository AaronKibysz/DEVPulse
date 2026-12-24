# Spec 007 — Disposición bento grid del panel principal

## Estado

Aprobada (2026-12-24). Sustituye la disposición del panel expandido definida en la Spec 005.

## Contexto y objetivo

El panel principal de DevPulse muestra la información en un orden vertical de tarjetas que crece con el contenido. La disposición definida en la Spec 005 no permite ver de un vistazo las métricas más importantes ni aprovechar el espacio de la ventana.

Esta especificación sustituye la disposición del panel expandido por una cuadrícula tipo bento, en la que cada bloque tiene un tamaño acorde a su importancia. El objetivo es que el usuario identifique el contexto, los tokens, el costo y la sesión activa sin desplazarse, y que las secciones secundarias queden disponibles bajo demanda.

La paleta, los componentes visuales y los criterios de color de la Spec 005 se mantienen. Esta especificación solo cambia la organización de los bloques.

## Usuarios / actores

- **Usuario de DevPulse:** consulta el estado de OpenCode mientras trabaja.

## Historias de usuario

- H1: Como usuario de DevPulse, quiero ver las métricas principales en una sola vista para saber el estado de mi sesión sin desplazarme.
- H2: Como usuario de DevPulse, quiero que el historial y el diagnóstico estén disponibles bajo demanda para no saturar la vista principal.
- H3: Como usuario de DevPulse, quiero que el modo compacto siga el mismo lenguaje visual para reconocer la información con rapidez.

## Requisitos funcionales (criterios de aceptación en EARS)

- RF-1: [Ubicuo] EL SISTEMA mostrará en el modo expandido una cuadrícula de bloques con los siguientes contenidos: contexto y cuota, tokens, costo, tendencia temporal, sesión y proyecto, y recomendaciones.
- RF-2: [Ubicuo] EL SISTEMA mostrará cada bloque con un tamaño relativo a su importancia, de modo que el bloque de contexto y cuota tenga la mayor prioridad visual.
- RF-3: [Estado] MIENTRAS la ventana esté en modo expandido, EL SISTEMA mantendrá visibles los seis bloques sin necesidad de desplazamiento vertical en el tamaño de ventana por defecto.
- RF-4: [Evento] CUANDO el tamaño de la ventana cambie, EL SISTEMA reorganizará los bloques manteniendo su orden de prioridad.
- RF-5: [Ubicuo] EL SISTEMA ocultará el historial global y el diagnóstico de la vista principal.
- RF-6: [Evento] CUANDO el usuario solicite el historial global o el diagnóstico, EL SISTEMA mostrará la sección correspondiente sin salir de la ventana principal.
- RF-7: [Evento] CUANDO el usuario oculte la sección solicitada, EL SISTEMA volverá a la vista principal de la cuadrícula.
- RF-8: [Ubicuo] EL SISTEMA mostrará el costo solo cuando sea fiable; en caso contrario mostrará «No disponible».
- RF-9: [Ubicuo] EL SISTEMA mostrará la cuota solo cuando la fuente la exponga; en caso contrario mostrará «No disponible».
- RF-10: [Ubicuo] EL SISTEMA indicará la procedencia de cada valor mostrado conforme a la Spec 006 (Oficial, Calculado, Estimado o No disponible).
- RF-11: [Opcional] DONDE el modo compacto esté activo, EL SISTEMA mostrará una versión en bloques con contexto, tokens, cuota y estado de conexión.
- RF-12: [Estado] MIENTRAS el modo compacto esté activo, EL SISTEMA mantendrá la posibilidad de alternar al modo expandido y los controles de la ventana.
- RF-13: [Error] SI un bloque no tiene datos, ENTONCES EL SISTEMA mostrará su estado vacío sin alterar el tamaño ni la posición de los demás bloques.
- RF-14: [Ubicuo] EL SISTEMA mantendrá la posición y el tamaño de la ventana restaurados entre ejecuciones, igual que hasta ahora.

## Requisitos no funcionales

- RNF-1: La disposición de los bloques no alterará la legibilidad de los valores numéricos en los tamaños de ventana soportados.
- RNF-2: Los textos de la interfaz se mostrarán en español, de acuerdo con la Spec 005.

## Casos límite

- Ventana mínima: los bloques deben seguir siendo legibles o desplazables sin solaparse.
- Ventana muy ancha o muy alta: la cuadrícula no debe dejar huecos vacíos sin contenido útil.
- Sin sesión activa: todos los bloques muestran su estado vacío.
- OpenCode deja de responder: los bloques conservan la última información conocida y lo indican.
- Datos incompletos: se muestra «No disponible» en el campo afectado, sin valores inventados.
- Historial o diagnóstico abiertos al cambiar de sesión: la sección se mantiene abierta y se actualiza.
- Modo compacto con datos parciales: el bloque sin datos se muestra vacío sin romper el diseño.

## Fuera de alcance

- Nuevas métricas, nuevas fuentes de datos o cambios en la integración con OpenCode.
- Velocidad, proyección y costos detallados (pendientes en la Spec 006).
- Personalización del orden o tamaño de los bloques por el usuario.
- Nuevo sistema de temas o cambios de paleta.
- Captura o exportación de la vista.
- Cambios en la configuración, en el almacenamiento local o en la bandeja del sistema.

## Criterios de finalización

- Los requisitos RF-1 a RF-14 verificados mediante pruebas automatizadas o revisión manual documentada.
- La suite de pruebas se ejecuta sin fallos nuevos respecto de la línea base actual (40 pasando, 1 omitida).
- La vista expandida se comprueba visualmente con el tamaño por defecto y con un tamaño reducido, y se documenta el resultado.
- `docs/specs/README.md`, `tasks.md` y `MEMORY.md` se actualizan al terminar.

## Dependencias y referencias

- **Spec 005 (rediseño visual):** paleta, componentes y textos en español. Esta spec reemplaza únicamente su disposición del panel expandido.
- **Spec 006 (centro de monitorización):** contenido de los bloques, procedencia de datos y tratamiento de costos y cuota.
- **Spec 004 (refinamiento visual):** comportamiento del modo compacto y del modo expandido ya aprobado.
- **Spec 003 (formato discreto):** ventana sin marco, siempre encima y restauración de posición.
- **Constitución del proyecto:** no mostrar datos ficticios, distinguir procedencia y no modificar datos de OpenCode.

## Decisiones tomadas en la aprobación

Las dudas abiertas se resolvieron con los valores propuestos al aprobar la especificación:

- **Modo compacto:** bloques de contexto, tokens, cuota y estado de conexión, apilados verticalmente.
- **Tamaño de la ventana expandida (desviación documentada):** el contenido no cabe sin desplazamiento en 760×560 con las fuentes del tema. El tamaño por defecto pasa a 820×640 y el ancho mínimo pasa de 760 a 800 píxeles. Sin este cambio, RF-3 no se cumple.
- **Estado de la Spec 005:** se considera aprobada, según `tasks.md`, y esta spec solo sustituye su disposición del panel expandido.

## Dudas abiertas

Ninguna.
