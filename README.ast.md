# BuscaCursos SEPE · Gratis · Privaos

> Buscador de cursos de formación pa l'empleu n'España: oferta del SEPE, cursos gratuitos y formación privada, con base de datos de centros, exportación de fichas en PDF/DOCX/CSV, preinscripción llocal y actualizador.
>
> ⚠️ Datos orientativos · Confirma siempre la convocatoria vixente na fonte oficial

> **Nota / Note:** La base de datos se guarda en el directorio del usuario (sin root/admin). Use `buscacursos actualizar --publicos` para actualizar desde proveedores públicos (SEPE/FUNDAE/CCAA/semilla). / The database is stored in the user directory (no root required). Use `buscacursos actualizar --publicos` to update from public providers.

## Qué inclúi

- **Busca avanzada** por pallabres clave, testu de la descripción, requisitos, familia profesional, códigu d'especialidá, fonte (SEPE / gratuito / priváu), centru, provincia, comunidá autónoma, modalidá, hores, preciu y certificación, con ordenación y facetes.
- **Fiches completes** con descripción, requisitos, destinatarios, certificación, places, enllaz oficial y datos del centru de formación.
- **Exportación** de la descripción d'un cursu a **PDF** y **DOCX**, y de seleiciones múltiples a **CSV** (tamién PDF/DOCX/JSON dende la CLI y l'API web).
- **Dase d'alta nel cursu**: formulariu básicu validáu (DNI/NIE con lletra de control, corréu, teléfonu, RGPD) que guarda una **preinscripción llocal** y xenera una ficha imprimible en PDF/DOCX.
- **Base de datos de centros de formación d'España** (toes les CCAA, Ceuta y Melilla; centros públicos, conciertaos y privaos).
- **Actualizador** de cursos y centros dende la semilla llocal, feeds JSON/CSV (llocales o URL) y adaptadores de meyor esfuerzu pa la sede del SEPE y FUNDAE.
- **Verificación de datos** (integridá SQLite, claves, centru referenciáu, fontes válides, families).
- **Multiplataforma**: Python (Windows/Linux/macOS/Termux), Java 17+ (Swing + CLI), .NET 10 (CLI + WinForms) y Android (Termux y APK).
- **Entornu gráficu y de comandu**: GUI Tkinter, GUI web llocal, menú TUI interactivu y CLI completa.
- **Documentación multillingüe** n'español, inglés, asturianu, alemán, andaluz, euskera, catalán y gallegu, incluyíes les 26 families profesionales oficiales del SEPE.

## Instalación rápida

**Nucleu Python (ensin dependencies esternes; Python 3.9+):**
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

## Usu rápidu

### Interface gráfica d'escritoriu
`buscacursos gui` abre Tkinter (Windows, Linux y macOS). Permite buscar, ver la descripción completa, seleccionar unu o varies cursos, guardar PDF/DOCX/CSV, abrir el formulariu d'alta y actualizar/verificar los datos. En Windows tamién ta `dist/buscacursos-gui-win-x64.exe` (.NET WinForms) y `dist/buscacursos-java.jar` (Java Swing).

### Interface web llocal
`buscacursos web` abre `http://127.0.0.1:8080/` nel navegador (útil tamién en Termux/Android). Ens dependencies esternes.

### Línea de comandos y menú interactivu

Comandu | Descripción
|---|
| `python3 -m buscacursos buscar -q "cocina" --fuente sepe` | Buscar cursos (pallabres clave, descripción, fonte, familia, provincia...) |
| `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx` | Ver ficha y guardar descripción en PDF / DOCX / CSV |
| `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002 -o listado.csv` | Seleición múltiple a CSV |
| `python3 -m buscacursos inscribir --curso CUR-SEPE-001 --interactivo` | Formulariu de preinscripción llocal |
| `python3 -m buscacursos centros --ccaa Andalucía` | Consultar centros de formación |
| `python3 -m buscacursos actualizar --adaptador json_feed --feed data/feed_ejemplo.json` | Actualizar cursos y centros |
| `python3 -m buscacursos verificar` | Verificar integridá de los datos |
| `python3 -m buscacursos familias --idioma ast --detallado` | Llistar les 26 families profesionales en cualquier idioma |
| `python3 -m buscacursos interactivo` | Menú TUI interactivu (ideal pa Termux) |

