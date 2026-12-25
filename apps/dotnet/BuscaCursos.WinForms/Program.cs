using System.Globalization;
using BuscaCursos;

ApplicationConfiguration.Initialize();
string raiz = Environment.GetEnvironmentVariable("BUSCACURSOS_RAIZ")
              ?? Environment.GetEnvironmentVariable("buscacursos.raiz")
              ?? AppContext.BaseDirectory;
if (!Directory.Exists(Path.Combine(raiz, "data", "cursos.json")))
    raiz = Directory.GetCurrentDirectory();
Application.Run(new MainForm(new Core(raiz)));

public sealed class MainForm : Form
{
    private readonly Core _core;
    private readonly TextBox _q = new() { Width = 190, PlaceholderText = "Palabras clave" };
    private readonly TextBox _desc = new() { Width = 165, PlaceholderText = "En descripción" };
    private readonly TextBox _familia = new() { Width = 90, PlaceholderText = "Familia" };
    private readonly TextBox _provincia = new() { Width = 110, PlaceholderText = "Provincia" };
    private readonly ComboBox _fuente = new() { DropDownStyle = ComboBoxStyle.DropDownList, Width = 105 };
    private readonly ComboBox _modalidad = new() { DropDownStyle = ComboBoxStyle.DropDownList, Width = 115 };
    private readonly CheckBox _soloGratis = new() { Text = "Solo gratuitos" };
    private readonly TextBox _feed = new() { Width = 260 };
    private readonly DataGridView _grid = new() { AutoGenerateColumns = false, AllowUserToAddRows = false,
        SelectionMode = DataGridViewSelectionMode.FullRowSelect, MultiSelect = true, Dock = DockStyle.Fill };
    private readonly TextBox _detalle = new() { Multiline = true, ReadOnly = true, ScrollBars = ScrollBars.Vertical,
        Dock = DockStyle.Fill, WordWrap = true, BackColor = Color.White };
    private List<Curso> _resultados = new();

    public MainForm(Core core)
    {
        _core = core;
        Text = "BuscaCursos SEPE · Gratis · Privados (.NET WinForms)";
        Size = new Size(1220, 760);
        MinimumSize = new Size(960, 620);
        StartPosition = FormStartPosition.CenterScreen;

        _fuente.Items.AddRange(["", "sepe", "gratuito", "privado"]);
        _fuente.SelectedIndex = 0;
        _modalidad.Items.AddRange(["", "presencial", "teleformacion", "mixta"]);
        _modalidad.SelectedIndex = 0;
        _feed.Text = Path.Combine(core.Raiz, "data", "feed_ejemplo.json");

        var fila1 = FlowPanel(_q, Label("Keywords:"), _desc, Label("Descripción:"), _familia,
            Label("Familia:"), _provincia, Label("Provincia:"));
        var fila2 = FlowPanel(Label("Fuente:"), _fuente, Label("Modalidad:"), _modalidad,
            _soloGratis, Boton("Buscar", (_, _) => Buscar()), Boton("Limpiar", (_, _) => Limpiar()));
        var busc = new GroupBox { Text = "Búsqueda", Dock = DockStyle.Top, Height = 92 };
        var panelBusc = new Panel { Dock = DockStyle.Fill };
        panelBusc.Controls.Add(fila2); fila2.Dock = DockStyle.Bottom;
        panelBusc.Controls.Add(fila1); fila1.Dock = DockStyle.Top;
        busc.Controls.Add(panelBusc);
        Controls.Add(busc);

        _grid.Columns.Add(new DataGridViewCheckBoxColumn { HeaderText = "Sel", Width = 42 });
        _grid.Columns.Add(new DataGridViewTextBoxColumn { HeaderText = "ID", Width = 125 });
        _grid.Columns.Add(new DataGridViewTextBoxColumn { HeaderText = "Curso", Width = 380 });
        _grid.Columns.Add(new DataGridViewTextBoxColumn { HeaderText = "Fuente", Width = 85 });
        _grid.Columns.Add(new DataGridViewTextBoxColumn { HeaderText = "Familia", Width = 75 });
        _grid.Columns.Add(new DataGridViewTextBoxColumn { HeaderText = "Centro / Provincia", Width = 290 });
        _grid.Columns.Add(new DataGridViewTextBoxColumn { HeaderText = "Modalidad", Width = 115 });
        _grid.Columns.Add(new DataGridViewTextBoxColumn { HeaderText = "Horas", Width = 60 });
        _grid.Columns.Add(new DataGridViewTextBoxColumn { HeaderText = "Precio", Width = 75 });
        _grid.CellDoubleClick += (_, _) => MostrarDetalle();
        _grid.SelectionChanged += (_, _) => MostrarDetalle();

        var split = new SplitContainer { Dock = DockStyle.Fill, Orientation = Orientation.Horizontal,
            SplitterDistance = 440, Panel1 = { Controls = { _grid } }, Panel2 = { Controls = { _detalle } } };
        Controls.Add(split);

        var barra = FlowPanel(
            Boton("Ver descripción", (_, _) => MostrarDetalle()),
            Boton("Guardar PDF", (_, _) => Exportar("pdf")),
            Boton("Guardar DOCX", (_, _) => Exportar("docx")),
            Boton("Guardar CSV", (_, _) => Exportar("csv")),
            Boton("Darse de alta en el curso", (_, _) => AbrirInscripcion()),
            Boton("Actualizar", (_, _) => Actualizar()),
            Boton("Verificar", (_, _) => MessageBox.Show(string.Join(Environment.NewLine,
                core.Verificar().Select(kv => $"{kv.Key}: {kv.Value}")))),
            Label(" Feed:"), _feed);
        barra.Dock = DockStyle.Bottom;
        barra.Height = 44;
        Controls.Add(barra);
        Buscar();
    }

