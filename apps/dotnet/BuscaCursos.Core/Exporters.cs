using System.Globalization;
using System.Text;
using System.Text.RegularExpressions;
using System.IO.Compression;

namespace BuscaCursos;

/// <summary>Exportación PDF, DOCX y CSV sin dependencias externas.</summary>
public static class Exporters
{
    public static List<(string Estilo, string Texto)> Ficha(Curso c, Centro? ce)
    {
        var l = new List<(string, string)>
        {
            ("titulo", c.Titulo),
            ("subtitulo", $"Ficha del curso · {c.Id} · Fuente: {c.Fuente.ToUpperInvariant()}"),
            ("titulo2", "Datos generales"),
            ("normal", $"Familia profesional: {c.Familia} ({c.CodigoEspecialidad})"),
            ("normal", $"Centro: {c.CentroNombre} [{c.CentroId}]"),
            ("normal", $"Ubicación: {c.Provincia} ({c.Ccaa})"),
            ("normal", $"Modalidad: {c.Modalidad} · Duración: {c.Horas} horas · Precio: {c.PrecioTexto()}"),
            ("normal", $"Certificación: {c.Certificado}"),
            ("normal", $"Plazas: {c.Plazas} · Inicio: {c.FechaInicio}"),
            ("normal", $"Enlace oficial: {c.Url}"),
            ("titulo2", "Descripción"),
            ("normal", c.Descripcion)
        };
        if (!string.IsNullOrEmpty(c.Requisitos)) { l.Add(("titulo2", "Requisitos")); l.Add(("normal", c.Requisitos)); }
        if (!string.IsNullOrEmpty(c.Destinatarios)) { l.Add(("titulo2", "Destinatarios")); l.Add(("normal", c.Destinatarios)); }
        if (ce != null)
        {
            l.Add(("titulo2", "Datos del centro de formación"));
            l.Add(("normal", $"{ce.Nombre} · {ce.Tipo} · {ce.Municipio}, {ce.Provincia}"));
            if (!string.IsNullOrEmpty(ce.Direccion)) l.Add(("normal", $"Dirección: {ce.Direccion} ({ce.CodigoPostal})"));
            if (!string.IsNullOrEmpty(ce.Telefono) || !string.IsNullOrEmpty(ce.Email))
                l.Add(("normal", $"Contacto: {ce.Telefono} · {ce.Email}"));
            if (!string.IsNullOrEmpty(ce.Web)) l.Add(("normal", "Web: " + ce.Web));
            if (!string.IsNullOrEmpty(ce.Notas)) l.Add(("normal", "Notas: " + ce.Notas));
        }
        l.Add(("pie", "Generado por BuscaCursos SEPE v1.0.0 · " + DateTimeOffset.UtcNow));
        l.Add(("pie", "Confirme siempre la oferta vigente en la fuente oficial antes de inscribirse."));
        return l;
    }

    public static List<(string, string)> FichaInscripcion(Inscripcion i) => new()
    {
        ("titulo", "Ficha de preinscripción local"),
        ("subtitulo", "Documento personal; no constituye inscripción oficial."),
        ("titulo2", "Curso seleccionado"),
        ("normal", $"{i.CursoTitulo} ({i.CursoId})"),
        ("normal", "Centro: " + i.CentroNombre),
        ("titulo2", "Datos del solicitante"),
        ("normal", $"Nombre y apellidos: {i.Nombre} {i.Apellidos}"),
        ("normal", $"DNI/NIE: {i.Dni} · Nacimiento: {i.FechaNacimiento}"),
        ("normal", $"Email: {i.Email} · Teléfono: {i.Telefono}"),
        ("normal", $"Provincia: {i.Provincia} · Situación laboral: {i.SituacionLaboral}"),
        ("titulo2", "Observaciones"),
        ("normal", string.IsNullOrEmpty(i.Comentarios) ? "Sin observaciones." : i.Comentarios),
        ("pie", $"Registro local: {i.Id} · {i.FechaCreacion}")
    };