## Exportación de fiches y llistaos
Cada cursu inclúi títulu, familia, especialidá, centru, allugamientu, modalidá, hores, preciu, certificación, requisitos, destinatarios, descripción y enllaz oficial. PDF y DOCX xeneranse cola biblioteca estándar (sin `reportlab`, `python-docx` nin `pip`), polo que funcionen ens conexón y en Termux. El CSV lleva BOM UTF-8 y separador `;` p'abrilu direutamente n'Excel/LibreOffice.

## Sobre «dase d'alta nel cursu»
Nun esiste una API pública única pa matricularse en cualquier cursu del SEPE: cada convocatoria xestionase na sede electrónica del SEPE, nel serviciu d'empleu autonómicu o nel centru priváu. Poro l'aplicación implementa una **preinscripción llocal validada** que guarda los datos nel equipu (`data/buscacursos.db`) y xenera una ficha PDF/DOCX imprimible colos datos del solicitante y del cursu, llista pa presentar nel centru o pa completar la inscripción oficial. **Los datos nunca s'unvíen automáticamente a nengún organismu.**

## Actualizador de cursos y centros
L'actualizador usa adaptadores independientes (`buscacursos/sources/`): `semilla` (reimporta los ficheros JSON incluyíos), `json_feed` (JSON o CSV llocal/URL, prueba `data/feed_ejemplo.json`), `sepe_sede` y `fundae` (consultes de meyor esfuerzu; si nun devuelven files parseables, avisen ens inventar datos). Todos los campos rexistranse na tabla `actualizaciones` y puen simulase con `--dry-run`.

## Fuentes y veracidá de los datos
Los 26 códigos y denominaciones de les families profesionales vienen del selector oficial `formulario:familiaProfesionalWrapper:familia` de la sede del Catálogu d'Especialidaes Formatives del SEPE. Los enllaces oficiales apunten a `sede.sepe.gob.es`, `experienciafundae.es` y a los servicios públicos d'empleu autonómicos. El catálogu incluyíu (34 cursos y 46 centros) ye una **semilla demostrativa y orientativa**: les convocatories, places y precios camuden periódicamente, asina que confirma siempre la oferta vixente.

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
| Android (Termux) | Python 3.9+ | `buscacursos-termux-install.sh` | TUI + Web llocal |
| Android (APK) | Java + Android SDK 35 | `buscacursos-sepe-android.apk` | WebView offline |

## Documentación n'8 idiomes
- [Español](README.md) · [Guía](GUIA_DIDACTICA.md) · [Familias](docs/familias_profesionales.md)
- [English](README.en.md) · [Guía](GUIA_DIDACTICA.en.md) · [Familias](docs/familias_profesionales_en.md)
- [Asturianu / Bable](README.ast.md) · [Guía](GUIA_DIDACTICA.ast.md) · [Familias](docs/familias_profesionales_ast.md)
- [Deutsch](README.de.md) · [Guía](GUIA_DIDACTICA.de.md) · [Familias](docs/familias_profesionales_de.md)
- [Andaluz](README.and.md) · [Guía](GUIA_DIDACTICA.and.md) · [Familias](docs/familias_profesionales_and.md)
- [Euskera](README.eu.md) · [Guía](GUIA_DIDACTICA.eu.md) · [Familias](docs/familias_profesionales_eu.md)
- [Català](README.ca.md) · [Guía](GUIA_DIDACTICA.ca.md) · [Familias](docs/familias_profesionales_ca.md)
- [Galego](README.gl.md) · [Guía](GUIA_DIDACTICA.gl.md) · [Familias](docs/familias_profesionales_gl.md)

README y Guía Didáctica: `README.md`, `GUIA_DIDACTICA.md` y variantes `.<idioma>.md` (`es`, `en`, `ast`, `de`, `and`, `eu`, `ca`, `gl`). Families profesionales: `docs/familias_profesionales_<idioma>.md` y `docs/familias_profesionales.md`.

Llicencia: MIT. Consulta `LICENSE`.