    private static Label Label(string t) => new() { Text = t, AutoSize = true, Padding = new Padding(4, 0, 2, 0) };
    private static FlowLayoutPanel FlowPanel(params Control[] controles)
    {
        var p = new FlowLayoutPanel { AutoScroll = false, WrapContents = false, Padding = new Padding(6, 4, 6, 4) };
        p.Controls.AddRange(controles);
        return p;
    }
    private static Button Boton(string texto, EventHandler accion)
    {
        var b = new Button { Text = texto, AutoSize = true, Padding = new Padding(6, 3, 6, 3) };
        b.Click += (s, e) => { try { accion(s, e); } catch (Exception ex) { MessageBox.Show(ex.Message, "Error", MessageBoxButtons.OK, MessageBoxIcon.Error); } };
        return b;
    }

    private void Buscar()
    {
        int? hmin = int.TryParse(_familia.Text, out _) && false ? null : null;
        _resultados = _core.Buscar(_q.Text.Trim(), _desc.Text.Trim(), _familia.Text.Trim(),
            _fuente.Text, _provincia.Text.Trim(), _modalidad.Text, _soloGratis.Checked,
            hmin, null, "relevancia");
        _grid.Rows.Clear();
        foreach (var c in _resultados)
            _grid.Rows.Add(false, c.Id, c.Titulo, c.Fuente, c.Familia,
                $"{c.CentroNombre} ({c.Provincia})", c.Modalidad, c.Horas, c.PrecioTexto());
        if (_grid.Rows.Count > 0) _grid.Rows[0].Selected = true;
        else _detalle.Clear();
    }

    private void Limpiar()
    {
        foreach (var t in new[] { _q, _desc, _familia, _provincia }) t.Clear();
        _fuente.SelectedIndex = 0; _modalidad.SelectedIndex = 0; _soloGratis.Checked = false;
        Buscar();
    }

    private Curso? Actual()
    {
        if (_grid.SelectedRows.Count > 0 && _grid.SelectedRows[0].Index < _resultados.Count)
            return _resultados[_grid.SelectedRows[0].Index];
        return null;
    }

    private List<Curso> Seleccionados()
    {
        var sel = new List<Curso>();
        for (int i = 0; i < _grid.RowCount; i++)
            if (_grid.Rows[i].Cells[0].Value is true && i < _resultados.Count) sel.Add(_resultados[i]);
        return sel;
    }

    private void MostrarDetalle()
    {
        var c = Actual();
        if (c == null) return;
        var ce = _core.CentroPorId(c.CentroId);
        _detalle.Text = $"{c.Titulo}\n{new string('=', 70)}\n" +
            $"ID: {c.Id} | Fuente: {c.Fuente.ToUpperInvariant()} | Precio: {c.PrecioTexto()}\n" +
            $"Familia: {c.Familia} ({c.CodigoEspecialidad})\n" +
            $"Centro: {c.CentroNombre} ({c.Provincia}, {c.Ccaa})\n" +
            $"Modalidad: {c.Modalidad} | Horas: {c.Horas} | Plazas: {c.Plazas}\n" +
            $"Certificación: {c.Certificado}\nEnlace: {c.Url}\n\nDESCRIPCIÓN\n{c.Descripcion}\n" +
            $"\nREQUISITOS\n{c.Requisitos}\n\nDESTINATARIOS\n{c.Destinatarios}" +
            (ce != null ? $"\n\nDATOS DEL CENTRO\n{ce.Nombre} · {ce.Direccion} · {ce.Telefono} · {ce.Email} · {ce.Web}\n{ce.Notas}" : "");
        _detalle.SelectionStart = 0;
    }

