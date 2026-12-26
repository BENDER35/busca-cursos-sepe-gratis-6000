# BuscaCursos SEPE · Gratis · Privados

> Buscador de cursos de formación para o emprego en España: oferta do SEPE, cursos gratuítos e formación privada, con base de datos de centros, exportación de fichas en PDF/DOCX/CSV, preinscrición local e actualizador.
>
> ⚠️ Datos orientativos · Confirme sempre a convocatoria vixente na fonte oficial

> **Nota / Note:** La base de datos se guarda en el directorio del usuario (sin root/admin). Use `buscacursos actualizar --publicos` para actualizar desde proveedores públicos (SEPE/FUNDAE/CCAA/semilla). / The database is stored in the user directory (no root required). Use `buscacursos actualizar --publicos` to update from public providers.

## Que inclúe

- **Busca avanzada** por palabras clave, texto da descripción, requisitos, familia profesional, código de especialidade, fonte (SEPE / gratuíto / privado), centro, provincia, comunidade autónoma, modalidade, horas, prezo e certificación, con ordenación e facetas.
- **Fichas completas** con descripción, requisitos, destinatarios, certificación, prazas, ligazón oficial e datos do centro de formación.
- **Exportación** da descripción dun curso a **PDF** e **DOCX**, e de seleccións múltiples a **CSV** (tamén PDF/DOCX/JSON desde a CLI e a API web).
- **Darse de alta no curso**: formulario básico validado (DNI/NIE con letra de control, correo, teléfono, RGPD) que garda unha **preinscrición local** e xera unha ficha imprimible en PDF/DOCX.
- **Base de datos de centros de formación de España** (todas as CCAA, Ceuta e Melilla; públicos, concertados e privados).
- **Actualizador** de cursos e centros desde a semente local, feeds JSON/CSV (locais ou URL) e adaptadores de mellor esforzo para a sede do SEPE e FUNDAE.
- **Verificación de datos** (integridade SQLite, claves, centro referenciado, fontes válidas, familias).
- **Multiplataforma**: Python (Windows/Linux/macOS/Termux), Java 17+ (Swing + CLI), .NET 10 (CLI + WinForms) e Android (Termux e APK).
- **Contorno gráfico e de comando**: GUI Tkinter, GUI web local, menú TUI interactivo e CLI completa.
- **Documentación multilingüe** en español, inglés, bable, alemán, andaluz, euskera, catalán e galego, incluídas as 26 familias profesionais oficiais do SEPE.

## Instalación rápida

**Núcleo Python (sen dependencias externas; Python 3.9+):**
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

**Edición .NET (binarios autocontidos en `dist/`):**
```bash
BUSCACURSOS_RAIZ="$PWD" ./dist/buscacursos-cli-linux-x64 verificar
BUSCACURSOS_RAIZ="$PWD" ./dist/buscacursos-cli-linux-x64 buscar --q "python"
# Windows: dist\buscacursos-gui-win-x64.exe e dist\buscacursos-cli-win-x64.exe
```

- Android: instale `buscacursos-sepe-android.apk` ou execute `bash apps/android/termux/install-termux.sh` en Termux.
- Linux (Debian/Ubuntu): `sudo dpkg -i dist/buscacursos-sepe_1.1.0_all.deb` e logo `buscacursos gui`.
- ZIP portátil: `dist/buscacursos-sepe-1.1.0-portable.zip` (inclúe datos, documentación, lanzadores e executables).

## Uso rápido

### Interface gráfica de escritorio
`buscacursos gui` abre Tkinter (Windows, Linux e macOS). Permite buscar, ver a descripción completa, seleccionar un ou varios cursos, gardar PDF/DOCX/CSV, abrir o formulario de alta e actualizar/verificar os datos. En Windows tamén están `dist/buscacursos-gui-win-x64.exe` (.NET WinForms) e `dist/buscacursos-java.jar` (Java Swing).

### Interface web local
`buscacursos web` abre `http://127.0.0.1:8080/` no navegador (útil tamén en Termux/Android). Sen dependencias externas.

### Liña de comandos e menú interactivo

Comando | Descripción
|---|
| `python3 -m buscacursos buscar -q "cocina" --fuente sepe` | Buscar cursos (palabras clave, descripción, fonte, familia, provincia...) |
| `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx` | Ver ficha e gardar descripción en PDF / DOCX / CSV |
| `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002 -o listado.csv` | Selección múltiple a CSV |
| `python3 -m buscacursos inscribir --curso CUR-SEPE-001 --interactivo` | Formulario de preinscrición local |
| `python3 -m buscacursos centros --ccaa Andalucía` | Consultar centros de formación |
| `python3 -m buscacursos actualizar --adaptador json_feed --feed data/feed_ejemplo.json` | Actualizar cursos e centros |
| `python3 -m buscacursos verificar` | Verificar integridade dos datos |
| `python3 -m buscacursos familias --idioma gl --detallado` | Listar as 26 familias profesionais en calquera idioma |
| `python3 -m buscacursos interactivo` | Menú TUI interactivo (ideal para Termux) |