    private static readonly Dictionary<char, byte> WinAnsiEspeciales = new()
    {
        ['€'] = 0x80, ['‚'] = 0x82, ['ƒ'] = 0x83, ['„'] = 0x84, ['…'] = 0x85,
        ['†'] = 0x86, ['‡'] = 0x87, ['ˆ'] = 0x88, ['‰'] = 0x89, ['Š'] = 0x8A,
        ['‹'] = 0x8B, ['Œ'] = 0x8C, ['Ž'] = 0x8E, ['‘'] = 0x91, ['’'] = 0x92,
        ['“'] = 0x93, ['”'] = 0x94, ['•'] = 0x95, ['–'] = 0x96, ['—'] = 0x97,
        ['˜'] = 0x98, ['™'] = 0x99, ['š'] = 0x9A, ['›'] = 0x9B, ['œ'] = 0x9C,
        ['ž'] = 0x9E, ['Ÿ'] = 0x9F
    };

    private static byte[] WinAnsi(string s)
    {
        var salida = new List<byte>();
        foreach (char c in s.Normalize(NormalizationForm.FormC))
        {
            if (c <= 0xFF) salida.Add((byte)c);
            else if (WinAnsiEspeciales.TryGetValue(c, out byte b)) salida.Add(b);
            else salida.Add((byte)'?');
        }
        return salida.ToArray();
    }

    private static string PdfEscape(string s)
    {
        var sb = new StringBuilder();
        foreach (byte b in WinAnsi(s))
        {
            if (b is (byte)'(' or (byte)')' or (byte)'\\') sb.Append('\\').Append((char)b);
            else if (b < 32 || b == 127) sb.Append(' ');
            else sb.Append((char)b);
        }
        return sb.ToString();
    }

    private static List<string> Wrap(string texto, int ancho)
    {
        var outp = new List<string>();
        string actual = "";
        foreach (string palabra in Regex.Replace(texto, @"[\r\t]+", " ").Split(' ', StringSplitOptions.RemoveEmptyEntries))
        {
            string cand = actual.Length == 0 ? palabra : actual + " " + palabra;
            if (cand.Length > ancho && actual.Length > 0) { outp.Add(actual); actual = palabra; }
            else actual = cand;
        }
        if (actual.Length > 0) outp.Add(actual);
        return outp.Count == 0 ? new List<string> { "" } : outp;
    }