    private void Exportar(string formato)
    {
        var sel = Seleccionados();
        if (sel.Count == 0) { var c = Actual(); if (c != null) sel.Add(c); }
        if (sel.Count == 0) { MessageBox.Show("Seleccione al menos un curso."); return; }
        using var fd = new SaveFileDialog { FileName = sel.Count > 1 ? "listado_cursos." + formato
            : sel[0].Id + "." + formato, Filter = formato.ToUpperInvariant() + " (*." + formato + ")|*." + formato };
        if (fd.ShowDialog() != DialogResult.OK) return;
        byte[] datos;
        if (formato == "csv") datos = Exporters.Csv(sel);
        else
        {
            var bloques = Exporters.Ficha(sel[0], _core.CentroPorId(sel[0].CentroId));
            datos = formato == "pdf" ? Exporters.Pdf(bloques) : Exporters.Docx(bloques);
        }
        Exporters.Guardar(datos, fd.FileName);
        MessageBox.Show("Guardado: " + fd.FileName);
    }

    private void AbrirInscripcion()
    {
        var c = Actual();
        if (c == null) { MessageBox.Show("Seleccione un curso."); return; }
        using var form = new Form { Text = "Darse de alta (preinscripción local)", Size = new Size(520, 580),
            StartPosition = FormStartPosition.CenterParent, FormBorderStyle = FormBorderStyle.FixedDialog,
            MaximizeBox = false, MinimizeBox = false };
        var campos = new[] { "Nombre*", "Apellidos*", "DNI/NIE*", "Email*", "Teléfono*",
            "Fecha nacimiento", "Provincia", "Situación laboral", "Comentarios" };
        var claves = new[] { "nombre", "apellidos", "dni", "email", "telefono",
            "fecha_nacimiento", "provincia", "situacion_laboral", "comentarios" };
        var inputs = new TextBox[campos.Length];
        var panel = new Panel { Dock = DockStyle.Fill, AutoScroll = true, Padding = new Padding(10) };
        for (int i = 0; i < campos.Length; i++)
        {
            inputs[i] = new TextBox { Dock = DockStyle.Top, Margin = new Padding(2, 2, 2, 10) };
            if (claves[i] == "provincia") inputs[i].Text = c.Provincia;
            panel.Controls.Add(inputs[i]);
            panel.Controls.Add(new Label { Text = campos[i], Dock = DockStyle.Top, Margin = new Padding(2, 6, 2, 0) });
        }
        var consent = new CheckBox { Text = "Acepto el tratamiento de mis datos (RGPD)*", Dock = DockStyle.Bottom, Height = 36 };
        var guardar = new Button { Text = "Guardar preinscripción", DialogResult = DialogResult.OK, Dock = DockStyle.Bottom, Height = 36 };
        form.Controls.Add(new Label { Text = $"{c.Titulo}\nLos datos se guardan solo en su equipo; no se envían al SEPE.",
            Dock = DockStyle.Top, Height = 52 });
        form.Controls.Add(panel);
        form.Controls.Add(consent);
        form.Controls.Add(guardar);
        form.AcceptButton = guardar;
        if (form.ShowDialog(this) != DialogResult.OK) return;
        var datos = new Dictionary<string, string>();
        for (int i = 0; i < claves.Length; i++) datos[claves[i]] = inputs[i].Text.Trim();
        datos["consentimiento"] = consent.Checked.ToString().ToLowerInvariant();
        var ins = _core.Inscribir(c.Id, datos);
        using var fd = new SaveFileDialog { FileName = ins.Id + ".pdf", Filter = "PDF (*.pdf)|*.pdf|DOCX (*.docx)|*.docx" };
        if (fd.ShowDialog() == DialogResult.OK)
        {
            var bloques = Exporters.FichaInscripcion(ins);
            Exporters.Guardar(fd.FileName.EndsWith(".docx", StringComparison.OrdinalIgnoreCase)
                ? Exporters.Docx(bloques) : Exporters.Pdf(bloques), fd.FileName);
        }
        MessageBox.Show($"Preinscripción local guardada: {ins.Id}\nComplete la inscripción oficial en el centro o la sede electrónica.");
    }

    private void Actualizar()
    {
        string feed = _feed.Text.Trim();
        if (string.IsNullOrEmpty(feed)) feed = Path.Combine(_core.Raiz, "data", "feed_ejemplo.json");
        var r = _core.Actualizar(feed);
        MessageBox.Show("Actualización completada:\n" + string.Join("\n", r.Select(kv => $"{kv.Key}: {kv.Value}")));
        Buscar();
    }
}
