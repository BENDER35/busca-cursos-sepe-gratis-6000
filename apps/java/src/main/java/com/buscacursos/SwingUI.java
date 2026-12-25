package com.buscacursos;

import javax.swing.*;
import javax.swing.table.DefaultTableModel;
import java.awt.*;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import java.util.List;

/** Interfaz gráfica de escritorio con Java Swing (Windows, Linux y macOS). */
public final class SwingUI {
    private SwingUI() {}

    public static void lanzar(Core core) {
        SwingUtilities.invokeLater(() -> new Ventana(core).setVisible(true));
    }

    static final class Ventana extends JFrame {
        private final Core core;
        private final JTextField q = new JTextField(22), desc = new JTextField(18),
                familia = new JTextField(10), provincia = new JTextField(12),
                horasMin = new JTextField(6), precioMax = new JTextField(8), feed = new JTextField(32);
        private final JComboBox<String> fuente = new JComboBox<>(new String[]{"", "sepe", "gratuito", "privado"});
        private final JComboBox<String> modalidad = new JComboBox<>(new String[]{"", "presencial", "teleformacion", "mixta"});
        private final JCheckBox gratis = new JCheckBox("Solo gratuitos");
        private final JTable tabla = new JTable();
        private final JTextArea detalle = new JTextArea();
        private List<Core.Curso> resultados = new ArrayList<>();

        Ventana(Core core) {
            this.core = core;
            setTitle("BuscaCursos SEPE · Gratis · Privados (Java Swing)");
            setSize(1200, 760);
            setDefaultCloseOperation(EXIT_ON_CLOSE);
            setLocationRelativeTo(null);
            detalle.setEditable(false);
            detalle.setLineWrap(true);
            detalle.setWrapStyleWord(true);

            JPanel busc = new JPanel(new GridBagLayout());
            busc.setBorder(BorderFactory.createTitledBorder("Búsqueda de cursos"));
            GridBagConstraints g = new GridBagConstraints();
            g.insets = new Insets(4, 6, 4, 6); g.anchor = GridBagConstraints.WEST;
            añadir(busc, g, 0, 0, "Palabras clave:", q, 1);
            añadir(busc, g, 2, 0, "En descripción:", desc, 1);
            añadir(busc, g, 0, 1, "Familia:", familia, 1);
            añadir(busc, g, 2, 1, "Provincia:", provincia, 1);
            añadir(busc, g, 0, 2, "Fuente:", fuente, 1);
            añadir(busc, g, 2, 2, "Modalidad:", modalidad, 1);
            añadir(busc, g, 0, 3, "Horas mín.:", horasMin, 1);
            añadir(busc, g, 2, 3, "Precio máx.:", precioMax, 1);
            busc.add(gratis, g);
            JButton bBuscar = new JButton("Buscar");
            bBuscar.addActionListener(e -> buscar());
            JButton bLimpiar = new JButton("Limpiar");
            bLimpiar.addActionListener(e -> {
                for (JTextField t : List.of(q, desc, familia, provincia, horasMin, precioMax)) t.setText("");
                fuente.setSelectedItem(""); modalidad.setSelectedItem(""); gratis.setSelected(false); buscar();
            });
            busc.add(bBuscar, g); busc.add(bLimpiar, g);
            add(busc, BorderLayout.NORTH);

            JPanel centro = new JPanel(new BorderLayout());
            tabla.setSelectionMode(ListSelectionModel.MULTIPLE_INTERVAL_SELECTION);
            tabla.addMouseListener(new MouseAdapter() {
                public void mouseClicked(MouseEvent e) { if (e.getClickCount() == 2) mostrarDetalle(); }
            });
            centro.add(new JScrollPane(tabla), BorderLayout.CENTER);
            JSplitPane split = new JSplitPane(JSplitPane.VERTICAL_SPLIT,
                    new JScrollPane(tabla), new JScrollPane(detalle));
            split.setResizeWeight(0.62);
            add(split, BorderLayout.CENTER);

            JPanel barra = new JPanel(new FlowLayout(FlowLayout.LEFT));
            barra.add(boton("Ver descripción", this::mostrarDetalle));
            barra.add(boton("Guardar PDF", () -> exportar("pdf")));
            barra.add(boton("Guardar DOCX", () -> exportar("docx")));
            barra.add(boton("Guardar CSV", () -> exportar("csv")));
            barra.add(boton("Darse de alta en el curso", this::abrirInscripcion));
            barra.add(boton("Actualizar", this::actualizar));
            barra.add(boton("Verificar", () -> JOptionPane.showMessageDialog(this, core.verificar().toString())));
            add(barra, BorderLayout.SOUTH);

            JPanel panFeed = new JPanel(new FlowLayout(FlowLayout.LEFT));
            panFeed.add(new JLabel("Feed actualizador:")); panFeed.add(feed);
            feed.setText(core.raiz().resolve("data/feed_ejemplo.json").toString());
            add(panFeed, BorderLayout.PAGE_END);
            // Reorganizar: feed va dentro del panel inferior junto a los botones
            remove(panFeed);
            barra.add(new JLabel(" Feed:")); barra.add(feed);
            buscar();
        }

