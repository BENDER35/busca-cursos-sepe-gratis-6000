# BuscaCursos SEPE · Gratis · Priváos

> Buscador de cursos de formación pa l'empleu n'España: oferta del SEPE, cursos gratis y formación privá, con base de datos de centros, exportación de fichas en PDF/DOCX/CSV, preinscripción local y actualizador.
>
> ⚠️ Datos orientativos · Confirma siempre la convocatoria vigente en la fuente oficial

> **Nota / Note:** La base de datos se guarda en el directorio del usuario (sin root/admin). Use `buscacursos actualizar --publicos` para actualizar desde proveedores públicos (SEPE/FUNDAE/CCAA/semilla). / The database is stored in the user directory (no root required). Use `buscacursos actualizar --publicos` to update from public providers.

## Qué trae

- **Búsqueda avanzá** por palabras clave, texto en la descripción, requisitos, familia profesional, códigu d'especialidá, fuente (SEPE / gratis / priváu), centru, provincia, CCAA, modalidá, hores, preciu y certificación, con ordenación y facetas.
- **Fiches completas** con descripción, requisitos, destinatarios, certificación, plazas, enllaz oficial y datos del centru de formación.
- **Exportación** de la descripción d'un cursu a **PDF** y **DOCX**, y de seleiciones múltiples a **CSV** (tamién PDF/DOCX/JSON dende la CLI y l'API web).
- **Darse d'alta nel cursu**: formulariu básicu validáu (DNI/NIE con lletra de control, correu, teléfono, RGPD) que guarda una **preinscripción local** y xenera una ficha imprimible en PDF/DOCX.
- **Base de datos de centros de formación d'España** (toas las CCAA, Ceuta y Melilla; públicos, conciertaos y priváos).
- **Actualizador** de cursos y centros dende la semilla local, feeds JSON/CSV (locales o URL) y adaptadores de meyor esfuerzu pa la sede del SEPE y FUNDAE.
- **Verificación de datos** (integridá SQLite, claves, centru referenciáu, fuentes válidas, families).
- **Multiplataforma**: Python (Windows/Linux/macOS/Termux), Java 17+ (Swing + CLI), .NET 10 (CLI + WinForms) y Android (Termux y APK).
- **Entornu gráficu y de comandu**: GUI Tkinter, GUI web local, menú TUI interactivu y CLI completa.
- **Documentación multillingüe** en español, inglés, bable, alemán, andaluz, euskera, catalán y gallego, incluyíes las 26 families profesionales oficiales del SEPE.

## Instalación rápida

**Núcleu Python (sin dependencies esternas; Python 3.9+):**
```bash
# Desde la raíz del proyecto / From the project root
python3 -m buscacursos inicializar
python3 -m buscacursos verificar
python3 -m buscacursos gui          # GUI Tkinter
python3 -m buscacursos web          # GUI web local en http://127.0.0.1:8080/
python3 -m buscacursos interactivo  # menú TUI (Termux)
```

**Edición Java (JAR executable con Swing + CLI):**
```bash
cd apps/java && mvn package
java -Dbuscacursos.raiz="$PWD/../.." -jar target/buscacursos-java.jar gui
java -Dbuscacursos.raiz="$PWD/../.." -jar target/buscacursos-java.jar buscar --q "cocina"
```

**Edición .NET (binarios autocontenidos en `dist/`):**
```bash
BUSCACURSOS_RAIZ="$PWD" ./dist/buscacursos-cli-linux-x64 verificar
BUSCACURSOS_RAIZ="$PWD" ./dist/buscacursos-cli-linux-x64 buscar --q "python"
# Windows: dist\buscacursos-gui-win-x64.exe e dist\buscacursos-cli-win-x64.exe
```

- Android: instala `buscacursos-sepe-android.apk` o executa `bash apps/android/termux/install-termux.sh` en Termux.
- Linux (Debian/Ubuntu): `sudo dpkg -i dist/buscacursos-sepe_1.1.0_all.deb` y depués `buscacursos gui`.
- ZIP portátil: `dist/buscacursos-sepe-1.1.0-portable.zip` (inclúe datos, documentación, lanzadores e executables).

## Usu rápido

### Interfaz gráfica d'escritoriu
`buscacursos gui` abre Tkinter (Windows, Linux y macOS). Permite buscar, ver la descripción completes, seleccionar unu o varies cursos, guardar PDF/DOCX/CSV, abrir el formulariu d'alta y actualizar/verificar. En Windows tamién `dist/buscacursos-gui-win-x64.exe` (.NET WinForms) y `dist/buscacursos-java.jar` (Java Swing).

### Interfaz web local
`buscacursos web` abre `http://127.0.0.1:8080/` nel navegador (útil tamién en Termux/Android). Sin dependencies esternas.

### Línea de comandos y menú interactivu

Comandu | Descripción
|---|
| `python3 -m buscacursos buscar -q "cocina" --fuente sepe` | Buscar cursos (palabras clave, descripción, fuente, familia, provincia...) |
| `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx` | Ver ficha y guardar descripción en PDF / DOCX / CSV |
| `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002 -o listado.csv` | Seleición múltiple a CSV |
| `python3 -m buscacursos inscribir --curso CUR-SEPE-001 --interactivo` | Formulariu de preinscripción local |
| `python3 -m buscacursos centros --ccaa Andalucía` | Consultar centros de formación |
| `python3 -m buscacursos actualizar --adaptador json_feed --feed data/feed_ejemplo.json` | Actualizar cursos y centros |
| `python3 -m buscacursos verificar` | Verificar integridá de los datos |
| `python3 -m buscacursos familias --idioma and --detallado` | Listar las 26 families profesionales en cualquier idioma |
| `python3 -m buscacursos interactivo` | Menú TUI interactivu (ideal pa Termux) |

