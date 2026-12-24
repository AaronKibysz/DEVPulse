# Spec 005 — Rediseño visual integral: Dark Premium + Neon Accents

## Estado

Aprobada (2026-11-16). Defaults aprobados: tema clásico mantenido con paleta clara coherente; gráficos activados con visualizaciones completas; tokens tipográficos/radios como valores de implementación; modo compacto 180×220 inicial redimensionable; pytest-qt no agregado por ahora.

## Contexto y objetivo

DEVPulse cuenta con una interfaz funcional pero visualmente inconsistente: reglas QSS duplicadas, fondos accidentales detrás de etiquetas, botones con bordes neón permanentes, tamaños de fuente pequeños y componentes con estilos dispares. Esta especificación define un rediseño visual integral que transforme la interfaz en una aplicación de escritorio profesional, manteniendo intacta toda la funcionalidad, la lógica de negocio, la integración con OpenCode y el almacenamiento.

El objetivo es mejorar profundamente presentación, consistencia, legibilidad, interacción y calidad percibida, sin reconstruir la aplicación ni modificar su arquitectura.

## Usuarios / actores

Usuario de DevPulse que monitoriza OpenCode (Desktop o CLI) mientras trabaja, en modo compacto (widget flotante) o modo expandido (dashboard). También el usuario que configura la aplicación mediante el diálogo de ajustes.

## Historias de usuario

- H1: Como usuario, quiero una interfaz oscura, limpia y profesional para monitorizar métricas sin distracciones visuales.
- H2: Como usuario, quiero distinguir claramente la jerarquía entre métricas principales, secundarias y metadatos.
- H3: Como usuario, quiero controles interactivos con estados visuales claros (hover, pressed, focus, disabled).
- H4: Como usuario, quiero que el modo compacto sea discreto y legible.
- H5: Como usuario, quiero que el dashboard expandido presente toda la información disponible sin desbordes ni superposiciones.
- H6: Como usuario, quiero configurar apariencia y conexión en un diálogo organizado y en español.
- H7: Como usuario, quiero que las preferencias existentes (tema, acento, glow, fuente, movimiento) sigan funcionando tras el rediseño.

## Identidad visual

La identidad visual será **Dark Premium + Neon Accents**:

- 80-90 % Dark Premium minimalista: fondos oscuros, superficies diferenciadas, tarjetas elegantes, bordes discretos, excelente legibilidad, jerarquía tipográfica clara, espaciados consistentes, controles modernos, iluminación mínima.
- 10-20 % Neon Developer: violeta como identidad principal, cian como acento secundario ocasional, indicadores circulares iluminados de forma sutil, pequeños detalles de iluminación en elementos importantes, estados visuales diferenciados, microanimaciones discretas.

No será una estética cyberpunk exagerada. El glow no dominará la interfaz.

## Requisitos funcionales

### RF-1 — Paleta centralizada

[Ubicuo] EL SISTEMA expondrá una paleta centralizada con los siguientes valores, y todos los componentes visuales la consumirán en lugar de definir colores arbitrarios:

- Fondos: principal `#0B1020`, secundario `#101827`, tarjeta `#131A29`, superficie elevada `#1B2537`, superficie hover `#222E43`, campos de entrada `#0E1524`.
- Acentos: violeta principal `#A855F7`, violeta claro `#C084FC`, cian secundario `#60A5FA`.
- Estados: correcto `#22C55E`, advertencia `#F59E0B`, error `#EF4444`, información `#60A5FA`.
- Texto: principal `#F8FAFC`, secundario `#A5B0C5`, terciario `#77839A`, deshabilitado de bajo contraste pero legible.
- Bordes: predeterminado `#29364B`, elevado `#35435A`, selección `#A855F7`.

### RF-2 — Uso del acento violeta

[Ubicuo] EL SISTEMA utilizará el violeta principalmente para identificar la aplicación y resaltar acciones importantes (indicadores de progreso, iconos destacados, selecciones activas, acciones principales, elementos interactivos seleccionados y detalles decorativos puntuales).

[Ubicuo] EL SISTEMA utilizará el cian únicamente como segundo acento en gráficos, estados o detalles puntuales.

### RF-3 — Tipografía y jerarquía

[Ubicuo] EL SISTEMA utilizará Inter como fuente preferida, Segoe UI como alternativa en Windows y la fuente de interfaz del sistema como fallback.

[Ubicuo] EL SISTEMA definirá estilos reutilizables para títulos principales, títulos de tarjetas, subtítulos, métricas principales, valores numéricos, etiquetas, descripciones, metadatos y texto secundario.

