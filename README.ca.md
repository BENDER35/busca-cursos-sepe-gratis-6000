# BuscaCursos SEPE · Gratis · Privats

> Cercador de cursos de formació per a l'ocupació a Espanya: oferta del SEPE, cursos gratuïts i formació privada, amb base de dades de centres, exportació de fitxes en PDF/DOCX/CSV, preinscripció local i actualitzador.
>
> ⚠️ Dades orientatives · Confirmeu sempre la convocatòria vigent a la font oficial

> **Nota / Note:** La base de datos se guarda en el directorio del usuario (sin root/admin). Use `buscacursos actualizar --publicos` para actualizar desde proveedores públicos (SEPE/FUNDAE/CCAA/semilla). / The database is stored in the user directory (no root required). Use `buscacursos actualizar --publicos` to update from public providers.

## Què inclou

- **Cerca avançada** per paraules clau, text de la descripció, requisits, família professional, codi d'especialitat, font (SEPE / gratuït / privat), centre, província, comunitat autònoma, modalitat, hores, preu i certificació, amb ordenació i facetes.
- **Fitxes completes** amb descripció, requisits, destinataris, certificació, places, enllaç oficial i dades del centre de formació.
- **Exportació** de la descripció d'un curs a **PDF** i **DOCX**, i de seleccions múltiples a **CSV** (també PDF/DOCX/JSON des de la CLI i l'API web).
- **Donar-se d'alta al curs**: formulari bàsic validat (DNI/NIE amb lletra de control, correu, telèfon, RGPD) que desa una **preinscripció local** i genera una fitxa imprimible en PDF/DOCX.
- **Base de dades de centres de formació d'Espanya** (totes les CCAA, Ceuta i Melilla; públics, concertats i privats).
- **Actualitzador** de cursos i centres des de la llavor local, feeds JSON/CSV (locals o URL) i adaptadors de millor esforç per a la seu del SEPE i FUNDAE.
- **Verificació de dades** (integritat SQLite, claus, centre referenciat, fonts vàlides, famílies).
- **Multiplataforma**: Python (Windows/Linux/macOS/Termux), Java 17+ (Swing + CLI), .NET 10 (CLI + WinForms) i Android (Termux i APK).
- **Entorn gràfic i de comandament**: GUI Tkinter, GUI web local, menú TUI interactiu i CLI completa.
- **Documentació multilingüe** en castellà, anglès, asturià, alemany, andalús, basc, català i gallec, incloses les 26 famílies professionals oficials del SEPE.

## Instal·lació ràpida

**Nucli Python (sense dependències externes; Python 3.9+):**
```bash
# Desde la raíz del proyecto / From the project root
python3 -m buscacursos inicializar
python3 -m buscacursos verificar
python3 -m buscacursos gui          # GUI Tkinter
python3 -m buscacursos web          # GUI web local en http://127.0.0.1:8080/
python3 -m buscacursos interactivo  # menú TUI (Termux)
```

**Edició Java (JAR executable amb Swing + CLI):**
```bash
cd apps/java && mvn package
java -Dbuscacursos.raiz="$PWD/../.." -jar target/buscacursos-java.jar gui
java -Dbuscacursos.raiz="$PWD/../.." -jar target/buscacursos-java.jar buscar --q "cocina"
```

**Edició .NET (binaris autònoms a `dist/`):**
```bash
BUSCACURSOS_RAIZ="$PWD" ./dist/buscacursos-cli-linux-x64 verificar
BUSCACURSOS_RAIZ="$PWD" ./dist/buscacursos-cli-linux-x64 buscar --q "python"
# Windows: dist\buscacursos-gui-win-x64.exe e dist\buscacursos-cli-win-x64.exe
```

- Android: instal·leu `buscacursos-sepe-android.apk` o executeu `bash apps/android/termux/install-termux.sh` a Termux.
- Linux (Debian/Ubuntu): `sudo dpkg -i dist/buscacursos-sepe_1.1.0_all.deb` i després `buscacursos gui`.
- ZIP portátil: `dist/buscacursos-sepe-1.1.0-portable.zip` (inclúe datos, documentación, lanzadores e executables).

## Ús ràpid

### Interfície gràfica d'escriptori
`buscacursos gui` obre Tkinter (Windows, Linux i macOS). Permet cercar, veure la descripció completa, seleccionar un o diversos cursos, desar PDF/DOCX/CSV, obrir el formulari d'alta i actualitzar/verificar les dades. A Windows també hi ha `.NET WinForms` i `Java Swing`.

### Interfície web local
`buscacursos web` obre `http://127.0.0.1:8080/` al navegador (útil també a Termux/Android). Sense dependències externes.

### Línia d'ordres i menú interactiu

Ordre | Descripció
|---|
| `python3 -m buscacursos buscar -q "cocina" --fuente sepe` | Cercar cursos (paraules clau, descripció, font, família, província...) |
| `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx` | Mostrar fitxa i desar descripció en PDF / DOCX / CSV |
| `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002 -o listado.csv` | Selecció múltiple a CSV |
| `python3 -m buscacursos inscribir --curso CUR-SEPE-001 --interactivo` | Formulari de preinscripció local |
| `python3 -m buscacursos centros --ccaa Andalucía` | Consultar centres de formació |
| `python3 -m buscacursos actualizar --adaptador json_feed --feed data/feed_ejemplo.json` | Actualitzar cursos i centres |
| `python3 -m buscacursos verificar` | Verificar integritat de les dades |
| `python3 -m buscacursos familias --idioma ca --detallado` | Llistar les 26 famílies professionals en qualsevol idioma |
| `python3 -m buscacursos interactivo` | Menú TUI interactiu (ideal per a Termux) |

