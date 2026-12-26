# Guía didáctica de BuscaCursos SEPE

> **Actualización v1.1.0:** la base de datos se guarda en el directorio del usuario (sin root). Use `buscacursos actualizar --publicos` para actualizar desde proveedores públicos (SEPE/FUNDAE/CCAA/semilla).

> Tutorial paso a paso para aprender a buscar cursos, interpretar as súas fichas, exportalas, realizar unha preinscrición local e manter actualizados os datos.

## 1. Arrancar a aplicación

Execute `bin/buscacursos` (ou `python3 -m buscacursos`) e escolla `gui`, `web` ou `interactivo`. Na primeira execución créase `data/buscacursos.db` e cárganse automaticamente `data/cursos.json` e `data/centros.json`.

## 2. Buscar por palabras clave e descripción

En «Palabras clave» escriba, por exemplo, `cocina` ou `administracion` (ignóranse os acentos e maiúsculas). En «Texto en descripción» pode esixir termos que aparezan na descripción, requisitos ou destinatarios, p. ex. `certificado prácticas`. Combine filtros de fonte, familia, provincia, modalidade, prezo máximo e horas mínimas.

## 3. Ler a ficha completa

Faga clic nun curso para abrir a ficha: título, familia e código de especialidade, centro, localización, modalidade, duración, prezo, certificación, prazas, ligazón oficial, descripción, requisitos, destinatarios e notas do centro.

## 4. Gardar a descripción en PDF e DOCX

Seleccione un curso e pulse «Gardar PDF» ou «Gardar DOCX». Desde a CLI: `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx`. Abra o DOCX con LibreOffice/Word e comprobe que conserva títulos e parágrafos.

## 5. Exportar varios cursos a CSV

Marque a casilla de selección de varios cursos e pulse «Gardar CSV» ou use `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002,CUR-PRI-001 -o seleccion.csv`. O CSV ten BOM UTF-8 e separador `;`.

## 6. Darse de alta no curso (preinscrición local)

Pulse «Darse de alta no curso» e encha nome, apelidos, DNI/NIE (valídase a letra de control), correo, teléfono e consentimento RGPD. Gárdase na base de datos local e ofrece descargar unha ficha PDF/DOCX. **Non é unha inscrición oficial**: presente a ficha no centro ou complete o trámite na sede electrónica.

## 7. Consultar centros e actualizar datos

Na pestaña «Centros de formación» filtre por nome, comunidade autónoma ou tipo. No actualizador probe `data/feed_ejemplo.json`: engádense 3 centros e 3 cursos novos sen duplicados, e repita para comprobar a idempotencia. `--dry-run` simula sen modificar a BD.

## 8. Verificar integridade e familias profesionais

Execute `python3 -m buscacursos verificar` e consulte `python3 -m buscacursos familias --idioma gl --detallado` ou `docs/familias_profesionales_*.md` para estudar as 26 familias oficiais en 8 idiomas.

## Exercicios propostos

1. Busque todos os cursos gratuítos de informática (`--familia IFC --gratuito true`) e expórteos a CSV.
2. Busque cursos cuxa descripción conteña «prácticas» e cuxa modalidade sexa `presencial`.
3. Xere a ficha PDF dun curso SEPE e a ficha DOCX dun curso privado; compare a estrutura.
4. Crear unha preinscrición local cun DNI inválido, observe a mensaxe de validación e corrixa a letra.
5. Execute `actualizar --adaptador json_feed --feed data/feed_ejemplo.json --dry-run` e despois sen `--dry-run`; comprobe os contadores e a idempotencia.
6. Consulte as 26 familias en alemán, euskera e asturiano e relacione cada curso da semente coa súa familia.

## Solución de problemas

`No module named tkinter`: instale `python3-tk` ou use `buscacursos web` / `interactivo`. `PEP 668`: o núcleo non precisa `pip`; execute sempre `python3 -m buscacursos`. `Non se atoparon cursos`: as buscas esixen que **todas** as palabras coincidan; revise os filtros. `A sede do SEPE non devolve filas`: `sepe_sede` é de mellor esforzo (JSF con cookies); use `semilla` ou un `json_feed`.

---
Licenza: MIT. Consulte `LICENSE`.
