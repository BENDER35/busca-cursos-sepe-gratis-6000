"""Interfaz gráfica de escritorio con Tkinter (Windows, Linux y macOS)."""

from __future__ import annotations

import json
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Dict, List, Optional

from .enrollment import CAMPOS_FORMULARIO, crear_inscripcion, validar_formulario
from .exporters import exportar_curso, exportar_listado
from .models import IDIOMA_NOMBRES, IDIOMAS, Curso
from .search import SearchQuery, buscar_centros, buscar_cursos
from .store import Store
from .updater import actualizar


class BuscaCursosGUI:
    def __init__(self, root: tk.Tk, store: Store):
        self.root = root
        self.store = store
        self.root.title("BuscaCursos SEPE · Gratis · Privados")
        self.root.geometry("1180x760")
        self.root.minsize(960, 620)
        self.seleccion: set = set()
        self.resultados: List[Curso] = []
        self.vars: Dict[str, tk.Variable] = {}
        self.item_vars: Dict[str, tk.BooleanVar] = {}
        self.adaptadores_vars: Dict[str, tk.BooleanVar] = {}
        self._construir()

    def _construir(self) -> None:
        estilo = ttk.Style()
        if "clam" in estilo.theme_names():
            estilo.theme_use("clam")
        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=8, pady=8)
        self.tab_cursos = ttk.Frame(self.tabs)
        self.tab_centros = ttk.Frame(self.tabs)
        self.tab_info = ttk.Frame(self.tabs)
        self.tabs.add(self.tab_cursos, text="Cursos")
        self.tabs.add(self.tab_centros, text="Centros de formación")
        self.tabs.add(self.tab_info, text="Actualizar y verificar")
        self._pestana_cursos()
        self._pestana_centros()
        self._pestana_info()
        self.buscar()

    # -------------------- Pestaña Cursos --------------------

    def _pestana_cursos(self) -> None:
        marco = ttk.LabelFrame(self.tab_cursos, text="Búsqueda (palabras clave, descripción, familia, ubicación...)")
        marco.pack(fill="x", padx=8, pady=6)
        campos = [
            ("q", "Palabras clave (todas las columnas):", 30),
            ("descripcion", "Texto en descripción:", 24),
            ("familia", "Familia / código:", 14),
            ("provincia", "Provincia:", 18),
            ("fuente", "Fuente:", 12),
            ("modalidad", "Modalidad:", 14),
            ("horas_min", "Horas mín.:", 8),
            ("precio_max", "Precio máx. (€):", 10),
        ]
        for fila, (clave, etiqueta, ancho) in enumerate(campos[:4]):
            ttk.Label(marco, text=etiqueta).grid(row=fila, column=0, sticky="w", padx=6, pady=4)
            if clave == "fuente":
                var = tk.StringVar(value="")
                cb = ttk.Combobox(marco, textvariable=var, values=["", "sepe", "gratuito", "privado"],
                                  width=ancho, state="readonly")
                cb.grid(row=fila, column=1, sticky="w", padx=6, pady=4)
            elif clave == "modalidad":
                var = tk.StringVar(value="")
                cb = ttk.Combobox(marco, textvariable=var, values=["", "presencial", "teleformacion", "mixta"],
                                  width=ancho, state="readonly")
                cb.grid(row=fila, column=3, sticky="w", padx=6, pady=4)
            else:
                var = tk.StringVar()
                ttk.Entry(marco, textvariable=var, width=ancho).grid(row=fila, column=1, sticky="w", padx=6, pady=4)
            self.vars[clave] = var
        for fila, (clave, etiqueta, ancho) in enumerate(campos[4:], start=0):
            ttk.Label(marco, text=etiqueta).grid(row=fila, column=2, sticky="w", padx=6, pady=4)
            var = tk.StringVar()
            if clave == "fuente":
                var = self.vars["fuente"]
            else:
                ttk.Entry(marco, textvariable=var, width=ancho).grid(row=fila, column=3, sticky="w", padx=6, pady=4)
            self.vars[clave] = var
        self.vars["gratuito"] = tk.BooleanVar(value=False)
        ttk.Checkbutton(marco, text="Solo gratuitos", variable=self.vars["gratuito"]).grid(
            row=3, column=2, sticky="w", padx=6, pady=4)
        ttk.Button(marco, text="Buscar", command=self.buscar).grid(row=0, column=4, rowspan=2, padx=10, pady=4, sticky="n")
        ttk.Button(marco, text="Limpiar", command=self.limpiar).grid(row=2, column=4, rowspan=2, padx=10, pady=4, sticky="n")

        # Panel dividido: lista con checkboxes + detalle
        distrib = ttk.PanedWindow(self.tab_cursos, orient="horizontal")
        distrib.pack(fill="both", expand=True, padx=8, pady=6)
        izq = ttk.Frame(distrib)
        der = ttk.Frame(distrib)
        distrib.add(izq, weight=3)
        distrib.add(der, weight=2)

        barra = ttk.Frame(izq)
        barra.pack(fill="x")
        self.lbl_resultados = ttk.Label(barra, text="0 resultados")
        self.lbl_resultados.pack(side="left", padx=4, pady=2)
        ttk.Button(barra, text="Seleccionar todos", command=lambda: self._marcar_todos(True)).pack(side="right", padx=2)
        ttk.Button(barra, text="Deseleccionar", command=lambda: self._marcar_todos(False)).pack(side="right", padx=2)

        cont = ttk.Frame(izq)
        cont.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(cont, highlightthickness=0)
        scroll = ttk.Scrollbar(cont, orient="vertical", command=self.canvas.yview)
        self.lista = ttk.Frame(self.canvas)
        self.canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.create_window((0, 0), window=self.lista, anchor="nw")
        self.lista.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

        ttk.Label(der, text="Ficha del curso").pack(anchor="w", padx=6, pady=4)
        self.detalle = tk.Text(der, wrap="word", height=22)
        self.detalle.pack(fill="both", expand=True, padx=6, pady=4)

        botones = ttk.Frame(der)
        botones.pack(fill="x", padx=6, pady=6)
        ttk.Button(botones, text="Ver descripción", command=self.ver_seleccionado).pack(side="left", padx=2)
        ttk.Button(botones, text="Guardar PDF", command=lambda: self.exportar("pdf")).pack(side="left", padx=2)
        ttk.Button(botones, text="Guardar DOCX", command=lambda: self.exportar("docx")).pack(side="left", padx=2)
        ttk.Button(botones, text="Guardar CSV", command=lambda: self.exportar("csv")).pack(side="left", padx=2)
        ttk.Button(botones, text="Darse de alta en el curso", command=self.abrir_inscripcion).pack(side="left", padx=2)

    def _parametros(self) -> SearchQuery:
        return SearchQuery.desde_dict({
            "q": self.vars["q"].get().strip(),
            "descripcion": self.vars["descripcion"].get().strip(),
            "familia": self.vars["familia"].get().strip(),
            "provincia": self.vars["provincia"].get().strip(),
            "fuente": self.vars["fuente"].get().strip(),
            "modalidad": self.vars["modalidad"].get().strip(),
            "horas_min": self.vars["horas_min"].get().strip(),
            "precio_max": self.vars["precio_max"].get().strip(),
            "gratuito": True if self.vars["gratuito"].get() else None,
        })

    def buscar(self) -> None:
        self.resultados = [c for c, _ in buscar_cursos(self.store.listar_cursos(), self._parametros())]
        self.seleccion.clear()
        self.item_vars.clear()
        for w in self.lista.winfo_children():
            w.destroy()
        self.lbl_resultados.config(text=f"{len(self.resultados)} curso(s) encontrado(s)")
        for curso in self.resultados:
            var = tk.BooleanVar(value=False)
            self.item_vars[curso.id] = var
            var.trace_add("write", lambda *_a, cid=curso.id, v=var: self._cambio_seleccion(cid, v))
            fila = ttk.Frame(self.lista)
            fila.pack(fill="x", padx=4, pady=2)
            ttk.Checkbutton(fila, variable=var).pack(side="left")
            etiqueta = ttk.Label(fila, text=f"{curso.titulo}  [{curso.fuente}] · {curso.provincia} · {curso.horas} h",
                                 cursor="hand2")
            etiqueta.pack(side="left", fill="x", expand=True)
            etiqueta.bind("<Button-1>", lambda _e, cid=curso.id: self.mostrar_detalle(cid))
        if self.resultados:
            self.mostrar_detalle(self.resultados[0].id)

    def limpiar(self) -> None:
        for clave, var in self.vars.items():
            if isinstance(var, tk.BooleanVar):
                var.set(False)
            else:
                var.set("")
        self.buscar()

    def _cambio_seleccion(self, cid: str, var: tk.BooleanVar) -> None:
        if var.get():
            self.seleccion.add(cid)
        else:
            self.seleccion.discard(cid)

    def _marcar_todos(self, valor: bool) -> None:
        for cid, var in self.item_vars.items():
            var.set(valor)
            if valor:
                self.seleccion.add(cid)
            else:
                self.seleccion.discard(cid)

    def _curso_activo(self) -> Optional[Curso]:
        if self.seleccion:
            return self.store.get_curso(next(iter(self.seleccion)))
        return self.resultados[0] if self.resultados else None

    def mostrar_detalle(self, curso_id: str) -> None:
        curso = self.store.get_curso(curso_id)
        if not curso:
            return
        centro = self.store.get_centro(curso.centro_id) if curso.centro_id else None
        texto = (f"{curso.titulo}\n{'=' * 70}\n"
                 f"ID: {curso.id} | Fuente: {curso.fuente.upper()} | Precio: "
                 f"{'Gratis' if curso.gratuito or curso.precio == 0 else str(curso.precio) + ' €'}\n"
                 f"Familia: {curso.familia} ({curso.codigo_especialidad or '—'})\n"
                 f"Centro: {curso.centro_nombre} ({curso.provincia}, {curso.ccaa})\n"
                 f"Modalidad: {curso.modalidad} | Horas: {curso.horas} | Plazas: {curso.plazas or '—'}\n"
                 f"Certificación: {curso.certificado or '—'}\n"
                 f"Enlace: {curso.url or '—'}\n\nDESCRIPCIÓN\n{curso.descripcion}\n")
        if curso.requisitos:
            texto += f"\nREQUISITOS\n{curso.requisitos}\n"
        if curso.destinatarios:
            texto += f"\nDESTINATARIOS\n{curso.destinatarios}\n"
        if centro and centro.notas:
            texto += f"\nNOTAS DEL CENTRO\n{centro.notas}\n"
        self.detalle.delete("1.0", "end")
        self.detalle.insert("1.0", texto)

    def ver_seleccionado(self) -> None:
        c = self._curso_activo()
        if c:
            self.mostrar_detalle(c.id)
        else:
            messagebox.showinfo("Sin cursos", "No hay ningún curso seleccionado.")

    def exportar(self, formato: str) -> None:
        cursos = [self.store.get_curso(cid) for cid in self.seleccion if self.store.get_curso(cid)]
        if len(cursos) > 1:
            ruta = filedialog.asksaveasfilename(defaultextension=".csv", initialfile="listado_cursos.csv",
                                                filetypes=[("CSV", "*.csv"), ("PDF", "*.pdf"),
                                                           ("DOCX", "*.docx"), ("JSON", "*.json")])
            if not ruta:
                return
            fmt = ruta.rsplit(".", 1)[-1].lower()
            try:
                exportar_listado(cursos, fmt, ruta)
                messagebox.showinfo("Exportado", f"{len(cursos)} cursos guardados en:\n{ruta}")
            except Exception as exc:
                messagebox.showerror("Error", str(exc))
            return
        curso = cursos[0] if cursos else self._curso_activo()
        if not curso:
            messagebox.showinfo("Sin cursos", "Seleccione al menos un curso.")
            return
        ext = ".pdf" if formato == "pdf" else ".docx" if formato == "docx" else ".csv"
        ruta = filedialog.asksaveasfilename(defaultextension=ext,
                                            initialfile=f"{curso.id}{ext}",
                                            filetypes=[(formato.upper(), f"*{ext}")])
        if not ruta:
            return
        try:
            centro = self.store.get_centro(curso.centro_id) if curso.centro_id else None
            exportar_curso(curso, formato, ruta, centro)
            messagebox.showinfo("Exportado", f"Ficha guardada en:\n{ruta}")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def abrir_inscripcion(self) -> None:
        curso = self._curso_activo()
        if not curso:
            messagebox.showinfo("Sin curso", "Seleccione un curso antes de darse de alta.")
            return
        dialogo = tk.Toplevel(self.root)
        dialogo.title("Darse de alta en el curso (preinscripción local)")
        dialogo.geometry("600x640")
        ttk.Label(dialogo, text=curso.titulo, wraplength=560, font=("TkDefaultFont", 11, "bold")).pack(padx=10, pady=8)
        ttk.Label(dialogo, text="Los datos se guardan únicamente en su equipo y generan una ficha imprimible. "
                                "No se envían automáticamente al SEPE ni a los centros.",
                  wraplength=560, foreground="#555555").pack(padx=10, pady=(0, 8))
        campos: Dict[str, tk.Variable] = {}
        lienzo = tk.Canvas(dialogo)
        scroll = ttk.Scrollbar(dialogo, orient="vertical", command=lienzo.yview)
        marco = ttk.Frame(lienzo)
        lienzo.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        lienzo.pack(side="left", fill="both", expand=True)
        lienzo.create_window((0, 0), window=marco, anchor="nw")
        marco.bind("<Configure>", lambda e: lienzo.configure(scrollregion=lienzo.bbox("all")))
        for campo in CAMPOS_FORMULARIO:
            fila = ttk.Frame(marco)
            fila.pack(fill="x", padx=10, pady=4)
            ttk.Label(fila, text=campo["label"] + (" *" if campo["required"] else ""),
                      wraplength=500).pack(anchor="w")
            if campo["type"] == "checkbox":
                var = tk.BooleanVar(value=False)
                ttk.Checkbutton(fila, variable=var).pack(anchor="w")
            elif campo["type"] == "select":
                var = tk.StringVar(value="")
                ttk.Combobox(fila, textvariable=var, values=campo["options"], state="readonly", width=40).pack(anchor="w")
            elif campo["type"] == "textarea":
                var = tk.StringVar()
                tk.Text(fila, height=3, width=60).pack(anchor="w")
                widget = fila.winfo_children()[-1]
                campos[campo["name"]] = widget
                continue
            else:
                var = tk.StringVar(value=curso.provincia if campo["name"] == "provincia" else "")
                ttk.Entry(fila, textvariable=var, width=55).pack(anchor="w")
            campos[campo["name"]] = var

        def guardar() -> None:
            datos = {}
            for nombre, widget in campos.items():
                if isinstance(widget, tk.Text):
                    datos[nombre] = widget.get("1.0", "end").strip()
                elif isinstance(widget, tk.BooleanVar):
                    datos[nombre] = widget.get()
                else:
                    datos[nombre] = widget.get().strip()
            errores = validar_formulario(datos)
            if errores:
                messagebox.showerror("Formulario incompleto", "\n".join("• " + e for e in errores))
                return
            ruta = filedialog.asksaveasfilename(defaultextension=".pdf", initialfile="preinscripcion.pdf",
                                                filetypes=[("PDF", "*.pdf"), ("DOCX", "*.docx")])
            ins = crear_inscripcion(self.store, curso.id, datos, exportar=ruta or "")
            messagebox.showinfo("Preinscripción guardada",
                                f"Registro local: {ins.id}\n"
                                + (f"Ficha guardada en: {ruta}\n" if ruta else "")
                                + "Recuerde completar la inscripción oficial en el centro o sede electrónica.")
            dialogo.destroy()

        ttk.Button(dialogo, text="Guardar preinscripción", command=guardar).pack(pady=8)

    # -------------------- Pestaña Centros --------------------

    def _pestana_centros(self) -> None:
        marco = ttk.Frame(self.tab_centros)
        marco.pack(fill="x", padx=8, pady=6)
        self.centro_q = tk.StringVar()
        self.centro_ccaa = tk.StringVar()
        ttk.Label(marco, text="Texto:").pack(side="left", padx=4)
        ttk.Entry(marco, textvariable=self.centro_q, width=30).pack(side="left")
        ttk.Label(marco, text="CCAA:").pack(side="left", padx=4)
        ttk.Entry(marco, textvariable=self.centro_ccaa, width=22).pack(side="left")
        ttk.Button(marco, text="Buscar centros", command=self.buscar_centros).pack(side="left", padx=6)

        columnas = ("id", "nombre", "ccaa", "provincia", "tipo", "modalidades")
        self.tree_centros = ttk.Treeview(self.tab_centros, columns=columnas, show="headings", height=20)
        for col, ancho in zip(columnas, (130, 420, 190, 150, 100, 180)):
            self.tree_centros.heading(col, text=col)
            self.tree_centros.column(col, width=ancho, stretch=True)
        self.tree_centros.pack(fill="both", expand=True, padx=8, pady=6)
        self.buscar_centros()

    def buscar_centros(self) -> None:
        self.tree_centros.delete(*self.tree_centros.get_children())
        for c in buscar_centros(self.store.listar_centros(), q=self.centro_q.get().strip(),
                                ccaa=self.centro_ccaa.get().strip()):
            self.tree_centros.insert("", "end", values=(c.id, c.nombre, c.ccaa, c.provincia,
                                                        c.tipo, ", ".join(c.modalidades)))

    # -------------------- Pestaña Actualizar --------------------

    def _pestana_info(self) -> None:
        marco = ttk.LabelFrame(self.tab_info, text="Actualizador de centros y cursos")
        marco.pack(fill="x", padx=8, pady=8)
        ttk.Label(marco, text="Adaptadores disponibles: semilla (local), json_feed (URL/archivo),\n"
                              "sepe_sede (sede oficial SEPE, mejor esfuerzo), fundae (fichas públicas).",
                  justify="left").pack(anchor="w", padx=8, pady=6)
        for nombre, texto in [("semilla", "Semilla local"), ("json_feed", "Feed JSON/CSV"),
                              ("sepe_sede", "Sede oficial SEPE"), ("fundae", "Experiencia FUNDAE")]:
            var = tk.BooleanVar(value=nombre == "semilla")
            self.adaptadores_vars[nombre] = var
            ttk.Checkbutton(marco, text=texto, variable=var).pack(anchor="w", padx=12)
        self.feed_var = tk.StringVar()
        ttk.Label(marco, text="Ruta o URL del feed (para json_feed):").pack(anchor="w", padx=8, pady=(6, 0))
        ttk.Entry(marco, textvariable=self.feed_var, width=80).pack(anchor="w", padx=8)
        ttk.Button(marco, text="Ejecutar actualización", command=self.ejecutar_actualizacion).pack(anchor="w", padx=8, pady=8)
        self.log = tk.Text(self.tab_info, wrap="word")
        self.log.pack(fill="both", expand=True, padx=8, pady=6)
        ttk.Button(self.tab_info, text="Verificar datos actuales", command=self.verificar_datos).pack(anchor="w", padx=8, pady=6)

    def ejecutar_actualizacion(self) -> None:
        try:
            nombres = [n for n, v in self.adaptadores_vars.items() if v.get()] or ["semilla"]
            informe = actualizar(self.store, nombres=nombres, feed=self.feed_var.get().strip() or None)
            self.log.delete("1.0", "end")
            self.log.insert("1.0", json.dumps(informe, ensure_ascii=False, indent=2))
            self.buscar()
            self.buscar_centros()
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def actualizar_publicos(self) -> None:
        try:
            informe = actualizar(self.store, nombres=["publicos"], feed=self.feed_var.get().strip() or None)
            self.log.delete("1.0", "end")
            self.log.insert("1.0", json.dumps(informe, ensure_ascii=False, indent=2))
            self.buscar()
            self.buscar_centros()
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def verificar_datos(self) -> None:
        informe = self.store.verificar()
        self.log.delete("1.0", "end")
        self.log.insert("1.0", json.dumps(informe, ensure_ascii=False, indent=2))
        messagebox.showinfo("Verificación", "Integridad correcta" if informe["ok"]
                            else f"Se encontraron {len(informe['problemas'])} problemas")


def lanzar(store: Store) -> None:
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        raise RuntimeError(f"No se pudo abrir la interfaz gráfica Tkinter ({exc}). "
                           "Use 'web' o 'interactivo' en entornos sin pantalla.") from exc
    BuscaCursosGUI(root, store)
    root.mainloop()


if __name__ == "__main__":
    from .store import Store as _Store
    lanzar(_Store())
