package com.buscacursos;

import android.content.Context;
import android.content.ContentValues;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.provider.MediaStore;
import android.webkit.JavascriptInterface;
import android.widget.Toast;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Capa de datos y exportación de la aplicación Android (APK). */
public final class Datos {
    private final Context ctx;
    private final MainActivity activity;

    public Datos(Context ctx, MainActivity activity) {
        this.ctx = ctx;
        this.activity = activity;
    }

    private String leerAsset(String nombre) throws Exception {
        try (InputStream is = ctx.getAssets().open(nombre)) {
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buf = new byte[8192];
            int n;
            while ((n = is.read(buf)) > 0) out.write(buf, 0, n);
            return out.toString("UTF-8");
        }
    }

    private File fichero(String nombre) { return new File(ctx.getFilesDir(), nombre); }

    private String leerJson(String nombre, String asset) throws Exception {
        File f = fichero(nombre);
        return f.exists() ? new String(java.nio.file.Files.readAllBytes(f.toPath()), StandardCharsets.UTF_8)
                          : leerAsset(asset);
    }

    private void escribirJson(String nombre, String contenido) throws Exception {
        try (FileOutputStream out = new FileOutputStream(fichero(nombre))) {
            out.write(contenido.getBytes(StandardCharsets.UTF_8));
        }
    }

    @JavascriptInterface
    public String getDatos() {
        try {
            JSONObject root = new JSONObject();
            root.put("cursos", new JSONArray(leerJson("cursos.json", "cursos.json")));
            root.put("centros", new JSONArray(leerJson("centros.json", "centros.json")));
            root.put("familias", new JSONArray(leerAsset("familias.json")));
            File ins = fichero("inscripciones.json");
            root.put("inscripciones", ins.exists()
                    ? new JSONArray(new String(java.nio.file.Files.readAllBytes(ins.toPath()), StandardCharsets.UTF_8))
                    : new JSONArray());
            return root.toString();
        } catch (Exception e) {
            return "{\"error\":\"" + e.getMessage().replace("\"", "'") + "\"}";
        }
    }

    private static String str(JSONObject o, String k) { return o.optString(k, ""); }
    private static List<String> lista(JSONObject o, String k) {
        List<String> out = new ArrayList<>();
        JSONArray a = o.optJSONArray(k);
        if (a != null) for (int i = 0; i < a.length(); i++) out.add(a.optString(i, ""));
        else if (!str(o, k).isEmpty()) out.add(str(o, k));
        return out;
    }

    private static JSONObject cursoJson(JSONObject o) {
        JSONObject r = new JSONObject();
        String[] simple = {"id","titulo","descripcion","fuente","familia","codigo_especialidad",
                "centro_id","centro_nombre","ccaa","provincia","modalidad","certificado",
                "requisitos","destinatarios","fecha_inicio","fecha_fin","url","idioma","actualizado"};
        for (String k : simple) try { r.put(k, o.optString(k, "")); } catch (Exception ignored) {}
        try {
            r.put("horas", o.optInt("horas")); r.put("precio", o.optDouble("precio"));
            r.put("gratuito", o.optBoolean("gratuito")); r.put("plazas", o.optInt("plazas"));
            r.put("palabras_clave", new JSONArray(lista(o, "palabras_clave")));
        } catch (Exception ignored) {}
        return r;
    }

    private static JSONObject centroJson(JSONObject o) {
        JSONObject r = new JSONObject();
        String[] simple = {"id","nombre","ccaa","provincia","municipio","direccion","codigo_postal",
                "telefono","email","web","tipo","fuente","notas","actualizado"};
        for (String k : simple) try { r.put(k, o.optString(k, "")); } catch (Exception ignored) {}
        try {
            r.put("verificado", o.optBoolean("verificado"));
            r.put("modalidades", new JSONArray(lista(o, "modalidades")));
        } catch (Exception ignored) {}
        return r;
    }

