package com.buscacursos;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.nio.charset.Charset;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.zip.ZipEntry;
import java.util.zip.ZipOutputStream;

/** Exportación PDF, DOCX y CSV en Java sin dependencias adicionales. */
public final class Exporters {
    private Exporters() {}

    public static List<String[]> ficha(Core.Curso c, Core.Centro ce) {
        List<String[]> l = new ArrayList<>();
        l.add(new String[]{"titulo", c.titulo()});
        l.add(new String[]{"subtitulo", "Ficha del curso · " + c.id() + " · Fuente: " + c.fuente().toUpperCase()});
        l.add(new String[]{"titulo2", "Datos generales"});
        l.add(new String[]{"normal", "Familia profesional: " + c.familia() + " (" + c.codigo_especialidad() + ")"});
        l.add(new String[]{"normal", "Centro: " + c.centro_nombre() + " [" + c.centro_id() + "]"});
        l.add(new String[]{"normal", "Ubicación: " + c.provincia() + " (" + c.ccaa() + ")"});
        l.add(new String[]{"normal", "Modalidad: " + c.modalidad() + " · Duración: " + c.horas() + " horas · Precio: " + c.precioTexto()});
        l.add(new String[]{"normal", "Certificación: " + c.certificado()});
        l.add(new String[]{"normal", "Plazas: " + c.plazas() + " · Inicio: " + c.fecha_inicio()});
        l.add(new String[]{"normal", "Enlace oficial: " + c.url()});
        l.add(new String[]{"titulo2", "Descripción"});
        l.add(new String[]{"normal", c.descripcion()});
        if (!c.requisitos().isEmpty()) {
            l.add(new String[]{"titulo2", "Requisitos"});
            l.add(new String[]{"normal", c.requisitos()});
        }
        if (!c.destinatarios().isEmpty()) {
            l.add(new String[]{"titulo2", "Destinatarios"});
            l.add(new String[]{"normal", c.destinatarios()});
        }
        if (ce != null) {
            l.add(new String[]{"titulo2", "Datos del centro de formación"});
            l.add(new String[]{"normal", ce.nombre() + " · " + ce.tipo() + " · " + ce.municipio() + ", " + ce.provincia()});
            if (!ce.direccion().isEmpty()) l.add(new String[]{"normal", "Dirección: " + ce.direccion() + " (" + ce.codigo_postal() + ")"});
            if (!ce.telefono().isEmpty() || !ce.email().isEmpty())
                l.add(new String[]{"normal", "Contacto: " + ce.telefono() + " · " + ce.email()});
            if (!ce.web().isEmpty()) l.add(new String[]{"normal", "Web: " + ce.web()});
            if (!ce.notas().isEmpty()) l.add(new String[]{"normal", "Notas: " + ce.notas()});
        }
        l.add(new String[]{"pie", "Generado por BuscaCursos SEPE v1.0.0 · " + Instant.now()});
        l.add(new String[]{"pie", "Confirme siempre la oferta vigente en la fuente oficial antes de inscribirse."});
        return l;
    }

    public static List<String[]> fichaInscripcion(Core.Inscripcion i) {
        List<String[]> l = new ArrayList<>();
        l.add(new String[]{"titulo", "Ficha de preinscripción local"});
        l.add(new String[]{"subtitulo", "Documento personal; no constituye inscripción oficial."});
        l.add(new String[]{"titulo2", "Curso seleccionado"});
        l.add(new String[]{"normal", i.curso_titulo() + " (" + i.curso_id() + ")"});
        l.add(new String[]{"normal", "Centro: " + i.centro_nombre()});
        l.add(new String[]{"titulo2", "Datos del solicitante"});
        l.add(new String[]{"normal", "Nombre y apellidos: " + i.nombre() + " " + i.apellidos()});
        l.add(new String[]{"normal", "DNI/NIE: " + i.dni() + " · Nacimiento: " + i.fecha_nacimiento()});
        l.add(new String[]{"normal", "Email: " + i.email() + " · Teléfono: " + i.telefono()});
        l.add(new String[]{"normal", "Provincia: " + i.provincia() + " · Situación laboral: " + i.situacion_laboral()});
        l.add(new String[]{"titulo2", "Observaciones"});
        l.add(new String[]{"normal", i.comentarios().isEmpty() ? "Sin observaciones." : i.comentarios()});
        l.add(new String[]{"pie", "Registro local: " + i.id() + " · " + i.fecha_creacion()});
        return l;
    }