[Ubicuo] EL SISTEMA hará que los porcentajes importantes tengan mayor tamaño que sus descripciones y que los valores numéricos sean fácilmente identificables y alineados.

[Ubicuo] EL SISTEMA no presentará textos informativos con un tamaño inferior a 11 px.

### RF-4 — Espaciado y dimensiones

[Ubicuo] EL SISTEMA utilizará un sistema de espaciado basado en múltiplos de 4 px (4, 8, 12, 16, 20, 24) para separaciones, márgenes, radios, alturas de controles, tamaños de iconos y grosor de bordes, de forma consistente en todos los componentes.

### RF-5 — Fondos y transparencia (QSS)

[Ubicuo] EL SISTEMA hará que los QLabel normales tengan fondo transparente, que los iconos se integren con el fondo de sus contenedores, que las tarjetas definan explícitamente su fondo y que los contenedores delimiten correctamente sus fondos, resolviendo el problema desde la hoja de estilos centralizada y no mediante fondos transparentes arbitrarios en cada etiqueta.

[Ubicuo] EL SISTEMA eliminará franjas, rectángulos o áreas de transparencia accidental en ventana principal, ScrollArea, viewport, widgets de contenido, tarjetas, indicadores circulares, gráficos, diálogos, tooltips y menús.

### RF-6 — QSS sin duplicados contradictorios

[Ubicuo] EL SISTEMA mantendrá una única definición coherente por selector (QPushButton, QLineEdit, QComboBox, QSpinBox, QPlainTextEdit, QLabel, etc.), organizando los estilos por componentes o secciones y evitando reglas posteriores que anulen accidentalmente las anteriores.

### RF-7 — Tarjetas uniformes

[Ubicuo] EL SISTEMA presentará tarjetas con fondo sólido, borde fino y discreto, separación visible respecto al fondo principal, sin glow permanente, alturas coherentes dentro de una misma fila y márgenes internos uniformes.

### RF-8 — SectionHeader

[Ubicuo] EL SISTEMA presentará encabezados de sección con icono, título, tamaño tipográfico consistente, separación adecuada y alineación correcta, sin ocupar espacio innecesario.

### RF-9 — MetricCard

[Ubicuo] EL SISTEMA utilizará un patrón compartido para tarjetas de métricas (título, valor, unidad, descripción, indicador de estado) sin introducir información ficticia.

### RF-10 — ContextSummary

[Ubicuo] EL SISTEMA distinguirá visualmente los nombres de las métricas de sus valores en el resumen de contexto, con números alineados y formato coherente.

### RF-11 — QuotaCard

[Ubicuo] EL SISTEMA presentará la tarjeta de cuota con jerarquía claramente definida: título, porcentaje de cuota restante, barra de progreso, fecha de renovación, estado del servicio y acción para abrir la página de cuota. Los estados no disponibles se mostrarán como no disponibles, sin convertirlos en positivos o negativos.

### RF-12 — Sistema de botones

[Ubicuo] EL SISTEMA ofrecerá variantes de botón reutilizables (Primary, Secondary, Ghost, Icon, Danger cuando corresponda) con estados normal, hover, pressed, focus y disabled, y dimensiones unificadas (altura, padding, tamaño de iconos, separación icono-texto, radio).

[Ubicuo] EL SISTEMA hará visible el estado focus para navegación por teclado y no utilizará únicamente cambios de color para comunicar estados importantes.

### RF-13 — Controles adicionales

[Ubicuo] EL SISTEMA presentará QComboBox, QLineEdit, QSpinBox, QCheckBox, QToolButton, QProgressBar, QTabWidget (cuando corresponda), QScrollBar, QMenu y tooltips con fondos oscuros consistentes, opciones legibles, selección diferenciada, hover discreto, flechas bien alineadas y estados normal/hover/focus/disabled claramente visibles.

### RF-14 — Iluminación controlada (glow)

[Ubicuo] EL SISTEMA ofrecerá intensidades de glow controladas (mínimo/sutil/medio/fuerte) con valores predeterminados que aproximen la nueva identidad (violeta `#A855F7` e iluminación sutil para instalaciones nuevas), sin aplicar sombras intensas a todas las tarjetas ni generar múltiples efectos innecesarios.

[Ubicuo] EL SISTEMA conservará las preferencias existentes (tema, color de acento, intensidad de glow, tamaño de fuente, reducción de movimiento), su funcionalidad y la compatibilidad con configuraciones anteriores, sin eliminar opciones ni romper configuraciones guardadas.