        private void añadir(JPanel p, GridBagConstraints g, int x, int y, String label, Component c, int w) {
            g.gridx = x; g.gridy = y; g.gridwidth = 1;
            p.add(new JLabel(label), g);
            g.gridx = x + 1; g.gridwidth = w;
            p.add(c, g);
        }

        private JButton boton(String texto, Runnable accion) {
            JButton b = new JButton(texto);
            b.addActionListener(e -> {
                try { accion.run(); }
                catch (Exception ex) { JOptionPane.showMessageDialog(this, ex.getMessage(), "Error", JOptionPane.ERROR_MESSAGE); }
            });
            return b;
        }

        private void buscar() {
            Integer hmin = horasMin.getText().isBlank() ? null : Integer.parseInt(horasMin.getText().trim());
            Double pmax = precioMax.getText().isBlank() ? null : Double.parseDouble(precioMax.getText().trim());
            resultados = core.buscar(q.getText(), desc.getText(), familia.getText(),
                    Objects.toString(fuente.getSelectedItem(), ""), provincia.getText(),
                    Objects.toString(modalidad.getSelectedItem(), ""), gratis.isSelected(),
                    hmin, pmax, "relevancia");
            String[] cols = {"Sel", "ID", "Título", "Fuente", "Familia", "Centro / Provincia", "Modalidad", "Horas", "Precio"};
            Object[][] filas = new Object[resultados.size()][cols.length];
            for (int i = 0; i < resultados.size(); i++) {
                Core.Curso c = resultados.get(i);
                filas[i] = new Object[]{false, c.id(), c.titulo(), c.fuente(), c.familia(),
                        c.centro_nombre() + " (" + c.provincia() + ")", c.modalidad(), c.horas(), c.precioTexto()};
            }
            tabla.setModel(new DefaultTableModel(filas, cols) {
                public Class<?> getColumnClass(int col) { return col == 0 ? Boolean.class : String.class; }
            });
            tabla.getColumnModel().getColumn(0).setMaxWidth(45);
            tabla.getColumnModel().getColumn(1).setPreferredWidth(120);
            tabla.getColumnModel().getColumn(2).setPreferredWidth(380);
            if (!resultados.isEmpty()) {
                tabla.setRowSelectionInterval(0, 0);
                mostrarDetalle();
            }
        }

        private List<Core.Curso> seleccionados() {
            List<Core.Curso> out = new ArrayList<>();
            for (int i = 0; i < tabla.getRowCount(); i++) {
                if (Boolean.TRUE.equals(tabla.getValueAt(i, 0))) out.add(resultados.get(i));
            }
            return out;
        }

        private void mostrarDetalle() {
            int row = tabla.getSelectedRow();
            if (row < 0 || row >= resultados.size()) return;
            Core.Curso c = resultados.get(row);
            Core.Centro ce = core.centro(c.centro_id());
            detalle.setText(c.titulo() + "\n" + "=".repeat(70) + "\n"
                    + "ID: " + c.id() + " | Fuente: " + c.fuente().toUpperCase() + " | Precio: " + c.precioTexto() + "\n"
                    + "Familia: " + c.familia() + " (" + c.codigo_especialidad() + ")\n"
                    + "Centro: " + c.centro_nombre() + " (" + c.provincia() + ", " + c.ccaa() + ")\n"
                    + "Modalidad: " + c.modalidad() + " | Horas: " + c.horas() + " | Plazas: " + c.plazas() + "\n"
                    + "Certificación: " + c.certificado() + "\nEnlace: " + c.url()
                    + "\n\nDESCRIPCIÓN\n" + c.descripcion()
                    + "\n\nREQUISITOS\n" + c.requisitos()
                    + "\n\nDESTINATARIOS\n" + c.destinatarios()
                    + (ce != null ? "\n\nDATOS DEL CENTRO\n" + ce.nombre() + " · " + ce.direccion() + " · "
                        + ce.telefono() + " · " + ce.email() + " · " + ce.web() + "\n" + ce.notas() : ""));
            detalle.setCaretPosition(0);
        }

