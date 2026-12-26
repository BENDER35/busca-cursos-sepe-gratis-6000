package com.buscacursos;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.text.Normalizer;
import java.time.Instant;
import java.util.*;
import java.util.regex.Pattern;
import java.util.stream.Collectors;

/** Modelo, carga de datos, búsqueda, verificación, actualización y preinscripción. */
public final class Core {
    public static final ObjectMapper MAPPER = new ObjectMapper();

    public record Centro(String id, String nombre, String ccaa, String provincia, String municipio,
                         String direccion, String codigo_postal, String telefono, String email,
                         String web, String tipo, List<String> modalidades, String fuente,
                         boolean verificado, String notas, String actualizado) {
        public String searchText() {
            return norm(id + " " + nombre + " " + ccaa + " " + provincia + " " + municipio
                    + " " + direccion + " " + tipo + " " + notas);
        }
    }

    public record Curso(String id, String titulo, String descripcion, String fuente, String familia,
                        String codigo_especialidad, String centro_id, String centro_nombre, String ccaa,
                        String provincia, String modalidad, int horas, double precio, boolean gratuito,
                        String certificado, String requisitos, String destinatarios, String fecha_inicio,
                        String fecha_fin, int plazas, String url, List<String> palabras_clave,
                        String idioma, String actualizado) {
        public String searchText() {
            return norm(String.join(" ", id, titulo, descripcion, fuente, familia, codigo_especialidad,
                    centro_nombre, ccaa, provincia, modalidad, certificado, requisitos, destinatarios,
                    String.join(" ", palabras_clave)));
        }
        public String precioTexto() {
            return (gratuito || precio == 0) ? "Gratis" : String.format(new Locale("es", "ES"), "%.2f €", precio);
        }
    }

    public record Inscripcion(String id, String curso_id, String curso_titulo, String centro_nombre,
                              String nombre, String apellidos, String dni, String email, String telefono,
                              String fecha_nacimiento, String provincia, String situacion_laboral,
                              String comentarios, boolean consentimiento, String fecha_creacion) {}

    public static String norm(String texto) {
        if (texto == null) return "";
        String n = Normalizer.normalize(texto, Normalizer.Form.NFKD)
                .replaceAll("\\p{InCombiningDiacriticalMarks}+", "");
        return n.replaceAll("\\s+", " ").trim().toLowerCase(Locale.ROOT);
    }

    private final Path raiz;
    public List<Curso> cursos = new ArrayList<>();
    public List<Centro> centros = new ArrayList<>();
    public List<Inscripcion> inscripciones = new ArrayList<>();

    /** raiz es la carpeta con data/cursos.json y data/centros.json. */
    public Core(Path raiz) throws IOException {
        this.raiz = resolverRaizDatos(raiz);
        recargar();
        Path ins = this.raiz.resolve("data/inscripciones.json");
        if (Files.exists(ins)) {
            JsonNode arr = MAPPER.readTree(ins.toFile());
            for (JsonNode n : arr) {
                inscripciones.add(new Inscripcion(text(n, "id"), text(n, "curso_id"), text(n, "curso_titulo"),
                        text(n, "centro_nombre"), text(n, "nombre"), text(n, "apellidos"), text(n, "dni"),
                        text(n, "email"), text(n, "telefono"), text(n, "fecha_nacimiento"),
                        text(n, "provincia"), text(n, "situacion_laboral"), text(n, "comentarios"),
                        n.path("consentimiento").asBoolean(), text(n, "fecha_creacion")));
            }
        }
    }

    public Path raiz() { return raiz; }

