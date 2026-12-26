# BuscaCursos SEPE · Free · Private

> Search engine for employment training courses in Spain: SEPE catalogue, free courses and private training, with a directory of training centres, PDF/DOCX/CSV export, local pre-enrolment and an updater.
>
> ⚠️ Indicative data · Always confirm the current call for applications with the official source

## What is included

- **Advanced search** by keywords, description text, requirements, professional family, specialisation code, source (SEPE / free / private), centre, province, autonomous community, mode, hours, price and certification, with sorting and facets.
- **Full course sheets** with description, requirements, target audience, certification, places, official link and training centre details.
- **Export** a course description to **PDF** and **DOCX**, and multiple selections to **CSV** (also PDF/DOCX/JSON via CLI and web API).
- **Sign up for a course**: validated basic form (DNI/NIE check letter, email, phone, GDPR) that stores a **local pre-enrolment** and generates a printable PDF/DOCX sheet.
- **Directory of training centres across Spain** (all autonomous communities, Ceuta and Melilla; public, subsidised and private centres).
- **Updater** for courses and centres from the local seed, JSON/CSV feeds (local or URL), regional public providers (CCAA registry in `data/feeds_ccaa.json`) and best-effort adapters for the SEPE e-office and FUNDAE. **No admin/root required**: the database is stored in the user directory (`~/.local/share/buscacursos/` on Linux, `%APPDATA%\BuscaCursosSEPE\` on Windows).
- **Data verification** (SQLite integrity, keys, referenced centre, valid sources, families).
- **Cross-platform**: Python (Windows/Linux/macOS/Termux), Java 17+ (Swing + CLI), .NET 10 (CLI + WinForms) and Android (Termux and APK).
- **GUI and command line**: Tkinter desktop GUI, local web GUI, interactive TUI menu and full CLI.
- **Multilingual documentation** in Spanish, English, Asturian, German, Andalusian, Basque, Catalan and Galician, covering the 26 official SEPE professional families.

## Quick installation

**Python core (no external dependencies; Python 3.9+):**
```bash
# Desde la raíz del proyecto / From the project root
python3 -m buscacursos inicializar
python3 -m buscacursos verificar
python3 -m buscacursos gui          # GUI Tkinter
python3 -m buscacursos web          # GUI web local en http://127.0.0.1:8080/
python3 -m buscacursos interactivo  # menú TUI (Termux)
```

**Java edition (executable JAR with Swing + CLI):**
```bash
cd apps/java && mvn package
java -Dbuscacursos.raiz="$PWD/../.." -jar target/buscacursos-java.jar gui
java -Dbuscacursos.raiz="$PWD/../.." -jar target/buscacursos-java.jar buscar --q "cocina"
```

**.NET edition (self-contained binaries published in `dist/`):**
```bash
BUSCACURSOS_RAIZ="$PWD" ./dist/buscacursos-cli-linux-x64 verificar
BUSCACURSOS_RAIZ="$PWD" ./dist/buscacursos-cli-linux-x64 buscar --q "python"
# Windows: dist\buscacursos-gui-win-x64.exe e dist\buscacursos-cli-win-x64.exe
```

- Android: install `buscacursos-sepe-android.apk` or run `bash apps/android/termux/install-termux.sh` in Termux.
- Linux (Debian/Ubuntu): `sudo dpkg -i dist/buscacursos-sepe_1.1.0_all.deb` then `buscacursos gui`.
- ZIP portátil: `dist/buscacursos-sepe-1.1.0-portable.zip` (inclúe datos, documentación, lanzadores e executables).

## Quick start

### Desktop graphical interface
`buscacursos gui` opens Tkinter (Windows, Linux and macOS). Search, read full descriptions, select one or several courses, save PDF/DOCX/CSV, open the enrolment form and update/verify data. Windows also has `dist/buscacursos-gui-win-x64.exe` (.NET WinForms) and `dist/buscacursos-java.jar` (Java Swing).

### Local web GUI
`buscacursos web` opens `http://127.0.0.1:8080/` in your browser (also useful in Termux/Android). No external dependencies.

### Command line and interactive menu

Command | Description
|---|
| `python3 -m buscacursos buscar -q "cocina" --fuente sepe` | Search courses (keywords, description, source, family, province...) |
| `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx` | Show sheet and save description as PDF / DOCX / CSV |
| `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002 -o listado.csv` | Multiple selection to CSV |
| `python3 -m buscacursos inscribir --curso CUR-SEPE-001 --interactivo` | Local pre-enrolment form |
| `python3 -m buscacursos centros --ccaa Andalucía` | Browse training centres |
| `python3 -m buscacursos actualizar --adaptador json_feed --feed data/feed_ejemplo.json` | Update courses and centres |
| `python3 -m buscacursos verificar` | Verify data integrity |
| `python3 -m buscacursos familias --idioma en --detallado` | List the 26 professional families in any language |
| `python3 -m buscacursos interactivo` | Interactive TUI menu (ideal for Termux) |

## Exporting sheets and listings
Every course includes title, family, specialisation, centre, location, mode, hours, price, certification, requirements, target audience, description and official link. PDF and DOCX are generated with the standard library (no `reportlab`, `python-docx` or `pip`), so they work offline and in Termux. CSV is delivered with UTF-8 BOM and `;` delimiter for Excel/LibreOffice.

## About "signing up for a course"
There is no single public API to enrol in every SEPE course: each call is managed through the SEPE e-office, the regional employment service or the private centre. Therefore the app implements a **validated local pre-enrolment** that saves your data on your device (`data/buscacursos.db`) and generates a printable PDF/DOCX sheet with applicant and course details, ready to hand in at the centre or to complete the official registration. **Data is never sent automatically to any authority.**

## Courses and centres updater
The updater uses independent adapters (`buscacursos/sources/`): `semilla` (reimports bundled JSON files), `json_feed` (JSON or CSV local/URL, try `data/feed_ejemplo.json`), `sepe_sede` and `fundae` (best-effort queries to public sources; when they return no parseable rows they warn without inventing data). Every change is logged in the `actualizaciones` table and can be simulated with `--dry-run`.

## Sources and data accuracy
The 26 professional family codes and names come from the official `formulario:familiaProfesionalWrapper:familia` selector of the SEPE Training Specialisations Catalogue e-office. Official links point to `sede.sepe.gob.es`, `experienciafundae.es` and regional public employment services. The bundled catalogue (34 courses and 46 centres) is a **demonstrative, indicative seed**: calls, places and prices change regularly, so always confirm the current offer before enrolling or paying.

## Project structure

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

## Available builds
| Platform | Technology | Artifact | GUI / CLI |
|---|---|---|---|
| Windows | Python 3.9+ | `bin/buscacursos.bat`, zip | Tkinter + TUI + CLI |
| Windows | Java 17+ | `dist/buscacursos-java.jar` | Swing + CLI |
| Windows | .NET 10 | `dist/buscacursos-gui-win-x64.exe`, `dist/buscacursos-cli-win-x64.exe` | WinForms + CLI |
| Linux | Python 3.9+ | `.deb`, `.rpm`, zip, `bin/buscacursos` | Tkinter + Web + TUI + CLI |
| Linux | Java 17+ / .NET 10 | `buscacursos-java.jar`, `buscacursos-cli-linux-x64` | Swing / CLI |
| macOS | Python 3.9+ / Java / .NET | zip, `bin/buscacursos.command`, `buscacursos-cli-osx-*` | Tkinter + Web + CLI |
| Android (Termux) | Python 3.9+ | `buscacursos-termux-install.sh` | TUI + local Web |
| Android (APK) | Java + Android SDK 35 | `buscacursos-sepe-android.apk` | Offline WebView |

## Documentation in 8 languages
- [Español](README.md) · [Guía](GUIA_DIDACTICA.md) · [Familias](docs/familias_profesionales.md)
- [English](README.en.md) · [Guía](GUIA_DIDACTICA.en.md) · [Familias](docs/familias_profesionales_en.md)
- [Asturianu / Bable](README.ast.md) · [Guía](GUIA_DIDACTICA.ast.md) · [Familias](docs/familias_profesionales_ast.md)
- [Deutsch](README.de.md) · [Guía](GUIA_DIDACTICA.de.md) · [Familias](docs/familias_profesionales_de.md)
- [Andaluz](README.and.md) · [Guía](GUIA_DIDACTICA.and.md) · [Familias](docs/familias_profesionales_and.md)
- [Euskera](README.eu.md) · [Guía](GUIA_DIDACTICA.eu.md) · [Familias](docs/familias_profesionales_eu.md)
- [Català](README.ca.md) · [Guía](GUIA_DIDACTICA.ca.md) · [Familias](docs/familias_profesionales_ca.md)
- [Galego](README.gl.md) · [Guía](GUIA_DIDACTICA.gl.md) · [Familias](docs/familias_profesionales_gl.md)

README and Teaching Guide: `README.md`, `GUIA_DIDACTICA.md` and `.<lang>.md` variants (`es`, `en`, `ast`, `de`, `and`, `eu`, `ca`, `gl`). Professional families: `docs/familias_profesionales_<lang>.md` and `docs/familias_profesionales.md`.

License: MIT. See `LICENSE`.