## Exportación de fichas e listados
Cada curso inclúe título, familia, especialidade, centro, localización, modalidade, horas, prezo, certificación, requisitos, destinatarios, descripción e ligazón oficial. O PDF e o DOCX xéranse coa biblioteca estándar (sen `reportlab`, `python-docx` nin `pip`), polo que funcionan sen conexión e en Termux. O CSV entrégase con BOM UTF-8 e separador `;`.

## Sobre «darse de alta no curso»
Non existe unha API pública única para matricularse en calquera curso do SEPE: cada convocatoria xestiónase na sede electrónica do SEPE, no servizo de emprego autonómico ou no centro privado. Por iso a aplicación implementa unha **preinscrición local validada** que garda os datos no equipo (`data/buscacursos.db`) e xera unha ficha PDF/DOCX imprimible cos datos do solicitante e do curso, lista para presentar no centro ou completar a inscrición oficial. **Os datos nunca se envían automaticamente a ningún organismo.**

## Actualizador de cursos e centros
O actualizador usa adaptadores independentes (`buscacursos/sources/`): `semilla` (reimporta os ficheiros JSON incluídos), `json_feed` (JSON ou CSV local/URL, probe `data/feed_ejemplo.json`), `sepe_sede` e `fundae` (consultas de mellor esforzo; se non devolven filas parseables, avisan sen inventar datos). Todos os cambios rexístranse na táboa `actualizaciones` e pódense simular con `--dry-run`.

## Fontes e veracidade dos datos
Os 26 códigos e denominacións das familias profesionais proceden do selector oficial `formulario:familiaProfesionalWrapper:familia` da sede do Catálogo de Especialidades Formativas do SEPE. As ligazóns oficiais apuntan a `sede.sepe.gob.es`, `experienciafundae.es` e aos servizos públicos de emprego autonómicos. O catálogo incluído (34 cursos e 46 centros) é unha **semente demostrativa e orientativa**: as convocatorias, prazas e prezos cambian periodicamente.

## Estrutura do proxecto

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

## Versións dispoñibles
| Plataforma | Tecnoloxía | Artefacto | GUI / CLI |
|---|---|---|---|
| Windows | Python 3.9+ | `bin/buscacursos.bat`, zip | Tkinter + TUI + CLI |
| Windows | Java 17+ | `dist/buscacursos-java.jar` | Swing + CLI |
| Windows | .NET 10 | `dist/buscacursos-gui-win-x64.exe`, `dist/buscacursos-cli-win-x64.exe` | WinForms + CLI |
| Linux | Python 3.9+ | `.deb`, `.rpm`, zip, `bin/buscacursos` | Tkinter + Web + TUI + CLI |
| Linux | Java 17+ / .NET 10 | `buscacursos-java.jar`, `buscacursos-cli-linux-x64` | Swing / CLI |
| macOS | Python 3.9+ / Java / .NET | zip, `bin/buscacursos.command`, `buscacursos-cli-osx-*` | Tkinter + Web + CLI |
| Android (Termux) | Python 3.9+ | `buscacursos-termux-install.sh` | TUI + Web local |
| Android (APK) | Java + Android SDK 35 | `buscacursos-sepe-android.apk` | WebView sen conexión |

## Documentación en 8 idiomas
- [Español](README.md) · [Guía](GUIA_DIDACTICA.md) · [Familias](docs/familias_profesionales.md)
- [English](README.en.md) · [Guía](GUIA_DIDACTICA.en.md) · [Familias](docs/familias_profesionales_en.md)
- [Asturianu / Bable](README.ast.md) · [Guía](GUIA_DIDACTICA.ast.md) · [Familias](docs/familias_profesionales_ast.md)
- [Deutsch](README.de.md) · [Guía](GUIA_DIDACTICA.de.md) · [Familias](docs/familias_profesionales_de.md)
- [Andaluz](README.and.md) · [Guía](GUIA_DIDACTICA.and.md) · [Familias](docs/familias_profesionales_and.md)
- [Euskera](README.eu.md) · [Guía](GUIA_DIDACTICA.eu.md) · [Familias](docs/familias_profesionales_eu.md)
- [Català](README.ca.md) · [Guía](GUIA_DIDACTICA.ca.md) · [Familias](docs/familias_profesionales_ca.md)
- [Galego](README.gl.md) · [Guía](GUIA_DIDACTICA.gl.md) · [Familias](docs/familias_profesionales_gl.md)

README e Guía Didáctica: `README.md`, `GUIA_DIDACTICA.md` e variantes `.<idioma>.md` (`es`, `en`, `ast`, `de`, `and`, `eu`, `ca`, `gl`). Familias profesionais: `docs/familias_profesionales_<idioma>.md` e `docs/familias_profesionales.md`.

Licenza: MIT. Consulte `LICENSE`.
