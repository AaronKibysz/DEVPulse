# Spec 006 — Centro de monitorización de sesiones de programación con IA

## Estado

Aprobada (2026-11-16). Defaults aprobados: historial global como sección colapsable; comparación de sesiones fuera de alcance de esta spec; métricas de velocidad sobre los últimos 5 minutos; costo por modelo "No disponible" hasta fuente fiable.

## Contexto y objetivo

DEVPulse evoluciona de un widget que muestra porcentajes y tokens hacia un **centro de monitorización de sesiones de programación con IA**. El modo expandido debe permitir responder rápidamente:

- ¿Cómo está funcionando OpenCode?
- ¿Qué sesión estoy utilizando?
- ¿Cuánto contexto estoy consumiendo?
- ¿Cuántos tokens estoy utilizando y de qué tipo?
- ¿Cuánto me queda de cuota?
- ¿Cómo está evolucionando el consumo?
- ¿Hay algo que debería tener en cuenta?

La información se organizará por niveles de importancia, evitando saturar la pantalla con todos los datos simultáneamente.

Esta especificación define la visión y los requisitos funcionales de esa evolución. No modifica la lógica de integración, cálculos ni almacenamiento existentes; amplía la presentación, el historial y la analítica.

## Usuarios / actores

Usuario de DevPulse que monitoriza OpenCode (Desktop o CLI) y desea analizar sesiones, consumo y tendencias a lo largo del tiempo.

## Historias de usuario

- H1: Como usuario, quiero ver de un vistazo el estado general de OpenCode y la sesión activa.
- H2: Como usuario, quiero consultar cuánto contexto y cuota me quedan.
- H3: Como usuario, quiero analizar el consumo de tokens por categoría.
- H4: Como usuario, quiero observar la evolución del consumo en el tiempo.
- H5: Como usuario, quiero recibir recomendaciones sobre el estado de la sesión.
- H6: Como usuario, quiero consultar el historial de sesiones anteriores.
- H7: Como usuario, quiero distinguir la procedencia de los datos (oficial, calculado, estimado, no disponible).

## Principios de organización

1. No mostrar todo simultáneamente; organizar por niveles de importancia.
2. La información principal (visión general) se ve apenas se abre el modo expandido.
3. Las secciones detalladas se organizan en niveles secundarios y, cuando corresponda, colapsables.
4. Las proyecciones y estimaciones se marcan explícitamente como estimaciones.
5. No presentar datos ficticios cuando la fuente no los proporcione.

## Requisitos funcionales

### RF-1 — Visión general (primera fila)

[Ubicuo] EL SISTEMA presentará, al abrir el modo expandido, una primera fila con cuatro indicadores principales:

- Contexto utilizado (porcentaje y tokens usados / capacidad), con disponibilidad restante.
- Cuota del servicio (porcentaje disponible y estado: consumo normal / limitado).
- Tokens de la sesión (total acumulado: entrada + salida + caché + razonamiento).
- Costo acumulado (costo de la sesión cuando esté disponible; en caso contrario, "No disponible").

[Ubicuo] EL SISTEMA mantendrá separados el porcentaje de contexto y el de cuota del servicio, por ser recursos diferentes.

### RF-2 — Información de la sesión actual

[Ubicuo] EL SISTEMA presentará la información de la sesión activa: modelo activo, proveedor (cuando esté disponible), identificador de sesión, proyecto, directorio, estado (activa/inactiva/desconocida), inicio de sesión (cuando pueda determinarse) y última actividad.

[Ubicuo] EL SISTEMA distinguirá visualmente entre OpenCode Desktop y OpenCode CLI.

[Ubicuo] EL SISTEMA mostrará el modelo como etiqueta junto al nombre del proyecto cuando sea posible.

[Ubicuo] EL SISTEMA no mostrará duración ni cantidad de mensajes como datos ficticios cuando la fuente no los proporcione (mostrará "No disponible").

### RF-3 — Análisis detallado de tokens

