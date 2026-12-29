# MEMORY.md — DevPulse

## Decisiones vigentes
- Widget de escritorio para monitorizar OpenCode Desktop y CLI.
- Windows primero; arquitectura ampliable.
- Stack aprobado: Python + PySide6.
- Métricas solo si son fiables; distinguir oficial/calculado/estimación/no disponible.
- API HTTP oficial de OpenCode como fuente principal.
- Sin cuentas, nube ni sincronización en v1.

## Estado actual
Fase 2 en progreso (Spec 005 aprobada, Spec 006 aprobada e implementación P1 en curso, Spec 007 disposición bento grid implementada en el panel expandido y en el compacto, Spec 008 paleta sobria gris azulado, beige y azul implementada, Spec 009 refinamiento visual de la cuadrícula y barra superior implementada). Rediseño visual Dark Premium + Neon Accents: paleta centralizada actualizada, QSS reorganizado por secciones, fondos de QLabel corregidos, componentes pulidos, indicador compacto convertido a anillo, botones con variantes y estados, dashboard reestructurado con visión general de cuatro indicadores, analítica temporal con vistas Contexto/Tokens/Actividad, información de sesión ampliada, historial global, diagnóstico con procedencia, recomendaciones como bloques con severidad, textos unificados en español. Gráfico de evolución con eje temporal real, estadísticas del periodo, tooltip, estado vacío y anillo con umbrales 70 % / 85 % (Spec 010). Versión 1.0.0 preparada: empaquetado PyInstaller en modo carpeta, instalador Inno Setup, actualización verificada por SHA-256. 115 pruebas pasando, 1 omitida (Python 3.12). Corrección: la app instalada no mostraba sesiones porque el CLI filtraba por el directorio desde el que se ejecutaba; ahora lee la API global de OpenCode.

## Logros verificados
- Entorno inspeccionado.
- PySide6 instalado y verificado.
- Esqueleto mínimo de aplicación creado.
- Ventana inicial funcional verificada.
- Prueba básica pasando.
- API de OpenCode v2.1.2 verificada.
- Disponibilidad de métricas documentada.
- Stack aprobado y documentado.
- Visualización avanzada con historial temporal en memoria.
- Tema neon/clásico configurable con glow, tipografía y accesibilidad básica.
- Rediseño profundo de la interfaz con cards y animaciones sutiles.
- Formato discreto: ventana sin marco, siempre encima, arrastrable, restricción al área visible, controles por hover, minimización a bandeja.
- Gráfico circular modernizado con glow y animación.
- Context Trend simplificado con tiempo relativo.
- Uso del servicio (tokens/costo) y botón opcional a OpenCode Console.
- Contexto en modo CLI: export corregido a `session export`, resolución de límites de modelo vía `opencode api`, cálculo de porcentaje cuando es posible.

## Próximos pasos
1. Compilar `devpulse-installer.iss` con Inno Setup 6 y probar instalar, actualizar y desinstalar.
2. Publicar el tag `v1.0.0` (solo tras confirmación) y comprobar el workflow de release.
3. Validar la integración real con OpenCode en Windows y el modo compacto/expandido con datos reales.
4. Publicar la licencia MIT en el próximo commit (ya preparada) y decidir si se reemplaza el tag `v1.0.0`.
5. Diseñar mecanismo seguro para credenciales de OpenCode Console.
6. Investigar cuota restante/reset (API o consola web).

## Archivos clave
- `AGENTS.md`
- `docs/constitution.md`
- `docs/architecture.md`
- `docs/roadmap.md`
- `tasks.md`

## Problemas conocidos
- OpenCode Desktop no disponible en este entorno.
- Cuota restante no disponible en la API observada.
- Detección de múltiples instancias no verificada.

## Última actualización
2026-12-24: Spec 010 implementada (gráfico de evolución con eje temporal real, umbrales 70 % / 85 %, coste "No disponible", 14 pruebas nuevas). Revisión para 1.0.0: `pyproject.toml` roto (versión dinámica mal declarada, `pip install -e .` fallaba) corregido; `devpulse-installer.iss` con directivas inválidas y AppId mal escapado reescrito con GUID real; spec de PyInstaller en modo carpeta y con datos de QtAwesome; `build_windows.ps1` ya no aborta por el stderr de PyInstaller; workflow de release comprueba que el tag coincide con `version.py`, ejecuta pruebas y publica `SHA256SUMS.txt`; el chequeo de actualizaciones deja de bloquear la ventana y verifica el instalador antes de ejecutarlo. Pruebas nuevas: `test_packaging.py`, `test_window_controls.py`, y ampliación de `test_updater.py`.

## Rediseño integral (Etapa 1-2 parcial)

- QtAwesome instalado. Paleta centralizada en theme.py (COLORS).
- Componentes: SectionHeader, MetricCard, ContextProgress, QuotaCard, ContextSummary, ContextChart.
- MainWindow: context_ring=ContextProgress, context_summary, quota_card=QuotaCard, trend_chart=ContextChart.
- Data-binding actualizado. Tests: 40 passed, 1 skipped.

## Rediseño completo (Etapa 3-6)

- Estado de conexion con icono y color.
- Tarjetas secundarias con iconos QtAwesome.
- Top bar con iconos.
- Config dialog con iconos en botones.
- Boton Console (opcional) conectado a _open_console.
- Tray icon con QtAwesome.
- Correccion de _apply_glow_effects (referencias inexistentes).
- Tests: 40 passed, 1 skipped. App sin errores (temas clasico y neon verificados).