## Exportació de fitxes i llistats
Cada curs inclou títol, família, especialitat, centre, ubicació, modalitat, hores, preu, certificació, requisits, destinataris, descripció i enllaç oficial. PDF i DOCX es generen amb la biblioteca estàndard (sense `reportlab`, `python-docx` ni `pip`), de manera que funcionen sense connexió i a Termux. El CSV s'entrega amb BOM UTF-8 i separador `;`.

## Sobre «donar-se d'alta al curs»
No existeix una API pública única per matricular-se en qualsevol curs del SEPE: cada convocatòria es gestiona a la seu electrònica del SEPE, al servei d'ocupació autonòmic o al centre privat. Per això l'aplicació implementa una **preinscripció local validada** que desa les dades a l'equip (`data/buscacursos.db`) i genera una fitxa PDF/DOCX imprimible amb les dades del sol·licitant i del curs, a punt per presentar al centre o completar la inscripció oficial. **Les dades mai s'envien automàticament a cap organisme.**

## Actualitzador de cursos i centres
L'actualitzador empra adaptadors independents (`buscacursos/sources/`): `semilla` (reimporta els JSON inclosos), `json_feed` (JSON o CSV local/URL, proveu `data/feed_ejemplo.json`), `sepe_sede` i `fundae` (consultes de millor esforç; si no retornen files parsejables, avisen sense inventar dades). Tots els canvis queden registrats a la taula `actualizaciones` i es poden simular amb `--dry-run`.

## Fonts i veracitat de les dades
Els 26 codis i denominacions de les famílies professionals provenen del selector oficial `formulario:familiaProfesionalWrapper:familia` de la seu del Catàleg d'Especialitats Formatives del SEPE. Els enllaços oficials apunten a `sede.sepe.gob.es`, `experienciafundae.es` i als serveis públics d'ocupació autonòmics. El catàleg inclòs (34 cursos i 46 centres) és una **llavor demostrativa i orientativa**: les convocatòries, places i preus canvien periòdicament.

## Estructura del projecte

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

## Versions disponibles
| Plataforma | Tecnologia | Artefacte | GUI / CLI |
|---|---|---|---|
| Windows | Python 3.9+ | `bin/buscacursos.bat`, zip | Tkinter + TUI + CLI |
| Windows | Java 17+ | `dist/buscacursos-java.jar` | Swing + CLI |
| Windows | .NET 10 | `dist/buscacursos-gui-win-x64.exe`, `dist/buscacursos-cli-win-x64.exe` | WinForms + CLI |
| Linux | Python 3.9+ | `.deb`, `.rpm`, zip, `bin/buscacursos` | Tkinter + Web + TUI + CLI |
| Linux | Java 17+ / .NET 10 | `buscacursos-java.jar`, `buscacursos-cli-linux-x64` | Swing / CLI |
| macOS | Python 3.9+ / Java / .NET | zip, `bin/buscacursos.command`, `buscacursos-cli-osx-*` | Tkinter + Web + CLI |
| Android (Termux) | Python 3.9+ | `buscacursos-termux-install.sh` | TUI + Web local |
| Android (APK) | Java + Android SDK 35 | `buscacursos-sepe-android.apk` | WebView fora de línia |

## Documentació en 8 idiomes
- [Español](README.md) · [Guía](GUIA_DIDACTICA.md) · [Familias](docs/familias_profesionales.md)
- [English](README.en.md) · [Guía](GUIA_DIDACTICA.en.md) · [Familias](docs/familias_profesionales_en.md)
- [Asturianu / Bable](README.ast.md) · [Guía](GUIA_DIDACTICA.ast.md) · [Familias](docs/familias_profesionales_ast.md)
- [Deutsch](README.de.md) · [Guía](GUIA_DIDACTICA.de.md) · [Familias](docs/familias_profesionales_de.md)
- [Andaluz](README.and.md) · [Guía](GUIA_DIDACTICA.and.md) · [Familias](docs/familias_profesionales_and.md)
- [Euskera](README.eu.md) · [Guía](GUIA_DIDACTICA.eu.md) · [Familias](docs/familias_profesionales_eu.md)
- [Català](README.ca.md) · [Guía](GUIA_DIDACTICA.ca.md) · [Familias](docs/familias_profesionales_ca.md)
- [Galego](README.gl.md) · [Guía](GUIA_DIDACTICA.gl.md) · [Familias](docs/familias_profesionales_gl.md)

README i Guia Didàctica: `README.md`, `GUIA_DIDACTICA.md` i variants `.<lang>.md` (`es`, `en`, `ast`, `de`, `and`, `eu`, `ca`, `gl`). Famílies professionals: `docs/familias_profesionales_<lang>.md` i `docs/familias_profesionales.md`.

Llicència: MIT. Consulteu `LICENSE`.