    @JavascriptInterface
    public String actualizar(String ubicacion) {
        try {
            String json;
            if (ubicacion.startsWith("http://") || ubicacion.startsWith("https://")) {
                HttpURLConnection conn = (HttpURLConnection) new URL(ubicacion).openConnection();
                conn.setConnectTimeout(15000); conn.setReadTimeout(20000);
                conn.setRequestProperty("User-Agent", "BuscaCursos-Android/1.0");
                try (InputStream is = conn.getInputStream()) {
                    ByteArrayOutputStream out = new ByteArrayOutputStream();
                    byte[] buf = new byte[8192]; int n;
                    while ((n = is.read(buf)) > 0) out.write(buf, 0, n);
                    json = out.toString("UTF-8");
                }
            } else if (ubicacion.startsWith("asset:")) {
                json = leerAsset(ubicacion.substring(6));
            } else {
                json = new String(java.nio.file.Files.readAllBytes(new File(ubicacion).toPath()), StandardCharsets.UTF_8);
            }
            JSONObject feed = new JSONObject(json);
            Map<String, JSONObject> mapC = new LinkedHashMap<>(), mapCe = new LinkedHashMap<>();
            for (JSONObject c : iterate(new JSONArray(leerJson("cursos.json", "cursos.json")))) mapC.put(str(c,"id"), c);
            for (JSONObject c : iterate(new JSONArray(leerJson("centros.json", "centros.json")))) mapCe.put(str(c,"id"), c);
            int nuevosC = 0, nuevosCe = 0;
            for (JSONObject c : iterate(feed.optJSONArray("centros"))) {
                JSONObject x = centroJson(c);
                if (!mapCe.containsKey(str(x,"id"))) nuevosCe++;
                mapCe.put(str(x,"id"), x);
            }
            for (JSONObject c : iterate(feed.optJSONArray("cursos"))) {
                JSONObject x = cursoJson(c);
                if (!mapC.containsKey(str(x,"id"))) nuevosC++;
                mapC.put(str(x,"id"), x);
            }
            escribirJson("cursos.json", new JSONArray(new ArrayList<>(mapC.values())).toString());
            escribirJson("centros.json", new JSONArray(new ArrayList<>(mapCe.values())).toString());
            JSONObject res = new JSONObject();
            res.put("cursos_nuevos", nuevosC); res.put("centros_nuevos", nuevosCe);
            res.put("total_cursos", mapC.size()); res.put("total_centros", mapCe.size());
            return res.toString();
        } catch (Exception e) {
            return "{\"error\":\"" + e.getMessage().replace("\"", "'") + "\"}";
        }
    }

    private static List<JSONObject> iterate(JSONArray a) throws Exception {
        List<JSONObject> out = new ArrayList<>();
        if (a == null) return out;
        for (int i = 0; i < a.length(); i++) out.add(a.getJSONObject(i));
        return out;
    }

    private static final String LETRA = "TRWAGMYFPDXBNJZSQVHLCKE";
    public static boolean validarDni(String valor) {
        String v = valor.replaceAll("[\\s\\-]", "").toUpperCase(Locale.ROOT);
        if (!v.matches("[0-9XYZ]?[0-9]{7}[A-Z]")) return false;
        String num = v.length() == 9 && "XYZ".contains(v.substring(0, 1))
                ? (v.startsWith("X") ? "0" : v.startsWith("Y") ? "1" : "2") + v.substring(1, 8)
                : v.substring(0, 8);
        return LETRA.charAt(Integer.parseInt(num) % 23) == v.charAt(8);
    }

    @JavascriptInterface
    public String inscribir(String datosJson) {
        try {
            JSONObject d = new JSONObject(datosJson);
            String cursoId = str(d, "curso_id");
            JSONObject curso = null;
            for (JSONObject c : iterate(new JSONArray(leerJson("cursos.json", "cursos.json"))))
                if (str(c, "id").equals(cursoId)) { curso = c; break; }
            if (curso == null) throw new IllegalArgumentException("Curso no encontrado");
            for (String k : new String[]{"nombre","apellidos","dni","email","telefono"})
                if (str(d, k).isEmpty()) throw new IllegalArgumentException("Falta el campo " + k);
            if (!validarDni(str(d, "dni"))) throw new IllegalArgumentException("DNI/NIE inválido");
            if (!str(d, "email").matches("[^@\\s]+@[^@\\s]+\\.[^@\\s]{2,}"))
                throw new IllegalArgumentException("Correo electrónico inválido");
            if (!d.optBoolean("consentimiento", false))
                throw new IllegalArgumentException("Debe aceptar el consentimiento RGPD");
            JSONObject ins = new JSONObject();
            ins.put("id", "INS-" + UUID.randomUUID().toString().substring(0, 8).toUpperCase(Locale.ROOT));
            ins.put("curso_id", cursoId); ins.put("curso_titulo", str(curso, "titulo"));
            ins.put("centro_nombre", str(curso, "centro_nombre"));
            for (String k : new String[]{"nombre","apellidos","dni","email","telefono",
                    "fecha_nacimiento","provincia","situacion_laboral","comentarios"})
                ins.put(k, str(d, k));
            ins.put("consentimiento", true);
            ins.put("fecha_creacion", new Date().toString());
            JSONArray arr = fichero("inscripciones.json").exists()
                    ? new JSONArray(new String(java.nio.file.Files.readAllBytes(
                        fichero("inscripciones.json").toPath()), StandardCharsets.UTF_8))
                    : new JSONArray();
            arr.put(ins);
            escribirJson("inscripciones.json", arr.toString());
            // Guardar también la ficha PDF en Descargas
            List<String[]> bloques = new ArrayList<>();
            bloques.add(new String[]{"titulo", "Ficha de preinscripción local"});
            bloques.add(new String[]{"subtitulo", "Documento personal; no constituye inscripción oficial."});
            bloques.add(new String[]{"titulo2", "Curso seleccionado"});
            bloques.add(new String[]{"normal", str(ins, "curso_titulo") + " (" + cursoId + ")"});
            bloques.add(new String[]{"normal", "Centro: " + str(ins, "centro_nombre")});
            bloques.add(new String[]{"titulo2", "Datos del solicitante"});
            bloques.add(new String[]{"normal", "Nombre y apellidos: " + str(ins, "nombre") + " " + str(ins, "apellidos")});
            bloques.add(new String[]{"normal", "DNI/NIE: " + str(ins, "dni")});
            bloques.add(new String[]{"normal", "Email: " + str(ins, "email") + " · Teléfono: " + str(ins, "telefono")});
            bloques.add(new String[]{"pie", "Registro local: " + str(ins, "id")});
            String ruta = guardarBytes(str(ins, "id") + ".pdf", "application/pdf", Exporters.pdf(bloques));
            ins.put("ficha", ruta);
            return ins.toString();
        } catch (Exception e) {
            return "{\"error\":\"" + e.getMessage().replace("\"", "'") + "\"}";
        }
    }

