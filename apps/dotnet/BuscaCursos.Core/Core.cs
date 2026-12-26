using System.Globalization;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace BuscaCursos;

public sealed record Centro(
    string Id, string Nombre, string Ccaa, string Provincia, string Municipio, string Direccion,
    string CodigoPostal, string Telefono, string Email, string Web, string Tipo,
    List<string> Modalidades, string Fuente, bool Verificado, string Notas, string Actualizado)
{
    public string SearchText() => Core.Norm(string.Join(' ',
        Id, Nombre, Ccaa, Provincia, Municipio, Direccion, Tipo, Notas));
}

public sealed record Curso(
    string Id, string Titulo, string Descripcion, string Fuente, string Familia,
    string CodigoEspecialidad, string CentroId, string CentroNombre, string Ccaa, string Provincia,
    string Modalidad, int Horas, double Precio, bool Gratuito, string Certificado,
    string Requisitos, string Destinatarios, string FechaInicio, string FechaFin, int Plazas,
    string Url, List<string> PalabrasClave, string Idioma, string Actualizado)
{
    public string SearchText() => Core.Norm(string.Join(' ', Id, Titulo, Descripcion, Fuente,
        Familia, CodigoEspecialidad, CentroNombre, Ccaa, Provincia, Modalidad, Certificado,
        Requisitos, Destinatarios, string.Join(' ', PalabrasClave)));
    public string PrecioTexto() => (Gratuito || Precio == 0)
        ? "Gratis" : Precio.ToString("0.00", new CultureInfo("es-ES")) + " €";
}

public sealed record Inscripcion(
    string Id, string CursoId, string CursoTitulo, string CentroNombre,
    string Nombre, string Apellidos, string Dni, string Email, string Telefono,
    string FechaNacimiento, string Provincia, string SituacionLaboral,
    string Comentarios, bool Consentimiento, string FechaCreacion);

public sealed class Core
{
    private static readonly JsonSerializerOptions Pretty = new() { WriteIndented = true };
    private readonly string _raiz;
    public List<Curso> Cursos { get; private set; } = new();
    public List<Centro> Centros { get; private set; } = new();
    public List<Inscripcion> Inscripciones { get; private set; } = new();
    public string Raiz => _raiz;

    public Core(string raiz)
    {
        _raiz = ResolverRaizDatos(Path.GetFullPath(raiz));
        Recargar();
        string ins = Path.Combine(_raiz, "data", "inscripciones.json");
        if (File.Exists(ins))
            foreach (var n in JsonNode.Parse(File.ReadAllText(ins))!.AsArray())
                Inscripciones.Add(LeerInscripcion(n!));
    }

    private static string ResolverRaizDatos(string raiz)
    {
        string datos = Path.Combine(raiz, "data");
        string probe = Path.Combine(datos, "cursos.json");
        if (!File.Exists(probe)) return raiz;
        try {
            string test = Path.Combine(datos, ".write_test");
            File.WriteAllText(test, "");
            File.Delete(test);
            return raiz;
        } catch { /* no escribible: usar directorio de usuario */ }
        string home = Environment.GetFolderPath(Environment.SpecialFolder.UserProfile);
        string xdg = Environment.GetEnvironmentVariable("XDG_DATA_HOME") ?? "";
        string baseDir = !string.IsNullOrEmpty(xdg) ? xdg : Path.Combine(home, ".local", "share");
        string user = Path.Combine(baseDir, "buscacursos");
        Directory.CreateDirectory(Path.Combine(user, "data"));
        foreach (var nombre in new[] { "cursos.json", "centros.json", "familias.json", "feed_ejemplo.json" })
        {
            string src = Path.Combine(datos, nombre);
            string dst = Path.Combine(user, "data", nombre);
            if (File.Exists(src) && !File.Exists(dst)) File.Copy(src, dst);
        }
        string insSrc = Path.Combine(datos, "inscripciones.json");
        string insDst = Path.Combine(user, "data", "inscripciones.json");
        if (File.Exists(insSrc) && !File.Exists(insDst)) File.Copy(insSrc, insDst);
        return user;
    }

