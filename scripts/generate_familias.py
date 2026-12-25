#!/usr/bin/env python3
"""Genera data/familias.json y docs/familias_profesionales_<idioma>.md.

Fuente de los códigos y nombres oficiales: Catálogo de Especialidades Formativas
del SEPE (https://sede.sepe.gob.es/FOET_CATALOGO_EEFF_SEDE/flows/main).
Idiomas: español (es), inglés (en), bable/asturiano (ast), alemán (de),
andaluz (and), euskera (eu), catalán (ca) y gallego (gl).
"""

from __future__ import annotations

import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DATA = RAIZ / "data"
DOCS = RAIZ / "docs"

IDIOMAS = ["es", "en", "ast", "de", "and", "eu", "ca", "gl"]
NOMBRES_IDIOMA = {
    "es": "Español", "en": "English", "ast": "Bable / Asturianu",
    "de": "Deutsch", "and": "Andaluz", "eu": "Euskera",
    "ca": "Català", "gl": "Galego",
}
PLANTILLAS = {
    "es": ("Familia profesional del Catálogo de Especialidades Formativas del SEPE dedicada a {d}. "
           "Agrupa especialidades para la cualificación, la formación continua y la reconversión profesional, "
           "con salidas laborales en el tejido productivo español."),
    "en": ("Professional family in the SEPE Catalogue of Training Specialisations covering {d}. "
           "It brings together training pathways for vocational qualification, continuing education "
           "and reskilling, with career opportunities in the Spanish labour market."),
    "ast": ("Familia profesional del Catálogu d'Especialidaes Formatives del SEPE dedicada a {d}. "
            "Axunta especialidaes pa la cualificación, la formación continua y la reconversión profesional, "
            "con salíes llaborales nel texíu productivu asturianu y español."),
    "de": ("Berufsfamilie im Katalog der Ausbildungsfachrichtungen des SEPE für {d}. "
           "Sie bündelt Ausbildungsgänge für die berufliche Qualifizierung, Weiterbildung "
           "und Umschulung mit Perspektiven auf dem spanischen Arbeitsmarkt."),
    "and": ("Familia profesional del Catálogo d'Especialidaes Formativas del SEPE dedicá a {d}. "
            "Junta especialidaes pa la cualificación, la formación continua y la reconversión profesional, "
            "con salidas laborales en el texíu productivo andaluz y español."),
    "eu": ("SEPEren Prestakuntza Espezialitateen Katalogoko lanbide-familia, {d} jorratzen duena. "
           "Lanbide-kualifikaziorako, etengabeko prestakuntzarako eta birgaitze profesionalerako "
           "espezialitateak biltzen ditu, Espainiako lan-merkatuan aukerak eskainiz."),
    "ca": ("Família professional del Catàleg d'Especialitats Formatives del SEPE dedicada a {d}. "
           "Agrupa especialitats per a la qualificació, la formació contínua i la reconversió professional, "
           "amb sortides laborals al teixit productiu català i espanyol."),
    "gl": ("Familia profesional do Catálogo de Especialidades Formativas do SEPE dedicada a {d}. "
           "Agrupa especialidades para a cualificación, a formación continua e a reconversión profesional, "
           "con saídas laborais no tecido produtivo galego e español."),
}

TITULOS = {
    "es": ("Familias profesionales del Catálogo de Especialidades Formativas del SEPE",
           "Guía detallada de las 26 familias profesionales, con códigos oficiales, denominaciones y ejemplos de especialidades formativas."),
    "en": ("Professional Families of the SEPE Catalogue of Training Specialisations",
           "Detailed guide to the 26 professional families, with official codes, names and examples of training specialisations."),
    "ast": ("Families profesionales del Catálogu d'Especialidaes Formatives del SEPE",
            "Guía detallada de les 26 families profesionales, con códigos oficiales, denominaciones y exemplos d'especialidaes formatives."),
    "de": ("Berufsfamilien im Katalog der Ausbildungsfachrichtungen des SEPE",
           "Ausführlicher Leitfaden zu den 26 Berufsfamilien mit amtlichen Codes, Bezeichnungen und Beispielen für Ausbildungsfachrichtungen."),
    "and": ("Familias profesionales del Catálogo d'Especialidaes Formativas del SEPE",
            "Guía detallá de las 26 familias profesionales, con códigos oficiales, denominaciones y ejemplos d'especialidaes formativas."),
    "eu": ("SEPEren Prestakuntza Espezialitateen Katalogoko Lanbide-Familiak",
           "26 lanbide-familien gida zehatza, kode ofizialekin, izenekin eta prestakuntza-espezialitateen adibideekin."),
    "ca": ("Famílies professionals del Catàleg d'Especialitats Formatives del SEPE",
           "Guia detallada de les 26 famílies professionals, amb codis oficials, denominacions i exemples d'especialitats formatives."),
    "gl": ("Familias profesionais do Catálogo de Especialidades Formativas do SEPE",
           "Guía detallada das 26 familias profesionais, con códigos oficiais, denominacións e exemplos de especialidades formativas."),
}

