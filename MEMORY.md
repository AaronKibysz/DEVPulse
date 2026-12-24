# MEMORY.md — DevPulse

## Decisiones vigentes
- Widget de escritorio para monitorizar OpenCode Desktop y CLI.
- Windows primero; arquitectura ampliable.
- Stack aprobado: Python + PySide6.
- Métricas solo si son fiables; distinguir oficial/calculado/estimación/no disponible.
- API HTTP oficial de OpenCode como fuente principal.
- Sin cuentas, nube ni sincronización en v1.

## Estado actual
Fase 2 en progreso (Spec 005 aprobada, Spec 006 aprobada e implementación P1 en curso, Spec 007 disposición bento grid implementada en el panel expandido y en el compacto, Spec 008 paleta sobria gris azulado, beige y azul implementada, Spec 009 refinamiento visual de la cuadrícula y barra superior implementada). Rediseño visual Dark Premium + Neon Accents: paleta centralizada actualizada, QSS reorganizado por secciones, fondos de QLabel corregidos, componentes pulidos, indicador compacto convertido a anillo, botones con variantes y estados, dashboard reestructurado con visión general de cuatro indicadores, analítica temporal con vistas Contexto/Tokens/Actividad, información de sesión ampliada, historial global, diagnóstico con procedencia, recomendaciones como bloques con severidad, textos unificados en español. Gráfico de evolución con eje temporal real, estadísticas del periodo, tooltip, estado vacío y anillo con umbrales 70 % / 85 % (Spec 010). 69 pruebas pasando, 1 omitida.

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
1. Validar la integración real en Windows.
2. Probar modo compacto/expandido y bandeja del sistema.
3. Evaluar empaquetado con PyInstaller.
4. Diseñar mecanismo seguro para credenciales de OpenCode Console.
5. Investigar cuota restante/reset (API o consola web).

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
2026-12-24: Spec 007 implementada (cuadrícula bento, historial y diagnóstico bajo demanda, compacto en bloques). Tamaño expandido por defecto 820×640 (mínimo 800 de ancho). Uniformidad visual aplicada (tokens en theme.py, Segoe UI, iconos corregidos). Spec 008 (paleta sobria gris azulado, beige y azul) implementada y predeterminada en instalaciones nuevas; los temas neon y clásico siguen disponibles. Spec 009 aplicada: barra superior rediseñada, cabeceras de sección uniformes, cuota y acciones con estilo secundario. Pruebas: 69 passed, 1 skipped. Las capturas válidas requieren la plataforma Windows; en `QT_QPA_PLATFORM=offscreen` no hay Segoe UI y la tipografía no es representativa.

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