    public static string Norm(string? texto)
    {
        if (string.IsNullOrEmpty(texto)) return "";
        var form = texto.Normalize(NormalizationForm.FormD);
        var sb = new StringBuilder();
        foreach (char c in form)
            if (CharUnicodeInfo.GetUnicodeCategory(c) != UnicodeCategory.NonSpacingMark) sb.Append(c);
        return Regex.Replace(sb.ToString().Normalize(NormalizationForm.FormC), @"\s+", " ").Trim().ToLowerInvariant();
    }

    private static string S(JsonNode? n, string k) => n?[k]?.GetValue<string>() ?? "";
    private static List<string> L(JsonNode? n, string k)
    {
        var res = new List<string>();
        if (n?[k] is JsonArray a) foreach (var x in a) res.Add(x?.GetValue<string>() ?? "");
        else if (!string.IsNullOrEmpty(S(n, k))) res.Add(S(n, k));
        return res;
    }

    private static Curso LeerCurso(JsonNode n) => new(
        S(n,"id"), S(n,"titulo"), S(n,"descripcion"),
        string.IsNullOrEmpty(S(n,"fuente")) ? "sepe" : S(n,"fuente"), S(n,"familia"),
        S(n,"codigo_especialidad"), S(n,"centro_id"), S(n,"centro_nombre"), S(n,"ccaa"),
        S(n,"provincia"), string.IsNullOrEmpty(S(n,"modalidad")) ? "presencial" : S(n,"modalidad"),
        n["horas"]?.GetValue<int>() ?? 0, n["precio"]?.GetValue<double>() ?? 0,
        n["gratuito"]?.GetValue<bool>() ?? false, S(n,"certificado"), S(n,"requisitos"),
        S(n,"destinatarios"), S(n,"fecha_inicio"), S(n,"fecha_fin"), n["plazas"]?.GetValue<int>() ?? 0,
        S(n,"url"), L(n,"palabras_clave"), string.IsNullOrEmpty(S(n,"idioma")) ? "es" : S(n,"idioma"),
        S(n,"actualizado"));

    private static Centro LeerCentro(JsonNode n) => new(
        S(n,"id"), S(n,"nombre"), S(n,"ccaa"), S(n,"provincia"), S(n,"municipio"),
        S(n,"direccion"), S(n,"codigo_postal"), S(n,"telefono"), S(n,"email"), S(n,"web"),
        string.IsNullOrEmpty(S(n,"tipo")) ? "publico" : S(n,"tipo"), L(n,"modalidades"),
        string.IsNullOrEmpty(S(n,"fuente")) ? "semilla" : S(n,"fuente"),
        n["verificado"]?.GetValue<bool>() ?? false, S(n,"notas"), S(n,"actualizado"));

    private static Inscripcion LeerInscripcion(JsonNode n) => new(
        S(n,"id"), S(n,"curso_id"), S(n,"curso_titulo"), S(n,"centro_nombre"), S(n,"nombre"),
        S(n,"apellidos"), S(n,"dni"), S(n,"email"), S(n,"telefono"), S(n,"fecha_nacimiento"),
        S(n,"provincia"), S(n,"situacion_laboral"), S(n,"comentarios"),
        n["consentimiento"]?.GetValue<bool>() ?? false, S(n,"fecha_creacion"));

    public void Recargar()
    {
        Cursos.Clear(); Centros.Clear();
        string cp = Path.Combine(_raiz, "data", "cursos.json");
        string ce = Path.Combine(_raiz, "data", "centros.json");
        if (File.Exists(cp))
            foreach (var n in JsonNode.Parse(File.ReadAllText(cp))!.AsArray()) Cursos.Add(LeerCurso(n!));
        if (File.Exists(ce))
            foreach (var n in JsonNode.Parse(File.ReadAllText(ce))!.AsArray()) Centros.Add(LeerCentro(n!));
    }