    /**
     * Si los datos empaquetados están en una ruta no escribible (p.ej. /usr/share),
     * copia la semilla al directorio del usuario para permitir actualizaciones.
     */
    private static Path resolverRaizDatos(Path raiz) throws IOException {
        Path datos = raiz.resolve("data");
        if (Files.isWritable(datos) || !Files.exists(datos.resolve("cursos.json"))) {
            return raiz;
        }
        String home = System.getProperty("user.home");
        String xdg = System.getenv("XDG_DATA_HOME");
        Path base = (xdg != null && !xdg.isBlank()) ? Path.of(xdg) : Path.of(home, ".local", "share");
        Path user = base.resolve("buscacursos");
        Files.createDirectories(user.resolve("data"));
        for (String nombre : List.of("cursos.json", "centros.json", "familias.json", "feed_ejemplo.json")) {
            Path src = datos.resolve(nombre);
            Path dst = user.resolve("data").resolve(nombre);
            if (Files.exists(src) && !Files.exists(dst)) {
                Files.copy(src, dst);
            }
        }
        Path ins = datos.resolve("inscripciones.json");
        Path insDst = user.resolve("data").resolve("inscripciones.json");
        if (Files.exists(ins) && !Files.exists(insDst)) Files.copy(ins, insDst);
        return user;
    }

    public void recargar() throws IOException {
        cursos.clear(); centros.clear();
        Path cp = raiz.resolve("data/cursos.json");
        Path ce = raiz.resolve("data/centros.json");
        if (Files.exists(cp)) {
            for (JsonNode n : MAPPER.readTree(cp.toFile())) cursos.add(parseCurso(n));
        }
        if (Files.exists(ce)) {
            for (JsonNode n : MAPPER.readTree(ce.toFile())) centros.add(parseCentro(n));
        }
    }

    private static String text(JsonNode n, String k) { return n.path(k).asText(""); }
    private static List<String> listaTexto(JsonNode n, String k) {
        List<String> out = new ArrayList<>();
        JsonNode v = n.path(k);
        if (v.isArray()) v.forEach(x -> out.add(x.asText()));
        else if (!v.isMissingNode() && !v.asText().isEmpty()) out.add(v.asText());
        return out;
    }

    private static Curso parseCurso(JsonNode n) {
        return new Curso(text(n,"id"), text(n,"titulo"), text(n,"descripcion"),
                n.path("fuente").asText("sepe"), text(n,"familia"), text(n,"codigo_especialidad"),
                text(n,"centro_id"), text(n,"centro_nombre"), text(n,"ccaa"), text(n,"provincia"),
                n.path("modalidad").asText("presencial"), n.path("horas").asInt(),
                n.path("precio").asDouble(), n.path("gratuito").asBoolean(),
                text(n,"certificado"), text(n,"requisitos"), text(n,"destinatarios"),
                text(n,"fecha_inicio"), text(n,"fecha_fin"), n.path("plazas").asInt(),
                text(n,"url"), listaTexto(n,"palabras_clave"), n.path("idioma").asText("es"),
                text(n,"actualizado"));
    }

    private static Centro parseCentro(JsonNode n) {
        return new Centro(text(n,"id"), text(n,"nombre"), text(n,"ccaa"), text(n,"provincia"),
                text(n,"municipio"), text(n,"direccion"), text(n,"codigo_postal"),
                text(n,"telefono"), text(n,"email"), text(n,"web"),
                n.path("tipo").asText("publico"), listaTexto(n,"modalidades"),
                n.path("fuente").asText("semilla"), n.path("verificado").asBoolean(),
                text(n,"notas"), text(n,"actualizado"));
    }

    private static ObjectNode cursoJson(Curso c) {
        ObjectNode n = MAPPER.createObjectNode();
        n.put("id", c.id()); n.put("titulo", c.titulo()); n.put("descripcion", c.descripcion());
        n.put("fuente", c.fuente()); n.put("familia", c.familia());
        n.put("codigo_especialidad", c.codigo_especialidad()); n.put("centro_id", c.centro_id());
        n.put("centro_nombre", c.centro_nombre()); n.put("ccaa", c.ccaa());
        n.put("provincia", c.provincia()); n.put("modalidad", c.modalidad());
        n.put("horas", c.horas()); n.put("precio", c.precio()); n.put("gratuito", c.gratuito());
        n.put("certificado", c.certificado()); n.put("requisitos", c.requisitos());
        n.put("destinatarios", c.destinatarios()); n.put("fecha_inicio", c.fecha_inicio());
        n.put("fecha_fin", c.fecha_fin()); n.put("plazas", c.plazas()); n.put("url", c.url());
        ArrayNode kw = n.putArray("palabras_clave"); c.palabras_clave().forEach(kw::add);
        n.put("idioma", c.idioma()); n.put("actualizado", c.actualizado());
        return n;
    }

