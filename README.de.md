# BuscaCursos SEPE · Kostenlos · Privat

> Suchmaschine für Weiterbildungskurse in Spanien: SEPE-Angebot, kostenlose Kurse und private Fortbildung, mit Verzeichnis der Bildungszentren, PDF/DOCX/CSV-Export, lokaler Voranmeldung und Aktualisierer.
>
> ⚠️ Richtwerte · Bitte immer die aktuelle Ausschreibung bei der offiziellen Quelle prüfen

> **Nota / Note:** La base de datos se guarda en el directorio del usuario (sin root/admin). Use `buscacursos actualizar --publicos` para actualizar desde proveedores públicos (SEPE/FUNDAE/CCAA/semilla). / The database is stored in the user directory (no root required). Use `buscacursos actualizar --publicos` to update from public providers.

## Funktionsumfang

- **Erweiterte Suche** nach Stichwörtern, Beschreibungstext, Voraussetzungen, Berufsfamilie, Fachcode, Quelle (SEPE / kostenlos / privat), Zentrum, Provinz, Autonome Gemeinschaft, Modus, Stunden, Preis und Zertifikat, mit Sortierung und Facetten.
- **Vollständige Kursblätter** mit Beschreibung, Voraussetzungen, Zielgruppe, Zertifikat, Plätzen, offiziellem Link und Angaben zum Bildungszentrum.
- **Export** einer Kursbeschreibung als **PDF** und **DOCX** sowie mehrerer ausgewählter Kurse als **CSV** (auch PDF/DOCX/JSON über CLI und Web-API).
- **Kursanmeldung**: validiertes Basisformular (DNI/NIE mit Prüfbuchstabe, E-Mail, Telefon, DSGVO) speichert eine **lokale Voranmeldung** und erzeugt ein druckbares PDF/DOCX-Blatt.
- **Datenbank der Bildungszentren in Spanien** (alle Autonomen Gemeinschaften, Ceuta und Melilla; öffentliche, subsidierte und private Zentren).
- **Aktualisierer** für Kurse und Zentren aus lokalen Seed-Dateien, JSON/CSV-Feeds (lokal oder URL) sowie Best-Effort-Adaptern für das SEPE-Portal und FUNDAE.
- **Datenprüfung** (SQLite-Integrität, Schlüssel, referenziertes Zentrum, gültige Quellen, Familien).
- **Plattformübergreifend**: Python (Windows/Linux/macOS/Termux), Java 17+ (Swing + CLI), .NET 10 (CLI + WinForms) und Android (Termux und APK).
- **Grafische Oberfläche und Kommandozeile**: Tkinter-GUI, lokale Web-GUI, interaktives TUI-Menü und vollständige CLI.
- **Mehrsprachige Dokumentation** auf Spanisch, Englisch, Asturisch, Deutsch, Andalusisch, Baskisch, Katalanisch und Galicisch, einschließlich der 26 offiziellen SEPE-Berufsfamilien.

## Schnellinstallation

**Python-Kern (keine externen Abhängigkeiten; Python 3.9+):**
```bash
# Desde la raíz del proyecto / From the project root
python3 -m buscacursos inicializar
python3 -m buscacursos verificar
python3 -m buscacursos gui          # GUI Tkinter
python3 -m buscacursos web          # GUI web local en http://127.0.0.1:8080/
python3 -m buscacursos interactivo  # menú TUI (Termux)
```

**Java-Edition (ausführbares JAR mit Swing + CLI):**
```bash
cd apps/java && mvn package
java -Dbuscacursos.raiz="$PWD/../.." -jar target/buscacursos-java.jar gui
java -Dbuscacursos.raiz="$PWD/../.." -jar target/buscacursos-java.jar buscar --q "cocina"
```

**.NET-Edition (eigenständige Binaries in `dist/`):**
```bash
BUSCACURSOS_RAIZ="$PWD" ./dist/buscacursos-cli-linux-x64 verificar
BUSCACURSOS_RAIZ="$PWD" ./dist/buscacursos-cli-linux-x64 buscar --q "python"
# Windows: dist\buscacursos-gui-win-x64.exe e dist\buscacursos-cli-win-x64.exe
```

- Android: `buscacursos-sepe-android.apk` installieren oder `bash apps/android/termux/install-termux.sh` in Termux ausführen.
- Linux (Debian/Ubuntu): `sudo dpkg -i dist/buscacursos-sepe_1.1.0_all.deb`, danach `buscacursos gui`.
- ZIP portátil: `dist/buscacursos-sepe-1.1.0-portable.zip` (inclúe datos, documentación, lanzadores e executables).

## Schnellstart

### Desktop-Grafikoberfläche
`buscacursos gui` öffnet Tkinter (Windows, Linux, macOS). Suche, vollständige Beschreibungen, Ein-/Mehrfachauswahl, PDF/DOCX/CSV-Export, Anmeldeformular sowie Aktualisierung/Prüfung. Unter Windows zusätzlich `dist/buscacursos-gui-win-x64.exe` (.NET WinForms) und `dist/buscacursos-java.jar` (Java Swing).

### Lokale Web-Oberfläche
`buscacursos web` öffnet `http://127.0.0.1:8080/` im Browser (auch für Termux/Android geeignet). Ohne externe Abhängigkeiten.

### Kommandozeile und interaktives Menü

