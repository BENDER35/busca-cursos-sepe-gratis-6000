# BuscaCursos SEPE · Doan · Pribatua

> Espainiako enplegu-prestakuntza ikastaroen bilatzailea: SEPE eskaintza, doako ikastaroak eta prestakuntza pribatua, prestakuntza-zentroen datu-basea, PDF/DOCX/CSV esportazioa, tokiko aurre-inskripzioa eta eguneratzailea.
>
> ⚠️ Datu orientagarriak · Berretsi beti deialdi indarrean dagoena iturri ofizialean

> **Nota / Note:** La base de datos se guarda en el directorio del usuario (sin root/admin). Use `buscacursos actualizar --publicos` para actualizar desde proveedores públicos (SEPE/FUNDAE/CCAA/semilla). / The database is stored in the user directory (no root required). Use `buscacursos actualizar --publicos` to update from public providers.

## Zer barne hartzen du

- **Bilaketa aurreratua** gako-hitz, deskribapen-testu, baldintza, lanbide-familia, espezialitate-kode, iturri (SEPE / doakoa / pribatua), zentro, probintzia, autonomia-erkidego, modalitate, ordu, prezio eta ziurtagiriaren arabera, ordenazioa eta facetak barne.
- **Ikastaro-fitxa osoak**: deskribapena, baldintzak, hartzaileak, ziurtagiria, plazak, esteka ofiziala eta prestakuntza-zentroaren datuak.
- **Esportazioa**: ikastaro baten deskribapena **PDF** eta **DOCX** formatuetara, eta hautaketa anitzak **CSV** formatura (PDF/DOCX/JSON ere CLI eta web API bidez).
- **Ikastaroan izena ematea**: balidatutako oinarrizko inprimakia (DNI/NIE kontrol-letrarekin, posta, telefonoa, RGPD) tokiko **aurre-inskripzioa** gordetzen du eta inprimagarria den PDF/DOCX fitxa sortzen du.
- **Espainiako prestakuntza-zentroen datu-basea** (autonomia-erkidego guztiak, Ceuta eta Melilla; publikoak, kontzertatuak eta pribatuak).
- **Eguneratzailea** tokiko hazia, JSON/CSV jarioak (tokikoak edo URL) eta SEPE eta FUNDAE iturrietarako ahalegin-oneneko egokitzaileak erabiliz.
- **Datu-egiaztapena** (SQLite osotasuna, gakoak, aipatutako zentroa, iturri baliozkoak, familiak).
- **Plataforma anitzekoa**: Python (Windows/Linux/macOS/Termux), Java 17+ (Swing + CLI), .NET 10 (CLI + WinForms) eta Android (Termux eta APK).
- **Interfaz grafikoa eta komando-lerroa**: Tkinter GUI, tokiko web GUI, TUI menu interaktiboa eta CLI osoa.
- **Dokumentazioa 8 hizkuntzatan**: gaztelania, ingelesa, asturiera, alemana, andaluziera, euskera, katalana eta galiziera, SEPEren 26 lanbide-familia ofizialekin.

## Instalazio azkarra

**Python nukleoa (kanpo-menpekotasunik gabe; Python 3.9+):**
```bash
# Desde la raíz del proyecto / From the project root
python3 -m buscacursos inicializar
python3 -m buscacursos verificar
python3 -m buscacursos gui          # GUI Tkinter
python3 -m buscacursos web          # GUI web local en http://127.0.0.1:8080/
python3 -m buscacursos interactivo  # menú TUI (Termux)
```

**Java edizioa (Swing + CLI dituen JAR exekutagarria):**
```bash
cd apps/java && mvn package
java -Dbuscacursos.raiz="$PWD/../.." -jar target/buscacursos-java.jar gui
java -Dbuscacursos.raiz="$PWD/../.." -jar target/buscacursos-java.jar buscar --q "cocina"
```