### RF-15 — Barra superior del dashboard

[Ubicuo] EL SISTEMA presentará en la barra superior: identidad de DEVPulse, herramienta detectada (OpenCode), estado de conexión, modelo activo y última actualización; y controles organizados por importancia (selector de instancia, selector de sesión, actualizar, cambiar de modo, configuración, consola, selector de modalidad de tokens cuando corresponda), sin desborde en anchos reducidos y sin eliminar controles.

### RF-16 — Tarjeta principal de contexto

[Ubicuo] EL SISTEMA presentará el indicador circular de contexto (anillo de progreso violeta, anillo de fondo gris azulado, extremos redondeados, antialiasing, animación suave, porcentaje central destacado, etiqueta inferior discreta) integrado con la superficie de la tarjeta, sin fondos cuadrados, marcos innecesarios ni rectángulos coloreados detrás del indicador.

[Ubicuo] EL SISTEMA mostrará, junto al indicador, contexto utilizado, tokens utilizados, capacidad total, tokens restantes y porcentaje disponible, con valores importantes destacados y metadatos secundarios.

[Ubicuo] EL SISTEMA utilizará el mismo valor y criterio de presentación para una misma métrica de contexto en todas sus representaciones (etiquetas y gráfico), sin cambiar el cálculo original.

### RF-17 — Tarjeta de cuota

[Ubicuo] EL SISTEMA presentará la cuota disponible, barra de progreso con altura adecuada y esquinas redondeadas, renovación, estado y acceso a la página correspondiente, con colores según umbrales existentes y textos coherentes con el significado real (consumo vs disponibilidad), sin cambiar la lógica de cálculo.

### RF-18 — Tokens por tipo

[Ubicuo] EL SISTEMA presentará las filas de entrada, salida, caché y razonamiento con nombres alineados a la izquierda y valores alineados a la derecha, con jerarquía visual clara, sin gráficos adicionales que no aporten información nueva.

### RF-19 — Sesión actual

[Ubicuo] EL SISTEMA presentará sesiones activas, duración, mensajes y última actividad con valores destacados y etiquetas pequeñas para los nombres de los campos, sin mostrar datos ficticios ni sustituir información no disponible por valores inventados.

### RF-20 — Proyecto actual

[Ubicuo] EL SISTEMA presentará nombre del proyecto, directorio, rama Git y estado del repositorio, truncando visualmente directorios extensos y permitiendo consultar la ruta completa mediante tooltip o mecanismo equivalente, conservando la información original.

### RF-21 — Recomendaciones

[Ubicuo] EL SISTEMA presentará las recomendaciones como bloques informativos con icono, mensaje, nivel de importancia, fondo discreto y color semántico cuando corresponda, usando estados y reglas existentes, sin recomendaciones inventadas ni cambios en criterios de negocio.

[Ubicuo] CUANDO no existan recomendaciones, EL SISTEMA mostrará un estado vacío elegante y discreto.

### RF-22 — Detalles técnicos

[Ubicuo] EL SISTEMA mantendrá la sección colapsable de detalles técnicos con botón de expansión, indicador de apertura, separación del contenido, presentación de estadísticas, visualización de logs y tipografía monoespaciada integrada con el dashboard, conservando su comportamiento de solo lectura.

### RF-23 — Gráficos e historial

[Ubicuo] EL SISTEMA integrará visualmente los gráficos existentes (evolución del contexto, evolución de tokens) en el dashboard expandido, respetando las funcionalidades previstas y sin activar visualizaciones incompletas, con curva, ejes, indicadores, área bajo la curva con transparencia, rejilla discreta y color violeta para contexto; colores coherentes y leyenda clara para tokens.

[Ubicuo] EL SISTEMA conservará los filtros temporales (1h, 6h, 24h, 7d, 30d) con estilo segmentado o selector compacto consistente.

[Ubicuo] CUANDO no haya historial suficiente, EL SISTEMA no mostrará gráficos ficticios y mostrará un mensaje explicativo manteniendo la estructura visual, evitando ejes y leyendas innecesarios.

[Ubicuo] EL SISTEMA adaptará los gráficos al ancho disponible.

### RF-24 — Modo compacto

[Ubicuo] EL SISTEMA presentará el widget compacto con indicador circular de contexto (elemento central), barra horizontal de cuota (segundo nivel), porcentaje restante e indicador de conexión (punto pequeño con tooltip), sin parecer una versión recortada del dashboard.