    private static ObjectNode centroJson(Centro c) {
        ObjectNode n = MAPPER.createObjectNode();
        n.put("id", c.id()); n.put("nombre", c.nombre()); n.put("ccaa", c.ccaa());
        n.put("provincia", c.provincia()); n.put("municipio", c.municipio());
        n.put("direccion", c.direccion()); n.put("codigo_postal", c.codigo_postal());
        n.put("telefono", c.telefono()); n.put("email", c.email()); n.put("web", c.web());
        n.put("tipo", c.tipo());
        ArrayNode m = n.putArray("modalidades"); c.modalidades().forEach(m::add);
        n.put("fuente", c.fuente()); n.put("verificado", c.verificado());
        n.put("notas", c.notas()); n.put("actualizado", c.actualizado());
        return n;
    }

    public Curso curso(String id) {
        return cursos.stream().filter(c -> c.id().equals(id)).findFirst().orElse(null);
    }
    public Centro centro(String id) {
        return centros.stream().filter(c -> c.id().equals(id)).findFirst().orElse(null);
    }

    /** Filtro de búsqueda: palabras clave, descripción, fuente, familia, provincia, modalidad, horas, precio. */
    public List<Curso> buscar(String q, String descripcion, String familia, String fuente,
                              String provincia, String modalidad, boolean soloGratis,
                              Integer horasMin, Double precioMax, String ordenar) {
        List<String> terminos = Arrays.stream(norm(q).split("[\\s,;]+")).filter(s -> !s.isEmpty()).toList();
        List<String> descTerms = Arrays.stream(norm(descripcion).split("[\\s,;]+")).filter(s -> !s.isEmpty()).toList();
        List<Curso> out = new ArrayList<>();
        for (Curso c : cursos) {
            if (!fuente.isEmpty() && !norm(c.fuente()).equals(norm(fuente))) continue;
            if (!modalidad.isEmpty() && !norm(c.modalidad()).equals(norm(modalidad))) continue;
            if (!provincia.isEmpty() && !norm(c.provincia()).contains(norm(provincia))) continue;
            if (!familia.isEmpty() && !norm(c.familia() + " " + c.codigo_especialidad()).contains(norm(familia))) continue;
            if (soloGratis && !(c.gratuito() || c.precio() == 0)) continue;
            if (horasMin != null && c.horas() < horasMin) continue;
            if (precioMax != null && c.precio() > precioMax) continue;
            String txt = c.searchText();
            if (!terminos.stream().allMatch(txt::contains)) continue;
            String desc = norm(c.descripcion() + " " + c.requisitos() + " " + c.destinatarios());
            if (!descTerms.stream().allMatch(desc::contains)) continue;
            out.add(c);
        }
        if ("titulo".equals(ordenar)) out.sort(Comparator.comparing(c -> norm(c.titulo())));
        else if ("horas".equals(ordenar)) out.sort(Comparator.comparingInt(Curso::horas).reversed());
        else if ("precio".equals(ordenar)) out.sort(Comparator.comparingDouble(Curso::precio));
        else out.sort((a, b) -> {
            int pa = (int) terminos.stream().filter(t -> norm(a.titulo()).contains(t)).count();
            int pb = (int) terminos.stream().filter(t -> norm(b.titulo()).contains(t)).count();
            return pb != pa ? Integer.compare(pb, pa) : norm(a.titulo()).compareTo(norm(b.titulo()));
        });
        return out;
    }

    public List<Centro> buscarCentros(String q, String ccaa) {
        List<String> terminos = Arrays.stream(norm(q).split("[\\s,;]+")).filter(s -> !s.isEmpty()).toList();
        return centros.stream()
                .filter(c -> ccaa.isEmpty() || norm(c.ccaa()).contains(norm(ccaa)))
                .filter(c -> terminos.stream().allMatch(t -> c.searchText().contains(t)))
                .sorted(Comparator.comparing(Centro::ccaa).thenComparing(Centro::nombre))
                .toList();
    }