[Ubicuo] EL SISTEMA presentará el consumo de tokens mediante:

- Distribución de tokens (comparación por categorías: entrada, salida, caché leída, caché escrita cuando esté disponible, razonamiento).
- Evolución de tokens (gráfico temporal).
- Resumen numérico por categoría y total agregado calculado.

[Ubicuo] EL SISTEMA documentará qué categorías son acumulativas y cuáles pueden solaparse, para evitar sumar dos veces el mismo consumo.

[Ubicuo] EL SISTEMA ofrecerá un filtro entre: última muestra, sesión completa y período seleccionado.

### RF-4 — Centro de analítica temporal

[Ubicuo] EL SISTEMA ofrecerá una sección de analítica con vistas seleccionables:

- Contexto: cuánto contexto se utiliza y cómo evoluciona.
- Tokens: cuánto se consume y de qué tipo.
- Actividad: cuándo se reciben actualizaciones, interrupciones y recuperación de conexión.

[Ubicuo] EL SISTEMA conservará los filtros temporales (1h, 6h, 24h, 7d, 30d) en las vistas temporales.

[Ubicuo] EL SISTEMA mostrará, para la vista de contexto, máximo, promedio y variación del período (cuando existan suficientes muestras).

[Ubicuo] EL SISTEMA mostrará estados vacíos explicativos cuando no haya historial suficiente.

### RF-5 — Rendimiento y velocidad de consumo

[Ubicuo] EL SISTEMA podrá mostrar métricas de velocidad de consumo cuando existan suficientes muestras recientes: tokens de entrada por minuto, tokens de salida por minuto, variación de contexto por minuto y tiempo desde la última actividad.

[Ubicuo] EL SISTEMA podrá mostrar una proyección del tiempo hasta alcanzar umbrales de contexto (advertencia 70 %, crítico 85 %) cuando exista una tendencia suficientemente estable.

[Ubicuo] EL SISTEMA marcará explícitamente las proyecciones como estimaciones, no como datos oficiales de OpenCode.

[Ubicuo] EL SISTEMA hará opcional la visualización de velocidad y proyección.

### RF-6 — Costos y consumo económico

[Ubicuo] EL SISTEMA mostrará costo de sesión, costo por modelo, costo de entrada, costo de salida, evolución del costo y costo acumulado por período cuando la fuente proporcione datos fiables.

[Ubicuo] EL SISTEMA no calculará costos usando tarifas genéricas sin conocer exactamente modelo, proveedor, modalidad de caché y condiciones aplicables.

[Ubicuo] CUANDO no haya datos fiables de costo, EL SISTEMA mostrará "No disponible".

### RF-7 — Estado del sistema y diagnóstico

[Ubicuo] EL SISTEMA ofrecerá una sección colapsable de diagnóstico con: estado de conexión, fuente de datos (HTTP/CLI/automática), última actualización exitosa, latencia HTTP cuando pueda medirse, errores recientes, versión de OpenCode cuando pueda detectarse, estado del historial (muestras disponibles) y estado del almacenamiento.

[Ubicuo] EL SISTEMA presentará la procedencia de la información mediante etiquetas: Oficial, Calculado, Estimado, No disponible.

### RF-8 — Recomendaciones

[Ubicuo] EL SISTEMA presentará recomendaciones basadas en reglas existentes (contexto alto, cuota próxima a agotarse) como bloques con icono, mensaje, nivel de importancia y color semántico.

[Ubicuo] CUANDO no existan recomendaciones, EL SISTEMA mostrará un estado vacío elegante.

### RF-9 — Historial global de sesiones

[Ubicuo] EL SISTEMA ofrecerá una sección de historial global donde consultar sesiones anteriores: proyecto, modelo, duración cuando pueda determinarse, tokens consumidos, contexto máximo alcanzado, costo reportado o calculado con tarifa identificada, evolución del consumo, fecha de inicio y última actividad.

[Ubicuo] EL SISTEMA permitirá comparar dos sesiones del mismo proyecto cuando existan datos suficientes.

