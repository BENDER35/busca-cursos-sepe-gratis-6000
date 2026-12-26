# Guía didáctica de BuscaCursos SEPE

> **Actualización v1.1.0:** la base de datos se guarda en el directorio del usuario (sin root). Use `buscacursos actualizar --publicos` para actualizar desde proveedores públicos (SEPE/FUNDAE/CCAA/semilla).

> Tutorial paso a paso para aprender a buscar cursos, interpretar sus fichas, exportarlas, realizar una preinscripción local y mantener actualizados los datos.

## 1. Arrancar la aplicación

Ejecute `bin/buscacursos` (o `python3 -m buscacursos`) y elija `gui` para la interfaz gráfica, `web` para el navegador o `interactivo` para el menú de texto. En la primera ejecución se crea `data/buscacursos.db` y se cargan automáticamente los ficheros semilla `data/cursos.json` y `data/centros.json`.

## 2. Buscar por palabras clave y descripción

En el campo «Palabras clave» escriba, por ejemplo, `cocina` o `administracion` (los acentos y mayúsculas se ignoran). En «Texto en descripción» puede exigir términos que aparezcan en la descripción, requisitos o destinatarios, p. ej. `certificado prácticas`. Combine filtros de fuente (`sepe`, `gratuito`, `privado`), familia, provincia, modalidad, precio máximo y horas mínimas.

## 3. Leer la ficha completa

Haga clic en un curso (o doble clic en la tabla Java) para abrir la ficha: título, familia y código de especialidad, centro de formación, ubicación, modalidad, duración, precio, certificación, plazas, enlace oficial, descripción, requisitos, destinatarios y notas del centro.

## 4. Guardar la descripción en PDF y DOCX

Seleccione un curso y pulse «Guardar PDF» o «Guardar DOCX». Desde la CLI: `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx`. También puede guardar un único curso en CSV o JSON. Abra el DOCX con LibreOffice/Word y compruebe que conserva títulos y párrafos.

## 5. Exportar varios cursos a CSV

Marque la casilla de selección de varios cursos y pulse «Guardar CSV» (GUI) o use `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002,CUR-PRI-001 -o seleccion.csv`. El CSV incluye BOM UTF-8 y separador `;`: ábralo en Excel o LibreOffice Calc y ordene por precio u horas.

## 6. Darse de alta en el curso (preinscripción local)

Pulse «Darse de alta en el curso» y rellene nombre, apellidos, DNI/NIE (se valida la letra de control), email, teléfono y consentimiento RGPD. Se guarda en la base de datos local y se ofrece descargar una ficha PDF/DOCX. **No es una inscripción oficial**: presente la ficha en el centro o complete el trámite en la sede electrónica del SEPE o del servicio autonómico correspondiente.

## 7. Consultar centros y actualizar datos

En la pestaña «Centros de formación» filtre por nombre, comunidad autónoma o tipo. En «Actualizar y verificar» ejecute el actualizador: pruebe con `data/feed_ejemplo.json` para ver cómo se añaden 3 centros y 3 cursos nuevos sin duplicados, y repita la actualización para comprobar que es idempotente. Use `--dry-run` para simular sin modificar la BD.

## 8. Verificar la integridad y las familias profesionales

Ejecute `python3 -m buscacursos verificar`: comprueba integridad SQLite, IDs únicos, centros referenciados, fuentes válidas y ausencia de campos obligatorios vacíos. Consulte `python3 -m buscacursos familias --idioma eu --detallado` o los ficheros `docs/familias_profesionales_*.md` para estudiar las 26 familias oficiales en 8 idiomas.

## Ejercicios propuestos

1. Busque todos los cursos gratuitos de informática (`--familia IFC --gratuito true`) y expórtelos a CSV.
2. Busque cursos cuya descripción contenga «prácticas» y cuya modalidad sea `presencial`.
3. Genere la ficha PDF de un curso SEPE y la ficha DOCX de un curso privado; compare la estructura.
4. Cree una preinscripción local con un DNI inválido y observe el mensaje de validación; corrija la letra y guárdela.
5. Ejecute `actualizar --adaptador json_feed --feed data/feed_ejemplo.json --dry-run` y después sin `--dry-run`; compruebe los contadores y vuelva a ejecutar para verificar idempotencia.
6. Consulte las 26 familias en alemán, euskera y andaluz y relacione cada curso de la semilla con su familia.

## Solución de problemas

`No module named tkinter`: instale `python3-tk` (Debian/Ubuntu) o use `buscacursos web` / `buscacursos interactivo`. `PEP 668 externally managed`: el núcleo no necesita `pip`; ejecute siempre con `python3 -m buscacursos`. `No se encontraron cursos`: recuerde que las búsquedas exigen que **todas** las palabras coincidezcan y que no distinguer acentos ni mayúsculas, pero sí minúsculas en los términos; pruebe a quitar filtros. `La sede del SEPE no devuelve filas`: el adaptador `sepe_sede` es de mejor esfuerzo (JSF con cookies); use `semilla` o un `json_feed` para datos verificables.

---
Licencia: MIT. Consulte `LICENSE`.