[Ubicuo] EL SISTEMA perfeccionará el indicador circular (anillo preciso, grosor proporcional, fondo gris azulado, progreso violeta, texto central legible, antialiasing, animación suave, sin bordes cuadrados innecesarios ni glow excesivo).

[Ubicuo] EL SISTEMA presentará la barra de cuota compacta con altura reducida, bordes redondeados, color semántico, fondo discreto y porcentaje restante identificado.

[Ubicuo] EL SISTEMA conservará el mecanismo de controles al pasar el cursor (expandir, configuración, actualizar) con botones de iconos, fondo elevado discreto, hover violeta, tooltips y dimensiones consistentes, sin ocultar permanentemente el indicador circular.

[Ubicuo] EL SISTEMA definirá dimensiones coherentes para el modo compacto (referencia inicial 180 × 220 px) sin recortes ni superposiciones, sin forzar un tamaño menor al mínimo de la ventana, preservando el comportamiento flotante, el arrastre, la posición y los controles existentes.

### RF-25 — Configuración y diálogos

[Ubicuo] EL SISTEMA organizará visualmente los ajustes existentes en secciones: Conexión (URL, contraseña opcional, intervalo de actualización, fuente de datos), Apariencia (tema, color de acento, intensidad de glow, tamaño de fuente, reducción de movimiento) y Privacidad (almacenamiento de datos sensibles, autorización de logs sensibles), sin agregar nuevas opciones funcionales.

[Ubicuo] EL SISTEMA presentará campos con etiquetas claras, descripciones cuando sean necesarias, alturas uniformes, fondos oscuros, bordes discretos, hover y focus, y separación adecuada; checkbox con aspecto moderno; selectores consistentes con el dashboard.

[Ubicuo] EL SISTEMA implementará botones Guardar (Primary) y Cancelar (Secondary) claramente separados del contenido.

[Ubicuo] EL SISTEMA unificará la interfaz en español (títulos de ventanas, botones, tooltips, mensajes, estados, errores, formularios, diálogos), usando nombres técnicos en inglés únicamente cuando sea apropiado (OpenCode, HTTP, CLI, API, Git), sin modificar logs técnicos que deban conservar nombres originales.

[Ubicuo] EL SISTEMA hará que todos los diálogos compartan paleta, tipografía, radios, bordes, botones, campos, espaciado y fondos con la ventana principal.

### RF-26 — Responsive y escalado

[Ubicuo] EL SISTEMA adaptará los layouts a distintos tamaños de ventana: con espacio suficiente, contexto y cuota en una fila y tokens/sesión/proyecto en otra; con ancho reducido, las tarjetas se reorganizarán sin superposición, desbordes ni pérdida de legibilidad.

[Ubicuo] EL SISTEMA mantendrá scroll accesible y discreto, sin ocultar contenido fuera de la ventana.

[Ubicuo] EL SISTEMA validará la distribución en escalas de Windows del 100 %, 125 %, 150 % y 200 %.

### RF-27 — Animaciones y microinteracciones

[Ubicuo] EL SISTEMA conservará las animaciones existentes cuando aporten valor, con duración breve, transiciones suaves, curvas de easing apropiadas, actualización de valores sin saltos visuales, hover discreto y apertura/cierre fluidos.

[Ubicuo] EL SISTEMA no animará continuamente elementos estáticos ni agregará efectos que consuman recursos innecesariamente.

[Ubicuo] CUANDO la opción de reducción de movimiento esté activada, EL SISTEMA deshabilitará o simplificará las animaciones no esenciales.

### RF-28 — Formato de datos y legibilidad

[Ubicuo] EL SISTEMA presentará números, fechas y porcentajes con formato coherente con el idioma español (separadores de miles, decimales, fechas y horas uniformes, porcentajes con precisión coherente), sin cambiar valores internos ni cálculos.

[Ubicuo] EL SISTEMA podrá truncar visualmente directorios largos, nombres de proyecto y cadenas técnicas, conservando el valor completo mediante tooltips o mecanismos equivalentes.

### RF-29 — Accesibilidad y usabilidad

[Ubicuo] EL SISTEMA verificará contraste de texto, tamaño de fuente, navegación por teclado, estados focus, tooltips, tamaño de objetivos interactivos, legibilidad de estados e identificación de elementos deshabilitados.

[Ubicuo] EL SISTEMA no utilizará únicamente colores para identificar estados y proporcionará tooltips a los iconos cuya función no sea evidente.

### RF-30 — Bandeja del sistema y atajos

