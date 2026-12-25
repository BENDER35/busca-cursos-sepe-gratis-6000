#!/usr/bin/env python3
"""Genera README y Guía Didáctica en los 8 idiomas del proyecto."""

from __future__ import annotations

import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
IDIOMAS = ["es", "en", "ast", "de", "and", "eu", "ca", "gl"]

NOMBRES = {
    "es": "Español", "en": "English", "ast": "Asturianu / Bable", "de": "Deutsch",
    "and": "Andaluz", "eu": "Euskera", "ca": "Català", "gl": "Galego",
}

T = {
"es": {
 "readme_title": "BuscaCursos SEPE · Gratis · Privados",
 "readme_sub": "Buscador de cursos de formación para el empleo en España: oferta del SEPE, cursos gratuitos y formación privada, con base de datos de centros, exportación de fichas en PDF/DOCX/CSV, preinscripción local y actualizador.",
 "badge": "Datos orientativos · Confirme siempre la convocatoria vigente en la fuente oficial",
 "que_es": "Qué incluye",
 "caracteristicas": [
  "**Búsqueda avanzada** por palabras clave, texto en la descripción, requisitos, familia profesional, código de especialidad, fuente (SEPE / gratuito / privado), centro, provincia, CCAA, modalidad, horas, precio y certificación, con ordenación y facetas.",
  "**Fichas completas** con descripción, requisitos, destinatarios, certificación, plazas, enlace oficial y datos del centro de formación.",
  "**Exportación** de la descripción de un curso a **PDF** y **DOCX**, y de selecciones múltiples a **CSV** (también PDF/DOCX/JSON desde la CLI y la API web).",
  "**Darse de alta en el curso**: formulario básico validado (DNI/NIE con letra de control, email, teléfono, RGPD) que guarda una **preinscripción local** y genera una ficha imprimible en PDF/DOCX.",
  "**Base de datos de centros de formación de España** (todas las CCAA, Ceuta y Melilla; centros públicos, concertados y privados).",
  "**Actualizador** de cursos y centros desde la semilla local, feeds JSON/CSV (locales o URL), y adaptadores de mejor esfuerzo para la sede electrónica del SEPE y FUNDAE.",
  "**Verificación de datos** (integridad SQLite, claves, centro referenciado, fuentes válidas, familias).",
  "**Multiplataforma**: Python (Windows/Linux/macOS/Termux), Java 17+ (Swing + CLI), .NET 10 (CLI + WinForms) y Android (Termux y APK).",
  "**Entorno gráfico y de comando**: GUI Tkinter, GUI web local, menú TUI interactivo y CLI completa.",
  "**Documentación multilingüe** en español, inglés, bable, alemán, andaluz, euskera, catalán y gallego, incluidas las 26 familias profesionales oficiales del SEPE.",
 ],
 "instalacion": "Instalación rápida",
 "inst_python": "Núcleo Python (sin dependencias externas; Python 3.9+):",
 "inst_java": "Edición Java (JAR ejecutable con Swing + CLI):",
 "inst_dotnet": "Edición .NET (binarios autocontenidos publicados en `dist/`):",
 "inst_android": "Android: instale `buscacursos-sepe-android.apk` o ejecute `bash apps/android/termux/install-termux.sh` en Termux.",
 "inst_deb": "Linux (Debian/Ubuntu): `sudo dpkg -i dist/buscacursos-sepe_1.0.0_all.deb` y luego `buscacursos gui`.",
 "uso": "Uso rápido",
 "uso_gui": "Interfaz gráfica de escritorio",
 "uso_gui_body": "`buscacursos gui` abre Tkinter (Windows, Linux y macOS). Permite buscar, ver la descripción completa, seleccionar uno o varios cursos, guardar PDF/DOCX/CSV, abrir el formulario de alta y actualizar/verificar los datos. En Windows también está disponible `dist/buscacursos-gui-win-x64.exe` (.NET WinForms) y `dist/buscacursos-java.jar` (Java Swing).",
 "uso_web": "Interfaz gráfica web local",
 "uso_web_body": "`buscacursos web` abre `http://127.0.0.1:8080/` en el navegador (útil también en Termux/Android). Sin dependencias externas.",
 "uso_cli": "Línea de comandos y menú interactivo",
 "cmd_buscar": "Buscar cursos (palabras clave, descripción, fuente, familia, provincia...)",
 "cmd_curso": "Ver ficha y guardar descripción en PDF / DOCX / CSV",
 "cmd_exportar": "Selección múltiple en CSV",
 "cmd_inscribir": "Formulario de preinscripción local",
 "cmd_centros": "Consultar centros de formación",
 "cmd_actualizar": "Actualizar cursos y centros",
 "cmd_verificar": "Verificar integridad de los datos actuales",
 "cmd_familias": "Listar las 26 familias profesionales en cualquier idioma",
 "cmd_interactivo": "Menú TUI interactivo (ideal para Termux)",
 "tabla_cmd": "Comando | Descripción",
 "exportacion": "Exportación de fichas y listados",
 "exportacion_body": "Cada curso incluye título, familia, especialidad, centro, ubicación, modalidad, horas, precio, certificación, requisitos, destinatarios, descripción y enlace oficial. El PDF y el DOCX se generan con la biblioteca estándar (sin `reportlab`, `python-docx` ni `pip`), por lo que funcionan sin conexión y en Termux. El CSV se entrega con BOM UTF-8 y delimitador `;` para abrirlo directamente en Excel/LibreOffice.",
 "inscripcion": "Sobre «darse de alta en el curso»",
 "inscripcion_body": "No existe una API pública única para matricularse en cualquier curso del SEPE: cada convocatoria se gestiona en la sede electrónica del SEPE, en el servicio de empleo autonómico o en el centro privado. Por ello la aplicación implementa una **preinscripción local validada** que guarda los datos en su equipo (`data/buscacursos.db`) y genera una ficha PDF/DOCX imprimible con los datos del solicitante y del curso, lista para presentar en el centro o para completar la inscripción oficial. **Los datos nunca se envían automáticamente a ningún organismo.**",
 "actualizador": "Actualizador de cursos y centros",
 "actualizador_body": "El actualizador usa adaptadores independientes (`buscacursos/sources/`): `semilla` (reimporta los ficheros JSON incluidos), `json_feed` (JSON o CSV local/URL, probar con `data/feed_ejemplo.json`), `sepe_sede` y `fundae` (consultas de mejor esfuerzo a las fuentes públicas; si no devuelven filas parseables, avisan sin inventar datos). Todos los cambios quedan registrados en la tabla `actualizaciones` y se pueden simular con `--dry-run`.",
 "fuentes": "Fuentes y veracidad de los datos",
 "fuentes_body": "Los 26 códigos y denominaciones de las familias profesionales proceden del selector oficial `formulario:familiaProfesionalWrapper:familia` de la sede del Catálogo de Especialidades Formativas del SEPE. Los enlaces oficiales apuntan a `sede.sepe.gob.es`, `experienciafundae.es` y a los servicios públicos de empleo autonómicos. El catálogo incluido (34 cursos y 46 centros) es una **semilla demostrativa y orientativa**: las convocatorias, plazas y precios cambian periódicamente, por lo que debe confirmar siempre la oferta vigente antes de inscribirse o pagar.",
 "estructura": "Estructura del proyecto",
 "plataformas": "Versiones disponibles",
 "plataformas_body": "| Plataforma | Tecnología | Artefacto | GUI / CLI |\n|---|---|---|---|\n| Windows | Python 3.9+ | `bin/buscacursos.bat`, zip | Tkinter + TUI + CLI |\n| Windows | Java 17+ | `dist/buscacursos-java.jar` | Swing + CLI |\n| Windows | .NET 10 | `dist/buscacursos-gui-win-x64.exe`, `dist/buscacursos-cli-win-x64.exe` | WinForms + CLI |\n| Linux | Python 3.9+ | `.deb`, `.rpm`, zip, `bin/buscacursos` | Tkinter + Web + TUI + CLI |\n| Linux | Java 17+ / .NET 10 | `buscacursos-java.jar`, `buscacursos-cli-linux-x64` | Swing / CLI |\n| macOS | Python 3.9+ / Java / .NET | zip, `bin/buscacursos.command`, `buscacursos-cli-osx-*` | Tkinter + Web + CLI |\n| Android (Termux) | Python 3.9+ | `buscacursos-termux-install.sh` | TUI + Web local |\n| Android (APK) | Java + Android SDK 35 | `buscacursos-sepe-android.apk` | WebView offline |\n",
 "idiomas_doc": "Documentación en 8 idiomas",
 "idiomas_doc_body": "README y Guía Didáctica: `README.md`, `GUIA_DIDACTICA.md` y sus variantes `.<idioma>.md` (`es`, `en`, `ast`, `de`, `and`, `eu`, `ca`, `gl`). Familias profesionales: `docs/familias_profesionales_<idioma>.md` y `docs/familias_profesionales.md`.",
 "licencia": "Licencia: MIT. Consulte `LICENSE`.",
 "guia_title": "Guía didáctica de BuscaCursos SEPE",
 "guia_intro": "Tutorial paso a paso para aprender a buscar cursos, interpretar sus fichas, exportarlas, realizar una preinscripción local y mantener actualizados los datos.",
 "pasos": [
  ("1. Arrancar la aplicación", "Ejecute `bin/buscacursos` (o `python3 -m buscacursos`) y elija `gui` para la interfaz gráfica, `web` para el navegador o `interactivo` para el menú de texto. En la primera ejecución se crea `data/buscacursos.db` y se cargan automáticamente los ficheros semilla `data/cursos.json` y `data/centros.json`."),
  ("2. Buscar por palabras clave y descripción", "En el campo «Palabras clave» escriba, por ejemplo, `cocina` o `administracion` (los acentos y mayúsculas se ignoran). En «Texto en descripción» puede exigir términos que aparezcan en la descripción, requisitos o destinatarios, p. ej. `certificado prácticas`. Combine filtros de fuente (`sepe`, `gratuito`, `privado`), familia, provincia, modalidad, precio máximo y horas mínimas."),
  ("3. Leer la ficha completa", "Haga clic en un curso (o doble clic en la tabla Java) para abrir la ficha: título, familia y código de especialidad, centro de formación, ubicación, modalidad, duración, precio, certificación, plazas, enlace oficial, descripción, requisitos, destinatarios y notas del centro."),
  ("4. Guardar la descripción en PDF y DOCX", "Seleccione un curso y pulse «Guardar PDF» o «Guardar DOCX». Desde la CLI: `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx`. También puede guardar un único curso en CSV o JSON. Abra el DOCX con LibreOffice/Word y compruebe que conserva títulos y párrafos."),
  ("5. Exportar varios cursos a CSV", "Marque la casilla de selección de varios cursos y pulse «Guardar CSV» (GUI) o use `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002,CUR-PRI-001 -o seleccion.csv`. El CSV incluye BOM UTF-8 y separador `;`: ábralo en Excel o LibreOffice Calc y ordene por precio u horas."),
  ("6. Darse de alta en el curso (preinscripción local)", "Pulse «Darse de alta en el curso» y rellene nombre, apellidos, DNI/NIE (se valida la letra de control), email, teléfono y consentimiento RGPD. Se guarda en la base de datos local y se ofrece descargar una ficha PDF/DOCX. **No es una inscripción oficial**: presente la ficha en el centro o complete el trámite en la sede electrónica del SEPE o del servicio autonómico correspondiente."),
  ("7. Consultar centros y actualizar datos", "En la pestaña «Centros de formación» filtre por nombre, comunidad autónoma o tipo. En «Actualizar y verificar» ejecute el actualizador: pruebe con `data/feed_ejemplo.json` para ver cómo se añaden 3 centros y 3 cursos nuevos sin duplicados, y repita la actualización para comprobar que es idempotente. Use `--dry-run` para simular sin modificar la BD."),
  ("8. Verificar la integridad y las familias profesionales", "Ejecute `python3 -m buscacursos verificar`: comprueba integridad SQLite, IDs únicos, centros referenciados, fuentes válidas y ausencia de campos obligatorios vacíos. Consulte `python3 -m buscacursos familias --idioma eu --detallado` o los ficheros `docs/familias_profesionales_*.md` para estudiar las 26 familias oficiales en 8 idiomas."),
 ],
 "ejercicios": "Ejercicios propuestos",
 "ejercicios_lista": [
  "Busque todos los cursos gratuitos de informática (`--familia IFC --gratuito true`) y expórtelos a CSV.",
  "Busque cursos cuya descripción contenga «prácticas» y cuya modalidad sea `presencial`.",
  "Genere la ficha PDF de un curso SEPE y la ficha DOCX de un curso privado; compare la estructura.",
  "Cree una preinscripción local con un DNI inválido y observe el mensaje de validación; corrija la letra y guárdela.",
  "Ejecute `actualizar --adaptador json_feed --feed data/feed_ejemplo.json --dry-run` y después sin `--dry-run`; compruebe los contadores y vuelva a ejecutar para verificar idempotencia.",
  "Consulte las 26 familias en alemán, euskera y andaluz y relacione cada curso de la semilla con su familia.",
 ],
 "solucion": "Solución de problemas",
 "solucion_body": "`No module named tkinter`: instale `python3-tk` (Debian/Ubuntu) o use `buscacursos web` / `buscacursos interactivo`. `PEP 668 externally managed`: el núcleo no necesita `pip`; ejecute siempre con `python3 -m buscacursos`. `No se encontraron cursos`: recuerde que las búsquedas exigen que **todas** las palabras coincidezcan y que no distinguer acentos ni mayúsculas, pero sí minúsculas en los términos; pruebe a quitar filtros. `La sede del SEPE no devuelve filas`: el adaptador `sepe_sede` es de mejor esfuerzo (JSF con cookies); use `semilla` o un `json_feed` para datos verificables.",
},
"en": {
 "readme_title": "BuscaCursos SEPE · Free · Private",
 "readme_sub": "Search engine for employment training courses in Spain: SEPE catalogue, free courses and private training, with a directory of training centres, PDF/DOCX/CSV export, local pre-enrolment and an updater.",
 "badge": "Indicative data · Always confirm the current call for applications with the official source",
 "que_es": "What is included",
 "caracteristicas": [
  "**Advanced search** by keywords, description text, requirements, professional family, specialisation code, source (SEPE / free / private), centre, province, autonomous community, mode, hours, price and certification, with sorting and facets.",
  "**Full course sheets** with description, requirements, target audience, certification, places, official link and training centre details.",
  "**Export** a course description to **PDF** and **DOCX**, and multiple selections to **CSV** (also PDF/DOCX/JSON via CLI and web API).",
  "**Sign up for a course**: validated basic form (DNI/NIE check letter, email, phone, GDPR) that stores a **local pre-enrolment** and generates a printable PDF/DOCX sheet.",
  "**Directory of training centres across Spain** (all autonomous communities, Ceuta and Melilla; public, subsidised and private centres).",
  "**Updater** for courses and centres from the local seed, JSON/CSV feeds (local or URL), and best-effort adapters for the SEPE e-office and FUNDAE.",
  "**Data verification** (SQLite integrity, keys, referenced centre, valid sources, families).",
  "**Cross-platform**: Python (Windows/Linux/macOS/Termux), Java 17+ (Swing + CLI), .NET 10 (CLI + WinForms) and Android (Termux and APK).",
  "**GUI and command line**: Tkinter desktop GUI, local web GUI, interactive TUI menu and full CLI.",
  "**Multilingual documentation** in Spanish, English, Asturian, German, Andalusian, Basque, Catalan and Galician, covering the 26 official SEPE professional families.",
 ],
 "instalacion": "Quick installation",
 "inst_python": "Python core (no external dependencies; Python 3.9+):",
 "inst_java": "Java edition (executable JAR with Swing + CLI):",
 "inst_dotnet": ".NET edition (self-contained binaries published in `dist/`):",
 "inst_android": "Android: install `buscacursos-sepe-android.apk` or run `bash apps/android/termux/install-termux.sh` in Termux.",
 "inst_deb": "Linux (Debian/Ubuntu): `sudo dpkg -i dist/buscacursos-sepe_1.0.0_all.deb` then `buscacursos gui`.",
 "uso": "Quick start",
 "uso_gui": "Desktop graphical interface",
 "uso_gui_body": "`buscacursos gui` opens Tkinter (Windows, Linux and macOS). Search, read full descriptions, select one or several courses, save PDF/DOCX/CSV, open the enrolment form and update/verify data. Windows also has `dist/buscacursos-gui-win-x64.exe` (.NET WinForms) and `dist/buscacursos-java.jar` (Java Swing).",
 "uso_web": "Local web GUI",
 "uso_web_body": "`buscacursos web` opens `http://127.0.0.1:8080/` in your browser (also useful in Termux/Android). No external dependencies.",
 "uso_cli": "Command line and interactive menu",
 "cmd_buscar": "Search courses (keywords, description, source, family, province...)",
 "cmd_curso": "Show sheet and save description as PDF / DOCX / CSV",
 "cmd_exportar": "Multiple selection to CSV",
 "cmd_inscribir": "Local pre-enrolment form",
 "cmd_centros": "Browse training centres",
 "cmd_actualizar": "Update courses and centres",
 "cmd_verificar": "Verify data integrity",
 "cmd_familias": "List the 26 professional families in any language",
 "cmd_interactivo": "Interactive TUI menu (ideal for Termux)",
 "tabla_cmd": "Command | Description",
 "exportacion": "Exporting sheets and listings",
 "exportacion_body": "Every course includes title, family, specialisation, centre, location, mode, hours, price, certification, requirements, target audience, description and official link. PDF and DOCX are generated with the standard library (no `reportlab`, `python-docx` or `pip`), so they work offline and in Termux. CSV is delivered with UTF-8 BOM and `;` delimiter for Excel/LibreOffice.",
 "inscripcion": "About \"signing up for a course\"",
 "inscripcion_body": "There is no single public API to enrol in every SEPE course: each call is managed through the SEPE e-office, the regional employment service or the private centre. Therefore the app implements a **validated local pre-enrolment** that saves your data on your device (`data/buscacursos.db`) and generates a printable PDF/DOCX sheet with applicant and course details, ready to hand in at the centre or to complete the official registration. **Data is never sent automatically to any authority.**",
 "actualizador": "Courses and centres updater",
 "actualizador_body": "The updater uses independent adapters (`buscacursos/sources/`): `semilla` (reimports bundled JSON files), `json_feed` (JSON or CSV local/URL, try `data/feed_ejemplo.json`), `sepe_sede` and `fundae` (best-effort queries to public sources; when they return no parseable rows they warn without inventing data). Every change is logged in the `actualizaciones` table and can be simulated with `--dry-run`.",
 "fuentes": "Sources and data accuracy",
 "fuentes_body": "The 26 professional family codes and names come from the official `formulario:familiaProfesionalWrapper:familia` selector of the SEPE Training Specialisations Catalogue e-office. Official links point to `sede.sepe.gob.es`, `experienciafundae.es` and regional public employment services. The bundled catalogue (34 courses and 46 centres) is a **demonstrative, indicative seed**: calls, places and prices change regularly, so always confirm the current offer before enrolling or paying.",
 "estructura": "Project structure",
 "plataformas": "Available builds",
 "plataformas_body": "| Platform | Technology | Artifact | GUI / CLI |\n|---|---|---|---|\n| Windows | Python 3.9+ | `bin/buscacursos.bat`, zip | Tkinter + TUI + CLI |\n| Windows | Java 17+ | `dist/buscacursos-java.jar` | Swing + CLI |\n| Windows | .NET 10 | `dist/buscacursos-gui-win-x64.exe`, `dist/buscacursos-cli-win-x64.exe` | WinForms + CLI |\n| Linux | Python 3.9+ | `.deb`, `.rpm`, zip, `bin/buscacursos` | Tkinter + Web + TUI + CLI |\n| Linux | Java 17+ / .NET 10 | `buscacursos-java.jar`, `buscacursos-cli-linux-x64` | Swing / CLI |\n| macOS | Python 3.9+ / Java / .NET | zip, `bin/buscacursos.command`, `buscacursos-cli-osx-*` | Tkinter + Web + CLI |\n| Android (Termux) | Python 3.9+ | `buscacursos-termux-install.sh` | TUI + local Web |\n| Android (APK) | Java + Android SDK 35 | `buscacursos-sepe-android.apk` | Offline WebView |\n",
 "idiomas_doc": "Documentation in 8 languages",
 "idiomas_doc_body": "README and Teaching Guide: `README.md`, `GUIA_DIDACTICA.md` and `.<lang>.md` variants (`es`, `en`, `ast`, `de`, `and`, `eu`, `ca`, `gl`). Professional families: `docs/familias_profesionales_<lang>.md` and `docs/familias_profesionales.md`.",
 "licencia": "License: MIT. See `LICENSE`.",
 "guia_title": "BuscaCursos SEPE Teaching Guide",
 "guia_intro": "Step-by-step tutorial to learn how to search courses, read their sheets, export them, create a local pre-enrolment and keep data up to date.",
 "pasos": [
  ("1. Start the application", "Run `bin/buscacursos` (or `python3 -m buscacursos`) and choose `gui` for the graphical interface, `web` for the browser or `interactivo` for the text menu. On first run `data/buscacursos.db` is created and `data/cursos.json` and `data/centros.json` are loaded automatically."),
  ("2. Search by keywords and description", "Type `cooking` or `administracion` in 'Keywords' (accents and case are ignored). Use 'Text in description' to require words appearing in the description, requirements or audience, e.g. `certificado prácticas`. Combine source filters (`sepe`, `gratuito`, `privado`), family, province, mode, maximum price and minimum hours."),
  ("3. Read the full sheet", "Click a course (or double-click a row in the Java table) to open its sheet: title, family and specialisation code, training centre, location, mode, duration, price, certification, places, official link, description, requirements, audience and centre notes."),
  ("4. Save the description as PDF and DOCX", "Select one course and click 'Save PDF' or 'Save DOCX'. From the CLI: `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx`. A single course can also be saved as CSV or JSON. Open the DOCX in LibreOffice/Word and check headings and paragraphs."),
  ("5. Export several courses to CSV", "Tick the checkboxes of several courses and click 'Save CSV' (GUI) or run `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002,CUR-PRI-001 -o seleccion.csv`. The CSV has a UTF-8 BOM and `;` separator: open it in Excel or LibreOffice Calc and sort by price or hours."),
  ("6. Sign up for a course (local pre-enrolment)", "Click 'Sign up for a course' and fill in name, surnames, DNI/NIE (check digit validated), email, phone and GDPR consent. It is saved to the local database and offers a downloadable PDF/DOCX sheet. **This is not an official enrolment**: hand the sheet to the centre or complete the process on the SEPE e-office or the regional service."),
  ("7. Browse centres and update data", "In the 'Training centres' tab filter by name, autonomous community or type. In 'Update & verify' run the updater: try `data/feed_ejemplo.json` to see 3 new centres and 3 new courses added without duplicates, then run again to confirm idempotence. Use `--dry-run` to simulate without modifying the DB."),
  ("8. Verify integrity and professional families", "Run `python3 -m buscacursos verificar`: checks SQLite integrity, unique IDs, referenced centres, valid sources and non-empty mandatory fields. Run `python3 -m buscacursos familias --idioma eu --detallado` or read `docs/familias_profesionales_*.md` to study the 26 official families in 8 languages."),
 ],
 "ejercicios": "Suggested exercises",
 "ejercicios_lista": [
  "Find all free IT courses (`--familia IFC --gratuito true`) and export them to CSV.",
  "Find courses whose description contains 'prácticas' and whose mode is `presencial`.",
  "Generate the PDF sheet of a SEPE course and the DOCX sheet of a private course; compare their structure.",
  "Create a local pre-enrolment with an invalid DNI to see the validation message; fix the check letter and save it.",
  "Run `actualizar --adaptador json_feed --feed data/feed_ejemplo.json --dry-run` and then without `--dry-run`; check counters and rerun to verify idempotence.",
  "List the 26 families in German, Basque and Andalusian and match each seed course to its family.",
 ],
 "solucion": "Troubleshooting",
 "solucion_body": "`No module named tkinter`: install `python3-tk` (Debian/Ubuntu) or use `buscacursos web` / `buscacursos interactivo`. `PEP 668 externally managed`: the core needs no `pip`; always run `python3 -m buscacursos`. `No courses found`: searches require **all** keywords to match; accents and case are ignored, but check your filters. `SEPE e-office returns no rows`: `sepe_sede` is best-effort (JSF with cookies); use `semilla` or a `json_feed` for verifiable data.",
},
"ast": {
 "readme_title": "BuscaCursos SEPE · Gratis · Privaos",
 "readme_sub": "Buscador de cursos de formación pa l'empleu n'España: oferta del SEPE, cursos gratuitos y formación privada, con base de datos de centros, exportación de fichas en PDF/DOCX/CSV, preinscripción llocal y actualizador.",
 "badge": "Datos orientativos · Confirma siempre la convocatoria vixente na fonte oficial",
 "que_es": "Qué inclúi",
 "caracteristicas": [
  "**Busca avanzada** por pallabres clave, testu de la descripción, requisitos, familia profesional, códigu d'especialidá, fonte (SEPE / gratuito / priváu), centru, provincia, comunidá autónoma, modalidá, hores, preciu y certificación, con ordenación y facetes.",
  "**Fiches completes** con descripción, requisitos, destinatarios, certificación, places, enllaz oficial y datos del centru de formación.",
  "**Exportación** de la descripción d'un cursu a **PDF** y **DOCX**, y de seleiciones múltiples a **CSV** (tamién PDF/DOCX/JSON dende la CLI y l'API web).",
  "**Dase d'alta nel cursu**: formulariu básicu validáu (DNI/NIE con lletra de control, corréu, teléfonu, RGPD) que guarda una **preinscripción llocal** y xenera una ficha imprimible en PDF/DOCX.",
  "**Base de datos de centros de formación d'España** (toes les CCAA, Ceuta y Melilla; centros públicos, conciertaos y privaos).",
  "**Actualizador** de cursos y centros dende la semilla llocal, feeds JSON/CSV (llocales o URL) y adaptadores de meyor esfuerzu pa la sede del SEPE y FUNDAE.",
  "**Verificación de datos** (integridá SQLite, claves, centru referenciáu, fontes válides, families).",
  "**Multiplataforma**: Python (Windows/Linux/macOS/Termux), Java 17+ (Swing + CLI), .NET 10 (CLI + WinForms) y Android (Termux y APK).",
  "**Entornu gráficu y de comandu**: GUI Tkinter, GUI web llocal, menú TUI interactivu y CLI completa.",
  "**Documentación multillingüe** n'español, inglés, asturianu, alemán, andaluz, euskera, catalán y gallegu, incluyíes les 26 families profesionales oficiales del SEPE.",
 ],
 "instalacion": "Instalación rápida",
 "inst_python": "Nucleu Python (ensin dependencies esternes; Python 3.9+):",
 "inst_java": "Edición Java (JAR executable con Swing + CLI):",
 "inst_dotnet": "Edición .NET (binarios autocontenidos en `dist/`):",
 "inst_android": "Android: instala `buscacursos-sepe-android.apk` o executa `bash apps/android/termux/install-termux.sh` en Termux.",
 "inst_deb": "Linux (Debian/Ubuntu): `sudo dpkg -i dist/buscacursos-sepe_1.0.0_all.deb` y depués `buscacursos gui`.",
 "uso": "Usu rápidu",
 "uso_gui": "Interface gráfica d'escritoriu",
 "uso_gui_body": "`buscacursos gui` abre Tkinter (Windows, Linux y macOS). Permite buscar, ver la descripción completa, seleccionar unu o varies cursos, guardar PDF/DOCX/CSV, abrir el formulariu d'alta y actualizar/verificar los datos. En Windows tamién ta `dist/buscacursos-gui-win-x64.exe` (.NET WinForms) y `dist/buscacursos-java.jar` (Java Swing).",
 "uso_web": "Interface web llocal",
 "uso_web_body": "`buscacursos web` abre `http://127.0.0.1:8080/` nel navegador (útil tamién en Termux/Android). Ens dependencies esternes.",
 "uso_cli": "Línea de comandos y menú interactivu",
 "cmd_buscar": "Buscar cursos (pallabres clave, descripción, fonte, familia, provincia...)",
 "cmd_curso": "Ver ficha y guardar descripción en PDF / DOCX / CSV",
 "cmd_exportar": "Seleición múltiple a CSV",
 "cmd_inscribir": "Formulariu de preinscripción llocal",
 "cmd_centros": "Consultar centros de formación",
 "cmd_actualizar": "Actualizar cursos y centros",
 "cmd_verificar": "Verificar integridá de los datos",
 "cmd_familias": "Llistar les 26 families profesionales en cualquier idioma",
 "cmd_interactivo": "Menú TUI interactivu (ideal pa Termux)",
 "tabla_cmd": "Comandu | Descripción",
 "exportacion": "Exportación de fiches y llistaos",
 "exportacion_body": "Cada cursu inclúi títulu, familia, especialidá, centru, allugamientu, modalidá, hores, preciu, certificación, requisitos, destinatarios, descripción y enllaz oficial. PDF y DOCX xeneranse cola biblioteca estándar (sin `reportlab`, `python-docx` nin `pip`), polo que funcionen ens conexón y en Termux. El CSV lleva BOM UTF-8 y separador `;` p'abrilu direutamente n'Excel/LibreOffice.",
 "inscripcion": "Sobre «dase d'alta nel cursu»",
 "inscripcion_body": "Nun esiste una API pública única pa matricularse en cualquier cursu del SEPE: cada convocatoria xestionase na sede electrónica del SEPE, nel serviciu d'empleu autonómicu o nel centru priváu. Poro l'aplicación implementa una **preinscripción llocal validada** que guarda los datos nel equipu (`data/buscacursos.db`) y xenera una ficha PDF/DOCX imprimible colos datos del solicitante y del cursu, llista pa presentar nel centru o pa completar la inscripción oficial. **Los datos nunca s'unvíen automáticamente a nengún organismu.**",
 "actualizador": "Actualizador de cursos y centros",
 "actualizador_body": "L'actualizador usa adaptadores independientes (`buscacursos/sources/`): `semilla` (reimporta los ficheros JSON incluyíos), `json_feed` (JSON o CSV llocal/URL, prueba `data/feed_ejemplo.json`), `sepe_sede` y `fundae` (consultes de meyor esfuerzu; si nun devuelven files parseables, avisen ens inventar datos). Todos los campos rexistranse na tabla `actualizaciones` y puen simulase con `--dry-run`.",
 "fuentes": "Fuentes y veracidá de los datos",
 "fuentes_body": "Los 26 códigos y denominaciones de les families profesionales vienen del selector oficial `formulario:familiaProfesionalWrapper:familia` de la sede del Catálogu d'Especialidaes Formatives del SEPE. Los enllaces oficiales apunten a `sede.sepe.gob.es`, `experienciafundae.es` y a los servicios públicos d'empleu autonómicos. El catálogu incluyíu (34 cursos y 46 centros) ye una **semilla demostrativa y orientativa**: les convocatories, places y precios camuden periódicamente, asina que confirma siempre la oferta vixente.",
 "estructura": "Estructura del proyeutu",
 "plataformas": "Versiones disponibles",
 "plataformas_body": "| Plataforma | Teunoloxía | Artefactu | GUI / CLI |\n|---|---|---|---|\n| Windows | Python 3.9+ | `bin/buscacursos.bat`, zip | Tkinter + TUI + CLI |\n| Windows | Java 17+ | `dist/buscacursos-java.jar` | Swing + CLI |\n| Windows | .NET 10 | `dist/buscacursos-gui-win-x64.exe`, `dist/buscacursos-cli-win-x64.exe` | WinForms + CLI |\n| Linux | Python 3.9+ | `.deb`, `.rpm`, zip, `bin/buscacursos` | Tkinter + Web + TUI + CLI |\n| Linux | Java 17+ / .NET 10 | `buscacursos-java.jar`, `buscacursos-cli-linux-x64` | Swing / CLI |\n| macOS | Python 3.9+ / Java / .NET | zip, `bin/buscacursos.command`, `buscacursos-cli-osx-*` | Tkinter + Web + CLI |\n| Android (Termux) | Python 3.9+ | `buscacursos-termux-install.sh` | TUI + Web llocal |\n| Android (APK) | Java + Android SDK 35 | `buscacursos-sepe-android.apk` | WebView offline |\n",
 "idiomas_doc": "Documentación n'8 idiomes",
 "idiomas_doc_body": "README y Guía Didáctica: `README.md`, `GUIA_DIDACTICA.md` y variantes `.<idioma>.md` (`es`, `en`, `ast`, `de`, `and`, `eu`, `ca`, `gl`). Families profesionales: `docs/familias_profesionales_<idioma>.md` y `docs/familias_profesionales.md`.",
 "licencia": "Llicencia: MIT. Consulta `LICENSE`.",
 "guia_title": "Guía didáctica de BuscaCursos SEPE",
 "guia_intro": "Tutorial pasu a pasu pa aprender a buscar cursos, interpretar les sos fiches, exportales, facer una preinscripción llocal y caltener actualizaos los datos.",
 "pasos": [
  ("1. Arrancar l'aplicación", "Executa `bin/buscacursos` (o `python3 -m buscacursos`) y elixe `gui` pa la interface gráfica, `web` pa'l navegador o `interactivo` pa'l menú de testu. Na primer execución créase `data/buscacursos.db` y cárguense automáticamente `data/cursos.json` y `data/centros.json`."),
  ("2. Buscar por pallabres clave y descripción", "En «Pallabres clave» escribe, por exemplu, `cocina` o `administracion` (ignórense los acentos y mayúscules). En «Testu en descripción» puedes esixir términos que apaecan na descripción, requisitos o destinatarios, p. ex. `certificado prácticas`. Combina filtros de fonte (`sepe`, `gratuito`, `privado`), familia, provincia, modalidá, preciu máximu y hores mínimes."),
  ("3. Lleer la ficha completa", "Fai clic nun cursu pa abrir la ficha: títulu, familia y códigu d'especialidá, centru, allugamientu, modalidá, duración, preciu, certificación, places, enllaz oficial, descripción, requisitos, destinatarios y notes del centru."),
  ("4. Guardar la descripción en PDF y DOCX", "Selecciona un cursu y pulsa «Guardar PDF» o «Guardar DOCX». Dende la CLI: `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx`. Tamién puedes guardar un cursu en CSV o JSON. Abre'l DOCX con LibreOffice/Word y comprueba que caltién títulos y párrafos."),
  ("5. Exportar varies cursos a CSV", "Marca la casilla de seleición de varies cursos y pulsa «Guardar CSV» (GUI) o usa `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002,CUR-PRI-001 -o seleccion.csv`. El CSV lleva BOM UTF-8 y separador `;`: ábrelu n'Excel o LibreOffice Calc y ordena por preciu o hores."),
  ("6. Dase d'alta nel cursu (preinscripción llocal)", "Pulsa «Dase d'alta nel cursu» y rellena nome, apellidos, DNI/NIE (valídase la lletra de control), corréu, teléfonu y consentimientu RGPD. Guárdase na base de datos llocal y ufre descargar una ficha PDF/DOCX. **Non ye una inscripción oficial**: presenta la ficha nel centru o completa'l trámite na sede electrónica."),
  ("7. Consultar centros y actualizar datos", "Na pestaña «Centros de formación» filtra por nome, comunidá autónoma o tipu. En «Actualizar y verificar» executa l'actualizador: prueba con `data/feed_ejemplo.json` pa ver cómo s'añaden 3 centros y 3 cursos nuevos sin duplicaos, y repite pa comprobar la idempotencia. Usa `--dry-run` pa simular sin modificar la BD."),
  ("8. Verificar integridá y families profesionales", "Executa `python3 -m buscacursos verificar`: comprueba integridá SQLite, IDs únicos, centros referenciaos, fontes válides y campos obligatorios non vacíos. Consulta `python3 -m buscacursos familias --idioma ast --detallado` o `docs/familias_profesionales_*.md` pa estudiar les 26 families oficiales n'8 idiomes."),
 ],
 "ejercicios": "Exercicios propuestos",
 "ejercicios_lista": [
  "Busca tolos cursos gratuitos d'informática (`--familia IFC --gratuito true`) y expórtalos a CSV.",
  "Busca cursos cuya descripción contenga «prácticas» y cuya modalidá sía `presencial`.",
  "Xenera la ficha PDF d'un cursu SEPE y la ficha DOCX d'un cursu priváu; compara la estructura.",
  "Crea una preinscripción llocal con un DNI inválidu y observa'l mensaxe de validación; corrixe la lletra y guárdala.",
  "Executa `actualizar --adaptador json_feed --feed data/feed_ejemplo.json --dry-run` y depués ensin `--dry-run`; comprueba los contadores y repite pa verificar idempotencia.",
  "Consulta les 26 families n'alemán, euskera y andaluz y rellaciona cada cursu de la semilla cola so familia.",
 ],
 "solucion": "Solución de problemes",
 "solucion_body": "`No module named tkinter`: instala `python3-tk` (Debian/Ubuntu) o usa `buscacursos web` / `buscacursos interactivo`. `PEP 668`: el nucleu nun precisa `pip`; executa siempre `python3 -m buscacursos`. `Non s'atoparon cursos`: les busques esixen que **toes** les pallabres coincidan; comprueba los filtros. `La sede del SEPE nun devuelve files`: l'adaptador `sepe_sede` ye de meyor esfuerzu (JSF con cookies); usa `semilla` o un `json_feed`.",
},
"de": {
 "readme_title": "BuscaCursos SEPE · Kostenlos · Privat",
 "readme_sub": "Suchmaschine für Weiterbildungskurse in Spanien: SEPE-Angebot, kostenlose Kurse und private Fortbildung, mit Verzeichnis der Bildungszentren, PDF/DOCX/CSV-Export, lokaler Voranmeldung und Aktualisierer.",
 "badge": "Richtwerte · Bitte immer die aktuelle Ausschreibung bei der offiziellen Quelle prüfen",
 "que_es": "Funktionsumfang",
 "caracteristicas": [
  "**Erweiterte Suche** nach Stichwörtern, Beschreibungstext, Voraussetzungen, Berufsfamilie, Fachcode, Quelle (SEPE / kostenlos / privat), Zentrum, Provinz, Autonome Gemeinschaft, Modus, Stunden, Preis und Zertifikat, mit Sortierung und Facetten.",
  "**Vollständige Kursblätter** mit Beschreibung, Voraussetzungen, Zielgruppe, Zertifikat, Plätzen, offiziellem Link und Angaben zum Bildungszentrum.",
  "**Export** einer Kursbeschreibung als **PDF** und **DOCX** sowie mehrerer ausgewählter Kurse als **CSV** (auch PDF/DOCX/JSON über CLI und Web-API).",
  "**Kursanmeldung**: validiertes Basisformular (DNI/NIE mit Prüfbuchstabe, E-Mail, Telefon, DSGVO) speichert eine **lokale Voranmeldung** und erzeugt ein druckbares PDF/DOCX-Blatt.",
  "**Datenbank der Bildungszentren in Spanien** (alle Autonomen Gemeinschaften, Ceuta und Melilla; öffentliche, subsidierte und private Zentren).",
  "**Aktualisierer** für Kurse und Zentren aus lokalen Seed-Dateien, JSON/CSV-Feeds (lokal oder URL) sowie Best-Effort-Adaptern für das SEPE-Portal und FUNDAE.",
  "**Datenprüfung** (SQLite-Integrität, Schlüssel, referenziertes Zentrum, gültige Quellen, Familien).",
  "**Plattformübergreifend**: Python (Windows/Linux/macOS/Termux), Java 17+ (Swing + CLI), .NET 10 (CLI + WinForms) und Android (Termux und APK).",
  "**Grafische Oberfläche und Kommandozeile**: Tkinter-GUI, lokale Web-GUI, interaktives TUI-Menü und vollständige CLI.",
  "**Mehrsprachige Dokumentation** auf Spanisch, Englisch, Asturisch, Deutsch, Andalusisch, Baskisch, Katalanisch und Galicisch, einschließlich der 26 offiziellen SEPE-Berufsfamilien.",
 ],
 "instalacion": "Schnellinstallation",
 "inst_python": "Python-Kern (keine externen Abhängigkeiten; Python 3.9+):",
 "inst_java": "Java-Edition (ausführbares JAR mit Swing + CLI):",
 "inst_dotnet": ".NET-Edition (eigenständige Binaries in `dist/`):",
 "inst_android": "Android: `buscacursos-sepe-android.apk` installieren oder `bash apps/android/termux/install-termux.sh` in Termux ausführen.",
 "inst_deb": "Linux (Debian/Ubuntu): `sudo dpkg -i dist/buscacursos-sepe_1.0.0_all.deb`, danach `buscacursos gui`.",
 "uso": "Schnellstart",
 "uso_gui": "Desktop-Grafikoberfläche",
 "uso_gui_body": "`buscacursos gui` öffnet Tkinter (Windows, Linux, macOS). Suche, vollständige Beschreibungen, Ein-/Mehrfachauswahl, PDF/DOCX/CSV-Export, Anmeldeformular sowie Aktualisierung/Prüfung. Unter Windows zusätzlich `dist/buscacursos-gui-win-x64.exe` (.NET WinForms) und `dist/buscacursos-java.jar` (Java Swing).",
 "uso_web": "Lokale Web-Oberfläche",
 "uso_web_body": "`buscacursos web` öffnet `http://127.0.0.1:8080/` im Browser (auch für Termux/Android geeignet). Ohne externe Abhängigkeiten.",
 "uso_cli": "Kommandozeile und interaktives Menü",
 "cmd_buscar": "Kurse suchen (Stichwörter, Beschreibung, Quelle, Familie, Provinz...)",
 "cmd_curso": "Kursblatt anzeigen und Beschreibung als PDF / DOCX / CSV speichern",
 "cmd_exportar": "Mehrfachauswahl nach CSV",
 "cmd_inscribir": "Formular für lokale Voranmeldung",
 "cmd_centros": "Bildungszentren durchsuchen",
 "cmd_actualizar": "Kurse und Zentren aktualisieren",
 "cmd_verificar": "Datenintegrität prüfen",
 "cmd_familias": "Die 26 Berufsfamilien in beliebiger Sprache auflisten",
 "cmd_interactivo": "Interaktives TUI-Menü (ideal für Termux)",
 "tabla_cmd": "Befehl | Beschreibung",
 "exportacion": "Blätter und Listen exportieren",
 "exportacion_body": "Jeder Kurs enthält Titel, Familie, Fachrichtung, Zentrum, Standort, Modus, Stunden, Preis, Zertifikat, Voraussetzungen, Zielgruppe, Beschreibung und offiziellen Link. PDF und DOCX werden mit der Standardbibliothek erzeugt (ohne `reportlab`, `python-docx` oder `pip`) und funktionieren offline sowie in Termux. CSV wird mit UTF-8-BOM und `;`-Trennzeichen geliefert.",
 "inscripcion": "Zur „Kursanmeldung“",
 "inscripcion_body": "Es gibt keine einheitliche öffentliche API für die Anmeldung zu allen SEPE-Kursen: jede Ausschreibung wird über das SEPE-Portal, den regionalen Arbeitsdienst oder das private Zentrum verwaltet. Daher implementiert die Anwendung eine **validierte lokale Voranmeldung**, die Ihre Daten auf dem Gerät speichert (`data/buscacursos.db`) und ein druckbares PDF/DOCX-Blatt erzeugt, das Sie beim Zentrum einreichen oder für die offizielle Anmeldung nutzen können. **Daten werden niemals automatisch an Behörden übermittelt.**",
 "actualizador": "Aktualisierer für Kurse und Zentren",
 "actualizador_body": "Der Aktualisierer verwendet unabhängige Adapter (`buscacursos/sources/`): `semilla` (importiert mitgelieferte JSON-Dateien neu), `json_feed` (JSON/CSV lokal oder URL, Test mit `data/feed_ejemplo.json`), `sepe_sede` und `fundae` (Best-Effort-Abfragen; bei nicht parsebaren Antworten wird gewarnt, ohne Daten zu erfinden). Alle Änderungen werden in der Tabelle `actualizaciones` protokolliert und lassen sich mit `--dry-run` simulieren.",
 "fuentes": "Quellen und Datenqualität",
 "fuentes_body": "Die 26 Berufsfamilien stammen aus dem offiziellen Selektor `formulario:familiaProfesionalWrapper:familia` des SEPE-Katalogs. Offizielle Links verweisen auf `sede.sepe.gob.es`, `experienciafundae.es` und regionale Arbeitsdienste. Der mitgelieferte Katalog (34 Kurse und 46 Zentren) ist eine **demonstrative Stichprobe**: Ausschreibungen, Plätze und Preise ändern sich regelmäßig.",
 "estructura": "Projektstruktur",
 "plataformas": "Verfügbare Builds",
 "plataformas_body": "| Plattform | Technologie | Artefakt | GUI / CLI |\n|---|---|---|---|\n| Windows | Python 3.9+ | `bin/buscacursos.bat`, zip | Tkinter + TUI + CLI |\n| Windows | Java 17+ | `dist/buscacursos-java.jar` | Swing + CLI |\n| Windows | .NET 10 | `dist/buscacursos-gui-win-x64.exe`, `dist/buscacursos-cli-win-x64.exe` | WinForms + CLI |\n| Linux | Python 3.9+ | `.deb`, `.rpm`, zip, `bin/buscacursos` | Tkinter + Web + TUI + CLI |\n| Linux | Java 17+ / .NET 10 | `buscacursos-java.jar`, `buscacursos-cli-linux-x64` | Swing / CLI |\n| macOS | Python 3.9+ / Java / .NET | zip, `bin/buscacursos.command`, `buscacursos-cli-osx-*` | Tkinter + Web + CLI |\n| Android (Termux) | Python 3.9+ | `buscacursos-termux-install.sh` | TUI + lokales Web |\n| Android (APK) | Java + Android SDK 35 | `buscacursos-sepe-android.apk` | Offline-WebView |\n",
 "idiomas_doc": "Dokumentation in 8 Sprachen",
 "idiomas_doc_body": "README und Lernleitfaden: `README.md`, `GUIA_DIDACTICA.md` und Varianten `.<lang>.md` (`es`, `en`, `ast`, `de`, `and`, `eu`, `ca`, `gl`). Berufsfamilien: `docs/familias_profesionales_<lang>.md` und `docs/familias_profesionales.md`.",
 "licencia": "Lizenz: MIT. Siehe `LICENSE`.",
 "guia_title": "Lernleitfaden zu BuscaCursos SEPE",
 "guia_intro": "Schritt-für-Schritt-Anleitung zum Suchen von Kursen, Lesen der Kursblätter, Exportieren, Erstellen einer lokalen Voranmeldung und Aktualisieren der Daten.",
 "pasos": [
  ("1. Anwendung starten", "Führen Sie `bin/buscacursos` (oder `python3 -m buscacursos`) aus und wählen Sie `gui` für die Grafikoberfläche, `web` für den Browser oder `interactivo` für das Textmenü. Beim ersten Start wird `data/buscacursos.db` angelegt und die Dateien `data/cursos.json` und `data/centros.json` geladen."),
  ("2. Nach Stichwörtern und Beschreibung suchen", "Geben Sie z. B. `cocina` oder `administracion` ein (Akzente und Groß-/Kleinschreibung werden ignoriert). Im Feld „Beschreibungstext“ können Sie Begriffe verlangen, die in Beschreibung, Voraussetzungen oder Zielgruppe vorkommen. Kombinieren Sie Quellen-, Familien-, Provinz-, Modus-, Preis- und Stundenfilter."),
  ("3. Vollständiges Kursblatt lesen", "Klicken Sie auf einen Kurs, um Titel, Familie und Fachcode, Zentrum, Standort, Modus, Dauer, Preis, Zertifikat, Plätze, offiziellen Link, Beschreibung, Voraussetzungen, Zielgruppe und Zentrumsnotizen zu sehen."),
  ("4. Beschreibung als PDF und DOCX speichern", "Wählen Sie einen Kurs und klicken Sie auf „PDF speichern“ oder „DOCX speichern“. Über die CLI: `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx`. Öffnen Sie das DOCX in LibreOffice/Word."),
  ("5. Mehrere Kurse als CSV exportieren", "Markieren Sie mehrere Kurse und klicken Sie auf „CSV speichern“ oder nutzen Sie `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002,CUR-PRI-001 -o seleccion.csv`. Die CSV hat UTF-8-BOM und `;` als Trennzeichen."),
  ("6. Kursanmeldung (lokale Voranmeldung)", "Klicken Sie auf „Am Kurs anmelden“ und füllen Sie Name, DNI/NIE (Prüfbuchstabe wird validiert), E-Mail, Telefon und DSGVO-Zustimmung aus. Die Daten werden lokal gespeichert und ein PDF/DOCX-Blatt angeboten. **Dies ist keine offizielle Anmeldung**: reichen Sie das Blatt beim Zentrum ein oder schließen Sie das Verfahren im offiziellen Portal ab."),
  ("7. Zentren durchsuchen und Daten aktualisieren", "Filtern Sie im Reiter „Bildungszentren“ nach Name, Gemeinschaft oder Typ. Testen Sie im Aktualisierer `data/feed_ejemplo.json`: 3 neue Zentren und 3 neue Kurse werden ohne Duplikate hinzugefügt; eine Wiederholung bestätigt die Idempotenz. Mit `--dry-run` simulieren Sie ohne Änderung."),
  ("8. Integrität und Berufsfamilien prüfen", "Führen Sie `python3 -m buscacursos verificar` aus und konsultieren Sie `python3 -m buscacursos familias --idioma de --detallado` sowie `docs/familias_profesionales_*.md` für die 26 offiziellen Familien in 8 Sprachen."),
 ],
 "ejercicios": "Übungsaufgaben",
 "ejercicios_lista": [
  "Finden Sie alle kostenlosen IT-Kurse (`--familia IFC --gratuito true`) und exportieren Sie sie als CSV.",
  "Suchen Sie Kurse, deren Beschreibung „prácticas“ enthält und die `presencial` sind.",
  "Erzeugen Sie das PDF-Blatt eines SEPE-Kurses und das DOCX-Blatt eines Privatkurses; vergleichen Sie die Struktur.",
  "Erstellen Sie eine lokale Voranmeldung mit ungültigem DNI, prüfen Sie die Fehlermeldung und korrigieren Sie den Prüfbuchstaben.",
  "Führen Sie `actualizar --adaptador json_feed --feed data/feed_ejemplo.json --dry-run` und anschließend ohne `--dry-run` aus; prüfen Sie die Zähler und die Idempotenz.",
  "Sehen Sie sich die 26 Familien auf Deutsch, Baskisch und Andalusisch an und ordnen Sie jeden Seed-Kurs seiner Familie zu.",
 ],
 "solucion": "Fehlerbehebung",
 "solucion_body": "`No module named tkinter`: installieren Sie `python3-tk` oder nutzen Sie `buscacursos web` / `interactivo`. `PEP 668`: der Kern benötigt kein `pip`; starten Sie stets mit `python3 -m buscacursos`. `Keine Kurse gefunden`: alle Suchbegriffe müssen vorkommen; prüfen Sie die Filter. `SEPE-Portal liefert keine Zeilen`: `sepe_sede` arbeitet nach Best-Effort (JSF mit Cookies); nutzen Sie `semilla` oder einen `json_feed`.",
},
"and": {
 "readme_title": "BuscaCursos SEPE · Gratis · Priváos",
 "readme_sub": "Buscador de cursos de formación pa l'empleu n'España: oferta del SEPE, cursos gratis y formación privá, con base de datos de centros, exportación de fichas en PDF/DOCX/CSV, preinscripción local y actualizador.",
 "badge": "Datos orientativos · Confirma siempre la convocatoria vigente en la fuente oficial",
 "que_es": "Qué trae",
 "caracteristicas": [
  "**Búsqueda avanzá** por palabras clave, texto en la descripción, requisitos, familia profesional, códigu d'especialidá, fuente (SEPE / gratis / priváu), centru, provincia, CCAA, modalidá, hores, preciu y certificación, con ordenación y facetas.",
  "**Fiches completas** con descripción, requisitos, destinatarios, certificación, plazas, enllaz oficial y datos del centru de formación.",
  "**Exportación** de la descripción d'un cursu a **PDF** y **DOCX**, y de seleiciones múltiples a **CSV** (tamién PDF/DOCX/JSON dende la CLI y l'API web).",
  "**Darse d'alta nel cursu**: formulariu básicu validáu (DNI/NIE con lletra de control, correu, teléfono, RGPD) que guarda una **preinscripción local** y xenera una ficha imprimible en PDF/DOCX.",
  "**Base de datos de centros de formación d'España** (toas las CCAA, Ceuta y Melilla; públicos, conciertaos y priváos).",
  "**Actualizador** de cursos y centros dende la semilla local, feeds JSON/CSV (locales o URL) y adaptadores de meyor esfuerzu pa la sede del SEPE y FUNDAE.",
  "**Verificación de datos** (integridá SQLite, claves, centru referenciáu, fuentes válidas, families).",
  "**Multiplataforma**: Python (Windows/Linux/macOS/Termux), Java 17+ (Swing + CLI), .NET 10 (CLI + WinForms) y Android (Termux y APK).",
  "**Entornu gráficu y de comandu**: GUI Tkinter, GUI web local, menú TUI interactivu y CLI completa.",
  "**Documentación multillingüe** en español, inglés, bable, alemán, andaluz, euskera, catalán y gallego, incluyíes las 26 families profesionales oficiales del SEPE.",
 ],
 "instalacion": "Instalación rápida",
 "inst_python": "Núcleu Python (sin dependencies esternas; Python 3.9+):",
 "inst_java": "Edición Java (JAR executable con Swing + CLI):",
 "inst_dotnet": "Edición .NET (binarios autocontenidos en `dist/`):",
 "inst_android": "Android: instala `buscacursos-sepe-android.apk` o executa `bash apps/android/termux/install-termux.sh` en Termux.",
 "inst_deb": "Linux (Debian/Ubuntu): `sudo dpkg -i dist/buscacursos-sepe_1.0.0_all.deb` y depués `buscacursos gui`.",
 "uso": "Usu rápido",
 "uso_gui": "Interfaz gráfica d'escritoriu",
 "uso_gui_body": "`buscacursos gui` abre Tkinter (Windows, Linux y macOS). Permite buscar, ver la descripción completes, seleccionar unu o varies cursos, guardar PDF/DOCX/CSV, abrir el formulariu d'alta y actualizar/verificar. En Windows tamién `dist/buscacursos-gui-win-x64.exe` (.NET WinForms) y `dist/buscacursos-java.jar` (Java Swing).",
 "uso_web": "Interfaz web local",
 "uso_web_body": "`buscacursos web` abre `http://127.0.0.1:8080/` nel navegador (útil tamién en Termux/Android). Sin dependencies esternas.",
 "uso_cli": "Línea de comandos y menú interactivu",
 "cmd_buscar": "Buscar cursos (palabras clave, descripción, fuente, familia, provincia...)",
 "cmd_curso": "Ver ficha y guardar descripción en PDF / DOCX / CSV",
 "cmd_exportar": "Seleición múltiple a CSV",
 "cmd_inscribir": "Formulariu de preinscripción local",
 "cmd_centros": "Consultar centros de formación",
 "cmd_actualizar": "Actualizar cursos y centros",
 "cmd_verificar": "Verificar integridá de los datos",
 "cmd_familias": "Listar las 26 families profesionales en cualquier idioma",
 "cmd_interactivo": "Menú TUI interactivu (ideal pa Termux)",
 "tabla_cmd": "Comandu | Descripción",
 "exportacion": "Exportación de fiches y llistaos",
 "exportacion_body": "Cada cursu inclúi títulu, familia, especialidá, centru, ubicación, modalidá, hores, preciu, certificación, requisitos, destinatarios, descripción y enllaz oficial. PDF y DOCX xeneranse cola biblioteca estándar (sin `reportlab`, `python-docx` nin `pip`), polo que funcionan sin conexón y en Termux. El CSV lleva BOM UTF-8 y separador `;` p'abrilu en Excel/LibreOffice.",
 "inscripcion": "Sobre «darse d'alta nel cursu»",
 "inscripcion_body": "No hay una API pública única pa matricularse en cualquier cursu del SEPE: cada convocatoria se xestiona na sede electrónica del SEPE, nel servicio autonómicu d'empleu o nel centru priváu. Por eso l'aplicación implementa una **preinscripción local validada** que guarda los datos n'equipu (`data/buscacursos.db`) y xenera una ficha PDF/DOCX imprimible colos datos del solicitante y del cursu, lista pa presentar nel centru o pa completar la inscripción oficial. **Los datos nunca s'envíen automáticamente a nengún organismu.**",
 "actualizador": "Actualizador de cursos y centros",
 "actualizador_body": "L'actualizador usa adaptadores independientes (`buscacursos/sources/`): `semilla` (reimporta los JSON incluyíos), `json_feed` (JSON o CSV local/URL, prueba `data/feed_ejemplo.json`), `sepe_sede` y `fundae` (consultes de meyor esfuerzu; si no devuelven filas parseables, avisan sin inventar datos). Todos los cambios queden rexistraos na tabla `actualizaciones` y puen simulase con `--dry-run`.",
 "fuentes": "Fuentes y veracidá de los datos",
 "fuentes_body": "Los 26 códigos y denominaciones de las families profesionales vienen del selector oficial `formulario:familiaProfesionalWrapper:familia` de la sede del Catálogu d'Especialidaes Formatives del SEPE. Los enllaces oficiales apunten a `sede.sepe.gob.es`, `experienciafundae.es` y a los servicios públicos autonómicos. El catálogu incluyíu (34 cursos y 46 centros) ye una **semilla demostrativa y orientativa**: las convocatories, plazas y precios cambian periódicamente, asina que confirma siempre la oferta vigente.",
 "estructura": "Estructura del proyeutu",
 "plataformas": "Versiones disponibles",
 "plataformas_body": "| Plataforma | Teunoloxía | Artefactu | GUI / CLI |\n|---|---|---|---|\n| Windows | Python 3.9+ | `bin/buscacursos.bat`, zip | Tkinter + TUI + CLI |\n| Windows | Java 17+ | `dist/buscacursos-java.jar` | Swing + CLI |\n| Windows | .NET 10 | `dist/buscacursos-gui-win-x64.exe`, `dist/buscacursos-cli-win-x64.exe` | WinForms + CLI |\n| Linux | Python 3.9+ | `.deb`, `.rpm`, zip, `bin/buscacursos` | Tkinter + Web + TUI + CLI |\n| Linux | Java 17+ / .NET 10 | `buscacursos-java.jar`, `buscacursos-cli-linux-x64` | Swing / CLI |\n| macOS | Python 3.9+ / Java / .NET | zip, `bin/buscacursos.command`, `buscacursos-cli-osx-*` | Tkinter + Web + CLI |\n| Android (Termux) | Python 3.9+ | `buscacursos-termux-install.sh` | TUI + Web local |\n| Android (APK) | Java + Android SDK 35 | `buscacursos-sepe-android.apk` | WebView offline |\n",
 "idiomas_doc": "Documentación n'8 idiomas",
 "idiomas_doc_body": "README y Guía Didáctica: `README.md`, `GUIA_DIDACTICA.md` y variantes `.<idioma>.md` (`es`, `en`, `ast`, `de`, `and`, `eu`, `ca`, `gl`). Families: `docs/familias_profesionales_<idioma>.md` y `docs/familias_profesionales.md`.",
 "licencia": "Licencia: MIT. Consulta `LICENSE`.",
 "guia_title": "Guía didáctica de BuscaCursos SEPE",
 "guia_intro": "Tutorial pasu a pasu pa aprender a buscar cursos, interpretar las fichas, exportalas, fazer una preinscripción local y mantener actualizaos los datos.",
 "pasos": [
  ("1. Arrancar l'aplicación", "Executa `bin/buscacursos` (o `python3 -m buscacursos`) y elixe `gui`, `web` o `interactivo`. Na primera execución créase `data/buscacursos.db` y cárguense `data/cursos.json` y `data/centros.json`."),
  ("2. Buscar por palabras clave y descripción", "En «Palabras clave» escribe `cocina` o `administracion` (sin acentos ni mayúsculas). En «Texto en descripción» exige términos de la descripción, requisitos o destinatarios, p. ex. `certificado prácticas`. Combina filtros de fuente, familia, provincia, modalidá, preciu máximu y hores mínimas."),
  ("3. Lleer la ficha completa", "Fai clic nun cursu pa ver títulu, familia y códigu d'especialidá, centru, ubicación, modalidá, duración, preciu, certificación, plazas, enllaz oficial, descripción, requisitos, destinatarios y notes del centru."),
  ("4. Guardar la descripción en PDF y DOCX", "Selecciona un cursu y pulsa «Guardar PDF» o «Guardar DOCX». Dende la CLI: `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx`. Abre'l DOCX con LibreOffice/Word y comprueba los títulos y párrafos."),
  ("5. Exportar varies cursos a CSV", "Marca varies cursos y pulsa «Guardar CSV» o usa `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002,CUR-PRI-001 -o seleccion.csv`. El CSV lleva BOM UTF-8 y separador `;`."),
  ("6. Darse d'alta nel cursu (preinscripción local)", "Pulsa «Darse d'alta nel cursu» y rellena nome, apellidos, DNI/NIE (valídase la lletra), correu, teléfono y consentimientu RGPD. Guárdase localmente y ofrez descargar una ficha PDF/DOCX. **No ye una inscripción oficial**: presenta la ficha nel centru o completa'l trámite na sede oficial."),
  ("7. Consultar centros y actualizar datos", "Na pestaña «Centros» filtra por nome, CCAA o tipu. En «Actualizar» prueba `data/feed_ejemplo.json` pa ver cómo s'añaden 3 centros y 3 cursos nuevos sin duplicaos, y repite pa comprobar la idempotencia. Usa `--dry-run` pa simular."),
  ("8. Verificar integridá y families profesionales", "Executa `python3 -m buscacursos verificar` y consulta `python3 -m buscacursos familias --idioma and --detallado` o `docs/familias_profesionales_*.md` pa estudiar las 26 families n'8 idiomas."),
 ],
 "ejercicios": "Ejercicios propuestos",
 "ejercicios_lista": [
  "Busca tolos cursos gratis d'informática (`--familia IFC --gratuito true`) y expórtalos a CSV.",
  "Busca cursos cuya descripción contenga «prácticas» y modalidá `presencial`.",
  "Xenera la ficha PDF d'un cursu SEPE y la DOCX d'un cursu priváu y compara la estructura.",
  "Crea una preinscripción local con DNI inválidu, observa l'error, corrixe la lletra y guárdala.",
  "Executa `actualizar --adaptador json_feed --feed data/feed_ejemplo.json --dry-run` y depués ensin `--dry-run`; repite pa verificar idempotencia.",
  "Consulta las 26 families en alemán, euskera y asturianu y rellaciona cada cursu cola so familia.",
 ],
 "solucion": "Solución de problemes",
 "solucion_body": "`No module named tkinter`: instala `python3-tk` o usa `buscacursos web` / `interactivo`. `PEP 668`: el núcleu nun necesita `pip`; executa siempre `python3 -m buscacursos`. `No s'atoparon cursos`: les busques esixen que **toes** las pallabres coincidan; revisa los filtros. `La sede del SEPE no devuelve filas`: `sepe_sede` ye de meyor esfuerzu; usa `semilla` o un `json_feed`.",
},
"eu": {
 "readme_title": "BuscaCursos SEPE · Doan · Pribatua",
 "readme_sub": "Espainiako enplegu-prestakuntza ikastaroen bilatzailea: SEPE eskaintza, doako ikastaroak eta prestakuntza pribatua, prestakuntza-zentroen datu-basea, PDF/DOCX/CSV esportazioa, tokiko aurre-inskripzioa eta eguneratzailea.",
 "badge": "Datu orientagarriak · Berretsi beti deialdi indarrean dagoena iturri ofizialean",
 "que_es": "Zer barne hartzen du",
 "caracteristicas": [
  "**Bilaketa aurreratua** gako-hitz, deskribapen-testu, baldintza, lanbide-familia, espezialitate-kode, iturri (SEPE / doakoa / pribatua), zentro, probintzia, autonomia-erkidego, modalitate, ordu, prezio eta ziurtagiriaren arabera, ordenazioa eta facetak barne.",
  "**Ikastaro-fitxa osoak**: deskribapena, baldintzak, hartzaileak, ziurtagiria, plazak, esteka ofiziala eta prestakuntza-zentroaren datuak.",
  "**Esportazioa**: ikastaro baten deskribapena **PDF** eta **DOCX** formatuetara, eta hautaketa anitzak **CSV** formatura (PDF/DOCX/JSON ere CLI eta web API bidez).",
  "**Ikastaroan izena ematea**: balidatutako oinarrizko inprimakia (DNI/NIE kontrol-letrarekin, posta, telefonoa, RGPD) tokiko **aurre-inskripzioa** gordetzen du eta inprimagarria den PDF/DOCX fitxa sortzen du.",
  "**Espainiako prestakuntza-zentroen datu-basea** (autonomia-erkidego guztiak, Ceuta eta Melilla; publikoak, kontzertatuak eta pribatuak).",
  "**Eguneratzailea** tokiko hazia, JSON/CSV jarioak (tokikoak edo URL) eta SEPE eta FUNDAE iturrietarako ahalegin-oneneko egokitzaileak erabiliz.",
  "**Datu-egiaztapena** (SQLite osotasuna, gakoak, aipatutako zentroa, iturri baliozkoak, familiak).",
  "**Plataforma anitzekoa**: Python (Windows/Linux/macOS/Termux), Java 17+ (Swing + CLI), .NET 10 (CLI + WinForms) eta Android (Termux eta APK).",
  "**Interfaz grafikoa eta komando-lerroa**: Tkinter GUI, tokiko web GUI, TUI menu interaktiboa eta CLI osoa.",
  "**Dokumentazioa 8 hizkuntzatan**: gaztelania, ingelesa, asturiera, alemana, andaluziera, euskera, katalana eta galiziera, SEPEren 26 lanbide-familia ofizialekin.",
 ],
 "instalacion": "Instalazio azkarra",
 "inst_python": "Python nukleoa (kanpo-menpekotasunik gabe; Python 3.9+):",
 "inst_java": "Java edizioa (Swing + CLI dituen JAR exekutagarria):",
 "inst_dotnet": ".NET edizioa (bitar autonomoak `dist/` karpetan):",
 "inst_android": "Android: instalatu `buscacursos-sepe-android.apk` edo exekutatu `bash apps/android/termux/install-termux.sh` Termuxen.",
 "inst_deb": "Linux (Debian/Ubuntu): `sudo dpkg -i dist/buscacursos-sepe_1.0.0_all.deb` eta gero `buscacursos gui`.",
 "uso": "Erabilera azkarra",
 "uso_gui": "Mahaigaineko interfaz grafikoa",
 "uso_gui_body": "`buscacursos gui`-k Tkinter irekitzen du (Windows, Linux eta macOS). Bilatu, irakurri deskribapen osoa, hautatu ikastaro bat edo gehiago, gorde PDF/DOCX/CSV, bete izena-emate inprimakia eta eguneratu/egiaztatu datuak. Windowsen `.NET WinForms` eta `Java Swing` bertsioak ere badaude.",
 "uso_web": "Tokiko web interfaza",
 "uso_web_body": "`buscacursos web`-k `http://127.0.0.1:8080/` irekitzen du nabigatzailean (Termux/Androidentzat ere erabilgarria). Kanpo-menpekotasunik gabe.",
 "uso_cli": "Komando-lerroa eta menu interaktiboa",
 "cmd_buscar": "Bilatu ikastaroak (gako-hitzak, deskribapena, iturria, familia, probintzia...)",
 "cmd_curso": "Erakutsi fitxa eta gorde deskribapena PDF / DOCX / CSV formatuan",
 "cmd_exportar": "Hautaketa anitza CSVra",
 "cmd_inscribir": "Tokiko aurre-inskripzio inprimakia",
 "cmd_centros": "Kontsultatu prestakuntza-zentroak",
 "cmd_actualizar": "Eguneratu ikastaroak eta zentroak",
 "cmd_verificar": "Egiaztatu datuen osotasuna",
 "cmd_familias": "Zerrendatu 26 lanbide-familiak edozein hizkuntzatan",
 "cmd_interactivo": "TUI menu interaktiboa (Termuxentzat aproposa)",
 "tabla_cmd": "Komandoa | Deskribapena",
 "exportacion": "Fitxak eta zerrendak esportatzea",
 "exportacion_body": "Ikastaro bakoitzak izenburua, familia, espezialitatea, zentroa, kokapena, modalitatea, orduak, prezioa, ziurtagiria, baldintzak, hartzaileak, deskribapena eta esteka ofiziala ditu. PDF eta DOCX liburutegi estandarrarekin sortzen dira (`reportlab`, `python-docx` edo `pip` gabe), lineaz kanpo eta Termuxen ere. CSVak UTF-8 BOM eta `;` banatzailea ditu.",
 "inscripcion": "«Ikastaroan izena emateaz»",
 "inscripcion_body": "Ez dago SEPEko ikastaro guztietan izena emateko API publiko bakarra: deialdi bakoitza SEPEren egoitza elektronikoaren, autonomia-zerbitzuaren edo zentro pribatuaren bidez kudeatzen da. Horregatik aplikazioak **balidatutako tokiko aurre-inskripzioa** ezartzen du: datuak ekipoan gordetzen ditu (`data/buscacursos.db`) eta inprimagarria den PDF/DOCX fitxa sortzen du zentroan aurkezteko edo izena-emate ofiziala osatzeko. **Datuak ez dira inoiz automatikoki bidaltzen erakundeei.**",
 "actualizador": "Ikastaro eta zentro eguneratzailea",
 "actualizador_body": "Eguneratzaileak egokitzaile independenteak erabiltzen ditu (`buscacursos/sources/`): `semilla` (barne JSONak berrinportatzen ditu), `json_feed` (JSON/CSV tokikoa edo URL, probatu `data/feed_ejemplo.json`), `sepe_sede` eta `fundae` (ahalegin-oneneko kontsultak; errenkada parseagarririk ez badute, abisatu gabe daturik asmatu gabe). Aldaketa guztiak `actualizaciones` taulan erregistratzen dira eta `--dry-run`-ekin simula daitezke.",
 "fuentes": "Iturriak eta datuen zehaztasuna",
 "fuentes_body": "26 lanbide-familien kode eta izenak SEPEren Prestakuntza-Espezialitateen Katalogoko `formulario:familiaProfesionalWrapper:familia` hautatzaile ofizialetik datoz. Esteka ofizialek `sede.sepe.gob.es`, `experienciafundae.es` eta autonomia-enplegu zerbitzuak seinalatzen dituzte. Barne katalogoa (34 ikastaro eta 46 zentro) **hazi demostratibo eta orientagarria** da: deialdiak, plazak eta prezioak aldizka aldatzen dira.",
 "estructura": "Proiektuaren egitura",
 "plataformas": "Bertsio eskuragarriak",
 "plataformas_body": "| Plataforma | Teknologia | Artifactua | GUI / CLI |\n|---|---|---|---|\n| Windows | Python 3.9+ | `bin/buscacursos.bat`, zip | Tkinter + TUI + CLI |\n| Windows | Java 17+ | `dist/buscacursos-java.jar` | Swing + CLI |\n| Windows | .NET 10 | `dist/buscacursos-gui-win-x64.exe`, `dist/buscacursos-cli-win-x64.exe` | WinForms + CLI |\n| Linux | Python 3.9+ | `.deb`, `.rpm`, zip, `bin/buscacursos` | Tkinter + Web + TUI + CLI |\n| Linux | Java 17+ / .NET 10 | `buscacursos-java.jar`, `buscacursos-cli-linux-x64` | Swing / CLI |\n| macOS | Python 3.9+ / Java / .NET | zip, `bin/buscacursos.command`, `buscacursos-cli-osx-*` | Tkinter + Web + CLI |\n| Android (Termux) | Python 3.9+ | `buscacursos-termux-install.sh` | TUI + tokiko Web |\n| Android (APK) | Java + Android SDK 35 | `buscacursos-sepe-android.apk` | Lineaz kanpoko WebView |\n",
 "idiomas_doc": "Dokumentazioa 8 hizkuntzatan",
 "idiomas_doc_body": "README eta Gida Didaktikoa: `README.md`, `GUIA_DIDACTICA.md` eta `.<lang>.md` aldaerak (`es`, `en`, `ast`, `de`, `and`, `eu`, `ca`, `gl`). Lanbide-familiak: `docs/familias_profesionales_<lang>.md` eta `docs/familias_profesionales.md`.",
 "licencia": "Lizentzia: MIT. Ikusi `LICENSE`.",
 "guia_title": "BuscaCursos SEPE Gida Didaktikoa",
 "guia_intro": "Pausoz pausoko tutoriala ikastaroak bilatu, fitxak irakurri, esportatu, tokiko aurre-inskripzioa egin eta datuak eguneratzeko.",
 "pasos": [
  ("1. Aplikazioa abiarazi", "Exekutatu `bin/buscacursos` (edo `python3 -m buscacursos`) eta aukeratu `gui`, `web` edo `interactivo`. Lehen exekuzioan `data/buscacursos.db` sortzen da eta `data/cursos.json` zein `data/centros.json` automatikoki kargatzen dira."),
  ("2. Bilatu gako-hitz eta deskribapenaren arabera", "Idatzi adibidez `cocina` edo `administracion` (azentuak eta maiuskulak ez dira kontuan hartzen). «Deskribapeneko testua» eremuan deskribapen, baldintza edo hartzaileetan agertu behar diren hitzak eska ditzakezu. Konbinatu iturri, familia, probintzia, modalitate, gehienezko prezio eta gutxieneko ordu iragazkiak."),
  ("3. Irakurri fitxa osoa", "Egin klik ikastaro batean izenburua, familia eta espezialitate-kodea, zentroa, kokapena, modalitatea, iraupena, prezioa, ziurtagiria, plazak, esteka ofiziala, deskribapena, baldintzak, hartzaileak eta zentroaren oharrak ikusteko."),
  ("4. Gorde deskribapena PDF eta DOCX formatuan", "Hautatu ikastaro bat eta sakatu «Gorde PDF» edo «Gorde DOCX». CLI-tik: `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx`. Ireki DOCX LibreOffice/Word-ekin eta egiaztatu egitura."),
  ("5. Esportatu hainbat ikastaro CSVra", "Markatu hainbat ikastaro eta sakatu «Gorde CSV» edo exekutatu `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002,CUR-PRI-001 -o seleccion.csv`. CSVak UTF-8 BOM eta `;` banatzailea ditu."),
  ("6. Izena eman ikastaroan (tokiko aurre-inskripzioa)", "Sakatu «Izena eman ikastaroan» eta bete izena, abizenak, DNI/NIE (kontrol-letra balidatuta), posta, telefonoa eta RGPD baimena. Tokiko datu-basean gordetzen da eta PDF/DOCX fitxa deskargatzeko aukera ematen du. **Ez da izena-emate ofiziala**: aurkeztu fitxa zentroan edo osatu egoitza elektronikoan."),
  ("7. Kontsultatu zentroak eta eguneratu datuak", "«Zentroak» fitxan iragazi izen, erkidego edo motaren arabera. Probatu `data/feed_ejemplo.json` eguneratzailearekin: 3 zentro eta 3 ikastaro berri gehitzen dira bikoizketarik gabe; errepikatu idempotentzia egiaztatzeko. `--dry-run`-ek simulatzen du."),
  ("8. Egiaztatu osotasuna eta lanbide-familiak", "Exekutatu `python3 -m buscacursos verificar` eta kontsultatu `python3 -m buscacursos familias --idioma eu --detallado` edo `docs/familias_profesionales_*.md` 26 familia ofizialak 8 hizkuntzatan ikasteko."),
 ],
 "ejercicios": "Proposed exercises" if False else "Proposatutako ariketak",
 "ejercicios_lista": [
  "Bilatu doako informatika-ikastaro guztiak (`--familia IFC --gratuito true`) eta esportatu CSVra.",
  "Bilatu «prácticas» deskribapena duten eta `presencial` modalitateko ikastaroak.",
  "Sortu SEPE ikastaro baten PDF fitxa eta ikastaro pribatu baten DOCX fitxa; alderatu egiturak.",
  "Sortu tokiko aurre-inskripzioa DNI oker batekin, ikusi balidazio-mezua eta zuzendu kontrol-letra.",
  "Exekutatu `actualizar --adaptador json_feed --feed data/feed_ejemplo.json --dry-run` eta gero gabe; egiaztatu kontagailuak eta idempotentzia.",
  "Kontsultatu 26 familiak alemanez, andaluzieraz eta asturieraz eta lotu hazi-ikastaro bakoitza bere familiarekin.",
 ],
 "solucion": "Arazoen konponbidea",
 "solucion_body": "`No module named tkinter`: instalatu `python3-tk` edo erabili `buscacursos web` / `interactivo`. `PEP 668`: nukleoak ez du `pip` behar; exekutatu beti `python3 -m buscacursos`. `Ez da ikastarorik aurkitu`: bilaketak **gako-hitz guztiak** bat etorri behar ditu; berrikusi iragazkiak. `SEPE egoitzak ez du errenkadarik itzultzen`: `sepe_sede` ahalegin-onenekoa da (JSF cookieekin); erabili `semilla` edo `json_feed`.",
},
"ca": {
 "readme_title": "BuscaCursos SEPE · Gratis · Privats",
 "readme_sub": "Cercador de cursos de formació per a l'ocupació a Espanya: oferta del SEPE, cursos gratuïts i formació privada, amb base de dades de centres, exportació de fitxes en PDF/DOCX/CSV, preinscripció local i actualitzador.",
 "badge": "Dades orientatives · Confirmeu sempre la convocatòria vigent a la font oficial",
 "que_es": "Què inclou",
 "caracteristicas": [
  "**Cerca avançada** per paraules clau, text de la descripció, requisits, família professional, codi d'especialitat, font (SEPE / gratuït / privat), centre, província, comunitat autònoma, modalitat, hores, preu i certificació, amb ordenació i facetes.",
  "**Fitxes completes** amb descripció, requisits, destinataris, certificació, places, enllaç oficial i dades del centre de formació.",
  "**Exportació** de la descripció d'un curs a **PDF** i **DOCX**, i de seleccions múltiples a **CSV** (també PDF/DOCX/JSON des de la CLI i l'API web).",
  "**Donar-se d'alta al curs**: formulari bàsic validat (DNI/NIE amb lletra de control, correu, telèfon, RGPD) que desa una **preinscripció local** i genera una fitxa imprimible en PDF/DOCX.",
  "**Base de dades de centres de formació d'Espanya** (totes les CCAA, Ceuta i Melilla; públics, concertats i privats).",
  "**Actualitzador** de cursos i centres des de la llavor local, feeds JSON/CSV (locals o URL) i adaptadors de millor esforç per a la seu del SEPE i FUNDAE.",
  "**Verificació de dades** (integritat SQLite, claus, centre referenciat, fonts vàlides, famílies).",
  "**Multiplataforma**: Python (Windows/Linux/macOS/Termux), Java 17+ (Swing + CLI), .NET 10 (CLI + WinForms) i Android (Termux i APK).",
  "**Entorn gràfic i de comandament**: GUI Tkinter, GUI web local, menú TUI interactiu i CLI completa.",
  "**Documentació multilingüe** en castellà, anglès, asturià, alemany, andalús, basc, català i gallec, incloses les 26 famílies professionals oficials del SEPE.",
 ],
 "instalacion": "Instal·lació ràpida",
 "inst_python": "Nucli Python (sense dependències externes; Python 3.9+):",
 "inst_java": "Edició Java (JAR executable amb Swing + CLI):",
 "inst_dotnet": "Edició .NET (binaris autònoms a `dist/`):",
 "inst_android": "Android: instal·leu `buscacursos-sepe-android.apk` o executeu `bash apps/android/termux/install-termux.sh` a Termux.",
 "inst_deb": "Linux (Debian/Ubuntu): `sudo dpkg -i dist/buscacursos-sepe_1.0.0_all.deb` i després `buscacursos gui`.",
 "uso": "Ús ràpid",
 "uso_gui": "Interfície gràfica d'escriptori",
 "uso_gui_body": "`buscacursos gui` obre Tkinter (Windows, Linux i macOS). Permet cercar, veure la descripció completa, seleccionar un o diversos cursos, desar PDF/DOCX/CSV, obrir el formulari d'alta i actualitzar/verificar les dades. A Windows també hi ha `.NET WinForms` i `Java Swing`.",
 "uso_web": "Interfície web local",
 "uso_web_body": "`buscacursos web` obre `http://127.0.0.1:8080/` al navegador (útil també a Termux/Android). Sense dependències externes.",
 "uso_cli": "Línia d'ordres i menú interactiu",
 "cmd_buscar": "Cercar cursos (paraules clau, descripció, font, família, província...)",
 "cmd_curso": "Mostrar fitxa i desar descripció en PDF / DOCX / CSV",
 "cmd_exportar": "Selecció múltiple a CSV",
 "cmd_inscribir": "Formulari de preinscripció local",
 "cmd_centros": "Consultar centres de formació",
 "cmd_actualizar": "Actualitzar cursos i centres",
 "cmd_verificar": "Verificar integritat de les dades",
 "cmd_familias": "Llistar les 26 famílies professionals en qualsevol idioma",
 "cmd_interactivo": "Menú TUI interactiu (ideal per a Termux)",
 "tabla_cmd": "Ordre | Descripció",
 "exportacion": "Exportació de fitxes i llistats",
 "exportacion_body": "Cada curs inclou títol, família, especialitat, centre, ubicació, modalitat, hores, preu, certificació, requisits, destinataris, descripció i enllaç oficial. PDF i DOCX es generen amb la biblioteca estàndard (sense `reportlab`, `python-docx` ni `pip`), de manera que funcionen sense connexió i a Termux. El CSV s'entrega amb BOM UTF-8 i separador `;`.",
 "inscripcion": "Sobre «donar-se d'alta al curs»",
 "inscripcion_body": "No existeix una API pública única per matricular-se en qualsevol curs del SEPE: cada convocatòria es gestiona a la seu electrònica del SEPE, al servei d'ocupació autonòmic o al centre privat. Per això l'aplicació implementa una **preinscripció local validada** que desa les dades a l'equip (`data/buscacursos.db`) i genera una fitxa PDF/DOCX imprimible amb les dades del sol·licitant i del curs, a punt per presentar al centre o completar la inscripció oficial. **Les dades mai s'envien automàticament a cap organisme.**",
 "actualizador": "Actualitzador de cursos i centres",
 "actualizador_body": "L'actualitzador empra adaptadors independents (`buscacursos/sources/`): `semilla` (reimporta els JSON inclosos), `json_feed` (JSON o CSV local/URL, proveu `data/feed_ejemplo.json`), `sepe_sede` i `fundae` (consultes de millor esforç; si no retornen files parsejables, avisen sense inventar dades). Tots els canvis queden registrats a la taula `actualizaciones` i es poden simular amb `--dry-run`.",
 "fuentes": "Fonts i veracitat de les dades",
 "fuentes_body": "Els 26 codis i denominacions de les famílies professionals provenen del selector oficial `formulario:familiaProfesionalWrapper:familia` de la seu del Catàleg d'Especialitats Formatives del SEPE. Els enllaços oficials apunten a `sede.sepe.gob.es`, `experienciafundae.es` i als serveis públics d'ocupació autonòmics. El catàleg inclòs (34 cursos i 46 centres) és una **llavor demostrativa i orientativa**: les convocatòries, places i preus canvien periòdicament.",
 "estructura": "Estructura del projecte",
 "plataformas": "Versions disponibles",
 "plataformas_body": "| Plataforma | Tecnologia | Artefacte | GUI / CLI |\n|---|---|---|---|\n| Windows | Python 3.9+ | `bin/buscacursos.bat`, zip | Tkinter + TUI + CLI |\n| Windows | Java 17+ | `dist/buscacursos-java.jar` | Swing + CLI |\n| Windows | .NET 10 | `dist/buscacursos-gui-win-x64.exe`, `dist/buscacursos-cli-win-x64.exe` | WinForms + CLI |\n| Linux | Python 3.9+ | `.deb`, `.rpm`, zip, `bin/buscacursos` | Tkinter + Web + TUI + CLI |\n| Linux | Java 17+ / .NET 10 | `buscacursos-java.jar`, `buscacursos-cli-linux-x64` | Swing / CLI |\n| macOS | Python 3.9+ / Java / .NET | zip, `bin/buscacursos.command`, `buscacursos-cli-osx-*` | Tkinter + Web + CLI |\n| Android (Termux) | Python 3.9+ | `buscacursos-termux-install.sh` | TUI + Web local |\n| Android (APK) | Java + Android SDK 35 | `buscacursos-sepe-android.apk` | WebView fora de línia |\n",
 "idiomas_doc": "Documentació en 8 idiomes",
 "idiomas_doc_body": "README i Guia Didàctica: `README.md`, `GUIA_DIDACTICA.md` i variants `.<lang>.md` (`es`, `en`, `ast`, `de`, `and`, `eu`, `ca`, `gl`). Famílies professionals: `docs/familias_profesionales_<lang>.md` i `docs/familias_profesionales.md`.",
 "licencia": "Llicència: MIT. Consulteu `LICENSE`.",
 "guia_title": "Guia didàctica de BuscaCursos SEPE",
 "guia_intro": "Tutorial pas a pas per aprendre a cercar cursos, interpretar les fitxes, exportar-les, fer una preinscripció local i mantenir actualitzades les dades.",
 "pasos": [
  ("1. Arrencar l'aplicació", "Executeu `bin/buscacursos` (o `python3 -m buscacursos`) i trieu `gui`, `web` o `interactivo`. En la primera execució es crea `data/buscacursos.db` i es carreguen `data/cursos.json` i `data/centros.json`."),
  ("2. Cercar per paraules clau i descripció", "A «Paraules clau» escriviu per exemple `cocina` o `administracion` (s'ignoren els accents i les majúscules). A «Text a la descripció» podeu exigir termes que apareguin a la descripció, requisits o destinataris. Combineu filtres de font, família, província, modalitat, preu màxim i hores mínimes."),
  ("3. Llegir la fitxa completa", "Feu clic en un curs per veure títol, família i codi d'especialitat, centre, ubicació, modalitat, durada, preu, certificació, places, enllaç oficial, descripció, requisits, destinataris i notes del centre."),
  ("4. Desar la descripció en PDF i DOCX", "Seleccioneu un curs i premeu «Desa PDF» o «Desa DOCX». Des de la CLI: `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx`. Obreeu el DOCX amb LibreOffice/Word i comproveu l'estructura."),
  ("5. Exportar diversos cursos a CSV", "Marqueu diversos cursos i premeu «Desa CSV» o utilitzeu `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002,CUR-PRI-001 -o seleccion.csv`. El CSV té BOM UTF-8 i separador `;`."),
  ("6. Donar-se d'alta al curs (preinscripció local)", "Premeu «Donar-se d'alta al curs» i ompliu nom, cognoms, DNI/NIE (es valida la lletra de control), correu, telèfon i consentiment RGPD. Es desa a la base de dades local i s'ofereix descarregar una fitxa PDF/DOCX. **No és una inscripció oficial**: presenteu la fitxa al centre o completeu el tràmit a la seu electrònica."),
  ("7. Consultar centres i actualitzar dades", "A la pestanya «Centres de formació» filtreu per nom, comunitat o tipus. A l'actualitzador proveu `data/feed_ejemplo.json`: s'afegeixen 3 centres i 3 cursos nous sense duplicats; repetiu per comprovar la idempotència. `--dry-run` simula sense modificar la BD."),
  ("8. Verificar integritat i famílies professionals", "Executeu `python3 -m buscacursos verificar` i consulteu `python3 -m buscacursos familias --idioma ca --detallado` o `docs/familias_profesionales_*.md` per estudiar les 26 famílies oficials en 8 idiomes."),
 ],
 "ejercicios": "Exercicis proposats",
 "ejercicios_lista": [
  "Cercau tots els cursos gratuïts d'informàtica (`--familia IFC --gratuito true`) i exporteu-los a CSV.",
  "Cercau cursos la descripció dels quals contingui «prácticas» i la modalitat sigui `presencial`.",
  "Generau la fitxa PDF d'un curs SEPE i la fitxa DOCX d'un curs privat; comparau l'estructura.",
  "Creau una preinscripció local amb un DNI invàlid, observau el missatge i corregiu la lletra.",
  "Executau `actualizar --adaptador json_feed --feed data/feed_ejemplo.json --dry-run` i després sense `--dry-run`; comprovau els comptadors i la idempotència.",
  "Consulteu les 26 famílies en alemany, basc i andalús i relacioneu cada curs de la llavor amb la seva família.",
 ],
 "solucion": "Resolució de problemes",
 "solucion_body": "`No module named tkinter`: instal·leu `python3-tk` o feu servir `buscacursos web` / `interactivo`. `PEP 668`: el nucli no necessita `pip`; executeu sempre `python3 -m buscacursos`. `No s'han trobat cursos`: la cerca exigeix que **totes** les paraules coincideixin; revisau els filtres. `La seu del SEPE no retorna files`: `sepe_sede` és de millor esforç (JSF amb cookies); feu servir `semilla` o un `json_feed`.",
},
"gl": {
 "readme_title": "BuscaCursos SEPE · Gratis · Privados",
 "readme_sub": "Buscador de cursos de formación para o emprego en España: oferta do SEPE, cursos gratuítos e formación privada, con base de datos de centros, exportación de fichas en PDF/DOCX/CSV, preinscrición local e actualizador.",
 "badge": "Datos orientativos · Confirme sempre a convocatoria vixente na fonte oficial",
 "que_es": "Que inclúe",
 "caracteristicas": [
  "**Busca avanzada** por palabras clave, texto da descripción, requisitos, familia profesional, código de especialidade, fonte (SEPE / gratuíto / privado), centro, provincia, comunidade autónoma, modalidade, horas, prezo e certificación, con ordenación e facetas.",
  "**Fichas completas** con descripción, requisitos, destinatarios, certificación, prazas, ligazón oficial e datos do centro de formación.",
  "**Exportación** da descripción dun curso a **PDF** e **DOCX**, e de seleccións múltiples a **CSV** (tamén PDF/DOCX/JSON desde a CLI e a API web).",
  "**Darse de alta no curso**: formulario básico validado (DNI/NIE con letra de control, correo, teléfono, RGPD) que garda unha **preinscrición local** e xera unha ficha imprimible en PDF/DOCX.",
  "**Base de datos de centros de formación de España** (todas as CCAA, Ceuta e Melilla; públicos, concertados e privados).",
  "**Actualizador** de cursos e centros desde a semente local, feeds JSON/CSV (locais ou URL) e adaptadores de mellor esforzo para a sede do SEPE e FUNDAE.",
  "**Verificación de datos** (integridade SQLite, claves, centro referenciado, fontes válidas, familias).",
  "**Multiplataforma**: Python (Windows/Linux/macOS/Termux), Java 17+ (Swing + CLI), .NET 10 (CLI + WinForms) e Android (Termux e APK).",
  "**Contorno gráfico e de comando**: GUI Tkinter, GUI web local, menú TUI interactivo e CLI completa.",
  "**Documentación multilingüe** en español, inglés, bable, alemán, andaluz, euskera, catalán e galego, incluídas as 26 familias profesionais oficiais do SEPE.",
 ],
 "instalacion": "Instalación rápida",
 "inst_python": "Núcleo Python (sen dependencias externas; Python 3.9+):",
 "inst_java": "Edición Java (JAR executable con Swing + CLI):",
 "inst_dotnet": "Edición .NET (binarios autocontidos en `dist/`):",
 "inst_android": "Android: instale `buscacursos-sepe-android.apk` ou execute `bash apps/android/termux/install-termux.sh` en Termux.",
 "inst_deb": "Linux (Debian/Ubuntu): `sudo dpkg -i dist/buscacursos-sepe_1.0.0_all.deb` e logo `buscacursos gui`.",
 "uso": "Uso rápido",
 "uso_gui": "Interface gráfica de escritorio",
 "uso_gui_body": "`buscacursos gui` abre Tkinter (Windows, Linux e macOS). Permite buscar, ver a descripción completa, seleccionar un ou varios cursos, gardar PDF/DOCX/CSV, abrir o formulario de alta e actualizar/verificar os datos. En Windows tamén están `dist/buscacursos-gui-win-x64.exe` (.NET WinForms) e `dist/buscacursos-java.jar` (Java Swing).",
 "uso_web": "Interface web local",
 "uso_web_body": "`buscacursos web` abre `http://127.0.0.1:8080/` no navegador (útil tamén en Termux/Android). Sen dependencias externas.",
 "uso_cli": "Liña de comandos e menú interactivo",
 "cmd_buscar": "Buscar cursos (palabras clave, descripción, fonte, familia, provincia...)",
 "cmd_curso": "Ver ficha e gardar descripción en PDF / DOCX / CSV",
 "cmd_exportar": "Selección múltiple a CSV",
 "cmd_inscribir": "Formulario de preinscrición local",
 "cmd_centros": "Consultar centros de formación",
 "cmd_actualizar": "Actualizar cursos e centros",
 "cmd_verificar": "Verificar integridade dos datos",
 "cmd_familias": "Listar as 26 familias profesionais en calquera idioma",
 "cmd_interactivo": "Menú TUI interactivo (ideal para Termux)",
 "tabla_cmd": "Comando | Descripción",
 "exportacion": "Exportación de fichas e listados",
 "exportacion_body": "Cada curso inclúe título, familia, especialidade, centro, localización, modalidade, horas, prezo, certificación, requisitos, destinatarios, descripción e ligazón oficial. O PDF e o DOCX xéranse coa biblioteca estándar (sen `reportlab`, `python-docx` nin `pip`), polo que funcionan sen conexión e en Termux. O CSV entrégase con BOM UTF-8 e separador `;`.",
 "inscripcion": "Sobre «darse de alta no curso»",
 "inscripcion_body": "Non existe unha API pública única para matricularse en calquera curso do SEPE: cada convocatoria xestiónase na sede electrónica do SEPE, no servizo de emprego autonómico ou no centro privado. Por iso a aplicación implementa unha **preinscrición local validada** que garda os datos no equipo (`data/buscacursos.db`) e xera unha ficha PDF/DOCX imprimible cos datos do solicitante e do curso, lista para presentar no centro ou completar a inscrición oficial. **Os datos nunca se envían automaticamente a ningún organismo.**",
 "actualizador": "Actualizador de cursos e centros",
 "actualizador_body": "O actualizador usa adaptadores independentes (`buscacursos/sources/`): `semilla` (reimporta os ficheiros JSON incluídos), `json_feed` (JSON ou CSV local/URL, probe `data/feed_ejemplo.json`), `sepe_sede` e `fundae` (consultas de mellor esforzo; se non devolven filas parseables, avisan sen inventar datos). Todos os cambios rexístranse na táboa `actualizaciones` e pódense simular con `--dry-run`.",
 "fuentes": "Fontes e veracidade dos datos",
 "fuentes_body": "Os 26 códigos e denominacións das familias profesionais proceden do selector oficial `formulario:familiaProfesionalWrapper:familia` da sede do Catálogo de Especialidades Formativas do SEPE. As ligazóns oficiais apuntan a `sede.sepe.gob.es`, `experienciafundae.es` e aos servizos públicos de emprego autonómicos. O catálogo incluído (34 cursos e 46 centros) é unha **semente demostrativa e orientativa**: as convocatorias, prazas e prezos cambian periodicamente.",
 "estructura": "Estrutura do proxecto",
 "plataformas": "Versións dispoñibles",
 "plataformas_body": "| Plataforma | Tecnoloxía | Artefacto | GUI / CLI |\n|---|---|---|---|\n| Windows | Python 3.9+ | `bin/buscacursos.bat`, zip | Tkinter + TUI + CLI |\n| Windows | Java 17+ | `dist/buscacursos-java.jar` | Swing + CLI |\n| Windows | .NET 10 | `dist/buscacursos-gui-win-x64.exe`, `dist/buscacursos-cli-win-x64.exe` | WinForms + CLI |\n| Linux | Python 3.9+ | `.deb`, `.rpm`, zip, `bin/buscacursos` | Tkinter + Web + TUI + CLI |\n| Linux | Java 17+ / .NET 10 | `buscacursos-java.jar`, `buscacursos-cli-linux-x64` | Swing / CLI |\n| macOS | Python 3.9+ / Java / .NET | zip, `bin/buscacursos.command`, `buscacursos-cli-osx-*` | Tkinter + Web + CLI |\n| Android (Termux) | Python 3.9+ | `buscacursos-termux-install.sh` | TUI + Web local |\n| Android (APK) | Java + Android SDK 35 | `buscacursos-sepe-android.apk` | WebView sen conexión |\n",
 "idiomas_doc": "Documentación en 8 idiomas",
 "idiomas_doc_body": "README e Guía Didáctica: `README.md`, `GUIA_DIDACTICA.md` e variantes `.<idioma>.md` (`es`, `en`, `ast`, `de`, `and`, `eu`, `ca`, `gl`). Familias profesionais: `docs/familias_profesionales_<idioma>.md` e `docs/familias_profesionales.md`.",
 "licencia": "Licenza: MIT. Consulte `LICENSE`.",
 "guia_title": "Guía didáctica de BuscaCursos SEPE",
 "guia_intro": "Tutorial paso a paso para aprender a buscar cursos, interpretar as súas fichas, exportalas, realizar unha preinscrición local e manter actualizados os datos.",
 "pasos": [
  ("1. Arrancar a aplicación", "Execute `bin/buscacursos` (ou `python3 -m buscacursos`) e escolla `gui`, `web` ou `interactivo`. Na primeira execución créase `data/buscacursos.db` e cárganse automaticamente `data/cursos.json` e `data/centros.json`."),
  ("2. Buscar por palabras clave e descripción", "En «Palabras clave» escriba, por exemplo, `cocina` ou `administracion` (ignóranse os acentos e maiúsculas). En «Texto en descripción» pode esixir termos que aparezan na descripción, requisitos ou destinatarios, p. ex. `certificado prácticas`. Combine filtros de fonte, familia, provincia, modalidade, prezo máximo e horas mínimas."),
  ("3. Ler a ficha completa", "Faga clic nun curso para abrir a ficha: título, familia e código de especialidade, centro, localización, modalidade, duración, prezo, certificación, prazas, ligazón oficial, descripción, requisitos, destinatarios e notas do centro."),
  ("4. Gardar a descripción en PDF e DOCX", "Seleccione un curso e pulse «Gardar PDF» ou «Gardar DOCX». Desde a CLI: `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx`. Abra o DOCX con LibreOffice/Word e comprobe que conserva títulos e parágrafos."),
  ("5. Exportar varios cursos a CSV", "Marque a casilla de selección de varios cursos e pulse «Gardar CSV» ou use `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002,CUR-PRI-001 -o seleccion.csv`. O CSV ten BOM UTF-8 e separador `;`."),
  ("6. Darse de alta no curso (preinscrición local)", "Pulse «Darse de alta no curso» e encha nome, apelidos, DNI/NIE (valídase a letra de control), correo, teléfono e consentimento RGPD. Gárdase na base de datos local e ofrece descargar unha ficha PDF/DOCX. **Non é unha inscrición oficial**: presente a ficha no centro ou complete o trámite na sede electrónica."),
  ("7. Consultar centros e actualizar datos", "Na pestaña «Centros de formación» filtre por nome, comunidade autónoma ou tipo. No actualizador probe `data/feed_ejemplo.json`: engádense 3 centros e 3 cursos novos sen duplicados, e repita para comprobar a idempotencia. `--dry-run` simula sen modificar a BD."),
  ("8. Verificar integridade e familias profesionais", "Execute `python3 -m buscacursos verificar` e consulte `python3 -m buscacursos familias --idioma gl --detallado` ou `docs/familias_profesionales_*.md` para estudar as 26 familias oficiais en 8 idiomas."),
 ],
 "ejercicios": "Exercicios propostos",
 "ejercicios_lista": [
  "Busque todos os cursos gratuítos de informática (`--familia IFC --gratuito true`) e expórteos a CSV.",
  "Busque cursos cuxa descripción conteña «prácticas» e cuxa modalidade sexa `presencial`.",
  "Xere a ficha PDF dun curso SEPE e a ficha DOCX dun curso privado; compare a estrutura.",
  "Crear unha preinscrición local cun DNI inválido, observe a mensaxe de validación e corrixa a letra.",
  "Execute `actualizar --adaptador json_feed --feed data/feed_ejemplo.json --dry-run` e despois sen `--dry-run`; comprobe os contadores e a idempotencia.",
  "Consulte as 26 familias en alemán, euskera e asturiano e relacione cada curso da semente coa súa familia.",
 ],
 "solucion": "Solución de problemas",
 "solucion_body": "`No module named tkinter`: instale `python3-tk` ou use `buscacursos web` / `interactivo`. `PEP 668`: o núcleo non precisa `pip`; execute sempre `python3 -m buscacursos`. `Non se atoparon cursos`: as buscas esixen que **todas** as palabras coincidan; revise os filtros. `A sede do SEPE non devolve filas`: `sepe_sede` é de mellor esforzo (JSF con cookies); use `semilla` ou un `json_feed`.",
},
}

