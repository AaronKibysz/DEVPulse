# DevPulse

Widget de escritorio para monitorizar el uso de OpenCode Desktop y OpenCode CLI.

DevPulse muestra información relevante sobre sesiones, modelos, tokens, contexto y costos cuando los datos están disponibles, de forma discreta, configurable y segura.

## Estado actual del desarrollo

Proyecto en **Fase 2 (rediseño integral)**: esqueleto de aplicación con PySide6, integración con OpenCode, configuración, almacenamiento local, pruebas y rediseño visual en progreso (paleta centralizada, componentes reutilizables, iconos QtAwesome).

No hay instalador ni ejecutable distribuible disponible todavía.

## Problema que resuelve

Durante el trabajo con asistentes de programación con IA es difícil mantener visibilidad sobre:

- La sesión activa y su proyecto.
- El modelo utilizado.
- El consumo de tokens.
- El contexto disponible y restante.
- El costo reportado.
- El estado de la conexión con la herramienta.

DevPulse busca proporcionar esa visibilidad sin interrumpir el flujo de trabajo ni modificar los datos de OpenCode.

## Objetivos

1. Crear una herramienta personal realmente útil.
2. Desarrollar un proyecto de portfolio profesional, mantenible y técnicamente sólido.
3. Establecer una base que permita distribuir públicamente la aplicación en el futuro.

## Funcionalidades previstas

- Detección de instancias compatibles de OpenCode.
- Listado y selección de sesiones.
- Identificación de la sesión activa.
- Visualización de métricas disponibles: modelo, tokens, contexto, costo.
- Distinción entre datos oficiales, calculados, estimados y no disponibles.
- Modo compacto y modo expandido.
- Ventana de configuración independiente.
- Actualización adaptativa con eventos o sondeo eficiente.
- Conservación de las últimas estadísticas conocidas cuando OpenCode no está disponible.
- Empaquetado para Windows.

## Funcionalidades implementadas

- Esqueleto mínimo de aplicación con PySide6.
- Ventana inicial funcional.
- Modelos de dominio básicos.
- Cliente de integración con OpenCode (lectura).
- Configuración y almacenamiento local (SQLite).
- Restauración de posición y tamaño.
- Conservación de datos históricos.
- Sistema de registros seguro.
- Actualización adaptativa básica.
- Fuente híbrida HTTP/CLI con fallback automático.
- Visualización avanzada con gráficos e historial temporal en memoria.
- Gráfico de torta con porcentaje numérico.
- Tema clásico/neon configurable con glow y tamaños de fuente.
- Rediseño de interfaz con cards, animaciones sutiles y accesibilidad básica.
- Formato discreto: ventana sin marco, siempre encima, arrastrable y restricción al área visible.
- Controles revelados al pasar el mouse y configuración en diálogo independiente.
- Minimización a bandeja del sistema al cerrar.
- Gráfico circular modernizado con glow y animaciones.
- Rediseño visual: paleta centralizada en 	heme.py (COLORS) y QSS actualizado.
- Componentes reutilizables: ContextProgress, QuotaCard, ContextSummary, ContextChart, SectionHeader, MetricCard.
- Iconografía con QtAwesome en header y tarjetas.
- Refinamiento visual (Spec 004): paleta nueva, modo compacto sin superposición, modo extendido restaurado.
- Pruebas básicas e integración marcada.
- Gráfico de evolución del contexto con eje temporal real, estadísticas del periodo y tooltip (Spec 010).
- Empaquetado para Windows (PyInstaller) y script de instalación (Inno Setup).
- Comprobación de nuevas versiones en GitHub Releases con descarga verificada por SHA-256.

## Tecnologías seleccionadas

- **Lenguaje:** Python.
- **Interfaz gráfica:** PySide6.
- **Iconografía:** QtAwesome (iconos QtAwesome/FontAwesome).
- **Almacenamiento local:** SQLite para historial y datos persistentes; archivos locales para preferencias.
- **Integración con OpenCode:** API HTTP oficial, CLI y eventos cuando estén disponibles.
- **Pruebas:** pytest.

La decisión se documenta en `docs/decisions/ADR-001-stack-python-pyside6.md`.

## Requisitos del sistema

- Windows (plataforma objetivo).
- Python 3.11 o superior para ejecutar desde el código fuente (el instalador no lo requiere).
- OpenCode con API HTTP local o CLI instalada.

Entornos verificados: Windows con Python 3.12 (pruebas y build de PyInstaller) y OpenCode 2.1.2 en el entorno de desarrollo original (macOS 12.7.6, Python 3.13.9).

## Instalación

Requisitos: Windows y Python 3.11 o superior (verificado con Python 3.12).

### Desde el código fuente (desarrollo)

```powershell
git clone https://github.com/AaronKibysz/DEVPulse.git
cd DEVPulse
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
.\scripts\run_devpulse.ps1
```