[Ubicuo] EL SISTEMA conservará entre ejecuciones el historial de métricas ya almacenado, sin modificar la estructura del almacenamiento existente.

### RF-10 — Distribución definitiva del modo expandido

[Ubicuo] EL SISTEMA organizará el modo expandido en los siguientes niveles:

1. Visión general (cuatro indicadores principales).
2. Evolución y analítica (gráficos).
3. Consumo de tokens (distribución y evolución).
4. Información de sesión.
5. Recomendaciones.
6. Diagnóstico técnico (colapsable).

[Ubicuo] EL SISTEMA mantendrá el modo compacto sin cambios de propósito (widget flotante con métricas esenciales).

## Requisitos no funcionales

- RNF-1: No modificar la integración con OpenCode, los cálculos de tokens/contexto/cuotas, la lógica de selección de instancias/sesiones ni el almacenamiento SQLite.
- RNF-2: No introducir datos ficticios; las métricas no disponibles se mostrarán como "No disponible".
- RNF-3: Las proyecciones y estimaciones se marcarán explícitamente como estimaciones.
- RNF-4: No degradar el rendimiento perceptiblemente; los gráficos y vistas adicionales no deben bloquear la interfaz.
- RNF-5: Conservar las pruebas existentes y no debilitarlas.
- RNF-6: Mantener compatibilidad con configuraciones anteriores.

## Casos límite

- Datos no disponibles: mostrar "No disponible" en lugar de valores inventados.
- Historial insuficiente: estados vacíos con mensaje explicativo.
- Sesión sin selección: mostrar "Sin sesión seleccionada" y limpiar gráficos.
- Fuente CLI: algunas métricas (contexto %, cuota) pueden no estar disponibles; mostrarlo correctamente.
- Proyección no calculable: ocultar la proyección sin error.

## Fuera de alcance

- Modificación de la integración HTTP/CLI.
- Cambio de cálculos existentes.
- Migración de framework o bibliotecas visuales.
- Nuevas opciones funcionales de configuración (salvo las necesarias para activar vistas opcionales, documentadas).
- Corrección de problemas funcionales preexistentes (se documentarán por separado).

## Criterios de finalización

- Todos los RF y RNF aplicables cumplidos según priorización.
- Pruebas existentes aprobadas.
- Sin errores de importación ni ejecución.
- Modo compacto y expandido funcionales.
- Historial global funcional con datos reales almacenados.
- Documentación actualizada.

## Priorización propuesta

| Prioridad | Funcionalidad |
| --- | --- |
| P1 | Gráfico de contexto correctamente implementado |
| P1 | Historial persistente de métricas |
| P1 | Distribución y evolución de tokens |
| P1 | Mejor información de sesión y modelo |
| P2 | Estadísticas de consumo y velocidad |
| P2 | Historial de actividad y desconexiones |
| P2 | Diagnóstico y procedencia de datos |
| P3 | Proyecciones de consumo |
| P3 | Análisis histórico entre sesiones |
| P3 | Análisis de costos detallado |

## Dependencias y referencias

- Constitución del proyecto.
- `docs/architecture.md`.
- Specs 001 a 005.
- `docs/roadmap.md`.
- `AGENTS.md`, `MEMORY.md`.

## Dudas abiertas

- [NECESITA ACLARACIÓN: ¿La sección de historial global debe ser una vista separada (pestaña/ventana) o una sección colapsable dentro del modo expandido?]
- [NECESITA ACLARACIÓN: ¿La comparación de dos sesiones del mismo proyecto debe implementarse en esta spec o dejarse para una iteración posterior?]
- [NECESITA ACLARACIÓN: ¿Las métricas de velocidad (tokens/minuto) deben calcularse sobre el último minuto, los últimos 5 minutos o el período seleccionado?]
- [NECESITA ACLARACIÓN: ¿El costo por modelo requiere datos que OpenCode no expone actualmente; se deja como "No disponible" hasta que exista fuente fiable?]