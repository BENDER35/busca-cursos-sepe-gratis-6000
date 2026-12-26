# Guia didàctica de BuscaCursos SEPE

> **Actualización v1.1.0:** la base de datos se guarda en el directorio del usuario (sin root). Use `buscacursos actualizar --publicos` para actualizar desde proveedores públicos (SEPE/FUNDAE/CCAA/semilla).

> Tutorial pas a pas per aprendre a cercar cursos, interpretar les fitxes, exportar-les, fer una preinscripció local i mantenir actualitzades les dades.

## 1. Arrencar l'aplicació

Executeu `bin/buscacursos` (o `python3 -m buscacursos`) i trieu `gui`, `web` o `interactivo`. En la primera execució es crea `data/buscacursos.db` i es carreguen `data/cursos.json` i `data/centros.json`.

## 2. Cercar per paraules clau i descripció

A «Paraules clau» escriviu per exemple `cocina` o `administracion` (s'ignoren els accents i les majúscules). A «Text a la descripció» podeu exigir termes que apareguin a la descripció, requisits o destinataris. Combineu filtres de font, família, província, modalitat, preu màxim i hores mínimes.

## 3. Llegir la fitxa completa

Feu clic en un curs per veure títol, família i codi d'especialitat, centre, ubicació, modalitat, durada, preu, certificació, places, enllaç oficial, descripció, requisits, destinataris i notes del centre.

## 4. Desar la descripció en PDF i DOCX

Seleccioneu un curs i premeu «Desa PDF» o «Desa DOCX». Des de la CLI: `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx`. Obreeu el DOCX amb LibreOffice/Word i comproveu l'estructura.

## 5. Exportar diversos cursos a CSV

Marqueu diversos cursos i premeu «Desa CSV» o utilitzeu `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002,CUR-PRI-001 -o seleccion.csv`. El CSV té BOM UTF-8 i separador `;`.

## 6. Donar-se d'alta al curs (preinscripció local)

Premeu «Donar-se d'alta al curs» i ompliu nom, cognoms, DNI/NIE (es valida la lletra de control), correu, telèfon i consentiment RGPD. Es desa a la base de dades local i s'ofereix descarregar una fitxa PDF/DOCX. **No és una inscripció oficial**: presenteu la fitxa al centre o completeu el tràmit a la seu electrònica.

## 7. Consultar centres i actualitzar dades

A la pestanya «Centres de formació» filtreu per nom, comunitat o tipus. A l'actualitzador proveu `data/feed_ejemplo.json`: s'afegeixen 3 centres i 3 cursos nous sense duplicats; repetiu per comprovar la idempotència. `--dry-run` simula sense modificar la BD.

## 8. Verificar integritat i famílies professionals

Executeu `python3 -m buscacursos verificar` i consulteu `python3 -m buscacursos familias --idioma ca --detallado` o `docs/familias_profesionales_*.md` per estudiar les 26 famílies oficials en 8 idiomes.

## Exercicis proposats

1. Cercau tots els cursos gratuïts d'informàtica (`--familia IFC --gratuito true`) i exporteu-los a CSV.
2. Cercau cursos la descripció dels quals contingui «prácticas» i la modalitat sigui `presencial`.
3. Generau la fitxa PDF d'un curs SEPE i la fitxa DOCX d'un curs privat; comparau l'estructura.
4. Creau una preinscripció local amb un DNI invàlid, observau el missatge i corregiu la lletra.
5. Executau `actualizar --adaptador json_feed --feed data/feed_ejemplo.json --dry-run` i després sense `--dry-run`; comprovau els comptadors i la idempotència.
6. Consulteu les 26 famílies en alemany, basc i andalús i relacioneu cada curs de la llavor amb la seva família.

## Resolució de problemes

`No module named tkinter`: instal·leu `python3-tk` o feu servir `buscacursos web` / `interactivo`. `PEP 668`: el nucli no necessita `pip`; executeu sempre `python3 -m buscacursos`. `No s'han trobat cursos`: la cerca exigeix que **totes** les paraules coincideixin; revisau els filtres. `La seu del SEPE no retorna files`: `sepe_sede` és de millor esforç (JSF amb cookies); feu servir `semilla` o un `json_feed`.

---
Llicència: MIT. Consulteu `LICENSE`.