## Exportación de fiches y llistaos
Cada cursu inclúi títulu, familia, especialidá, centru, ubicación, modalidá, hores, preciu, certificación, requisitos, destinatarios, descripción y enllaz oficial. PDF y DOCX xeneranse cola biblioteca estándar (sin `reportlab`, `python-docx` nin `pip`), polo que funcionan sin conexón y en Termux. El CSV lleva BOM UTF-8 y separador `;` p'abrilu en Excel/LibreOffice.

## Sobre «darse d'alta nel cursu»
No hay una API pública única pa matricularse en cualquier cursu del SEPE: cada convocatoria se xestiona na sede electrónica del SEPE, nel servicio autonómicu d'empleu o nel centru priváu. Por eso l'aplicación implementa una **preinscripción local validada** que guarda los datos n'equipu (`data/buscacursos.db`) y xenera una ficha PDF/DOCX imprimible colos datos del solicitante y del cursu, lista pa presentar nel centru o pa completar la inscripción oficial. **Los datos nunca s'envíen automáticamente a nengún organismu.**

## Actualizador de cursos y centros
L'actualizador usa adaptadores independientes (`buscacursos/sources/`): `semilla` (reimporta los JSON incluyíos), `json_feed` (JSON o CSV local/URL, prueba `data/feed_ejemplo.json`), `sepe_sede` y `fundae` (consultes de meyor esfuerzu; si no devuelven filas parseables, avisan sin inventar datos). Todos los cambios queden rexistraos na tabla `actualizaciones` y puen simulase con `--dry-run`.

## Fuentes y veracidá de los datos
Los 26 códigos y denominaciones de las families profesionales vienen del selector oficial `formulario:familiaProfesionalWrapper:familia` de la sede del Catálogu d'Especialidaes Formatives del SEPE. Los enllaces oficiales apunten a `sede.sepe.gob.es`, `experienciafundae.es` y a los servicios públicos autonómicos. El catálogu incluyíu (34 cursos y 46 centros) ye una **semilla demostrativa y orientativa**: las convocatories, plazas y precios cambian periódicamente, asina que confirma siempre la oferta vigente.

## Estructura del proyeutu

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
| Plataforma | Teunoloxía | Artefactu | GUI / CLI |
|---|---|---|---|
| Windows | Python 3.9+ | `bin/buscacursos.bat`, zip | Tkinter + TUI + CLI |
| Windows | Java 17+ | `dist/buscacursos-java.jar` | Swing + CLI |
| Windows | .NET 10 | `dist/buscacursos-gui-win-x64.exe`, `dist/buscacursos-cli-win-x64.exe` | WinForms + CLI |
| Linux | Python 3.9+ | `.deb`, `.rpm`, zip, `bin/buscacursos` | Tkinter + Web + TUI + CLI |
| Linux | Java 17+ / .NET 10 | `buscacursos-java.jar`, `buscacursos-cli-linux-x64` | Swing / CLI |
| macOS | Python 3.9+ / Java / .NET | zip, `bin/buscacursos.command`, `buscacursos-cli-osx-*` | Tkinter + Web + CLI |
| Android (Termux) | Python 3.9+ | `buscacursos-termux-install.sh` | TUI + Web local |
| Android (APK) | Java + Android SDK 35 | `buscacursos-sepe-android.apk` | WebView offline |

## Documentación n'8 idiomas
- [Español](README.md) · [Guía](GUIA_DIDACTICA.md) · [Familias](docs/familias_profesionales.md)
- [English](README.en.md) · [Guía](GUIA_DIDACTICA.en.md) · [Familias](docs/familias_profesionales_en.md)
- [Asturianu / Bable](README.ast.md) · [Guía](GUIA_DIDACTICA.ast.md) · [Familias](docs/familias_profesionales_ast.md)
- [Deutsch](README.de.md) · [Guía](GUIA_DIDACTICA.de.md) · [Familias](docs/familias_profesionales_de.md)
- [Andaluz](README.and.md) · [Guía](GUIA_DIDACTICA.and.md) · [Familias](docs/familias_profesionales_and.md)
- [Euskera](README.eu.md) · [Guía](GUIA_DIDACTICA.eu.md) · [Familias](docs/familias_profesionales_eu.md)
- [Català](README.ca.md) · [Guía](GUIA_DIDACTICA.ca.md) · [Familias](docs/familias_profesionales_ca.md)
- [Galego](README.gl.md) · [Guía](GUIA_DIDACTICA.gl.md) · [Familias](docs/familias_profesionales_gl.md)

README y Guía Didáctica: `README.md`, `GUIA_DIDACTICA.md` y variantes `.<idioma>.md` (`es`, `en`, `ast`, `de`, `and`, `eu`, `ca`, `gl`). Families: `docs/familias_profesionales_<idioma>.md` y `docs/familias_profesionales.md`.

Licencia: MIT. Consulta `LICENSE`.
