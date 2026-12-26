# Guía didáctica de BuscaCursos SEPE

> **Actualización v1.1.0:** la base de datos se guarda en el directorio del usuario (sin root). Use `buscacursos actualizar --publicos` para actualizar desde proveedores públicos (SEPE/FUNDAE/CCAA/semilla).

> Tutorial pasu a pasu pa aprender a buscar cursos, interpretar las fichas, exportalas, fazer una preinscripción local y mantener actualizaos los datos.

## 1. Arrancar l'aplicación

Executa `bin/buscacursos` (o `python3 -m buscacursos`) y elixe `gui`, `web` o `interactivo`. Na primera execución créase `data/buscacursos.db` y cárguense `data/cursos.json` y `data/centros.json`.

## 2. Buscar por palabras clave y descripción

En «Palabras clave» escribe `cocina` o `administracion` (sin acentos ni mayúsculas). En «Texto en descripción» exige términos de la descripción, requisitos o destinatarios, p. ex. `certificado prácticas`. Combina filtros de fuente, familia, provincia, modalidá, preciu máximu y hores mínimas.

## 3. Lleer la ficha completa

Fai clic nun cursu pa ver títulu, familia y códigu d'especialidá, centru, ubicación, modalidá, duración, preciu, certificación, plazas, enllaz oficial, descripción, requisitos, destinatarios y notes del centru.

## 4. Guardar la descripción en PDF y DOCX

Selecciona un cursu y pulsa «Guardar PDF» o «Guardar DOCX». Dende la CLI: `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx`. Abre'l DOCX con LibreOffice/Word y comprueba los títulos y párrafos.

## 5. Exportar varies cursos a CSV

Marca varies cursos y pulsa «Guardar CSV» o usa `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002,CUR-PRI-001 -o seleccion.csv`. El CSV lleva BOM UTF-8 y separador `;`.

## 6. Darse d'alta nel cursu (preinscripción local)

Pulsa «Darse d'alta nel cursu» y rellena nome, apellidos, DNI/NIE (valídase la lletra), correu, teléfono y consentimientu RGPD. Guárdase localmente y ofrez descargar una ficha PDF/DOCX. **No ye una inscripción oficial**: presenta la ficha nel centru o completa'l trámite na sede oficial.

## 7. Consultar centros y actualizar datos

Na pestaña «Centros» filtra por nome, CCAA o tipu. En «Actualizar» prueba `data/feed_ejemplo.json` pa ver cómo s'añaden 3 centros y 3 cursos nuevos sin duplicaos, y repite pa comprobar la idempotencia. Usa `--dry-run` pa simular.

## 8. Verificar integridá y families profesionales

Executa `python3 -m buscacursos verificar` y consulta `python3 -m buscacursos familias --idioma and --detallado` o `docs/familias_profesionales_*.md` pa estudiar las 26 families n'8 idiomas.

## Ejercicios propuestos

1. Busca tolos cursos gratis d'informática (`--familia IFC --gratuito true`) y expórtalos a CSV.
2. Busca cursos cuya descripción contenga «prácticas» y modalidá `presencial`.
3. Xenera la ficha PDF d'un cursu SEPE y la DOCX d'un cursu priváu y compara la estructura.
4. Crea una preinscripción local con DNI inválidu, observa l'error, corrixe la lletra y guárdala.
5. Executa `actualizar --adaptador json_feed --feed data/feed_ejemplo.json --dry-run` y depués ensin `--dry-run`; repite pa verificar idempotencia.
6. Consulta las 26 families en alemán, euskera y asturianu y rellaciona cada cursu cola so familia.

## Solución de problemes

`No module named tkinter`: instala `python3-tk` o usa `buscacursos web` / `interactivo`. `PEP 668`: el núcleu nun necesita `pip`; executa siempre `python3 -m buscacursos`. `No s'atoparon cursos`: les busques esixen que **toes** las pallabres coincidan; revisa los filtros. `La sede del SEPE no devuelve filas`: `sepe_sede` ye de meyor esfuerzu; usa `semilla` o un `json_feed`.

---
Licencia: MIT. Consulta `LICENSE`.
