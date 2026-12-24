# Spec 010 — Gráfico de evolución del contexto y métricas principales

## Estado

Aprobada (2026-12-24). Implementación en curso.

## Contexto y objetivo

El gráfico de evolución del contexto muestra el tiempo como minutos desde la primera muestra, no como horas reales. No permite identificar el último valor, el promedio ni el máximo, y no ofrece detalle al pasar el cursor. Las métricas principales (contexto y coste) tampoco comunican bien su estado. Esta especificación mejora ambos bloques, sin cambiar la obtención de datos.

## Usuarios / actores

- **Usuario de DevPulse:** consulta el consumo de contexto y el coste de su sesión mientras trabaja.

## Historias de usuario

- H1: Como usuario de DevPulse, quiero ver la hora real de cada punto de la gráfica para saber cuándo subió el contexto.
- H2: Como usuario de DevPulse, quiero el último valor, el promedio y el máximo del periodo para entender la evolución de un vistazo.
- H3: Como usuario de DevPulse, quiero saber de un vistazo cuánto contexto me queda, con un color que refleje el nivel de uso.
- H4: Como usuario de DevPulse, quiero ver el coste con su estado de disponibilidad, sin valores inventados.

## Requisitos funcionales (criterios de aceptación en EARS)

- RF-1: [Ubicuo] EL SISTEMA mostrará las etiquetas del eje temporal como hora local (HH:MM) cuando el periodo sea menor o igual a 24 horas, y como fecha y hora cuando sea mayor.
- RF-2: [Ubicuo] EL SISTEMA nunca mostrará timestamps sin formatear al usuario.
- RF-3: [Ubicuo] EL SISTEMA mostrará, dentro del encabezado del gráfico, el último valor registrado, el promedio y el máximo del periodo seleccionado.
- RF-4: [Evento] CUANDO el usuario pase el cursor sobre un punto de la gráfica, EL SISTEMA mostrará la hora exacta y el porcentaje de contexto de ese punto.
- RF-5: [Estado] MIENTRAS el gráfico tenga menos de dos muestras en el periodo, EL SISTEMA mostrará un estado vacío que explique que aún no hay suficientes datos para representar la evolución.
- RF-6: [Ubicuo] EL SISTEMA mostrará una nota con el alcance de los datos: los valores proceden del tiempo transcurrido desde que se inició la aplicación.
- RF-7: [Ubicuo] EL SISTEMA mostrará el anillo de contexto con un color que cambie según el porcentaje de uso: normal por debajo de 70 %, advertencia desde 70 % y crítico desde 85 %. Los umbrales coinciden con los de las recomendaciones actuales.
- RF-8: [Ubicuo] EL SISTEMA mostrará los tokens utilizados, la capacidad, los tokens restantes y el porcentaje disponible junto al anillo, cuando la fuente los aporte.
- RF-9: [Error] SI la fuente no aporta la capacidad de contexto, ENTONCES EL SISTEMA mostrará «No disponible» en los campos afectados, sin estimar valores.
- RF-10: [Ubicuo] EL SISTEMA mostrará el coste acumulado de la sesión solo cuando la fuente lo aporte; en caso contrario, mostrará un estado vacío con la indicación «Coste no disponible en la fuente actual».
- RF-11: [Opcional] DONDE la fuente aporte la moneda, EL SISTEMA la mostrará junto al coste.
- RF-12: [Opcional] DONDE existan datos de coste de periodos anteriores comparables, EL SISTEMA mostrará la variación respecto del periodo anterior. En caso contrario, no mostrará ninguna variación.

## Requisitos no funcionales

- RNF-1: El gráfico no introduce dependencias nuevas; se reutiliza la biblioteca de gráficas actual.
- RNF-2: La actualización de la gráfica no provoca parpadeos perceptibles ni animaciones constantes.
- RNF-3: No se modifican la obtención de datos, la integración con OpenCode ni el almacenamiento del historial.

## Casos límite

- Historial vacío al iniciar la aplicación: se muestra el estado vacío y la nota de RF-6.
- Una sola muestra: se muestra el valor y el estado de RF-5, sin línea.
- Cambio de periodo sin datos en él: se muestra el estado vacío del periodo.
- Fuente sin capacidad de contexto: el anillo muestra «No disponible» y no cambia de color.
- Coste en cero o ausente: se distingue entre «0» reportado y «no disponible».

## Fuera de alcance

- Persistir el historial de contexto entre ejecuciones (requiere una especificación de almacenamiento propia).
- Tokens absolutos dentro del mismo gráfico de contexto (ya existe la vista de tokens por separado).
- Nuevas métricas, nuevas fuentes de datos o cálculo de coste a partir de tokens.
- Sesión actual, proyecto y recomendaciones (Specs 011 y 012).

## Criterios de finalización

- RF-1 a RF-12 y RNF-1 a RNF-3 verificados con pruebas automatizadas o revisión documentada.
- La suite de pruebas pasa sin fallos nuevos (55 pasando, 1 omitida como línea base).
- Captura revisada con historial vacío, con pocas muestras y con datos suficientes.

## Dependencias y referencias

- Spec 005: paleta y tipografía.
- Spec 007: disposición de la cuadrícula.
- Spec 008: tema sobrio.
- Spec 009: cabeceras uniformes.

## Dudas abiertas

Ninguna.
