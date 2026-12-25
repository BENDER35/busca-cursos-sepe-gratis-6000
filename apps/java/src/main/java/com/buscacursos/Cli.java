package com.buscacursos;

import java.nio.file.Path;
import java.util.*;

/** Interfaz de línea de comandos de la edición Java. */
public final class Cli {
    private Cli() {}

    public static void ejecutar(Core core, String[] args) throws Exception {
        if (args.length == 0 || args[0].equals("--help") || args[0].equals("help")) {
            System.out.println("""
                    BuscaCursos SEPE · Java Edition v1.0.0
                    Uso: java -jar buscacursos-java.jar <comando> [opciones]

                    Comandos:
                      buscar [--q TEXTO] [--descripcion TEXTO] [--fuente sepe|gratuito|privado]
                             [--familia CODIGO] [--provincia PROV] [--modalidad MOD]
                             [--gratis] [--horas-min N] [--precio-max N] [--ordenar titulo|horas|precio]
                      curso ID [--pdf RUTA] [--docx RUTA] [--csv RUTA]
                      exportar --ids ID1,ID2 -o listado.csv
                      inscribir --curso ID --nombre N --apellidos A --dni D --email E --telefono T
                      centros [--q TEXTO] [--ccaa CCAA]
                      actualizar --feed RUTA_O_URL
                      verificar
                      gui
                    """);
            return;
        }
        String cmd = args[0];
        Map<String, String> op = new HashMap<>();
        for (int i = 1; i < args.length; i++) {
            if (args[i].startsWith("--") && i + 1 < args.length) op.put(args[i].substring(2), args[++i]);
            else if (args[i].equals("--gratis")) op.put("gratis", "true");
            else op.put(args[i], "");
        }
        switch (cmd) {
            case "buscar" -> {
                Integer hmin = op.containsKey("horas-min") ? Integer.parseInt(op.get("horas-min")) : null;
                Double pmax = op.containsKey("precio-max") ? Double.parseDouble(op.get("precio-max")) : null;
                List<Core.Curso> res = core.buscar(op.getOrDefault("q",""), op.getOrDefault("descripcion",""),
                        op.getOrDefault("familia",""), op.getOrDefault("fuente",""),
                        op.getOrDefault("provincia",""), op.getOrDefault("modalidad",""),
                        op.containsKey("gratis"), hmin, pmax, op.getOrDefault("ordenar","relevancia"));
                res.forEach(c -> System.out.println(c.id() + " | " + c.fuente().toUpperCase() + " | "
                        + c.precioTexto() + " | " + c.horas() + "h | " + c.titulo() + " | " + c.centro_nombre()));
                System.out.println(res.size() + " curso(s) encontrado(s).");
            }
            case "curso" -> {
                Core.Curso c = core.curso(op.getOrDefault("id", args.length > 1 ? args[1] : ""));
                if (c == null) { System.err.println("Curso no encontrado"); return; }
                Core.Centro ce = core.centro(c.centro_id());
                System.out.println(c.titulo() + "\n" + "=".repeat(70) + "\n" + c.descripcion()
                        + "\nCentro: " + c.centro_nombre() + " · " + c.precioTexto() + " · " + c.horas() + " h");
                if (op.containsKey("pdf")) Exporters.guardar(Exporters.pdf(Exporters.ficha(c, ce)), Path.of(op.get("pdf")));
                if (op.containsKey("docx")) Exporters.guardar(Exporters.docx(Exporters.ficha(c, ce)), Path.of(op.get("docx")));
                if (op.containsKey("csv")) Exporters.guardar(Exporters.csv(List.of(c)), Path.of(op.get("csv")));
            }
            case "exportar" -> {
                List<Core.Curso> sel = new ArrayList<>();
                for (String id : op.getOrDefault("ids","").split(","))
                    if (!id.isBlank() && core.curso(id.trim()) != null) sel.add(core.curso(id.trim()));
                if (sel.isEmpty()) { System.err.println("No hay cursos válidos"); return; }
                String out = op.getOrDefault("o", "listado_cursos.csv");
                if (out.toLowerCase().endsWith(".pdf")) Exporters.guardar(Exporters.pdf(Exporters.ficha(sel.get(0), core.centro(sel.get(0).centro_id()))), Path.of(out));
                else if (out.toLowerCase().endsWith(".docx")) Exporters.guardar(Exporters.docx(Exporters.ficha(sel.get(0), core.centro(sel.get(0).centro_id()))), Path.of(out));
                else Exporters.guardar(Exporters.csv(sel), Path.of(out));
                System.out.println("Exportados " + sel.size() + " cursos a " + out);
            }
            case "inscribir" -> {
                String id = op.getOrDefault("curso", "");
                Map<String,String> d = new HashMap<>(op);
                d.putIfAbsent("consentimiento", "true");
                Core.Inscripcion ins = core.inscribir(id, d);
                String ruta = op.get("exportar");
                if (ruta != null) Exporters.guardar(Exporters.pdf(Exporters.fichaInscripcion(ins)), Path.of(ruta));
                System.out.println("Preinscripción local guardada: " + ins.id() + " (" + ins.curso_titulo() + ")");
            }
            case "centros" -> core.buscarCentros(op.getOrDefault("q",""), op.getOrDefault("ccaa",""))
                    .forEach(ce -> System.out.println(ce.id() + " | " + ce.nombre() + " | "
                            + ce.provincia() + " (" + ce.ccaa() + ") | " + ce.tipo()));
            case "actualizar" -> {
                String feed = op.getOrDefault("feed", core.raiz().resolve("data/feed_ejemplo.json").toString());
                System.out.println(core.actualizar(feed));
            }
            case "verificar" -> System.out.println(core.verificar());
            case "gui" -> SwingUI.lanzar(core);
            default -> throw new IllegalArgumentException("Comando desconocido: " + cmd);
        }
    }
}
