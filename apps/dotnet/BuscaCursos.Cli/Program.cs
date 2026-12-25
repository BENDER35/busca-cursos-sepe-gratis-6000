using BuscaCursos;

string raiz = Environment.GetEnvironmentVariable("BUSCACURSOS_RAIZ")
              ?? Environment.GetEnvironmentVariable("buscacursos.raiz")
              ?? Directory.GetCurrentDirectory();
var core = new Core(raiz);

static Dictionary<string, string> Opciones(string[] args, int desde = 1)
{
    var map = new Dictionary<string, string>();
    for (int i = desde; i < args.Length; i++)
    {
        if (args[i].StartsWith("--"))
        {
            string clave = args[i][2..];
            if (i + 1 < args.Length && !args[i + 1].StartsWith("--")) map[clave] = args[++i];
            else map[clave] = "true";
        }
        else if (i == desde && !args[i].StartsWith("-")) map["id"] = args[i];
    }
    return map;
}

static string Get(Dictionary<string, string> o, string k, string def = "") =>
    o.TryGetValue(k, out string? v) ? v : def;

if (args.Length == 0 || args[0] is "help" or "--help")
{
    Console.WriteLine("""
        BuscaCursos SEPE · .NET Edition v1.0.0
        Uso: buscacursos-cli <comando> [opciones]
        Variable BUSCACURSOS_RAIZ indica la carpeta con data/cursos.json y data/centros.json

        Comandos:
          buscar [--q TEXTO] [--descripcion TEXTO] [--fuente sepe|gratuito|privado]
                 [--familia CODIGO] [--provincia PROV] [--modalidad MOD] [--gratis]
                 [--horas-min N] [--precio-max N] [--ordenar titulo|horas|precio]
          curso ID [--pdf RUTA] [--docx RUTA] [--csv RUTA]
          exportar --ids ID1,ID2 -o listado.csv
          inscribir --curso ID --nombre N --apellidos A --dni D --email E --telefono T
          centros [--q TEXTO] [--ccaa CCAA]
          actualizar --feed RUTA_O_URL [--dry-run]
          verificar
        """);
    return;
}

var op = Opciones(args);
switch (args[0])
{
    case "buscar":
    {
        var res = core.Buscar(Get(op, "q"), Get(op, "descripcion"), Get(op, "familia"),
            Get(op, "fuente"), Get(op, "provincia"), Get(op, "modalidad"),
            op.ContainsKey("gratis"),
            op.TryGetValue("horas-min", out string? hm) ? int.Parse(hm) : null,
            op.TryGetValue("precio-max", out string? pm) ? double.Parse(pm, System.Globalization.CultureInfo.InvariantCulture) : null,
            Get(op, "ordenar", "relevancia"));
        foreach (var c in res)
            Console.WriteLine($"{c.Id} | {c.Fuente.ToUpperInvariant()} | {c.PrecioTexto()} | {c.Horas}h | {c.Titulo} | {c.CentroNombre}");
        Console.WriteLine($"{res.Count} curso(s) encontrado(s).");
        break;
    }
    case "curso":
    {
        var c = core.CursoPorId(Get(op, "id"));
        if (c == null) { Console.Error.WriteLine("Curso no encontrado"); Environment.Exit(1); return; }
        var ce = core.CentroPorId(c.CentroId);
        Console.WriteLine($"{c.Titulo}\n{new string('=', 70)}\n{c.Descripcion}\nCentro: {c.CentroNombre} · {c.PrecioTexto()} · {c.Horas} h");
        var bloques = Exporters.Ficha(c, ce);
        if (op.TryGetValue("pdf", out string? pdf)) Exporters.Guardar(Exporters.Pdf(bloques), pdf);
        if (op.TryGetValue("docx", out string? docx)) Exporters.Guardar(Exporters.Docx(bloques), docx);
        if (op.TryGetValue("csv", out string? csv)) Exporters.Guardar(Exporters.Csv([c]), csv);
        break;
    }
    case "exportar":
    {
        var sel = Get(op, "ids").Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries)
            .Select(id => core.CursoPorId(id)).Where(c => c != null).Select(c => c!).ToList();
        if (sel.Count == 0) { Console.Error.WriteLine("No hay cursos válidos"); Environment.Exit(1); return; }
        string outp = Get(op, "o", Get(op, "salida", "listado_cursos.csv"));
        if (outp.EndsWith(".pdf", StringComparison.OrdinalIgnoreCase))
            Exporters.Guardar(Exporters.Pdf(Exporters.Ficha(sel[0], core.CentroPorId(sel[0].CentroId))), outp);
        else if (outp.EndsWith(".docx", StringComparison.OrdinalIgnoreCase))
            Exporters.Guardar(Exporters.Docx(Exporters.Ficha(sel[0], core.CentroPorId(sel[0].CentroId))), outp);
        else Exporters.Guardar(Exporters.Csv(sel), outp);
        Console.WriteLine($"Exportados {sel.Count} cursos a {outp}");
        break;
    }
    case "inscribir":
    {
        var datos = new Dictionary<string, string>(op, StringComparer.OrdinalIgnoreCase);
        datos.TryAdd("consentimiento", "true");
        var ins = core.Inscribir(Get(op, "curso"), datos);
        if (op.TryGetValue("exportar", out string? ruta) && ruta.EndsWith(".docx", StringComparison.OrdinalIgnoreCase))
            Exporters.Guardar(Exporters.Docx(Exporters.FichaInscripcion(ins)), ruta);
        else if (op.ContainsKey("exportar"))
            Exporters.Guardar(Exporters.Pdf(Exporters.FichaInscripcion(ins)), Get(op, "exportar"));
        Console.WriteLine($"Preinscripción local guardada: {ins.Id} ({ins.CursoTitulo})");
        break;
    }
    case "centros":
        foreach (var ce in core.BuscarCentros(Get(op, "q"), Get(op, "ccaa")))
            Console.WriteLine($"{ce.Id} | {ce.Nombre} | {ce.Provincia} ({ce.Ccaa}) | {ce.Tipo}");
        break;
    case "actualizar":
    {
        string feed = Get(op, "feed", Path.Combine(raiz, "data", "feed_ejemplo.json"));
        var info = core.Actualizar(feed, op.ContainsKey("dry-run"));
        Console.WriteLine(string.Join(", ", info.Select(kv => $"{kv.Key}={kv.Value}")));
        break;
    }
    case "verificar":
        foreach (var kv in core.Verificar())
            Console.WriteLine(kv.Value is System.Collections.IEnumerable en and not string
                ? $"{kv.Key}: {string.Join(", ", en.Cast<object>())}"
                : $"{kv.Key}: {kv.Value}");
        break;
    default:
        Console.Error.WriteLine("Comando desconocido: " + args[0]);
        Environment.Exit(1);
        break;
}