    public static byte[] Pdf(List<(string Estilo, string Texto)> lineas)
    {
        const double W = 595.28, H = 841.89, MX = 50, MY = 55;
        var paginas = new List<List<string[]>>();
        var pag = new List<string[]>();
        double y = H - MY;
        foreach (var (estilo, texto) in lineas)
        {
            double size = estilo switch { "titulo" => 16, "titulo2" => 12, "subtitulo" => 10, "pie" => 8, _ => 10 };
            double inter = size + 4;
            double salto = estilo switch { "titulo" => 18, "titulo2" => 12, "subtitulo" => 12, "pie" => 6, _ => 5 };
            int ancho = Math.Max(20, (int)((W - 2 * MX) / (size * 0.50)));
            foreach (string frag in Wrap(texto, ancho))
            {
                if (y - inter < MY) { paginas.Add(pag); pag = new(); y = H - MY; }
                pag.Add(new[] { y.ToString("0", CultureInfo.InvariantCulture),
                    estilo is "titulo" or "titulo2" ? "F2" : "F1",
                    ((int)size).ToString(CultureInfo.InvariantCulture), frag });
                y -= inter;
            }
            y -= salto;
        }
        if (pag.Count > 0 || paginas.Count == 0) paginas.Add(pag);

        var objs = new List<byte[]>();
        int Add(byte[] body) { objs.Add(body); return objs.Count; }
        int cat = Add([]);
        int pages = Add([]);
        int f1 = Add(Encoding.ASCII.GetBytes("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>"));
        int f2 = Add(Encoding.ASCII.GetBytes("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>"));
        var kids = new StringBuilder();
        foreach (var p in paginas)
        {
            var st = new StringBuilder("BT\n");
            foreach (var ins in p)
                st.Append('/').Append(ins[1]).Append(' ').Append(ins[2])
                  .Append(" Tf 1 0 0 1 ").Append((int)MX).Append(' ').Append(ins[0])
                  .Append(" Tm (").Append(PdfEscape(ins[3])).Append(") Tj\n");
            st.Append("ET\n");
            byte[] stream = st.ToString().Select(ch => (byte)Math.Min((int)ch, 255)).ToArray();
            int content = Add(Encoding.ASCII.GetBytes($"<< /Length {stream.Length} >>\nstream\n"));
            objs[content - 1] = objs[content - 1].Concat(stream).Concat(Encoding.ASCII.GetBytes("\nendstream")).ToArray();
            int pid = Add(Encoding.ASCII.GetBytes(
                $"<< /Type /Page /Parent {pages} 0 R /MediaBox [0 0 {W} {H}] " +
                $"/Resources << /Font << /F1 {f1} 0 R /F2 {f2} 0 R >> >> /Contents {content} 0 R >>"));
            if (kids.Length > 0) kids.Append(' ');
            kids.Append(pid).Append(" 0 R");
        }
        objs[cat - 1] = Encoding.ASCII.GetBytes($"<< /Type /Catalog /Pages {pages} 0 R >>");
        objs[pages - 1] = Encoding.ASCII.GetBytes($"<< /Type /Pages /Kids [{kids}] /Count {paginas.Count} >>");

        using var ms = new MemoryStream();
        void Escribir(byte[] b) => ms.Write(b, 0, b.Length);
        Escribir(Encoding.ASCII.GetBytes("%PDF-1.4\n%").Concat(new byte[] { 0xE2, 0xE3, 0xCF, 0xD3 })
            .Concat(Encoding.ASCII.GetBytes("\n")).ToArray());
        var offsets = new int[objs.Count + 1];
        for (int i = 0; i < objs.Count; i++)
        {
            offsets[i + 1] = (int)ms.Position;
            Escribir(Encoding.ASCII.GetBytes($"{i + 1} 0 obj\n"));
            Escribir(objs[i]);
            Escribir(Encoding.ASCII.GetBytes("\nendobj\n"));
        }
        int xref = (int)ms.Position;
        Escribir(Encoding.ASCII.GetBytes($"xref\n0 {objs.Count + 1}\n0000000000 65535 f \n"));
        for (int i = 1; i < offsets.Length; i++)
            Escribir(Encoding.ASCII.GetBytes($"{offsets[i]:D10} 00000 n \n"));
        Escribir(Encoding.ASCII.GetBytes(
            $"trailer\n<< /Size {objs.Count + 1} /Root {cat} 0 R >>\nstartxref\n{xref}\n%%EOF\n"));
        return ms.ToArray();
    }

    private static string Xml(string s) => s.Replace("&", "&amp;").Replace("<", "&lt;")
        .Replace(">", "&gt;").Replace("\"", "&quot;").Replace("'", "&apos;");

