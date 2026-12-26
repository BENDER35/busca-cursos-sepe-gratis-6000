# BuscaCursos SEPE · Gratis · Privados

> Buscador de cursos de formación para el empleo en España: oferta del SEPE, cursos gratuitos y formación privada, con base de datos de centros, exportación de fichas en PDF/DOCX/CSV, preinscripción local y actualizador.
>
> ⚠️ Datos orientativos · Confirme siempre la convocatoria vigente en la fuente oficial

## Qué incluye

- **Búsqueda avanzada** por palabras clave, texto en la descripción, requisitos, familia profesional, código de especialidad, fuente (SEPE / gratuito / privado), centro, provincia, CCAA, modalidad, horas, precio y certificación, con ordenación y facetas.
- **Fichas completas** con descripción, requisitos, destinatarios, certificación, plazas, enlace oficial y datos del centro de formación.
- **Exportación** de la descripción de un curso a **PDF** y **DOCX**, y de selecciones múltiples a **CSV** (también PDF/DOCX/JSON desde la CLI y la API web).
- **Darse de alta en el curso**: formulario básico validado (DNI/NIE con letra de control, email, teléfono, RGPD) que guarda una **preinscripción local** y genera una ficha imprimible en PDF/DOCX.
- **Base de datos de centros de formación de España** (todas las CCAA, Ceuta y Melilla; centros públicos, concertados y privados).
- **Actualizador** de cursos y centros desde la semilla local, feeds JSON/CSV (locales o URL), proveedores públicos autonómicos (CCAA, registro en `data/feeds_ccaa.json`) y adaptadores de mejor esfuerzo para la sede electrónica del SEPE y FUNDAE. **No requiere permisos de administrador**: la base de datos se guarda en el directorio del usuario (`~/.local/share/buscacursos/` en Linux, `%APPDATA%\BuscaCursosSEPE\` en Windows).
- **Verificación de datos** (integridad SQLite, claves, centro referenciado, fuentes válidas, familias).
- **Multiplataforma**: Python (Windows/Linux/macOS/Termux), Java 17+ (Swing + CLI), .NET 10 (CLI + WinForms) y Android (Termux y APK).
- **Entorno gráfico y de comando**: GUI Tkinter, GUI web local, menú TUI interactivo y CLI completa.
- **Documentación multilingüe** en español, inglés, bable, alemán, andaluz, euskera, catalán y gallego, incluidas las 26 familias profesionales oficiales del SEPE.

## Instalación rápida

**Núcleo Python (sin dependencias externas; Python 3.9+):**
```bash
# Desde la raíz del proyecto / From the project root
python3 -m buscacursos inicializar
python3 -m buscacursos verificar
python3 -m buscacursos gui          # GUI Tkinter
python3 -m buscacursos web          # GUI web local en http://127.0.0.1:8080/
python3 -m buscacursos interactivo  # menú TUI (Termux)
```

**Edición Java (JAR ejecutable con Swing + CLI):**
```bash
cd apps/java && mvn package
java -Dbuscacursos.raiz="$PWD/../.." -jar target/buscacursos-java.jar gui
java -Dbuscacursos.raiz="$PWD/../.." -jar target/buscacursos-java.jar buscar --q "cocina"
```

**Edición .NET (binarios autocontenidos publicados en `dist/`):**
```bash
BUSCACURSOS_RAIZ="$PWD" ./dist/buscacursos-cli-linux-x64 verificar
BUSCACURSOS_RAIZ="$PWD" ./dist/buscacursos-cli-linux-x64 buscar --q "python"
# Windows: dist\buscacursos-gui-win-x64.exe e dist\buscacursos-cli-win-x64.exe
```

- Android: instale `buscacursos-sepe-android.apk` o ejecute `bash apps/android/termux/install-termux.sh` en Termux.
- Linux (Debian/Ubuntu): `sudo dpkg -i dist/buscacursos-sepe_1.1.0_all.deb` y luego `buscacursos gui`.
- ZIP portátil: `dist/buscacursos-sepe-1.1.0-portable.zip` (inclúe datos, documentación, lanzadores e executables).

## Uso rápido

### Interfaz gráfica de escritorio
`buscacursos gui` abre Tkinter (Windows, Linux y macOS). Permite buscar, ver la descripción completa, seleccionar uno o varios cursos, guardar PDF/DOCX/CSV, abrir el formulario de alta y actualizar/verificar los datos. En Windows también está disponible `dist/buscacursos-gui-win-x64.exe` (.NET WinForms) y `dist/buscacursos-java.jar` (Java Swing).

### Interfaz gráfica web local
`buscacursos web` abre `http://127.0.0.1:8080/` en el navegador (útil también en Termux/Android). Sin dependencias externas.

### Línea de comandos y menú interactivo

Comando | Descripción
|---|
| `python3 -m buscacursos buscar -q "cocina" --fuente sepe` | Buscar cursos (palabras clave, descripción, fuente, familia, provincia...) |
| `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx` | Ver ficha y guardar descripción en PDF / DOCX / CSV |
| `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002 -o listado.csv` | Selección múltiple en CSV |
| `python3 -m buscacursos inscribir --curso CUR-SEPE-001 --interactivo` | Formulario de preinscripción local |
| `python3 -m buscacursos centros --ccaa Andalucía` | Consultar centros de formación |
| `python3 -m buscacursos actualizar --adaptador json_feed --feed data/feed_ejemplo.json` | Actualizar cursos y centros |
| `python3 -m buscacursos verificar` | Verificar integridad de los datos actuales |
| `python3 -m buscacursos familias --idioma es --detallado` | Listar las 26 familias profesionales en cualquier idioma |
| `python3 -m buscacursos interactivo` | Menú TUI interactivo (ideal para Termux) |

## Exportación de fichas y listados
Cada curso incluye título, familia, especialidad, centro, ubicación, modalidad, horas, precio, certificación, requisitos, destinatarios, descripción y enlace oficial. El PDF y el DOCX se generan con la biblioteca estándar (sin `reportlab`, `python-docx` ni `pip`), por lo que funcionan sin conexión y en Termux. El CSV se entrega con BOM UTF-8 y delimitador `;` para abrirlo directamente en Excel/LibreOffice.

## Sobre «darse de alta en el curso»
No existe una API pública única para matricularse en cualquier curso del SEPE: cada convocatoria se gestiona en la sede electrónica del SEPE, en el servicio de empleo autonómico o en el centro privado. Por ello la aplicación implementa una **preinscripción local validada** que guarda los datos en su equipo (`data/buscacursos.db`) y genera una ficha PDF/DOCX imprimible con los datos del solicitante y del curso, lista para presentar en el centro o para completar la inscripción oficial. **Los datos nunca se envían automáticamente a ningún organismo.**

## Actualizador de cursos y centros
El actualizador usa adaptadores independientes (`buscacursos/sources/`): `semilla` (reimporta los ficheros JSON incluidos), `json_feed` (JSON o CSV local/URL, probar con `data/feed_ejemplo.json`), `sepe_sede` y `fundae` (consultas de mejor esfuerzo a las fuentes públicas; si no devuelven filas parseables, avisan sin inventar datos). Todos los cambios quedan registrados en la tabla `actualizaciones` y se pueden simular con `--dry-run`.

## Fuentes y veracidad de los datos
Los 26 códigos y denominaciones de las familias profesionales proceden del selector oficial `formulario:familiaProfesionalWrapper:familia` de la sede del Catálogo de Especialidades Formativas del SEPE. Los enlaces oficiales apuntan a `sede.sepe.gob.es`, `experienciafundae.es` y a los servicios públicos de empleo autonómicos. El catálogo incluido (34 cursos y 46 centros) es una **semilla demostrativa y orientativa**: las convocatorias, plazas y precios cambian periódicamente, por lo que debe confirmar siempre la oferta vigente antes de inscribirse o pagar.

## Estructura del proyecto

```
buscacursos/        núcleo Python (models, store, search, exporters, enrollment, updater, gui, web, cli)
                    sources/ adaptadores: semilla, json_feed, sepe_sede, fundae
data/               cursos.json, centros.json, familias.json, feed_ejemplo.json, buscacursos.db (xerado)
apps/java/          edición Java Swing + CLI (Maven, JAR autocontido)
apps/dotnet/        edición .NET 10 (Core, CLI multi-RID, WinForms)
apps/android/       termux/ (instalador) e apk/ (APK offline con Android SDK)
bin/                lanzadores para Linux/macOS/Windows
docs/               guías e 26 familias profesionales en 8 idiomas
scripts/            xeración de documentación, builds, deb, rpm, mirror
tests/              probas automatizadas (unittest)
dist/               artefactos publicados
```

## Versiones disponibles
| Plataforma | Tecnología | Artefacto | GUI / CLI |
|---|---|---|---|
| Windows | Python 3.9+ | `bin/buscacursos.bat`, zip | Tkinter + TUI + CLI |
| Windows | Java 17+ | `dist/buscacursos-java.jar` | Swing + CLI |
| Windows | .NET 10 | `dist/buscacursos-gui-win-x64.exe`, `dist/buscacursos-cli-win-x64.exe` | WinForms + CLI |
| Linux | Python 3.9+ | `.deb`, `.rpm`, zip, `bin/buscacursos` | Tkinter + Web + TUI + CLI |
| Linux | Java 17+ / .NET 10 | `buscacursos-java.jar`, `buscacursos-cli-linux-x64` | Swing / CLI |
| macOS | Python 3.9+ / Java / .NET | zip, `bin/buscacursos.command`, `buscacursos-cli-osx-*` | Tkinter + Web + CLI |
| Android (Termux) | Python 3.9+ | `buscacursos-termux-install.sh` | TUI + Web local |
| Android (APK) | Java + Android SDK 35 | `buscacursos-sepe-android.apk` | WebView offline |

## Documentación en 8 idiomas
- [Español](README.md) · [Guía](GUIA_DIDACTICA.md) · [Familias](docs/familias_profesionales.md)
- [English](README.en.md) · [Guía](GUIA_DIDACTICA.en.md) · [Familias](docs/familias_profesionales_en.md)
- [Asturianu / Bable](README.ast.md) · [Guía](GUIA_DIDACTICA.ast.md) · [Familias](docs/familias_profesionales_ast.md)
- [Deutsch](README.de.md) · [Guía](GUIA_DIDACTICA.de.md) · [Familias](docs/familias_profesionales_de.md)
- [Andaluz](README.and.md) · [Guía](GUIA_DIDACTICA.and.md) · [Familias](docs/familias_profesionales_and.md)
- [Euskera](README.eu.md) · [Guía](GUIA_DIDACTICA.eu.md) · [Familias](docs/familias_profesionales_eu.md)
- [Català](README.ca.md) · [Guía](GUIA_DIDACTICA.ca.md) · [Familias](docs/familias_profesionales_ca.md)
- [Galego](README.gl.md) · [Guía](GUIA_DIDACTICA.gl.md) · [Familias](docs/familias_profesionales_gl.md)

README y Guía Didáctica: `README.md`, `GUIA_DIDACTICA.md` y sus variantes `.<idioma>.md` (`es`, `en`, `ast`, `de`, `and`, `eu`, `ca`, `gl`). Familias profesionales: `docs/familias_profesionales_<idioma>.md` y `docs/familias_profesionales.md`.

Licencia: MIT. Consulte `LICENSE`.