**.NET edizioa (bitar autonomoak `dist/` karpetan):**
```bash
BUSCACURSOS_RAIZ="$PWD" ./dist/buscacursos-cli-linux-x64 verificar
BUSCACURSOS_RAIZ="$PWD" ./dist/buscacursos-cli-linux-x64 buscar --q "python"
# Windows: dist\buscacursos-gui-win-x64.exe e dist\buscacursos-cli-win-x64.exe
```

- Android: instalatu `buscacursos-sepe-android.apk` edo exekutatu `bash apps/android/termux/install-termux.sh` Termuxen.
- Linux (Debian/Ubuntu): `sudo dpkg -i dist/buscacursos-sepe_1.1.0_all.deb` eta gero `buscacursos gui`.
- ZIP portátil: `dist/buscacursos-sepe-1.1.0-portable.zip` (inclúe datos, documentación, lanzadores e executables).

## Erabilera azkarra

### Mahaigaineko interfaz grafikoa
`buscacursos gui`-k Tkinter irekitzen du (Windows, Linux eta macOS). Bilatu, irakurri deskribapen osoa, hautatu ikastaro bat edo gehiago, gorde PDF/DOCX/CSV, bete izena-emate inprimakia eta eguneratu/egiaztatu datuak. Windowsen `.NET WinForms` eta `Java Swing` bertsioak ere badaude.

### Tokiko web interfaza
`buscacursos web`-k `http://127.0.0.1:8080/` irekitzen du nabigatzailean (Termux/Androidentzat ere erabilgarria). Kanpo-menpekotasunik gabe.

### Komando-lerroa eta menu interaktiboa

Komandoa | Deskribapena
|---|
| `python3 -m buscacursos buscar -q "cocina" --fuente sepe` | Bilatu ikastaroak (gako-hitzak, deskribapena, iturria, familia, probintzia...) |
| `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx` | Erakutsi fitxa eta gorde deskribapena PDF / DOCX / CSV formatuan |
| `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002 -o listado.csv` | Hautaketa anitza CSVra |
| `python3 -m buscacursos inscribir --curso CUR-SEPE-001 --interactivo` | Tokiko aurre-inskripzio inprimakia |
| `python3 -m buscacursos centros --ccaa Andalucía` | Kontsultatu prestakuntza-zentroak |
| `python3 -m buscacursos actualizar --adaptador json_feed --feed data/feed_ejemplo.json` | Eguneratu ikastaroak eta zentroak |
| `python3 -m buscacursos verificar` | Egiaztatu datuen osotasuna |
| `python3 -m buscacursos familias --idioma eu --detallado` | Zerrendatu 26 lanbide-familiak edozein hizkuntzatan |
| `python3 -m buscacursos interactivo` | TUI menu interaktiboa (Termuxentzat aproposa) |

## Fitxak eta zerrendak esportatzea
Ikastaro bakoitzak izenburua, familia, espezialitatea, zentroa, kokapena, modalitatea, orduak, prezioa, ziurtagiria, baldintzak, hartzaileak, deskribapena eta esteka ofiziala ditu. PDF eta DOCX liburutegi estandarrarekin sortzen dira (`reportlab`, `python-docx` edo `pip` gabe), lineaz kanpo eta Termuxen ere. CSVak UTF-8 BOM eta `;` banatzailea ditu.

## «Ikastaroan izena emateaz»
Ez dago SEPEko ikastaro guztietan izena emateko API publiko bakarra: deialdi bakoitza SEPEren egoitza elektronikoaren, autonomia-zerbitzuaren edo zentro pribatuaren bidez kudeatzen da. Horregatik aplikazioak **balidatutako tokiko aurre-inskripzioa** ezartzen du: datuak ekipoan gordetzen ditu (`data/buscacursos.db`) eta inprimagarria den PDF/DOCX fitxa sortzen du zentroan aurkezteko edo izena-emate ofiziala osatzeko. **Datuak ez dira inoiz automatikoki bidaltzen erakundeei.**