    public static byte[] Docx(List<(string Estilo, string Texto)> lineas)
    {
        var pars = new StringBuilder();
        foreach (var (estilo, texto) in lineas)
        {
            string ppr = estilo switch
            {
                "titulo" => "<w:pPr><w:pStyle w:val=\"Title\"/></w:pPr>",
                "titulo2" => "<w:pPr><w:pStyle w:val=\"Heading2\"/><w:spacing w:before=\"160\"/></w:pPr>",
                "subtitulo" => "<w:pPr><w:pStyle w:val=\"Subtitle\"/></w:pPr>",
                _ => "<w:pPr><w:spacing w:after=\"60\"/></w:pPr>"
            };
            string rpr = estilo switch
            {
                "titulo" => "<w:rPr><w:b/><w:sz w:val=\"32\"/></w:rPr>",
                "titulo2" => "<w:rPr><w:b/><w:sz w:val=\"24\"/></w:rPr>",
                "pie" => "<w:rPr><w:i/><w:sz w:val=\"16\"/></w:rPr>",
                _ => ""
            };
            pars.Append("<w:p>").Append(ppr).Append("<w:r>").Append(rpr)
                .Append("<w:t xml:space=\"preserve\">").Append(Xml(texto))
                .Append("</w:t></w:r></w:p>");
        }
        string document = "<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>"
            + "<w:document xmlns:w=\"http://schemas.openxmlformats.org/wordprocessingml/2006/main\"><w:body>"
            + pars + "<w:sectPr><w:pgSz w:w=\"11906\" w:h=\"16838\"/>"
            + "<w:pgMar w:top=\"1417\" w:right=\"1417\" w:bottom=\"1417\" w:left=\"1417\"/></w:sectPr>"
            + "</w:body></w:document>";
        using var ms = new MemoryStream();
        using (var z = new ZipArchive(ms, ZipArchiveMode.Create, true))
        {
            void Escribir(string ruta, string contenido)
            {
                var e = z.CreateEntry(ruta);
                using var s = new StreamWriter(e.Open(), new UTF8Encoding(false));
                s.Write(contenido);
            }
            Escribir("[Content_Types].xml", "<?xml version=\"1.0\" encoding=\"UTF-8\"?>"
                + "<Types xmlns=\"http://schemas.openxmlformats.org/package/2006/content-types\">"
                + "<Default Extension=\"rels\" ContentType=\"application/vnd.openxmlformats-package.relationships+xml\"/>"
                + "<Default Extension=\"xml\" ContentType=\"application/xml\"/>"
                + "<Override PartName=\"/word/document.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml\"/>"
                + "</Types>");
            Escribir("_rels/.rels", "<?xml version=\"1.0\" encoding=\"UTF-8\"?>"
                + "<Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\">"
                + "<Relationship Id=\"rId1\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument\" Target=\"word/document.xml\"/>"
                + "</Relationships>");
            Escribir("word/document.xml", document);
        }
        return ms.ToArray();
    }

    public static byte[] Csv(IEnumerable<Curso> cursos)
    {
        string[] cols = { "id", "titulo", "fuente", "familia", "codigo_especialidad", "centro_id",
            "centro_nombre", "ccaa", "provincia", "modalidad", "horas", "precio", "gratuito",
            "certificado", "requisitos", "destinatarios", "fecha_inicio", "fecha_fin",
            "plazas", "url", "palabras_clave", "descripcion", "actualizado" };
        var sb = new StringBuilder(string.Join(';', cols) + "\n");
        string Q(string s) => "\"" + s.Replace("\"", "\"\"") + "\"";
        foreach (var c in cursos)
        {
            string[] vals = { c.Id, c.Titulo, c.Fuente, c.Familia, c.CodigoEspecialidad, c.CentroId,
                c.CentroNombre, c.Ccaa, c.Provincia, c.Modalidad, c.Horas.ToString(),
                c.Precio.ToString(CultureInfo.InvariantCulture), c.Gratuito.ToString().ToLowerInvariant(),
                c.Certificado, c.Requisitos, c.Destinatarios, c.FechaInicio, c.FechaFin,
                c.Plazas.ToString(), c.Url, string.Join(", ", c.PalabrasClave), c.Descripcion, c.Actualizado };
            sb.AppendLine(string.Join(';', vals.Select(Q)));
        }
        return Encoding.UTF8.GetPreamble().Concat(Encoding.UTF8.GetBytes(sb.ToString())).ToArray();
    }

    public static void Guardar(byte[] datos, string ruta)
    {
        string? dir = Path.GetDirectoryName(Path.GetFullPath(ruta));
        if (dir != null) Directory.CreateDirectory(dir);
        File.WriteAllBytes(ruta, datos);
    }
}