    /** Actualiza cursos y centros desde un feed JSON local o remoto; devuelve resumen. */
    public Map<String, Integer> actualizar(String ubicacion) throws IOException, InterruptedException {
        String json;
        if (ubicacion.startsWith("http://") || ubicacion.startsWith("https://")) {
            HttpClient client = HttpClient.newBuilder().connectTimeout(java.time.Duration.ofSeconds(15)).build();
            HttpRequest req = HttpRequest.newBuilder(URI.create(ubicacion))
                    .header("User-Agent", "BuscaCursos-Java/1.0")
                    .timeout(java.time.Duration.ofSeconds(25)).GET().build();
            json = client.send(req, HttpResponse.BodyHandlers.ofString()).body();
        } else {
            json = Files.readString(Path.of(ubicacion), StandardCharsets.UTF_8);
        }
        JsonNode root = MAPPER.readTree(json);
        Map<String, Curso> mapC = cursos.stream().collect(Collectors.toMap(Curso::id, c -> c, (a,b)->a, LinkedHashMap::new));
        Map<String, Centro> mapCe = centros.stream().collect(Collectors.toMap(Centro::id, c -> c, (a,b)->a, LinkedHashMap::new));
        int[] cambios = {0, 0};
        for (JsonNode n : root.path("centros")) {
            Centro ce = parseCentro(n);
            Centro viejo = mapCe.get(ce.id());
            if (viejo == null || !viejo.equals(ce)) { mapCe.put(ce.id(), ce); cambios[0]++; }
        }
        for (JsonNode n : root.path("cursos")) {
            Curso c = parseCurso(n);
            Curso viejo = mapC.get(c.id());
            if (viejo == null || !viejo.equals(c)) { mapC.put(c.id(), c); cambios[1]++; }
        }
        cursos = new ArrayList<>(mapC.values());
        centros = new ArrayList<>(mapCe.values());
        guardar();
        return Map.of("centros_actualizados", cambios[0], "cursos_actualizados", cambios[1],
                "total_cursos", cursos.size(), "total_centros", centros.size());
    }

    public void guardar() throws IOException {
        ArrayNode arrC = MAPPER.createArrayNode();
        cursos.forEach(c -> arrC.add(cursoJson(c)));
        ArrayNode arrCe = MAPPER.createArrayNode();
        centros.forEach(c -> arrCe.add(centroJson(c)));
        Files.createDirectories(raiz.resolve("data"));
        MAPPER.writerWithDefaultPrettyPrinter().writeValue(raiz.resolve("data/cursos.json").toFile(), arrC);
        MAPPER.writerWithDefaultPrettyPrinter().writeValue(raiz.resolve("data/centros.json").toFile(), arrCe);
        ArrayNode arrI = MAPPER.createArrayNode();
        for (Inscripcion i : inscripciones) {
            ObjectNode n = MAPPER.createObjectNode();
            n.put("id", i.id()); n.put("curso_id", i.curso_id()); n.put("curso_titulo", i.curso_titulo());
            n.put("centro_nombre", i.centro_nombre()); n.put("nombre", i.nombre());
            n.put("apellidos", i.apellidos()); n.put("dni", i.dni()); n.put("email", i.email());
            n.put("telefono", i.telefono()); n.put("fecha_nacimiento", i.fecha_nacimiento());
            n.put("provincia", i.provincia()); n.put("situacion_laboral", i.situacion_laboral());
            n.put("comentarios", i.comentarios()); n.put("consentimiento", i.consentimiento());
            n.put("fecha_creacion", i.fecha_creacion());
            arrI.add(n);
        }
        MAPPER.writerWithDefaultPrettyPrinter().writeValue(raiz.resolve("data/inscripciones.json").toFile(), arrI);
    }