COMANDOS = [
 ("inicializar", "cmd_inicializar", None),
]


def readme(lang: str) -> str:
    d = T[lang]
    codigo_py = """```bash
# Desde la raíz del proyecto / From the project root
python3 -m buscacursos inicializar
python3 -m buscacursos verificar
python3 -m buscacursos gui          # GUI Tkinter
python3 -m buscacursos web          # GUI web local en http://127.0.0.1:8080/
python3 -m buscacursos interactivo  # menú TUI (Termux)
```"""
    codigo_java = """```bash
cd apps/java && mvn package
java -Dbuscacursos.raiz="$PWD/../.." -jar target/buscacursos-java.jar gui
java -Dbuscacursos.raiz="$PWD/../.." -jar target/buscacursos-java.jar buscar --q "cocina"
```"""
    codigo_dotnet = """```bash
BUSCACURSOS_RAIZ="$PWD" ./dist/buscacursos-cli-linux-x64 verificar
BUSCACURSOS_RAIZ="$PWD" ./dist/buscacursos-cli-linux-x64 buscar --q "python"
# Windows: dist\\buscacursos-gui-win-x64.exe e dist\\buscacursos-cli-win-x64.exe
```"""
    tabla = "\n".join([
        f"| `python3 -m buscacursos buscar -q \"cocina\" --fuente sepe` | {d['cmd_buscar']} |",
        f"| `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx` | {d['cmd_curso']} |",
        f"| `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002 -o listado.csv` | {d['cmd_exportar']} |",
        f"| `python3 -m buscacursos inscribir --curso CUR-SEPE-001 --interactivo` | {d['cmd_inscribir']} |",
        f"| `python3 -m buscacursos centros --ccaa Andalucía` | {d['cmd_centros']} |",
        f"| `python3 -m buscacursos actualizar --adaptador json_feed --feed data/feed_ejemplo.json` | {d['cmd_actualizar']} |",
        f"| `python3 -m buscacursos verificar` | {d['cmd_verificar']} |",
        f"| `python3 -m buscacursos familias --idioma {lang} --detallado` | {d['cmd_familias']} |",
        f"| `python3 -m buscacursos interactivo` | {d['cmd_interactivo']} |",
    ])
    caract = "\n".join(f"- {x}" for x in d["caracteristicas"])
    enlaces = "\n".join(
        f"- [{NOMBRES[x]}]({'README.md' if x == 'es' else f'README.{x}.md'}) · "
        f"[Guía]({'GUIA_DIDACTICA.md' if x == 'es' else f'GUIA_DIDACTICA.{x}.md'}) · "
        f"[Familias]({'docs/familias_profesionales.md' if x == 'es' else f'docs/familias_profesionales_{x}.md'})"
        for x in IDIOMAS
    )
    return f"""# {d['readme_title']}

> {d['readme_sub']}
>
> ⚠️ {d['badge']}

## {d['que_es']}

{caract}

## {d['instalacion']}

**{d['inst_python']}**
{codigo_py}

**{d['inst_java']}**
{codigo_java}

**{d['inst_dotnet']}**
{codigo_dotnet}

- {d['inst_android']}
- {d['inst_deb']}
- ZIP portátil: `dist/buscacursos-sepe-1.0.0-portable.zip` (inclúe datos, documentación, lanzadores e executables).

## {d['uso']}

### {d['uso_gui']}
{d['uso_gui_body']}

### {d['uso_web']}
{d['uso_web_body']}

### {d['uso_cli']}

{d['tabla_cmd']}
|---|
{tabla}

## {d['exportacion']}
{d['exportacion_body']}

## {d['inscripcion']}
{d['inscripcion_body']}

## {d['actualizador']}
{d['actualizador_body']}

## {d['fuentes']}
{d['fuentes_body']}

## {d['estructura']}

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

## {d['plataformas']}
{d['plataformas_body']}
## {d['idiomas_doc']}
{enlaces}

{d['idiomas_doc_body']}

{d['licencia']}
"""


def guia(lang: str) -> str:
    d = T[lang]
    pasos = "\n\n".join(f"## {titulo}\n\n{texto}" for titulo, texto in d["pasos"])
    ejercicios = "\n".join(f"{i}. {x}" for i, x in enumerate(d["ejercicios_lista"], 1))
    return f"""# {d['guia_title']}

> {d['guia_intro']}

{pasos}

## {d['ejercicios']}

{ejercicios}

## {d['solucion']}

{d['solucion_body']}

---
{d['licencia']}
"""


def main() -> None:
    for lang in IDIOMAS:
        suf = "" if lang == "es" else f".{lang}"
        (RAIZ / f"README{suf}.md").write_text(readme(lang), encoding="utf-8")
        (RAIZ / f"GUIA_DIDACTICA{suf}.md").write_text(guia(lang), encoding="utf-8")
    # Alias solicitados en los idiomas del proyecto
    (RAIZ / "docs" / "README.guide.md").write_text(guia("en"), encoding="utf-8")
    print("Documentación generada en 8 idiomas: README + GUIA_DIDACTICA")


if __name__ == "__main__":
    main()
