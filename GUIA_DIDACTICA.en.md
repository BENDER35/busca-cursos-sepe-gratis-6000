# BuscaCursos SEPE Teaching Guide

> **v1.1.0 update:** the database is stored in the user directory (no root required). Use `buscacursos actualizar --publicos` to update from public providers (SEPE/FUNDAE/CCAA/seed).

> Step-by-step tutorial to learn how to search courses, read their sheets, export them, create a local pre-enrolment and keep data up to date.

## 1. Start the application

Run `bin/buscacursos` (or `python3 -m buscacursos`) and choose `gui` for the graphical interface, `web` for the browser or `interactivo` for the text menu. On first run `data/buscacursos.db` is created and `data/cursos.json` and `data/centros.json` are loaded automatically.

## 2. Search by keywords and description

Type `cooking` or `administracion` in 'Keywords' (accents and case are ignored). Use 'Text in description' to require words appearing in the description, requirements or audience, e.g. `certificado prácticas`. Combine source filters (`sepe`, `gratuito`, `privado`), family, province, mode, maximum price and minimum hours.

## 3. Read the full sheet

Click a course (or double-click a row in the Java table) to open its sheet: title, family and specialisation code, training centre, location, mode, duration, price, certification, places, official link, description, requirements, audience and centre notes.

## 4. Save the description as PDF and DOCX

Select one course and click 'Save PDF' or 'Save DOCX'. From the CLI: `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx`. A single course can also be saved as CSV or JSON. Open the DOCX in LibreOffice/Word and check headings and paragraphs.

## 5. Export several courses to CSV

Tick the checkboxes of several courses and click 'Save CSV' (GUI) or run `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002,CUR-PRI-001 -o seleccion.csv`. The CSV has a UTF-8 BOM and `;` separator: open it in Excel or LibreOffice Calc and sort by price or hours.

## 6. Sign up for a course (local pre-enrolment)

Click 'Sign up for a course' and fill in name, surnames, DNI/NIE (check digit validated), email, phone and GDPR consent. It is saved to the local database and offers a downloadable PDF/DOCX sheet. **This is not an official enrolment**: hand the sheet to the centre or complete the process on the SEPE e-office or the regional service.

## 7. Browse centres and update data

In the 'Training centres' tab filter by name, autonomous community or type. In 'Update & verify' run the updater: try `data/feed_ejemplo.json` to see 3 new centres and 3 new courses added without duplicates, then run again to confirm idempotence. Use `--dry-run` to simulate without modifying the DB.

## 8. Verify integrity and professional families

Run `python3 -m buscacursos verificar`: checks SQLite integrity, unique IDs, referenced centres, valid sources and non-empty mandatory fields. Run `python3 -m buscacursos familias --idioma eu --detallado` or read `docs/familias_profesionales_*.md` to study the 26 official families in 8 languages.

## Suggested exercises

1. Find all free IT courses (`--familia IFC --gratuito true`) and export them to CSV.
2. Find courses whose description contains 'prácticas' and whose mode is `presencial`.
3. Generate the PDF sheet of a SEPE course and the DOCX sheet of a private course; compare their structure.
4. Create a local pre-enrolment with an invalid DNI to see the validation message; fix the check letter and save it.
5. Run `actualizar --adaptador json_feed --feed data/feed_ejemplo.json --dry-run` and then without `--dry-run`; check counters and rerun to verify idempotence.
6. List the 26 families in German, Basque and Andalusian and match each seed course to its family.

## Troubleshooting

`No module named tkinter`: install `python3-tk` (Debian/Ubuntu) or use `buscacursos web` / `buscacursos interactivo`. `PEP 668 externally managed`: the core needs no `pip`; always run `python3 -m buscacursos`. `No courses found`: searches require **all** keywords to match; accents and case are ignored, but check your filters. `SEPE e-office returns no rows`: `sepe_sede` is best-effort (JSF with cookies); use `semilla` or a `json_feed` for verifiable data.

---
License: MIT. See `LICENSE`.