    private static JsonObject CursoJson(Curso c) => new()
    {
        ["id"] = c.Id, ["titulo"] = c.Titulo, ["descripcion"] = c.Descripcion, ["fuente"] = c.Fuente,
        ["familia"] = c.Familia, ["codigo_especialidad"] = c.CodigoEspecialidad,
        ["centro_id"] = c.CentroId, ["centro_nombre"] = c.CentroNombre, ["ccaa"] = c.Ccaa,
        ["provincia"] = c.Provincia, ["modalidad"] = c.Modalidad, ["horas"] = c.Horas,
        ["precio"] = c.Precio, ["gratuito"] = c.Gratuito, ["certificado"] = c.Certificado,
        ["requisitos"] = c.Requisitos, ["destinatarios"] = c.Destinatarios,
        ["fecha_inicio"] = c.FechaInicio, ["fecha_fin"] = c.FechaFin, ["plazas"] = c.Plazas,
        ["url"] = c.Url, ["palabras_clave"] = new JsonArray(c.PalabrasClave.Select(x => (JsonNode?)x).ToArray()),
        ["idioma"] = c.Idioma, ["actualizado"] = c.Actualizado
    };

    private static JsonObject CentroJson(Centro c) => new()
    {
        ["id"] = c.Id, ["nombre"] = c.Nombre, ["ccaa"] = c.Ccaa, ["provincia"] = c.Provincia,
        ["municipio"] = c.Municipio, ["direccion"] = c.Direccion, ["codigo_postal"] = c.CodigoPostal,
        ["telefono"] = c.Telefono, ["email"] = c.Email, ["web"] = c.Web, ["tipo"] = c.Tipo,
        ["modalidades"] = new JsonArray(c.Modalidades.Select(x => (JsonNode?)x).ToArray()),
        ["fuente"] = c.Fuente, ["verificado"] = c.Verificado, ["notas"] = c.Notas,
        ["actualizado"] = c.Actualizado
    };

    public void Guardar()
    {
        Directory.CreateDirectory(Path.Combine(_raiz, "data"));
        File.WriteAllText(Path.Combine(_raiz, "data", "cursos.json"),
            new JsonArray(Cursos.Select(c => (JsonNode?)CursoJson(c)).ToArray()).ToJsonString(Pretty));
        File.WriteAllText(Path.Combine(_raiz, "data", "centros.json"),
            new JsonArray(Centros.Select(c => (JsonNode?)CentroJson(c)).ToArray()).ToJsonString(Pretty));
        var arrI = new JsonArray();
        foreach (var i in Inscripciones)
            arrI.Add(new JsonObject
            {
                ["id"] = i.Id, ["curso_id"] = i.CursoId, ["curso_titulo"] = i.CursoTitulo,
                ["centro_nombre"] = i.CentroNombre, ["nombre"] = i.Nombre, ["apellidos"] = i.Apellidos,
                ["dni"] = i.Dni, ["email"] = i.Email, ["telefono"] = i.Telefono,
                ["fecha_nacimiento"] = i.FechaNacimiento, ["provincia"] = i.Provincia,
                ["situacion_laboral"] = i.SituacionLaboral, ["comentarios"] = i.Comentarios,
                ["consentimiento"] = i.Consentimiento, ["fecha_creacion"] = i.FechaCreacion
            });
        File.WriteAllText(Path.Combine(_raiz, "data", "inscripciones.json"), arrI.ToJsonString(Pretty));
    }

    public Curso? CursoPorId(string id) => Cursos.FirstOrDefault(c => c.Id == id);
    public Centro? CentroPorId(string id) => Centros.FirstOrDefault(c => c.Id == id);