    public Map<String, Object> verificar() {
        List<String> problemas = new ArrayList<>();
        Set<String> idsC = new HashSet<>();
        Set<String> idsCentros = centros.stream().map(Centro::id).collect(Collectors.toSet());
        for (Centro ce : centros) {
            if (!idsCentros.contains(ce.id()) || ce.nombre().isBlank() || ce.ccaa().isBlank() || ce.provincia().isBlank())
                problemas.add("Centro incompleto: " + ce.id());
        }
        Set<String> fuentes = Set.of("sepe", "gratuito", "privado");
        for (Curso c : cursos) {
            if (!idsC.add(c.id())) problemas.add("Curso duplicado: " + c.id());
            if (c.titulo().isBlank() || c.descripcion().isBlank()) problemas.add("Curso sin título/descripción: " + c.id());
            if (!fuentes.contains(c.fuente())) problemas.add("Fuente inválida: " + c.id());
            if (!c.centro_id().isEmpty() && !idsCentros.contains(c.centro_id()))
                problemas.add("Centro inexistente: " + c.centro_id());
        }
        Map<String, Object> out = new LinkedHashMap<>();
        out.put("ok", problemas.isEmpty());
        out.put("cursos", cursos.size());
        out.put("centros", centros.size());
        out.put("inscripciones", inscripciones.size());
        out.put("problemas", problemas);
        return out;
    }

    private static final String LETRA_DNI = "TRWAGMYFPDXBNJZSQVHLCKE";
    public static boolean validarDni(String valor) {
        String v = valor.replaceAll("[\\s\\-]", "").toUpperCase(Locale.ROOT);
        if (!v.matches("[0-9XYZ]?[0-9]{7}[A-Z]")) return false;
        int numero;
        if ("XYZ".contains(v.substring(0, 1))) {
            String pref = Map.of("X","0","Y","1","Z","2").get(v.substring(0,1));
            numero = Integer.parseInt(pref + v.substring(1, 8));
        } else numero = Integer.parseInt(v.substring(0, 8));
        return LETRA_DNI.charAt(numero % 23) == v.charAt(8);
    }

    public static List<String> validarFormulario(Map<String, String> d) {
        List<String> errores = new ArrayList<>();
        for (String k : List.of("nombre","apellidos","dni","email","telefono"))
            if (d.getOrDefault(k, "").isBlank()) errores.add("Falta " + k);
        if (!Boolean.parseBoolean(d.getOrDefault("consentimiento", "false")))
            errores.add("Debe aceptar el consentimiento RGPD");
        if (!d.getOrDefault("dni", "").isBlank() && !validarDni(d.get("dni")))
            errores.add("DNI/NIE inválido");
        if (!d.getOrDefault("email", "").isBlank() && !d.get("email").matches("[^@\\s]+@[^@\\s]+\\.[^@\\s]{2,}"))
            errores.add("Correo electrónico inválido");
        if (!d.getOrDefault("telefono", "").isBlank() && !d.get("telefono").replaceAll("[\\s\\-+]","").matches("[0-9]{9,15}"))
            errores.add("Teléfono inválido");
        return errores;
    }

    public Inscripcion inscribir(String cursoId, Map<String, String> datos) throws IOException {
        Curso c = curso(cursoId);
        if (c == null) throw new IllegalArgumentException("No existe el curso " + cursoId);
        List<String> errores = validarFormulario(datos);
        if (!errores.isEmpty()) throw new IllegalArgumentException(String.join("; ", errores));
        Inscripcion ins = new Inscripcion("INS-" + UUID.randomUUID().toString().substring(0, 8).toUpperCase(Locale.ROOT),
                c.id(), c.titulo(), c.centro_nombre(), datos.get("nombre").trim(),
                datos.get("apellidos").trim(), datos.get("dni").trim().toUpperCase(Locale.ROOT),
                datos.get("email").trim(), datos.get("telefono").trim(),
                datos.getOrDefault("fecha_nacimiento", ""), datos.getOrDefault("provincia", ""),
                datos.getOrDefault("situacion_laboral", ""), datos.getOrDefault("comentarios", ""),
                Boolean.parseBoolean(datos.getOrDefault("consentimiento", "false")), Instant.now().toString());
        inscripciones.add(ins);
        guardar();
        return ins;
    }
}