        private void exportar(String formato) {
            List<Core.Curso> sel = seleccionados();
            String ext = formato.equals("csv") ? "csv" : formato;
            JFileChooser fc = new JFileChooser();
            fc.setSelectedFile(new java.io.File(sel.size() > 1 ? "listado_cursos." + ext
                    : (sel.isEmpty() && tabla.getSelectedRow() >= 0
                        ? resultados.get(tabla.getSelectedRow()).id() + "." + ext : "ficha." + ext)));
            if (fc.showSaveDialog(this) != JFileChooser.APPROVE_OPTION) return;
            Path ruta = fc.getSelectedFile().toPath();
            try {
                if (sel.isEmpty() && tabla.getSelectedRow() >= 0) sel.add(resultados.get(tabla.getSelectedRow()));
                if (sel.isEmpty()) return;
                byte[] datos;
                if (formato.equals("csv")) datos = Exporters.csv(sel);
                else {
                    Core.Curso c = sel.get(0);
                    var bloques = Exporters.ficha(c, core.centro(c.centro_id()));
                    datos = formato.equals("pdf") ? Exporters.pdf(bloques) : Exporters.docx(bloques);
                }
                Exporters.guardar(datos, ruta);
                JOptionPane.showMessageDialog(this, "Guardado: " + ruta);
            } catch (IOException ex) {
                throw new RuntimeException(ex);
            }
        }

        private void abrirInscripcion() {
            int row = tabla.getSelectedRow();
            if (row < 0) { JOptionPane.showMessageDialog(this, "Seleccione un curso."); return; }
            Core.Curso c = resultados.get(row);
            String[] campos = {"Nombre*", "Apellidos*", "DNI/NIE*", "Email*", "Teléfono*",
                    "Fecha nacimiento (AAAA-MM-DD)", "Provincia", "Situación laboral", "Comentarios"};
            JTextField[] inputs = new JTextField[campos.length];
            JPanel p = new JPanel(new GridLayout(campos.length, 1, 4, 4));
            for (int i = 0; i < campos.length; i++) {
                inputs[i] = new JTextField();
                if (campos[i].startsWith("Provincia")) inputs[i].setText(c.provincia());
                JPanel fila = new JPanel(new BorderLayout());
                fila.add(new JLabel(campos[i]), BorderLayout.WEST);
                fila.add(inputs[i]);
                p.add(fila);
            }
            JCheckBox consent = new JCheckBox("Acepto el tratamiento de mis datos para esta preinscripción local (RGPD)*");
            JPanel todo = new JPanel(new BorderLayout());
            todo.add(new JLabel("<html><b>" + c.titulo() + "</b><br>Los datos se guardan solo en su equipo; "
                    + "no se envían al SEPE ni a terceros.</html>"), BorderLayout.NORTH);
            todo.add(p, BorderLayout.CENTER);
            todo.add(consent, BorderLayout.SOUTH);
            if (JOptionPane.showConfirmDialog(this, todo, "Darse de alta (preinscripción local)",
                    JOptionPane.OK_CANCEL_OPTION) != JOptionPane.OK_OPTION) return;
            Map<String, String> datos = new HashMap<>();
            String[] claves = {"nombre","apellidos","dni","email","telefono","fecha_nacimiento",
                    "provincia","situacion_laboral","comentarios"};
            for (int i = 0; i < claves.length; i++) datos.put(claves[i], inputs[i].getText().trim());
            datos.put("consentimiento", String.valueOf(consent.isSelected()));
            try {
                Core.Inscripcion ins = core.inscribir(c.id(), datos);
                JFileChooser fc = new JFileChooser();
                fc.setSelectedFile(new java.io.File(ins.id() + ".pdf"));
                if (fc.showSaveDialog(this) == JFileChooser.APPROVE_OPTION)
                    Exporters.guardar(Exporters.pdf(Exporters.fichaInscripcion(ins)), fc.getSelectedFile().toPath());
                JOptionPane.showMessageDialog(this, "Preinscripción local guardada: " + ins.id()
                        + "\nComplete la inscripción oficial en el centro o sede electrónica.");
            } catch (IllegalArgumentException ex) {
                JOptionPane.showMessageDialog(this, "Errores:\n• " + ex.getMessage().replace("; ", "\n• "),
                        "Formulario", JOptionPane.ERROR_MESSAGE);
            } catch (IOException ex) { throw new RuntimeException(ex); }
        }

        private void actualizar() {
            try {
                Map<String, Integer> r = core.actualizar(feed.getText().isBlank()
                        ? core.raiz().resolve("data/feed_ejemplo.json").toString() : feed.getText().trim());
                JOptionPane.showMessageDialog(this, "Actualización completada:\n" + r);
                buscar();
            } catch (Exception ex) {
                JOptionPane.showMessageDialog(this, "No se pudo actualizar: " + ex.getMessage(),
                        "Actualizador", JOptionPane.ERROR_MESSAGE);
            }
        }
    }
}