    private JSONObject cursoPorId(String id) throws Exception {
        for (JSONObject c : iterate(new JSONArray(leerJson("cursos.json", "cursos.json"))))
            if (str(c, "id").equals(id)) return c;
        throw new IllegalArgumentException("Curso no encontrado: " + id);
    }

    private JSONObject centroPorId(String id) throws Exception {
        for (JSONObject c : iterate(new JSONArray(leerJson("centros.json", "centros.json"))))
            if (str(c, "id").equals(id)) return c;
        return null;
    }

    @JavascriptInterface
    public String exportarCurso(String id, String formato) {
        try {
            JSONObject c = cursoPorId(id);
            JSONObject ce = centroPorId(str(c, "centro_id"));
            String fmt = formato.toLowerCase(Locale.ROOT);
            if (fmt.equals("csv")) {
                return guardarBytes(id + ".csv", "text/csv", Exporters.csv(List.of(c)));
            }
            List<String[]> bloques = Exporters.ficha(c, ce);
            byte[] data = fmt.equals("docx") ? Exporters.docx(bloques) : Exporters.pdf(bloques);
            String mime = fmt.equals("docx")
                    ? "application/vnd.openxmlformats-officedocument.wordprocessingml.document" : "application/pdf";
            return guardarBytes(id + "." + fmt, mime, data);
        } catch (Exception e) { return "ERROR: " + e.getMessage(); }
    }

    @JavascriptInterface
    public String exportarListado(String ids) {
        try {
            List<JSONObject> sel = new ArrayList<>();
            for (String id : ids.split(",")) if (!id.trim().isEmpty()) sel.add(cursoPorId(id.trim()));
            return guardarBytes("listado_cursos.csv", "text/csv", Exporters.csv(sel));
        } catch (Exception e) { return "ERROR: " + e.getMessage(); }
    }

    private String guardarBytes(String nombre, String mime, byte[] datos) throws Exception {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            ContentValues cv = new ContentValues();
            cv.put(MediaStore.Downloads.DISPLAY_NAME, nombre);
            cv.put(MediaStore.Downloads.MIME_TYPE, mime);
            cv.put(MediaStore.Downloads.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS + "/BuscaCursos");
            cv.put(MediaStore.Downloads.IS_PENDING, 1);
            Uri uri = ctx.getContentResolver().insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, cv);
            if (uri != null) {
                try (FileOutputStream out = (FileOutputStream) ctx.getContentResolver().openOutputStream(uri)) {
                    out.write(datos);
                }
                cv.clear(); cv.put(MediaStore.Downloads.IS_PENDING, 0);
                ctx.getContentResolver().update(uri, cv, null, null);
                activity.runOnUiThread(() -> Toast.makeText(ctx, "Guardado en Descargas/BuscaCursos: " + nombre,
                        Toast.LENGTH_LONG).show());
                return "Descargas/BuscaCursos/" + nombre;
            }
        }
        File dir = ctx.getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS);
        if (dir == null) dir = fichero("exportados");
        dir.mkdirs();
        File f = new File(dir, nombre);
        try (FileOutputStream out = new FileOutputStream(f)) { out.write(datos); }
        activity.runOnUiThread(() -> Toast.makeText(ctx, "Guardado: " + f.getAbsolutePath(),
                Toast.LENGTH_LONG).show());
        return f.getAbsolutePath();
    }
}
