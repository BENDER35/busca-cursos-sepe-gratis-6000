# Guía didáctica de BuscaCursos SEPE

> **Actualización v1.1.0:** la base de datos se guarda en el directorio del usuario (sin root). Use `buscacursos actualizar --publicos` para actualizar desde proveedores públicos (SEPE/FUNDAE/CCAA/semilla).

> Tutorial pasu a pasu pa aprender a buscar cursos, interpretar les sos fiches, exportales, facer una preinscripción llocal y caltener actualizaos los datos.

## 1. Arrancar l'aplicación

Executa `bin/buscacursos` (o `python3 -m buscacursos`) y elixe `gui` pa la interface gráfica, `web` pa'l navegador o `interactivo` pa'l menú de testu. Na primer execución créase `data/buscacursos.db` y cárguense automáticamente `data/cursos.json` y `data/centros.json`.

## 2. Buscar por pallabres clave y descripción

En «Pallabres clave» escribe, por exemplu, `cocina` o `administracion` (ignórense los acentos y mayúscules). En «Testu en descripción» puedes esixir términos que apaecan na descripción, requisitos o destinatarios, p. ex. `certificado prácticas`. Combina filtros de fonte (`sepe`, `gratuito`, `privado`), familia, provincia, modalidá, preciu máximu y hores mínimes.

## 3. Lleer la ficha completa

Fai clic nun cursu pa abrir la ficha: títulu, familia y códigu d'especialidá, centru, allugamientu, modalidá, duración, preciu, certificación, places, enllaz oficial, descripción, requisitos, destinatarios y notes del centru.

## 4. Guardar la descripción en PDF y DOCX

Selecciona un cursu y pulsa «Guardar PDF» o «Guardar DOCX». Dende la CLI: `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx`. Tamién puedes guardar un cursu en CSV o JSON. Abre'l DOCX con LibreOffice/Word y comprueba que caltién títulos y párrafos.

## 5. Exportar varies cursos a CSV

Marca la casilla de seleición de varies cursos y pulsa «Guardar CSV» (GUI) o usa `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002,CUR-PRI-001 -o seleccion.csv`. El CSV lleva BOM UTF-8 y separador `;`: ábrelu n'Excel o LibreOffice Calc y ordena por preciu o hores.

## 6. Dase d'alta nel cursu (preinscripción llocal)

Pulsa «Dase d'alta nel cursu» y rellena nome, apellidos, DNI/NIE (valídase la lletra de control), corréu, teléfonu y consentimientu RGPD. Guárdase na base de datos llocal y ufre descargar una ficha PDF/DOCX. **Non ye una inscripción oficial**: presenta la ficha nel centru o completa'l trámite na sede electrónica.

## 7. Consultar centros y actualizar datos

Na pestaña «Centros de formación» filtra por nome, comunidá autónoma o tipu. En «Actualizar y verificar» executa l'actualizador: prueba con `data/feed_ejemplo.json` pa ver cómo s'añaden 3 centros y 3 cursos nuevos sin duplicaos, y repite pa comprobar la idempotencia. Usa `--dry-run` pa simular sin modificar la BD.

## 8. Verificar integridá y families profesionales

Executa `python3 -m buscacursos verificar`: comprueba integridá SQLite, IDs únicos, centros referenciaos, fontes válides y campos obligatorios non vacíos. Consulta `python3 -m buscacursos familias --idioma ast --detallado` o `docs/familias_profesionales_*.md` pa estudiar les 26 families oficiales n'8 idiomes.

## Exercicios propuestos

1. Busca tolos cursos gratuitos d'informática (`--familia IFC --gratuito true`) y expórtalos a CSV.
2. Busca cursos cuya descripción contenga «prácticas» y cuya modalidá sía `presencial`.
3. Xenera la ficha PDF d'un cursu SEPE y la ficha DOCX d'un cursu priváu; compara la estructura.
4. Crea una preinscripción llocal con un DNI inválidu y observa'l mensaxe de validación; corrixe la lletra y guárdala.
5. Executa `actualizar --adaptador json_feed --feed data/feed_ejemplo.json --dry-run` y depués ensin `--dry-run`; comprueba los contadores y repite pa verificar idempotencia.
6. Consulta les 26 families n'alemán, euskera y andaluz y rellaciona cada cursu de la semilla cola so familia.

## Solución de problemes

`No module named tkinter`: instala `python3-tk` (Debian/Ubuntu) o usa `buscacursos web` / `buscacursos interactivo`. `PEP 668`: el nucleu nun precisa `pip`; executa siempre `python3 -m buscacursos`. `Non s'atoparon cursos`: les busques esixen que **toes** les pallabres coincidan; comprueba los filtros. `La sede del SEPE nun devuelve files`: l'adaptador `sepe_sede` ye de meyor esfuerzu (JSF con cookies); usa `semilla` o un `json_feed`.

---
Llicencia: MIT. Consulta `LICENSE`.