`run_devpulse.ps1` lanza la aplicación con `pythonw`, sin ventana de consola.

### Instalador de Windows (release)

1. Descargue `DevPulse-Setup-<versión>.exe` desde [GitHub Releases](https://github.com/AaronKibysz/DEVPulse/releases).
2. Ejecútelo. Por defecto se instala por usuario en `%LOCALAPPDATA%\Programs\DevPulse`, sin privilegios de administrador.
3. También hay un ZIP portable (`DevPulse-<versión>-portable.zip`) que no requiere instalación.

### Generar el instalador localmente

Requiere Inno Setup 6 instalado.

```powershell
pip install pyinstaller
.\scripts\build_windows.ps1
```

Genera `dist\DevPulse\DevPulse.exe` y, si Inno Setup está disponible, `dist\installer\DevPulse-Setup-<versión>.exe`.

### Actualización

Al iniciar, DevPulse consulta la última release de GitHub (en segundo plano, sin bloquear la ventana). Si hay una versión más reciente, pregunta si desea actualizar:

- **Actualizar ahora:** descarga el instalador, comprueba su SHA-256 contra `SHA256SUMS.txt` de la release y, solo si coincide, lo ejecuta y cierra DevPulse. El instalador usa el mismo `AppId`, así que actualiza la instalación existente.
- **Más tarde:** no hace nada; volverá a preguntar en el próximo inicio.

Si la release no incluye instalador o checksums verificables, se abre la página de releases en el navegador. Nada se instala sin confirmación.

### Publicar una versión

1. Cambie `__version__` en `src/devpulse/version.py` (fuente única de la versión).
2. Suba los cambios a `main` y cree un tag que coincida exactamente: `git tag v1.0.0` y `git push origin v1.0.0`.
3. El workflow `.github/workflows/release.yml` comprueba que el tag coincide con la versión, ejecuta las pruebas, construye el ejecutable y el instalador, genera `SHA256SUMS.txt` y publica la release.

Si el tag no coincide con `version.py`, el workflow falla antes de publicar nada.

## Ejecución de pruebas

## Configuración

Pendiente. La configuración se diseñará durante las fases posteriores.

## Uso

La aplicación puede ejecutarse desde el código fuente con las dependencias instaladas. Para ejecutar DevPulse sin consola:

```powershell
.\scripts\run_devpulse.ps1
```

Para monitorizar OpenCode en vivo, inicia primero el servidor local:

```powershell
.\scripts\start_opencode_server.ps1
```

La configuración de OpenCode se detecta automáticamente cuando es posible; si no, debe completarse en la pestaña de configuración.

## Comandos de desarrollo

Instalación en modo desarrollo: `pip install -e .`. Build del ejecutable: `.\scripts\build_windows.ps1`. Verificados: `pip install -e .`, `python -m pytest` y el build de PyInstaller en Windows con Python 3.12.

## Ejecución de pruebas

Ejecutar `python -m pytest` desde la raíz del repositorio. Resultado verificado en Python 3.12: 113 pruebas pasando y 1 omitida (la omitida requiere una instancia real de OpenCode).

## Compilación del instalador

PyInstaller genera `dist\DevPulse\DevPulse.exe` (verificado). El instalador Inno Setup (`devpulse-installer.iss`) está escrito pero aún no se ha compilado localmente: requiere Inno Setup 6 instalado. Se compila automáticamente en el workflow de release.

## Estructura del proyecto

Ver `directory-tree.txt` para la estructura actual del repositorio.

## Limitaciones conocidas

- OpenCode Desktop no está disponible en el entorno de desarrollo actual.
- La detección de múltiples instancias simultáneas no se ha verificado completamente.
- La cuota restante del servicio no está disponible en la API observada.
- PySide6 está instalado y verificado en el entorno de desarrollo.
- Tauri no es viable sin instalar Rust.

## Privacidad y seguridad

- La aplicación funcionará localmente.
- No se crearán cuentas de usuario propias en la primera versión.
- No habrá sincronización en la nube inicialmente.
- No se enviarán conversaciones ni código fuente a servicios externos.
- No se modificarán ni eliminarán datos de OpenCode.
- La primera versión se limitará a la monitorización.

## Roadmap

Ver `docs/roadmap.md`.

## Estado actual del desarrollo

Fase 2 (rediseño integral): esqueleto funcional con integración OpenCode, visualización avanzada, temas, formato discreto, gráficos modernos y rediseño visual en progreso (paleta, componentes, iconos).

## Licencia

MIT. Copyright (c) 2026 kibyszaarondeveloper. Consulte el archivo [LICENSE](LICENSE).

Las dependencias conservan sus propias licencias (PySide6 LGPL-3.0 o GPL, pyqtgraph y QtAwesome MIT, httpx BSD-3-Clause, cryptography Apache-2.0 o BSD-3).
