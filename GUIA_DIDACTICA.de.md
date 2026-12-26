# Lernleitfaden zu BuscaCursos SEPE

> **Actualización v1.1.0:** la base de datos se guarda en el directorio del usuario (sin root). Use `buscacursos actualizar --publicos` para actualizar desde proveedores públicos (SEPE/FUNDAE/CCAA/semilla).

> Schritt-für-Schritt-Anleitung zum Suchen von Kursen, Lesen der Kursblätter, Exportieren, Erstellen einer lokalen Voranmeldung und Aktualisieren der Daten.

## 1. Anwendung starten

Führen Sie `bin/buscacursos` (oder `python3 -m buscacursos`) aus und wählen Sie `gui` für die Grafikoberfläche, `web` für den Browser oder `interactivo` für das Textmenü. Beim ersten Start wird `data/buscacursos.db` angelegt und die Dateien `data/cursos.json` und `data/centros.json` geladen.

## 2. Nach Stichwörtern und Beschreibung suchen

Geben Sie z. B. `cocina` oder `administracion` ein (Akzente und Groß-/Kleinschreibung werden ignoriert). Im Feld „Beschreibungstext“ können Sie Begriffe verlangen, die in Beschreibung, Voraussetzungen oder Zielgruppe vorkommen. Kombinieren Sie Quellen-, Familien-, Provinz-, Modus-, Preis- und Stundenfilter.

## 3. Vollständiges Kursblatt lesen

Klicken Sie auf einen Kurs, um Titel, Familie und Fachcode, Zentrum, Standort, Modus, Dauer, Preis, Zertifikat, Plätze, offiziellen Link, Beschreibung, Voraussetzungen, Zielgruppe und Zentrumsnotizen zu sehen.

## 4. Beschreibung als PDF und DOCX speichern

Wählen Sie einen Kurs und klicken Sie auf „PDF speichern“ oder „DOCX speichern“. Über die CLI: `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx`. Öffnen Sie das DOCX in LibreOffice/Word.

## 5. Mehrere Kurse als CSV exportieren

Markieren Sie mehrere Kurse und klicken Sie auf „CSV speichern“ oder nutzen Sie `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002,CUR-PRI-001 -o seleccion.csv`. Die CSV hat UTF-8-BOM und `;` als Trennzeichen.

## 6. Kursanmeldung (lokale Voranmeldung)

Klicken Sie auf „Am Kurs anmelden“ und füllen Sie Name, DNI/NIE (Prüfbuchstabe wird validiert), E-Mail, Telefon und DSGVO-Zustimmung aus. Die Daten werden lokal gespeichert und ein PDF/DOCX-Blatt angeboten. **Dies ist keine offizielle Anmeldung**: reichen Sie das Blatt beim Zentrum ein oder schließen Sie das Verfahren im offiziellen Portal ab.

## 7. Zentren durchsuchen und Daten aktualisieren

Filtern Sie im Reiter „Bildungszentren“ nach Name, Gemeinschaft oder Typ. Testen Sie im Aktualisierer `data/feed_ejemplo.json`: 3 neue Zentren und 3 neue Kurse werden ohne Duplikate hinzugefügt; eine Wiederholung bestätigt die Idempotenz. Mit `--dry-run` simulieren Sie ohne Änderung.

## 8. Integrität und Berufsfamilien prüfen

Führen Sie `python3 -m buscacursos verificar` aus und konsultieren Sie `python3 -m buscacursos familias --idioma de --detallado` sowie `docs/familias_profesionales_*.md` für die 26 offiziellen Familien in 8 Sprachen.

## Übungsaufgaben

1. Finden Sie alle kostenlosen IT-Kurse (`--familia IFC --gratuito true`) und exportieren Sie sie als CSV.
2. Suchen Sie Kurse, deren Beschreibung „prácticas“ enthält und die `presencial` sind.
3. Erzeugen Sie das PDF-Blatt eines SEPE-Kurses und das DOCX-Blatt eines Privatkurses; vergleichen Sie die Struktur.
4. Erstellen Sie eine lokale Voranmeldung mit ungültigem DNI, prüfen Sie die Fehlermeldung und korrigieren Sie den Prüfbuchstaben.
5. Führen Sie `actualizar --adaptador json_feed --feed data/feed_ejemplo.json --dry-run` und anschließend ohne `--dry-run` aus; prüfen Sie die Zähler und die Idempotenz.
6. Sehen Sie sich die 26 Familien auf Deutsch, Baskisch und Andalusisch an und ordnen Sie jeden Seed-Kurs seiner Familie zu.

## Fehlerbehebung

`No module named tkinter`: installieren Sie `python3-tk` oder nutzen Sie `buscacursos web` / `interactivo`. `PEP 668`: der Kern benötigt kein `pip`; starten Sie stets mit `python3 -m buscacursos`. `Keine Kurse gefunden`: alle Suchbegriffe müssen vorkommen; prüfen Sie die Filter. `SEPE-Portal liefert keine Zeilen`: `sepe_sede` arbeitet nach Best-Effort (JSF mit Cookies); nutzen Sie `semilla` oder einen `json_feed`.

---
Lizenz: MIT. Siehe `LICENSE`.