    private static String pdfEscape(String s) {
        // Helvetica / WinAnsiEncoding: cubre español, alemán, catalán, gallego y euskera
        Charset cp1252 = Charset.forName("Cp1252");
        String cod = new String(s.getBytes(cp1252), cp1252);
        return cod.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)");
    }

    private static List<String> wrap(String texto, int ancho) {
        List<String> out = new ArrayList<>();
        String actual = "";
        for (String palabra : texto.replaceAll("[\\r\\t]", " ").split(" ")) {
            String cand = actual.isEmpty() ? palabra : actual + " " + palabra;
            if (cand.length() > ancho && !actual.isEmpty()) { out.add(actual); actual = palabra; }
            else actual = cand;
        }
        if (!actual.isEmpty()) out.add(actual);
        return out.isEmpty() ? List.of("") : out;
    }

    public static byte[] pdf(List<String[]> lineas) {
        double W = 595.28, H = 841.89, MX = 50, MY = 55;
        List<List<String[]>> paginas = new ArrayList<>();
        List<String[]> pag = new ArrayList<>();
        double y = H - MY;
        for (String[] item : lineas) {
            String estilo = item[0], texto = item[1];
            double size = estilo.equals("titulo") ? 16 : estilo.equals("titulo2") ? 12
                    : estilo.equals("subtitulo") ? 10 : estilo.equals("pie") ? 8 : 10;
            double inter = size + 4;
            double salto = estilo.equals("titulo") ? 18 : estilo.equals("titulo2") ? 12
                    : estilo.equals("subtitulo") ? 12 : estilo.equals("pie") ? 6 : 5;
            int ancho = Math.max(20, (int)((W - 2*MX) / (size * 0.50)));
            for (String frag : wrap(texto, ancho)) {
                if (y - inter < MY) { paginas.add(pag); pag = new ArrayList<>(); y = H - MY; }
                pag.add(new String[]{String.valueOf(y), estilo.equals("titulo") || estilo.equals("titulo2") ? "F2" : "F1",
                        String.valueOf((int)size), frag});
                y -= inter;
            }
            y -= salto;
        }
        if (!pag.isEmpty() || paginas.isEmpty()) paginas.add(pag);
        List<byte[]> objs = new ArrayList<>();
        int cat = addObj(objs, new byte[0]);
        int pages = addObj(objs, new byte[0]);
        int f1 = addObj(objs, "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>".getBytes(StandardCharsets.US_ASCII));
        int f2 = addObj(objs, "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>".getBytes(StandardCharsets.US_ASCII));
        StringBuilder kids = new StringBuilder();
        for (List<String[]> p : paginas) {
            StringBuilder st = new StringBuilder("BT\n");
            for (String[] ins : p)
                st.append('/').append(ins[1]).append(' ').append(ins[2]).append(" Tf 1 0 0 1 ")
                  .append((int)MX).append(' ').append(ins[0]).append(" Tm (")
                  .append(pdfEscape(ins[3])).append(") Tj\n");
            st.append("ET\n");
            byte[] stream = st.toString().getBytes(Charset.forName("Cp1252"));
            int content = addObj(objs, ("<< /Length " + stream.length + " >>\nstream\n").getBytes(StandardCharsets.US_ASCII));
            // Reemplazar el objeto recién añadido concatenando stream + endstream
            objs.set(content - 1, concat(objs.get(content - 1), concat(stream, "\nendstream".getBytes(StandardCharsets.US_ASCII))));
            int pid = addObj(objs, ("<< /Type /Page /Parent " + pages + " 0 R /MediaBox [0 0 " + W + " " + H
                    + "] /Resources << /Font << /F1 " + f1 + " 0 R /F2 " + f2 + " 0 R >> >> /Contents "
                    + content + " 0 R >>").getBytes(StandardCharsets.US_ASCII));
            if (kids.length() > 0) kids.append(' ');
            kids.append(pid).append(" 0 R");
        }
        objs.set(cat - 1, ("<< /Type /Catalog /Pages " + pages + " 0 R >>").getBytes(StandardCharsets.US_ASCII));
        objs.set(pages - 1, ("<< /Type /Pages /Kids [" + kids + "] /Count " + paginas.size() + " >>").getBytes(StandardCharsets.US_ASCII));
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        escribir(out, "%PDF-1.4\n%\u00e2\u00e3\u00cf\u00d3\n".getBytes(Charset.forName("Cp1252")));
        int[] offsets = new int[objs.size() + 1];
        for (int i = 0; i < objs.size(); i++) {
            offsets[i + 1] = out.size();
            escribir(out, (i + 1 + " 0 obj\n").getBytes(StandardCharsets.US_ASCII));
            escribir(out, objs.get(i));
            escribir(out, "\nendobj\n".getBytes(StandardCharsets.US_ASCII));
        }
        int xref = out.size();
        escribir(out, ("xref\n0 " + (objs.size() + 1) + "\n0000000000 65535 f \n").getBytes(StandardCharsets.US_ASCII));
        for (int i = 1; i < offsets.length; i++)
            escribir(out, String.format("%010d 00000 n \n", offsets[i]).getBytes(StandardCharsets.US_ASCII));
        escribir(out, ("trailer\n<< /Size " + (objs.size() + 1) + " /Root " + cat + " 0 R >>\nstartxref\n" + xref + "\n%%EOF\n")
                .getBytes(StandardCharsets.US_ASCII));
        return out.toByteArray();
    }

    private static void escribir(ByteArrayOutputStream out, byte[] datos) {
        out.write(datos, 0, datos.length);
    }

    private static int addObj(List<byte[]> objs, byte[] body) { objs.add(body); return objs.size(); }
    private static byte[] concat(byte[] a, byte[] b) {
        byte[] r = new byte[a.length + b.length];
        System.arraycopy(a, 0, r, 0, a.length);
        System.arraycopy(b, 0, r, a.length, b.length);
        return r;
    }

    private static String xml(String s) {
        return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
                .replace("\"","&quot;").replace("'","&apos;");
    }

    public static byte[] docx(List<String[]> lineas) throws IOException {
        StringBuilder pars = new StringBuilder();
        for (String[] item : lineas) {
            String e = item[0], t = xml(item[1]);
            String ppr = e.equals("titulo") ? "<w:pPr><w:pStyle w:val=\"Title\"/></w:pPr>"
                    : e.equals("titulo2") ? "<w:pPr><w:pStyle w:val=\"Heading2\"/><w:spacing w:before=\"160\"/></w:pPr>"
                    : e.equals("subtitulo") ? "<w:pPr><w:pStyle w:val=\"Subtitle\"/></w:pPr>"
                    : "<w:pPr><w:spacing w:after=\"60\"/></w:pPr>";
            String rpr = e.equals("titulo") ? "<w:rPr><w:b/><w:sz w:val=\"32\"/></w:rPr>"
                    : e.equals("titulo2") ? "<w:rPr><w:b/><w:sz w:val=\"24\"/></w:rPr>"
                    : e.equals("pie") ? "<w:rPr><w:i/><w:sz w:val=\"16\"/></w:rPr>" : "";
            pars.append("<w:p>").append(ppr).append("<w:r>").append(rpr)
                .append("<w:t xml:space=\"preserve\">").append(t).append("</w:t></w:r></w:p>");
        }
        String document = "<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>"
                + "<w:document xmlns:w=\"http://schemas.openxmlformats.org/wordprocessingml/2006/main\">"
                + "<w:body>" + pars + "<w:sectPr><w:pgSz w:w=\"11906\" w:h=\"16838\"/>"
                + "<w:pgMar w:top=\"1417\" w:right=\"1417\" w:bottom=\"1417\" w:left=\"1417\"/></w:sectPr>"
                + "</w:body></w:document>";
        ByteArrayOutputStream buf = new ByteArrayOutputStream();
        try (ZipOutputStream z = new ZipOutputStream(buf)) {
            escribir(z, "[Content_Types].xml", "<?xml version=\"1.0\" encoding=\"UTF-8\"?>"
                    + "<Types xmlns=\"http://schemas.openxmlformats.org/package/2006/content-types\">"
                    + "<Default Extension=\"rels\" ContentType=\"application/vnd.openxmlformats-package.relationships+xml\"/>"
                    + "<Default Extension=\"xml\" ContentType=\"application/xml\"/>"
                    + "<Override PartName=\"/word/document.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml\"/>"
                    + "</Types>");
            escribir(z, "_rels/.rels", "<?xml version=\"1.0\" encoding=\"UTF-8\"?>"
                    + "<Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\">"
                    + "<Relationship Id=\"rId1\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument\" Target=\"word/document.xml\"/>"
                    + "</Relationships>");
            escribir(z, "word/document.xml", document);
        }
        return buf.toByteArray();
    }

    private static void escribir(ZipOutputStream z, String ruta, String contenido) throws IOException {
        z.putNextEntry(new ZipEntry(ruta));
        z.write(contenido.getBytes(StandardCharsets.UTF_8));
        z.closeEntry();
    }

    public static byte[] csv(List<Core.Curso> cursos) {
        String[] cols = {"id","titulo","fuente","familia","codigo_especialidad","centro_id",
                "centro_nombre","ccaa","provincia","modalidad","horas","precio","gratuito",
                "certificado","requisitos","destinatarios","fecha_inicio","fecha_fin",
                "plazas","url","palabras_clave","descripcion","actualizado"};
        StringBuilder sb = new StringBuilder();
        sb.append(String.join(";", cols)).append("\n");
        for (Core.Curso c : cursos) {
            String[] vals = {c.id(), c.titulo(), c.fuente(), c.familia(), c.codigo_especialidad(),
                    c.centro_id(), c.centro_nombre(), c.ccaa(), c.provincia(), c.modalidad(),
                    String.valueOf(c.horas()), String.valueOf(c.precio()), String.valueOf(c.gratuito()),
                    c.certificado(), c.requisitos(), c.destinatarios(), c.fecha_inicio(),
                    c.fecha_fin(), String.valueOf(c.plazas()), c.url(),
                    String.join(", ", c.palabras_clave()), c.descripcion(), c.actualizado()};
            for (int i = 0; i < vals.length; i++) {
                if (i > 0) sb.append(';');
                sb.append('"').append(vals[i].replace("\"", "\"\"")).append('"');
            }
            sb.append('\n');
        }
        byte[] utf8 = sb.toString().getBytes(StandardCharsets.UTF_8);
        return concat(new byte[]{(byte)0xEF, (byte)0xBB, (byte)0xBF}, utf8);
    }

    public static void guardar(byte[] datos, Path ruta) throws IOException {
        if (ruta.getParent() != null) Files.createDirectories(ruta.getParent());
        Files.write(ruta, datos);
    }
}