    public List<Curso> Buscar(string q = "", string descripcion = "", string familia = "",
        string fuente = "", string provincia = "", string modalidad = "", bool soloGratis = false,
        int? horasMin = null, double? precioMax = null, string ordenar = "relevancia")
    {
        var terminos = Norm(q).Split([' ', ',', ';'], StringSplitOptions.RemoveEmptyEntries);
        var descTerms = Norm(descripcion).Split([' ', ',', ';'], StringSplitOptions.RemoveEmptyEntries);
        var res = Cursos.Where(c =>
            (fuente.Length == 0 || Norm(c.Fuente) == Norm(fuente)) &&
            (modalidad.Length == 0 || Norm(c.Modalidad) == Norm(modalidad)) &&
            (provincia.Length == 0 || Norm(c.Provincia).Contains(Norm(provincia))) &&
            (familia.Length == 0 || Norm(c.Familia + " " + c.CodigoEspecialidad).Contains(Norm(familia))) &&
            (!soloGratis || c.Gratuito || c.Precio == 0) &&
            (!horasMin.HasValue || c.Horas >= horasMin.Value) &&
            (!precioMax.HasValue || c.Precio <= precioMax.Value) &&
            terminos.All(t => c.SearchText().Contains(t)) &&
            descTerms.All(t => Norm(c.Descripcion + " " + c.Requisitos + " " + c.Destinatarios).Contains(t))
        ).ToList();
        res = ordenar switch
        {
            "titulo" => res.OrderBy(c => Norm(c.Titulo)).ToList(),
            "horas" => res.OrderByDescending(c => c.Horas).ToList(),
            "precio" => res.OrderBy(c => c.Precio).ToList(),
            _ => res.OrderByDescending(c => terminos.Count(t => Norm(c.Titulo).Contains(t)))
                    .ThenBy(c => Norm(c.Titulo)).ToList()
        };
        return res;
    }

    public List<Centro> BuscarCentros(string q = "", string ccaa = "")
    {
        var terminos = Norm(q).Split([' ', ',', ';'], StringSplitOptions.RemoveEmptyEntries);
        return Centros.Where(c => (ccaa.Length == 0 || Norm(c.Ccaa).Contains(Norm(ccaa)))
                                 && terminos.All(t => c.SearchText().Contains(t)))
                      .OrderBy(c => c.Ccaa).ThenBy(c => c.Nombre).ToList();
    }

    public Dictionary<string, int> Actualizar(string ubicacion, bool dryRun = false)
    {
        string json = ubicacion.StartsWith("http://", StringComparison.OrdinalIgnoreCase)
                   || ubicacion.StartsWith("https://", StringComparison.OrdinalIgnoreCase)
            ? new HttpClient { Timeout = TimeSpan.FromSeconds(25) }.GetStringAsync(ubicacion).GetAwaiter().GetResult()
            : File.ReadAllText(ubicacion);
        var root = JsonNode.Parse(json)!;
        var mapC = Cursos.ToDictionary(c => c.Id, c => c);
        var mapCe = Centros.ToDictionary(c => c.Id, c => c);
        int nc = 0, nce = 0;
        foreach (var n in root["centros"]?.AsArray() ?? [])
        {
            var ce = LeerCentro(n!);
            if (!mapCe.TryGetValue(ce.Id, out var viejo) || viejo != ce) { mapCe[ce.Id] = ce; nce++; }
        }
        foreach (var n in root["cursos"]?.AsArray() ?? [])
        {
            var c = LeerCurso(n!);
            if (!mapC.TryGetValue(c.Id, out var viejo) || viejo != c) { mapC[c.Id] = c; nc++; }
        }
        if (!dryRun)
        {
            Cursos = mapC.Values.ToList();
            Centros = mapCe.Values.ToList();
            Guardar();
        }
        return new Dictionary<string, int>
        {
            ["centros_actualizados"] = nce, ["cursos_actualizados"] = nc,
            ["total_cursos"] = dryRun ? Cursos.Count : Cursos.Count,
            ["total_centros"] = Centros.Count
        };
    }