Befehl | Beschreibung
|---|
| `python3 -m buscacursos buscar -q "cocina" --fuente sepe` | Kurse suchen (Stichwörter, Beschreibung, Quelle, Familie, Provinz...) |
| `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx` | Kursblatt anzeigen und Beschreibung als PDF / DOCX / CSV speichern |
| `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002 -o listado.csv` | Mehrfachauswahl nach CSV |
| `python3 -m buscacursos inscribir --curso CUR-SEPE-001 --interactivo` | Formular für lokale Voranmeldung |
| `python3 -m buscacursos centros --ccaa Andalucía` | Bildungszentren durchsuchen |
| `python3 -m buscacursos actualizar --adaptador json_feed --feed data/feed_ejemplo.json` | Kurse und Zentren aktualisieren |
| `python3 -m buscacursos verificar` | Datenintegrität prüfen |
| `python3 -m buscacursos familias --idioma de --detallado` | Die 26 Berufsfamilien in beliebiger Sprache auflisten |
| `python3 -m buscacursos interactivo` | Interaktives TUI-Menü (ideal für Termux) |

## Blätter und Listen exportieren
Jeder Kurs enthält Titel, Familie, Fachrichtung, Zentrum, Standort, Modus, Stunden, Preis, Zertifikat, Voraussetzungen, Zielgruppe, Beschreibung und offiziellen Link. PDF und DOCX werden mit der Standardbibliothek erzeugt (ohne `reportlab`, `python-docx` oder `pip`) und funktionieren offline sowie in Termux. CSV wird mit UTF-8-BOM und `;`-Trennzeichen geliefert.

## Zur „Kursanmeldung“
Es gibt keine einheitliche öffentliche API für die Anmeldung zu allen SEPE-Kursen: jede Ausschreibung wird über das SEPE-Portal, den regionalen Arbeitsdienst oder das private Zentrum verwaltet. Daher implementiert die Anwendung eine **validierte lokale Voranmeldung**, die Ihre Daten auf dem Gerät speichert (`data/buscacursos.db`) und ein druckbares PDF/DOCX-Blatt erzeugt, das Sie beim Zentrum einreichen oder für die offizielle Anmeldung nutzen können. **Daten werden niemals automatisch an Behörden übermittelt.**

## Aktualisierer für Kurse und Zentren
Der Aktualisierer verwendet unabhängige Adapter (`buscacursos/sources/`): `semilla` (importiert mitgelieferte JSON-Dateien neu), `json_feed` (JSON/CSV lokal oder URL, Test mit `data/feed_ejemplo.json`), `sepe_sede` und `fundae` (Best-Effort-Abfragen; bei nicht parsebaren Antworten wird gewarnt, ohne Daten zu erfinden). Alle Änderungen werden in der Tabelle `actualizaciones` protokolliert und lassen sich mit `--dry-run` simulieren.

## Quellen und Datenqualität
Die 26 Berufsfamilien stammen aus dem offiziellen Selektor `formulario:familiaProfesionalWrapper:familia` des SEPE-Katalogs. Offizielle Links verweisen auf `sede.sepe.gob.es`, `experienciafundae.es` und regionale Arbeitsdienste. Der mitgelieferte Katalog (34 Kurse und 46 Zentren) ist eine **demonstrative Stichprobe**: Ausschreibungen, Plätze und Preise ändern sich regelmäßig.

## Projektstruktur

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

## Verfügbare Builds
| Plattform | Technologie | Artefakt | GUI / CLI |
|---|---|---|---|
| Windows | Python 3.9+ | `bin/buscacursos.bat`, zip | Tkinter + TUI + CLI |
| Windows | Java 17+ | `dist/buscacursos-java.jar` | Swing + CLI |
| Windows | .NET 10 | `dist/buscacursos-gui-win-x64.exe`, `dist/buscacursos-cli-win-x64.exe` | WinForms + CLI |
| Linux | Python 3.9+ | `.deb`, `.rpm`, zip, `bin/buscacursos` | Tkinter + Web + TUI + CLI |
| Linux | Java 17+ / .NET 10 | `buscacursos-java.jar`, `buscacursos-cli-linux-x64` | Swing / CLI |
| macOS | Python 3.9+ / Java / .NET | zip, `bin/buscacursos.command`, `buscacursos-cli-osx-*` | Tkinter + Web + CLI |
| Android (Termux) | Python 3.9+ | `buscacursos-termux-install.sh` | TUI + lokales Web |
| Android (APK) | Java + Android SDK 35 | `buscacursos-sepe-android.apk` | Offline-WebView |

## Dokumentation in 8 Sprachen
- [Español](README.md) · [Guía](GUIA_DIDACTICA.md) · [Familias](docs/familias_profesionales.md)
- [English](README.en.md) · [Guía](GUIA_DIDACTICA.en.md) · [Familias](docs/familias_profesionales_en.md)
- [Asturianu / Bable](README.ast.md) · [Guía](GUIA_DIDACTICA.ast.md) · [Familias](docs/familias_profesionales_ast.md)
- [Deutsch](README.de.md) · [Guía](GUIA_DIDACTICA.de.md) · [Familias](docs/familias_profesionales_de.md)
- [Andaluz](README.and.md) · [Guía](GUIA_DIDACTICA.and.md) · [Familias](docs/familias_profesionales_and.md)
- [Euskera](README.eu.md) · [Guía](GUIA_DIDACTICA.eu.md) · [Familias](docs/familias_profesionales_eu.md)
- [Català](README.ca.md) · [Guía](GUIA_DIDACTICA.ca.md) · [Familias](docs/familias_profesionales_ca.md)
- [Galego](README.gl.md) · [Guía](GUIA_DIDACTICA.gl.md) · [Familias](docs/familias_profesionales_gl.md)

README und Lernleitfaden: `README.md`, `GUIA_DIDACTICA.md` und Varianten `.<lang>.md` (`es`, `en`, `ast`, `de`, `and`, `eu`, `ca`, `gl`). Berufsfamilien: `docs/familias_profesionales_<lang>.md` und `docs/familias_profesionales.md`.

Lizenz: MIT. Siehe `LICENSE`.