[Ubicuo] EL SISTEMA conservará la bandeja del sistema, los atajos existentes (Ctrl+R, Ctrl+M) y el comportamiento de minimización a bandeja al cerrar, con iconografía e identidad visual consistentes.

## Requisitos no funcionales

- RNF-1: No se migrará de framework ni se incorporarán bibliotecas visuales pesadas sin justificación; se mantendrán PySide6, QtAwesome, PyQtGraph y pytest. `pytest-qt` podrá evaluarse como dependencia de desarrollo si aporta valor real.
- RNF-2: No se modificará la integración con OpenCode, los mecanismos HTTP/CLI, los cálculos de tokens/contexto/cuotas, la lógica de selección de instancias/sesiones, la frecuencia de actualización predeterminada (salvo necesidad de compatibilidad visual documentada), el almacenamiento SQLite ni la estructura de los modelos de dominio.
- RNF-3: No se eliminará información existente ni se introducirán datos ficticios.
- RNF-4: No se eliminarán opciones de configuración ni funcionalidades (modo compacto, modo expandido, bandeja, controles hover, gráficos).
- RNF-5: No se modificará la seguridad ni el tratamiento de datos sensibles.
- RNF-6: El rendimiento no se degradará perceptiblemente; se controlarán los efectos gráficos y se evitarán múltiples `QGraphicsDropShadowEffect` innecesarios.
- RNF-7: Se conservarán y ejecutarán las pruebas existentes; toda regresión se corregirá antes de continuar.

## Casos límite

- Datos no disponibles: las métricas no disponibles se mostrarán como "n/a" o "No disponible", sin convertirlas en valores positivos o negativos.
- Sesión sin selección: se mostrará "No session selected" y los gráficos se limpiarán.
- Historial insuficiente: estado vacío con mensaje explicativo.
- Directorios extensos: truncamiento visual con tooltip de ruta completa.
- Ventana con ancho reducido: reorganización sin desbordes.
- Configuraciones anteriores: compatibilidad mantenida.
- Reducción de movimiento activada: animaciones simplificadas o deshabilitadas.
- Tema clásico: la identidad Dark Premium se aplicará también en modo clásico con paleta clara coherente (sin romper la opción existente).

## Fuera de alcance

- Modificación de la integración con OpenCode (HTTP/CLI).
- Cambio de cálculos de tokens, contexto, cuotas o costos.
- Cambio de lógica de selección de instancias/sesiones.
- Cambio de almacenamiento SQLite o modelos de dominio.
- Eliminación de funcionalidades existentes.
- Introducción de datos ficticios.
- Migración a otro framework o biblioteca de UI.
- Nuevas opciones funcionales de configuración.
- Corrección de problemas funcionales preexistentes (se documentarán por separado).

## Criterios de finalización

- Todos los requisitos RF-1 a RF-30 y RNF-1 a RNF-7 cumplidos.
- Pruebas existentes aprobadas (`pytest`).
- Sin errores de importación ni de ejecución.
- Modo compacto y expandido funcionales.
- Diálogos modernizados y en español.
- Gráficos integrados sin regresiones.
- Preferencias existentes conservadas y compatibles.
- Documentación actualizada (archivos modificados, componentes rediseñados, cambios de estilo, decisiones, pruebas, limitaciones).

## Dependencias y referencias

- Constitución del proyecto.
- `docs/architecture.md`.
- Specs 001 a 004.
- `docs/roadmap.md`.
- `AGENTS.md`, `MEMORY.md`.
- `skills/spec-generator/SKILL.md`.

## Dudas abiertas

- [NECESITA ACLARACIÓN: ¿El tema clásico (claro) debe mantenerse como opción o el rediseño debe convertir la aplicación en exclusivamente Dark Premium, manteniendo la preferencia por compatibilidad pero con una paleta clara actualizada?]
- [NECESITA ACLARACIÓN: ¿La tarjeta de gráficos (actualmente oculta) debe activarse en esta iteración, y cuáles de las visualizaciones existentes se consideran completas para mostrar?]
- [NECESITA ACLARACIÓN: ¿Los valores exactos de la jerarquía tipográfica (px por nivel) y los radios de bordes deben fijarse en la especificación o dejarse como tokens de implementación sujetos a validación visual?]
- [NECESITA ACLARACIÓN: ¿El modo compacto debe adoptar 180 × 220 px como tamaño fijo o seguir siendo redimensionable por el usuario?]
- [NECESITA ACLARACIÓN: ¿Se autoriza la incorporación de `pytest-qt` como dependencia de desarrollo para pruebas de interfaz?]