## Ikastaro eta zentro eguneratzailea
Eguneratzaileak egokitzaile independenteak erabiltzen ditu (`buscacursos/sources/`): `semilla` (barne JSONak berrinportatzen ditu), `json_feed` (JSON/CSV tokikoa edo URL, probatu `data/feed_ejemplo.json`), `sepe_sede` eta `fundae` (ahalegin-oneneko kontsultak; errenkada parseagarririk ez badute, abisatu gabe daturik asmatu gabe). Aldaketa guztiak `actualizaciones` taulan erregistratzen dira eta `--dry-run`-ekin simula daitezke.

## Iturriak eta datuen zehaztasuna
26 lanbide-familien kode eta izenak SEPEren Prestakuntza-Espezialitateen Katalogoko `formulario:familiaProfesionalWrapper:familia` hautatzaile ofizialetik datoz. Esteka ofizialek `sede.sepe.gob.es`, `experienciafundae.es` eta autonomia-enplegu zerbitzuak seinalatzen dituzte. Barne katalogoa (34 ikastaro eta 46 zentro) **hazi demostratibo eta orientagarria** da: deialdiak, plazak eta prezioak aldizka aldatzen dira.

## Proiektuaren egitura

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

## Bertsio eskuragarriak
| Plataforma | Teknologia | Artifactua | GUI / CLI |
|---|---|---|---|
| Windows | Python 3.9+ | `bin/buscacursos.bat`, zip | Tkinter + TUI + CLI |
| Windows | Java 17+ | `dist/buscacursos-java.jar` | Swing + CLI |
| Windows | .NET 10 | `dist/buscacursos-gui-win-x64.exe`, `dist/buscacursos-cli-win-x64.exe` | WinForms + CLI |
| Linux | Python 3.9+ | `.deb`, `.rpm`, zip, `bin/buscacursos` | Tkinter + Web + TUI + CLI |
| Linux | Java 17+ / .NET 10 | `buscacursos-java.jar`, `buscacursos-cli-linux-x64` | Swing / CLI |
| macOS | Python 3.9+ / Java / .NET | zip, `bin/buscacursos.command`, `buscacursos-cli-osx-*` | Tkinter + Web + CLI |
| Android (Termux) | Python 3.9+ | `buscacursos-termux-install.sh` | TUI + tokiko Web |
| Android (APK) | Java + Android SDK 35 | `buscacursos-sepe-android.apk` | Lineaz kanpoko WebView |

## Dokumentazioa 8 hizkuntzatan
- [Español](README.md) · [Guía](GUIA_DIDACTICA.md) · [Familias](docs/familias_profesionales.md)
- [English](README.en.md) · [Guía](GUIA_DIDACTICA.en.md) · [Familias](docs/familias_profesionales_en.md)
- [Asturianu / Bable](README.ast.md) · [Guía](GUIA_DIDACTICA.ast.md) · [Familias](docs/familias_profesionales_ast.md)
- [Deutsch](README.de.md) · [Guía](GUIA_DIDACTICA.de.md) · [Familias](docs/familias_profesionales_de.md)
- [Andaluz](README.and.md) · [Guía](GUIA_DIDACTICA.and.md) · [Familias](docs/familias_profesionales_and.md)
- [Euskera](README.eu.md) · [Guía](GUIA_DIDACTICA.eu.md) · [Familias](docs/familias_profesionales_eu.md)
- [Català](README.ca.md) · [Guía](GUIA_DIDACTICA.ca.md) · [Familias](docs/familias_profesionales_ca.md)
- [Galego](README.gl.md) · [Guía](GUIA_DIDACTICA.gl.md) · [Familias](docs/familias_profesionales_gl.md)

README eta Gida Didaktikoa: `README.md`, `GUIA_DIDACTICA.md` eta `.<lang>.md` aldaerak (`es`, `en`, `ast`, `de`, `and`, `eu`, `ca`, `gl`). Lanbide-familiak: `docs/familias_profesionales_<lang>.md` eta `docs/familias_profesionales.md`.

Lizentzia: MIT. Ikusi `LICENSE`.