    public Dictionary<string, object> Verificar()
    {
        var problemas = new List<string>();
        var idsCentros = Centros.Select(c => c.Id).ToHashSet();
        var idsCursos = new HashSet<string>();
        foreach (var ce in Centros)
            if (string.IsNullOrWhiteSpace(ce.Nombre) || string.IsNullOrWhiteSpace(ce.Ccaa)
                || string.IsNullOrWhiteSpace(ce.Provincia)) problemas.Add("Centro incompleto: " + ce.Id);
        string[] fuentes = ["sepe", "gratuito", "privado"];
        foreach (var c in Cursos)
        {
            if (!idsCursos.Add(c.Id)) problemas.Add("Curso duplicado: " + c.Id);
            if (string.IsNullOrWhiteSpace(c.Titulo) || string.IsNullOrWhiteSpace(c.Descripcion))
                problemas.Add("Curso sin título/descripción: " + c.Id);
            if (!fuentes.Contains(c.Fuente)) problemas.Add("Fuente inválida: " + c.Id);
            if (!string.IsNullOrEmpty(c.CentroId) && !idsCentros.Contains(c.CentroId))
                problemas.Add("Centro inexistente: " + c.CentroId);
        }
        return new Dictionary<string, object>
        {
            ["ok"] = problemas.Count == 0, ["cursos"] = Cursos.Count, ["centros"] = Centros.Count,
            ["inscripciones"] = Inscripciones.Count, ["problemas"] = problemas
        };
    }

    private const string LetraDni = "TRWAGMYFPDXBNJZSQVHLCKE";
    public static bool ValidarDni(string valor)
    {
        string v = Regex.Replace(valor, @"[\s\-]", "").ToUpperInvariant();
        if (!Regex.IsMatch(v, @"^[0-9XYZ]?[0-9]{7}[A-Z]$")) return false;
        string num = v.Length == 9 && "XYZ".Contains(v[0])
            ? (v[0] switch { 'X' => "0", 'Y' => "1", _ => "2" }) + v[1..8]
            : v[..8];
        return LetraDni[int.Parse(num) % 23] == v[^1];
    }

    public static List<string> ValidarFormulario(Dictionary<string, string> d)
    {
        var errores = new List<string>();
        foreach (string k in new[] { "nombre", "apellidos", "dni", "email", "telefono" })
            if (string.IsNullOrWhiteSpace(d.GetValueOrDefault(k))) errores.Add("Falta " + k);
        if (!bool.TryParse(d.GetValueOrDefault("consentimiento"), out bool cons) || !cons)
            errores.Add("Debe aceptar el consentimiento RGPD");
        if (!string.IsNullOrWhiteSpace(d.GetValueOrDefault("dni")) && !ValidarDni(d["dni"]))
            errores.Add("DNI/NIE inválido");
        if (!string.IsNullOrWhiteSpace(d.GetValueOrDefault("email"))
            && !Regex.IsMatch(d["email"], @"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$")) errores.Add("Correo inválido");
        if (!string.IsNullOrWhiteSpace(d.GetValueOrDefault("telefono"))
            && !Regex.IsMatch(Regex.Replace(d["telefono"], @"[\s\-+]", ""), @"^[0-9]{9,15}$"))
            errores.Add("Teléfono inválido");
        return errores;
    }

    public Inscripcion Inscribir(string cursoId, Dictionary<string, string> datos)
    {
        var c = CursoPorId(cursoId) ?? throw new ArgumentException("No existe el curso " + cursoId);
        var errores = ValidarFormulario(datos);
        if (errores.Count > 0) throw new ArgumentException(string.Join("; ", errores));
        var ins = new Inscripcion("INS-" + Guid.NewGuid().ToString("N")[..8].ToUpperInvariant(),
            c.Id, c.Titulo, c.CentroNombre, datos["nombre"].Trim(), datos["apellidos"].Trim(),
            datos["dni"].Trim().ToUpperInvariant(), datos["email"].Trim(), datos["telefono"].Trim(),
            datos.GetValueOrDefault("fecha_nacimiento", ""), datos.GetValueOrDefault("provincia", ""),
            datos.GetValueOrDefault("situacion_laboral", ""), datos.GetValueOrDefault("comentarios", ""),
            bool.Parse(datos.GetValueOrDefault("consentimiento", "false")),
            DateTimeOffset.UtcNow.ToString("o"));
        Inscripciones.Add(ins);
        Guardar();
        return ins;
    }
}