# n = nombre de la familia; d = sintagma nominal que completa "dedicada a ..." / "für ..."
FAMILIAS = [
    {"codigo": "AFD", "ejemplos": ["AFD041PO", "AFD042PO"],
     "n": {"es": "Actividades Físicas y Deportivas", "en": "Physical and Sports Activities",
           "ast": "Actividaes Físiques y Deportives", "de": "Körperliche und sportliche Aktivitäten",
           "and": "Actividaes Físicas y Deportivas", "eu": "Jarduera Fisikoak eta Kirolak",
           "ca": "Activitats Físiques i Esportives", "gl": "Actividades Físicas e Deportivas"},
     "d": {"es": "las actividades físicas, el deporte y la animación sociodeportiva",
           "en": "physical activity, sport and socio-sports animation",
           "ast": "les actividaes físiques, el deporte y l'animación sociodeportiva",
           "de": "Sport, Bewegung und soziosportliche Animation",
           "and": "las actividaes físicas, el deporte y la animación sociodeportiva",
           "eu": "jarduera fisikoa, kirola eta kirol-animazio soziala",
           "ca": "les activitats físiques, l'esport i l'animació socioesportiva",
           "gl": "as actividades físicas, o deporte e a animación sociodeportiva"}},

    {"codigo": "ADG", "ejemplos": ["ADGD037PO", "ADGG020PO", "ADGD030PO"],
     "n": {"es": "Administración y Gestión", "en": "Administration and Management",
           "ast": "Alministración y Xestión", "de": "Verwaltung und Management",
           "and": "Administración y Xestión", "eu": "Administrazioa eta Kudeaketa",
           "ca": "Administració i Gestió", "gl": "Administración e Xestión"},
     "d": {"es": "la administración de empresas, la gestión documental y los procesos de oficina",
           "en": "business administration, document management and office processes",
           "ast": "l'alministración d'empreses, la xestión documental y los procesos d'oficina",
           "de": "Unternehmensverwaltung, Dokumentenmanagement und Büroprozesse",
           "and": "la administración d'empresas, la xestión documental y los procesos d'oficina",
           "eu": "enpresen administrazioa, dokumentuen kudeaketa eta bulegoko prozesuak",
           "ca": "l'administració d'empreses, la gestió documental i els processos d'oficina",
           "gl": "a administración de empresas, a xestión documental e os procesos de oficina"}},

    {"codigo": "AGA", "ejemplos": ["AGAJ010PO", "AGAD020PO"],
     "n": {"es": "Agraria", "en": "Agriculture",
           "ast": "Agraria", "de": "Landwirtschaft",
           "and": "Agraria", "eu": "Nekazaritza",
           "ca": "Agrària", "gl": "Agraria"},
     "d": {"es": "la producción agrícola, la ganadería y la gestión sostenible del medio rural",
           "en": "crop production, livestock farming and sustainable rural land management",
           "ast": "la producción agrícola, la ganadería y la xestión sostenible del mediu rural",
           "de": "Ackerbau, Tierhaltung und nachhaltige Bewirtschaftung ländlicher Flächen",
           "and": "la producción agrícola, la ganadería y la xestión sostenible del mediu rural",
           "eu": "nekazaritza-ekoizpena, abeltzaintza eta landa-ingurunearen kudeaketa jasangarria",
           "ca": "la producció agrària, la ramaderia i la gestió sostenible del medi rural",
           "gl": "a produción agrícola, a gandería e a xestión sustentable do medio rural"}},

    {"codigo": "ARG", "ejemplos": ["ARGD010PO"],
     "n": {"es": "Artes Gráficas", "en": "Graphic Arts",
           "ast": "Artes Gráfiques", "de": "Grafische Künste",
           "and": "Artes Gráficas", "eu": "Arte Grafikoak",
           "ca": "Arts Gràfiques", "gl": "Artes Gráficas"},
     "d": {"es": "la impresión, la preimpresión, el diseño editorial y las artes de la comunicación visual",
           "en": "printing, prepress, editorial design and visual communication crafts",
           "ast": "la impresión, la prepresión, el diseñu editorial y les artes de comunicación visual",
           "de": "Druck, Vorstufe, Editorialdesign und visuelle Kommunikation",
           "and": "la impresión, la prepresión, el diseño editorial y las artes de la comunicación visual",
           "eu": "inprimaketa, aurre-inprimaketa, argitalpen-diseinua eta komunikazio bisualaren arteak",
           "ca": "la impressió, la preimpressió, el disseny editorial i les arts de la comunicació visual",
           "gl": "a impresión, a preimpresión, o deseño editorial e as artes da comunicación visual"}},

    {"codigo": "ART", "ejemplos": ["ARTD010PO"],
     "n": {"es": "Artes y Artesanías", "en": "Arts and Crafts",
           "ast": "Artes y Artesaníes", "de": "Kunst und Handwerk",
           "and": "Artes y Artesanías", "eu": "Arteak eta Eskulanak",
           "ca": "Arts i Artesanies", "gl": "Artes e Artesanías"},
     "d": {"es": "la creación artística, el diseño y las técnicas artesanales tradicionales",
           "en": "artistic creation, design and traditional craft techniques",
           "ast": "la creación artística, el diseñu y les téuniques artesanales tradicionales",
           "de": "künstlerisches Schaffen, Design und traditionelle Handwerkstechniken",
           "and": "la creación artística, el diseño y las técnicas artesanales tradicionales",
           "eu": "sormen artistikoa, diseinua eta eskulan-teknika tradizionalak",
           "ca": "la creació artística, el disseny i les tècniques artesanals tradicionals",
           "gl": "a creación artística, o deseño e as técnicas artesanais tradicionais"}},

    {"codigo": "COM", "ejemplos": ["COMD011PO", "COML010PO"],
     "n": {"es": "Comercio y Marketing", "en": "Commerce and Marketing",
           "ast": "Comerciu y Marketing", "de": "Handel und Marketing",
           "and": "Comercio y Marketing", "eu": "Merkataritza eta Marketinga",
           "ca": "Comerç i Màrqueting", "gl": "Comercio e Marketing"},
     "d": {"es": "la venta, la atención al cliente, la logística comercial y el marketing digital",
           "en": "sales, customer service, commercial logistics and digital marketing",
           "ast": "la venta, l'atención al cliente, la loxística comercial y el marketing dixital",
           "de": "Verkauf, Kundenbetreuung, Handelslogistik und digitales Marketing",
           "and": "la venta, la atención al cliente, la logística comercial y el marketing digital",
           "eu": "salmentak, bezeroarentzako arreta, merkataritza-logistika eta marketin digitala",
           "ca": "la venda, l'atenció al client, la logística comercial i el màrqueting digital",
           "gl": "a venda, a atención ao cliente, a loxística comercial e o marketing dixital"}},

    {"codigo": "EOC", "ejemplos": ["EOCD010PO", "EOCJ010PO"],
     "n": {"es": "Edificación y Obra Civil", "en": "Building and Civil Engineering",
           "ast": "Edificación y Obra Civil", "de": "Hochbau und Tiefbau",
           "and": "Edificación y Obra Civil", "eu": "Eraikuntza eta Obra Zibila",
           "ca": "Edificació i Obra Civil", "gl": "Edificación e Obra Civil"},
     "d": {"es": "la construcción de edificios, las infraestructuras y la rehabilitación de inmuebles",
           "en": "building construction, civil infrastructure and property refurbishment",
           "ast": "la construcción d'edificios, les infraestructures y la rehabilitación d'inmuebles",
           "de": "Hochbau, Infrastruktur und Gebäudesanierung",
           "and": "la construcción d'edificios, las infraestructuras y la rehabilitación d'inmuebles",
           "eu": "eraikinen eraikuntza, azpiegiturak eta eraikinen birgaitzea",
           "ca": "la construcció d'edificis, les infraestructures i la rehabilitació d'immobles",
           "gl": "a construción de edificios, as infraestruturas e a rehabilitación de inmobles"}},

    {"codigo": "ELE", "ejemplos": ["ELEDO01", "ELED010PO"],
     "n": {"es": "Electricidad y Electrónica", "en": "Electricity and Electronics",
           "ast": "Electricidá y Electrónica", "de": "Elektrotechnik und Elektronik",
           "and": "Electricidad y Electrónica", "eu": "Elektrizitatea eta Elektronika",
           "ca": "Electricitat i Electrònica", "gl": "Electricidade e Electrónica"},
     "d": {"es": "los sistemas eléctricos, la electrónica industrial y el montaje de instalaciones",
           "en": "electrical systems, industrial electronics and installation assembly",
           "ast": "los sistemes eléctricos, la electrónica industrial y el montaxe d'instalaciones",
           "de": "elektrische Systeme, Industrieelektronik und Installationstechnik",
           "and": "los sistemas eléctricos, la electrónica industrial y el montaje d'instalaciones",
           "eu": "sistema elektrikoak, industria-elektronika eta instalazioen muntaketa",
           "ca": "els sistemes elèctrics, l'electrònica industrial i el muntatge d'instal·lacions",
           "gl": "os sistemas eléctricos, a electrónica industrial e a montaxe de instalacións"}},

    {"codigo": "ENA", "ejemplos": ["ENAD010PO"],
     "n": {"es": "Energía y Agua", "en": "Energy and Water",
           "ast": "Enerxía y Agua", "de": "Energie und Wasser",
           "and": "Energía y Agua", "eu": "Energia eta Ura",
           "ca": "Energia i Aigua", "gl": "Enerxía e Auga"},
     "d": {"es": "la generación y distribución de energía, las energías renovables y la gestión del agua",
           "en": "energy generation and distribution, renewables and water management",
           "ast": "la xeneración y distribución d'enerxía, les enerxíes anovables y la xestión de l'agua",
           "de": "Energieerzeugung und -verteilung, erneuerbare Energien und Wassermanagement",
           "and": "la generación y distribución d'energía, las energías renovables y la xestión del agua",
           "eu": "energiaren sorkuntza eta banaketa, energia berriztagarriak eta uraren kudeaketa",
           "ca": "la generació i distribució d'energia, les energies renovables i la gestió de l'aigua",
           "gl": "a xeración e distribución de enerxía, as enerxías renovables e a xestión da auga"}},

    {"codigo": "FME", "ejemplos": ["FMED010PO", "FMEJ010PO"],
     "n": {"es": "Fabricación Mecánica", "en": "Mechanical Manufacturing",
           "ast": "Fabricación Mecánica", "de": "Mechanische Fertigung",
           "and": "Fabricación Mecánica", "eu": "Fabrikazio Mekanikoa",
           "ca": "Fabricació Mecànica", "gl": "Fabricación Mecánica"},
     "d": {"es": "el mecanizado, la fabricación de piezas, el control dimensional y la automatización industrial",
           "en": "machining, parts manufacturing, dimensional inspection and industrial automation",
           "ast": "el mecanizáu, la fabricación de pieces, el control dimensional y l'automatización industrial",
           "de": "Zerspanung, Teilefertigung, Maßprüfung und industrielle Automatisierung",
           "and": "el mecanizado, la fabricación de piezas, el control dimensional y la automatización industrial",
           "eu": "mekanizazioa, piezen fabrikazioa, dimentsio-kontrola eta industria-automatizazioa",
           "ca": "el mecanitzat, la fabricació de peces, el control dimensional i l'automatització industrial",
           "gl": "a mecanización, a fabricación de pezas, o control dimensional e a automatización industrial"}},

    {"codigo": "HOT", "ejemplos": ["HOTD011PO", "HOTJ010PO"],
     "n": {"es": "Hostelería y Turismo", "en": "Hospitality and Tourism",
           "ast": "Hostelería y Turismu", "de": "Gastgewerbe und Tourismus",
           "and": "Hostelería y Turismo", "eu": "Ostalaritza eta Turismoa",
           "ca": "Hostaleria i Turisme", "gl": "Hostalería e Turismo"},
     "d": {"es": "la cocina, el servicio de restauración, la gestión hotelera y la orientación turística",
           "en": "cooking, food and beverage service, hotel management and tourism guidance",
           "ast": "la cocina, el serviciu de restauración, la xestión hotelera y l'orientación turística",
           "de": "Küche, Gastronomieservice, Hotelmanagement und Tourismusberatung",
           "and": "la cocina, el servicio de restauración, la xestión hotelera y la orientación turística",
           "eu": "sukaldaritza, ostalaritza-zerbitzua, hotel-kudeaketa eta turismo-orientazioa",
           "ca": "la cuina, el servei de restauració, la gestió hotelera i l'orientació turística",
           "gl": "a cociña, o servizo de restauración, a xestión hoteleira e a orientación turística"}},

    {"codigo": "IMP", "ejemplos": ["IMPD010PO"],
     "n": {"es": "Imagen Personal", "en": "Personal Image",
           "ast": "Imaxe Personal", "de": "Personenbild und Kosmetik",
           "and": "Imagen Personal", "eu": "Irudi Pertsonala",
           "ca": "Imatge Personal", "gl": "Imaxe Persoal"},
     "d": {"es": "la peluquería, la estética, el maquillaje y el asesoramiento de imagen",
           "en": "hairdressing, aesthetics, make-up and image consulting",
           "ast": "la peluquería, l'estética, el maquillaxe y l'asesoramientu d'imaxe",
           "de": "Friseurhandwerk, Kosmetik, Schminken und Imageberatung",
           "and": "la peluquería, la estética, el maquillaje y el asesoramiento d'imagen",
           "eu": "ile-apaindegia, estetika, makillajea eta irudi-aholkularitza",
           "ca": "la perruqueria, l'estètica, el maquillatge i l'assessorament d'imatge",
           "gl": "a perruquería, a estética, a maquillaxe e o asesoramento de imaxe"}},

    {"codigo": "IMS", "ejemplos": ["IMSD010PO"],
     "n": {"es": "Imagen y Sonido", "en": "Image and Sound",
           "ast": "Imaxe y Soníu", "de": "Bild und Ton",
           "and": "Imagen y Sonido", "eu": "Irudia eta Soinua",
           "ca": "Imatge i So", "gl": "Imaxe e Son"},
     "d": {"es": "la producción audiovisual, la fotografía, el sonido y la realización de contenidos",
           "en": "audiovisual production, photography, sound engineering and content creation",
           "ast": "la producción audiovisual, la fotografía, el soníu y la realización de conteníos",
           "de": "audiovisuelle Produktion, Fotografie, Tontechnik und Inhaltserstellung",
           "and": "la producción audiovisual, la fotografía, el sonido y la realización de contenidos",
           "eu": "ikus-entzunezko ekoizpena, argazkilaritza, soinu-teknika eta edukien sorkuntza",
           "ca": "la producció audiovisual, la fotografia, el so i la realització de continguts",
           "gl": "a produción audiovisual, a fotografía, o son e a realización de contidos"}},

    {"codigo": "INA", "ejemplos": ["INAD010PO"],
     "n": {"es": "Industrias Alimentarias", "en": "Food Industries",
           "ast": "Industries Alimentaries", "de": "Lebensmittelindustrie",
           "and": "Industrias Alimentarias", "eu": "Elikagaien Industriak",
           "ca": "Indústries Alimentàries", "gl": "Industrias Alimentarias"},
     "d": {"es": "la elaboración, el envasado y el control de calidad de los productos alimenticios",
           "en": "food processing, packaging and quality control of food products",
           "ast": "l'ellaboración, l'envasáu y el control de calidá de los productos alimenticios",
           "de": "Lebensmittelverarbeitung, Verpackung und Qualitätskontrolle",
           "and": "la elaboración, el envasado y el control de calidad de los productos alimenticios",
           "eu": "elikagaien ekoizpena, ontziratzea eta kalitate-kontrola",
           "ca": "l'elaboració, l'envasament i el control de qualitat dels productes alimentaris",
           "gl": "a elaboración, o envasado e o control de calidade dos produtos alimenticios"}},

    {"codigo": "IEX", "ejemplos": ["IEXD010PO"],
     "n": {"es": "Industrias Extractivas", "en": "Extractive Industries",
           "ast": "Industries Extractives", "de": "Gewinnungsindustrie",
           "and": "Industrias Extractivas", "eu": "Erauzketa-Industriak",
           "ca": "Indústries Extractives", "gl": "Industrias Extractivas"},
     "d": {"es": "la extracción de minerales, la explotación de canteras y la seguridad en minas",
           "en": "mineral extraction, quarry operations and mine safety",
           "ast": "la estracción de minerales, la esplotación de canteres y la seguridá en mines",
           "de": "Mineralgewinnung, Steinbruchbetrieb und Bergbausicherheit",
           "and": "la extracción de minerales, la explotación de canteras y la seguridad en minas",
           "eu": "mineralen erauzketa, harrobiaren ustiapena eta meategietako segurtasuna",
           "ca": "l'extracció de minerals, l'explotació de pedreres i la seguretat a les mines",
           "gl": "a extracción de minerais, a explotación de canteiras e a seguridade nas minas"}},

    {"codigo": "IFC", "ejemplos": ["IFCD0110", "IFCT45", "IFCD0210", "IFCJ010PO"],
     "n": {"es": "Informática y Comunicaciones", "en": "Computing and Communications",
           "ast": "Informática y Comunicaciones", "de": "Informatik und Kommunikation",
           "and": "Informática y Comunicaciones", "eu": "Informatika eta Komunikazioak",
           "ca": "Informàtica i Comunicacions", "gl": "Informática e Comunicacións"},
     "d": {"es": "el desarrollo de software, las redes, la ciberseguridad y las telecomunicaciones",
           "en": "software development, networking, cybersecurity and telecommunications",
           "ast": "el desendolcu de software, les redes, la ciberseguridá y les telecomunicaciones",
           "de": "Softwareentwicklung, Netzwerktechnik, Cybersicherheit und Telekommunikation",
           "and": "el desarrollo de software, las redes, la ciberseguridad y las telecomunicaciones",
           "eu": "software-garapena, sareak, zibersegurtasuna eta telekomunikazioak",
           "ca": "el desenvolupament de programari, les xarxes, la ciberseguretat i les telecomunicacions",
           "gl": "o desenvolvemento de software, as redes, a ciberseguridade e as telecomunicacións"}},

    {"codigo": "IMA", "ejemplos": ["IMAD010PO", "IMAJ010PO"],
     "n": {"es": "Instalación y Mantenimiento", "en": "Installation and Maintenance",
           "ast": "Instalación y Mantenimientu", "de": "Installation und Instandhaltung",
           "and": "Instalación y Mantenimiento", "eu": "Instalazioa eta Mantentzea",
           "ca": "Instal·lació i Manteniment", "gl": "Instalación e Mantemento"},
     "d": {"es": "el montaje y mantenimiento de equipos, climatización, fontanería y sistemas industriales",
           "en": "equipment installation and maintenance, HVAC, plumbing and industrial systems",
           "ast": "el montaxe y mantenimientu d'equipos, climatización, fontanería y sistemes industriales",
           "de": "Montage und Wartung von Anlagen, Klimatechnik, Sanitär- und Industriesystemen",
           "and": "el montaje y mantenimiento d'equipos, climatización, fontanería y sistemas industriales",
           "eu": "ekipamenduen instalazioa eta mantentzea, klimatizazioa, iturgintza eta sistema industrialak",
           "ca": "el muntatge i manteniment d'equips, climatització, fontaneria i sistemes industrials",
           "gl": "a montaxe e mantemento de equipos, climatización, fontanería e sistemas industriais"}},

    {"codigo": "MAM", "ejemplos": ["MAMD010PO"],
     "n": {"es": "Madera, Mueble y Corcho", "en": "Wood, Furniture and Cork",
           "ast": "Madera, Mueble y Corchu", "de": "Holz, Möbel und Kork",
           "and": "Madera, Mueble y Corcho", "eu": "Zura, Altzariak eta Kortxoa",
           "ca": "Fusta, Moble i Suro", "gl": "Madeira, Mobre e Cortiza"},
     "d": {"es": "la carpintería, la fabricación de muebles, el tratado de la madera y la industria del corcho",
           "en": "carpentry, furniture making, wood treatment and the cork industry",
           "ast": "la carpintería, la fabricación de muebles, el tratamientu de la madera y la industria del corchu",
           "de": "Schreinerei, Möbelfertigung, Holzbehandlung und Korkindustrie",
           "and": "la carpintería, la fabricación de muebles, el tratamiento de la madera y la industria del corcho",
           "eu": "zurgintza, altzarien fabrikazioa, zuraren tratamendua eta kortxo-industria",
           "ca": "la fusteria, la fabricació de mobles, el tractament de la fusta i la indústria del suro",
           "gl": "a carpintaría, a fabricación de mobles, o tratamento da madeira e a industria da cortiza"}},

    {"codigo": "MAP", "ejemplos": ["MAPD010PO"],
     "n": {"es": "Marítimo Pesquera", "en": "Maritime and Fisheries",
           "ast": "Marítimu Pesquera", "de": "Schifffahrt und Fischerei",
           "and": "Marítima Pesquera", "eu": "Itsas eta Arrantzakoak",
           "ca": "Marítima i Pesquera", "gl": "Marítima e Pesqueira"},
     "d": {"es": "la navegación marítima, la pesca, la acuicultura y las operaciones portuarias",
           "en": "maritime navigation, fishing, aquaculture and port operations",
           "ast": "la navegación marítima, la pesca, l'acuicultura y les operaciones portuaries",
           "de": "Schifffahrt, Fischerei, Aquakultur und Hafenoperations",
           "and": "la navegación marítima, la pesca, la acuicultura y las operaciones portuarias",
           "eu": "itsas-nabigazioa, arrantza, akuikultura eta portu-eragiketak",
           "ca": "la navegació marítima, la pesca, l'aqüicultura i les operacions portuàries",
           "gl": "a navegación marítima, a pesca, a acuicultura e as operacións portuarias"}},

    {"codigo": "QUI", "ejemplos": ["QUID010PO"],
     "n": {"es": "Química", "en": "Chemistry",
           "ast": "Química", "de": "Chemie",
           "and": "Química", "eu": "Kimika",
           "ca": "Química", "gl": "Química"},
     "d": {"es": "los procesos químicos industriales, el laboratorio y el control de calidad",
           "en": "industrial chemical processes, laboratory work and quality control",
           "ast": "los procesos químicos industriales, el llaboratoriu y el control de calidá",
           "de": "industrielle Chemieverfahren, Laborarbeit und Qualitätskontrolle",
           "and": "los procesos químicos industriales, el laboratorio y el control de calidad",
           "eu": "industria-prozesu kimikoak, laborategiko lana eta kalitate-kontrola",
           "ca": "els processos químics industrials, el laboratori i el control de qualitat",
           "gl": "os procesos químicos industriais, o laboratorio e o control de calidade"}},

    {"codigo": "SAN", "ejemplos": ["SSCE03", "SAND010PO"],
     "n": {"es": "Sanidad", "en": "Healthcare",
           "ast": "Sanidá", "de": "Gesundheitswesen",
           "and": "Sanidá", "eu": "Osasuna",
           "ca": "Salut", "gl": "Sanidade"},
     "d": {"es": "la atención sanitaria, los cuidados auxiliares de enfermería y la promoción de la salud",
           "en": "healthcare delivery, nursing assistance and health promotion",
           "ast": "l'atención sanitaria, los cuidaos auxiliares d'enfermería y la promoción de la salú",
           "de": "Gesundheitsversorgung, pflegerische Assistenz und Gesundheitsförderung",
           "and": "la atención sanitaria, los cuidados auxiliares d'enfermería y la promoción de la salud",
           "eu": "osasun-arreta, erizaintzako laguntza-zaintzak eta osasun-sustapena",
           "ca": "l'atenció sanitària, els cuidats auxiliars d'infermeria i la promoció de la salut",
           "gl": "a atención sanitaria, os coidados auxiliares de enfermaría e a promoción da saúde"}},

    {"codigo": "SEA", "ejemplos": ["SEAD010PO", "SEAJ010PO"],
     "n": {"es": "Seguridad y Medioambiente", "en": "Security and Environment",
           "ast": "Seguridá y Medioambiente", "de": "Sicherheit und Umwelt",
           "and": "Seguridad y Medio Ambiente", "eu": "Segurtasuna eta Ingurumena",
           "ca": "Seguretat i Medi Ambient", "gl": "Seguridade e Medio Ambiente"},
     "d": {"es": "la prevención de riesgos laborales, la seguridad privada y la protección ambiental",
           "en": "occupational risk prevention, private security and environmental protection",
           "ast": "la prevención de riesgos llaborales, la seguridá privada y la proteición ambiental",
           "de": "Arbeitsschutz, private Sicherheit und Umweltschutz",
           "and": "la prevención de riesgos laborales, la seguridad privada y la protección ambiental",
           "eu": "laneko arriskuen prebentzioa, segurtasun pribatua eta ingurumen-babesa",
           "ca": "la prevenció de riscos laborals, la seguretat privada i la protecció ambiental",
           "gl": "a prevención de riscos laborais, a seguridade privada e a protección ambiental"}},

    {"codigo": "SSC", "ejemplos": ["SSCD010PO", "SSCE03"],
     "n": {"es": "Servicios Socioculturales y a la Comunidad", "en": "Sociocultural and Community Services",
           "ast": "Servicios Socioculturales y a la Comunidá", "de": "Soziokulturelle und Gemeinschaftsdienste",
           "and": "Servicios Socioculturales y a la Comunidad", "eu": "Gizarte- eta Kultura-Zerbitzuak",
           "ca": "Serveis Socioculturals i a la Comunitat", "gl": "Servizos Socioculturais e á Comunidade"},
     "d": {"es": "la atención social, la educación infantil, la animación sociocultural y el apoyo a la comunidad",
           "en": "social care, early childhood education, sociocultural animation and community support",
           "ast": "l'atención social, la educación infantil, l'animación sociocultural y l'aposoyu a la comunidá",
           "de": "Soziale Betreuung, Kindheitsbildung, soziokulturelle Animation und Gemeinschaftsarbeit",
           "and": "la atención social, la educación infantil, la animación sociocultural y el apoyo a la comunidad",
           "eu": "gizarte-arreta, haur-hezkuntza, animazio soziokulturala eta komunitate-laguntza",
           "ca": "l'atenció social, l'educació infantil, l'animació sociocultural i el suport a la comunitat",
           "gl": "a atención social, a educación infantil, a animación sociocultural e o apoio á comunidade"}},

    {"codigo": "TCP", "ejemplos": ["TCPD010PO"],
     "n": {"es": "Textil, Confección y Piel", "en": "Textiles, Clothing and Leather",
           "ast": "Testil, Confección y Piel", "de": "Textil, Bekleidung und Leder",
           "and": "Textil, Confección y Piel", "eu": "Ehungintza, Jantzigintza eta Larrugintza",
           "ca": "Tèxtil, Confecció i Pell", "gl": "Téxtil, Confección e Pel"},
     "d": {"es": "la fabricación textil, la confección de prendas, el curtido y la marroquinería",
           "en": "textile manufacturing, garment making, leather tanning and leather goods",
           "ast": "la fabricación testil, la confección de prendes, el curtíu y la marroquinería",
           "de": "Textilherstellung, Bekleidungsfertigung, Gerberei und Lederwaren",
           "and": "la fabricación textil, la confección de prendas, el curtido y la marroquinería",
           "eu": "ehungintza, jantzien joskintza, larruontzea eta larrugintza",
           "ca": "la fabricació tèxtil, la confecció de peces, l'adobament i la marroquineria",
           "gl": "a fabricación téxtil, a confección de pezas, o curtido e a marroquinería"}},

    {"codigo": "TMV", "ejemplos": ["TMVD010PO", "TMVJ010PO"],
     "n": {"es": "Transporte y Mantenimiento de Vehículos", "en": "Transport and Vehicle Maintenance",
           "ast": "Transporte y Mantenimientu de Vehículos", "de": "Verkehr und Fahrzeugwartung",
           "and": "Transporte y Mantenimiento de Vehículos", "eu": "Garraioa eta Ibilgailuen Mantentzea",
           "ca": "Transport i Manteniment de Vehicles", "gl": "Transporte e Mantemento de Vehículos"},
     "d": {"es": "el transporte de personas y mercancías, la conducción profesional y el taller automotriz",
           "en": "passenger and freight transport, professional driving and automotive workshop work",
           "ast": "el transporte de persones y mercancíes, la conducción profesional y el taller automotriz",
           "de": "Personen- und Güterverkehr, Berufskraftfahren und Kfz-Werkstatt",
           "and": "el transporte de personas y mercancías, la conducción profesional y el taller automotriz",
           "eu": "bidaiarien eta salgaien garraioa, gidaritza profesionala eta automobil-lantegia",
           "ca": "el transport de persones i mercaderies, la conducció professional i el taller automòbil",
           "gl": "o transporte de persoas e mercadorías, a condución profesional e o taller automóbil"}},

    {"codigo": "VIC", "ejemplos": ["VICD010PO"],
     "n": {"es": "Vidrio y Cerámica", "en": "Glass and Ceramics",
           "ast": "Vidriu y Cerámica", "de": "Glas und Keramik",
           "and": "Vidrio y Cerámica", "eu": "Beira eta Zeramika",
           "ca": "Vidre i Ceràmica", "gl": "Vidro e Cerámica"},
     "d": {"es": "la fabricación y transformación del vidrio, la cerámica y los materiales refractarios",
           "en": "glass and ceramic manufacturing and processing, and refractory materials",
           "ast": "la fabricación y tresformación del vidriu, la cerámica y los materiales refractarios",
           "de": "Glas- und Keramikherstellung sowie feuerfeste Werkstoffe",
           "and": "la fabricación y transformación del vidrio, la cerámica y los materiales refractarios",
           "eu": "beiraren eta zeramikaren fabrikazioa eta eraldaketa, eta material erregogorrak",
           "ca": "la fabricació i transformació del vidre, la ceràmica i els materials refractaris",
           "gl": "a fabricación e transformación do vidro, a cerámica e os materiais refractarios"}},
]


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)
    registros = []
    for f in FAMILIAS:
        registro = {
            "codigo": f["codigo"],
            "nombre": f["n"],
            "descripcion": {idi: PLANTILLAS[idi].format(d=f["d"][idi]) for idi in IDIOMAS},
            "ejemplos_especialidades": f["ejemplos"],
        }
        registros.append(registro)
    (DATA / "familias.json").write_text(
        json.dumps({"fuente": "SEPE · Catálogo de Especialidades Formativas",
                    "idiomas": IDIOMAS, "familias": registros},
                   ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for idi in IDIOMAS:
        titulo, intro = TITULOS[idi]
        lineas = [f"# {titulo}", "", intro, "",
                  "| Código | Denominación | Ejemplos de especialidades |",
                  "|---|---|---|"]
        for r in registros:
            lineas.append(f"| `{r['codigo']}` | {r['nombre'][idi]} | {', '.join(r['ejemplos_especialidades'])} |")
        lineas += ["", "## Descripción detallada", ""]
        for r in registros:
            lineas += [f"### {r['codigo']} · {r['nombre'][idi]}", "", r["descripcion"][idi], "",
                       f"*Especialidades de ejemplo:* {', '.join(r['ejemplos_especialidades'])}", ""]
        lineas += ["---", "",
                   "Fuente: Catálogo de Especialidades Formativas del Servicio Público de Empleo Estatal (SEPE). "
                   "Los códigos de ejemplo se corresponden con especialidades reales del catálogo; "
                   "consulte siempre la versión vigente en la sede electrónica del SEPE."]
        (DOCS / f"familias_profesionales_{idi}.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    # Índice principal en español
    (DOCS / "familias_profesionales.md").write_text(
        (DOCS / "familias_profesionales_es.md").read_text(encoding="utf-8"), encoding="utf-8")
    print(f"Generadas {len(registros)} familias en {len(IDIOMAS)} idiomas.")


if __name__ == "__main__":
    main()
