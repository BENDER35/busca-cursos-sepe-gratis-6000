# BuscaCursos SEPE Gida Didaktikoa

> **Actualización v1.1.0:** la base de datos se guarda en el directorio del usuario (sin root). Use `buscacursos actualizar --publicos` para actualizar desde proveedores públicos (SEPE/FUNDAE/CCAA/semilla).

> Pausoz pausoko tutoriala ikastaroak bilatu, fitxak irakurri, esportatu, tokiko aurre-inskripzioa egin eta datuak eguneratzeko.

## 1. Aplikazioa abiarazi

Exekutatu `bin/buscacursos` (edo `python3 -m buscacursos`) eta aukeratu `gui`, `web` edo `interactivo`. Lehen exekuzioan `data/buscacursos.db` sortzen da eta `data/cursos.json` zein `data/centros.json` automatikoki kargatzen dira.

## 2. Bilatu gako-hitz eta deskribapenaren arabera

Idatzi adibidez `cocina` edo `administracion` (azentuak eta maiuskulak ez dira kontuan hartzen). «Deskribapeneko testua» eremuan deskribapen, baldintza edo hartzaileetan agertu behar diren hitzak eska ditzakezu. Konbinatu iturri, familia, probintzia, modalitate, gehienezko prezio eta gutxieneko ordu iragazkiak.

## 3. Irakurri fitxa osoa

Egin klik ikastaro batean izenburua, familia eta espezialitate-kodea, zentroa, kokapena, modalitatea, iraupena, prezioa, ziurtagiria, plazak, esteka ofiziala, deskribapena, baldintzak, hartzaileak eta zentroaren oharrak ikusteko.

## 4. Gorde deskribapena PDF eta DOCX formatuan

Hautatu ikastaro bat eta sakatu «Gorde PDF» edo «Gorde DOCX». CLI-tik: `python3 -m buscacursos curso CUR-SEPE-001 --pdf ficha.pdf --docx ficha.docx`. Ireki DOCX LibreOffice/Word-ekin eta egiaztatu egitura.

## 5. Esportatu hainbat ikastaro CSVra

Markatu hainbat ikastaro eta sakatu «Gorde CSV» edo exekutatu `python3 -m buscacursos exportar --ids CUR-SEPE-001,CUR-GRA-002,CUR-PRI-001 -o seleccion.csv`. CSVak UTF-8 BOM eta `;` banatzailea ditu.

## 6. Izena eman ikastaroan (tokiko aurre-inskripzioa)

Sakatu «Izena eman ikastaroan» eta bete izena, abizenak, DNI/NIE (kontrol-letra balidatuta), posta, telefonoa eta RGPD baimena. Tokiko datu-basean gordetzen da eta PDF/DOCX fitxa deskargatzeko aukera ematen du. **Ez da izena-emate ofiziala**: aurkeztu fitxa zentroan edo osatu egoitza elektronikoan.

## 7. Kontsultatu zentroak eta eguneratu datuak

«Zentroak» fitxan iragazi izen, erkidego edo motaren arabera. Probatu `data/feed_ejemplo.json` eguneratzailearekin: 3 zentro eta 3 ikastaro berri gehitzen dira bikoizketarik gabe; errepikatu idempotentzia egiaztatzeko. `--dry-run`-ek simulatzen du.

## 8. Egiaztatu osotasuna eta lanbide-familiak

Exekutatu `python3 -m buscacursos verificar` eta kontsultatu `python3 -m buscacursos familias --idioma eu --detallado` edo `docs/familias_profesionales_*.md` 26 familia ofizialak 8 hizkuntzatan ikasteko.

## Proposatutako ariketak

1. Bilatu doako informatika-ikastaro guztiak (`--familia IFC --gratuito true`) eta esportatu CSVra.
2. Bilatu «prácticas» deskribapena duten eta `presencial` modalitateko ikastaroak.
3. Sortu SEPE ikastaro baten PDF fitxa eta ikastaro pribatu baten DOCX fitxa; alderatu egiturak.
4. Sortu tokiko aurre-inskripzioa DNI oker batekin, ikusi balidazio-mezua eta zuzendu kontrol-letra.
5. Exekutatu `actualizar --adaptador json_feed --feed data/feed_ejemplo.json --dry-run` eta gero gabe; egiaztatu kontagailuak eta idempotentzia.
6. Kontsultatu 26 familiak alemanez, andaluzieraz eta asturieraz eta lotu hazi-ikastaro bakoitza bere familiarekin.

## Arazoen konponbidea

`No module named tkinter`: instalatu `python3-tk` edo erabili `buscacursos web` / `interactivo`. `PEP 668`: nukleoak ez du `pip` behar; exekutatu beti `python3 -m buscacursos`. `Ez da ikastarorik aurkitu`: bilaketak **gako-hitz guztiak** bat etorri behar ditu; berrikusi iragazkiak. `SEPE egoitzak ez du errenkadarik itzultzen`: `sepe_sede` ahalegin-onenekoa da (JSF cookieekin); erabili `semilla` edo `json_feed`.

---
Lizentzia: MIT. Ikusi `LICENSE`.
