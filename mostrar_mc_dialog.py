from PySide6.QtCore import Qt, QSignalBlocker, QTimer
from PySide6.QtWidgets import (
    QAbstractItemView,
    QDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QHeaderView,
)

from ui_mostrar_MC import Ui_mostrar_MC
from class_mostrar_tabla import VentanaMostrarTabla
from class_mostrar_seccion import class_mostrar_seccion

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT
from matplotlib.figure import Figure
import matplotlib.ticker as mticker

import numpy as np


class CustomToolbar(NavigationToolbar2QT):
    toolitems = [
        ("Home", "Reset original view", "home", "home"),
        ("Back", "Back to previous view", "back", "back"),
        ("Forward", "Forward to next view", "forward", "forward"),
        ("Pan", "Pan axes with left mouse, zoom with right", "move", "pan"),
        ("Zoom", "Zoom to rectangle", "zoom_to_rect", "zoom"),
        ("Save", "Save the figure", "filesave", "save_figure"),
    ]

class VentanaMostrarParametrosMC(QDialog):
    FILAS = [
        ("Rigidez inicial, Ki (T-m²)", "Rigidez"),
        ("Curvatura de fluencia, φy (1/m)", ("Fluencia", "phi")),
        ("Momento de fluencia, My (T-m)", ("Fluencia", "M")),
        ("Curvatura máxima, φmax (1/m)", ("Maximo", "phi")),
        ("Momento máximo, Mmax (T-m)", ("Maximo", "M")),
        ("Curvatura de falla, φf (1/m)", ("Ultimo", "phi")),
        ("Momento de falla, Mf (T-m)", ("Ultimo", "M")),
        ("Ductilidad, μφ (-)", "Ductilidad"),
    ]

    ANCHO_COLUMNA_PARAMETRO = 270
    ANCHO_COLUMNA_MODELO = 145
    ALTO_FILA = 30
    ALTO_HEADER = 30
    ALTO_BOTON = 28

    def __init__(self, parametros, modelos, etiquetas, parent=None):
        super().__init__(parent)

        self.parametros = parametros
        self.modelos = modelos
        self.etiquetas = etiquetas

        self.setWindowTitle("Parámetros Característicos")

        self.layout_principal = QVBoxLayout(self)
        self.layout_principal.setContentsMargins(10, 10, 10, 10)
        self.layout_principal.setSpacing(8)

        self.tabla = QTableWidget(len(self.FILAS), 1 + len(self.modelos))
        self.tabla.setHorizontalHeaderLabels(
            ["Parámetro"] + [self.etiquetas[m] for m in self.modelos]
        )

        self._configurar_tabla()
        self._llenar_tabla()

        self.btn_cerrar = QPushButton("Cerrar")
        self.btn_cerrar.setFixedHeight(self.ALTO_BOTON)
        self.btn_cerrar.clicked.connect(self.accept)

        fila_boton = QHBoxLayout()
        fila_boton.addStretch()
        fila_boton.addWidget(self.btn_cerrar)

        self.layout_principal.addWidget(
            self.tabla,
            alignment=Qt.AlignCenter,
        )
        self.layout_principal.addLayout(fila_boton)

        self._ajustar_tamano_ventana()

    def _configurar_tabla(self):
        self.tabla.verticalHeader().setVisible(False)

        self.tabla.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tabla.setSelectionMode(QAbstractItemView.SingleSelection)
        self.tabla.setAlternatingRowColors(True)
        self.tabla.setWordWrap(False)

        self.tabla.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.tabla.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        header = self.tabla.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Fixed)
        header.setFixedHeight(self.ALTO_HEADER)

        self.tabla.setColumnWidth(0, self.ANCHO_COLUMNA_PARAMETRO)

        for columna in range(1, self.tabla.columnCount()):
            self.tabla.setColumnWidth(columna, self.ANCHO_COLUMNA_MODELO)

        for fila in range(self.tabla.rowCount()):
            self.tabla.setRowHeight(fila, self.ALTO_FILA)

        ancho_tabla = (
            self.tabla.frameWidth() * 2
            + self.ANCHO_COLUMNA_PARAMETRO
            + len(self.modelos) * self.ANCHO_COLUMNA_MODELO
        )

        alto_tabla = (
            self.tabla.frameWidth() * 2
            + self.ALTO_HEADER
            + len(self.FILAS) * self.ALTO_FILA
        )

        self.tabla.setFixedSize(ancho_tabla, alto_tabla)

    def _ajustar_tamano_ventana(self):
        margen_izq, margen_sup, margen_der, margen_inf = (
            self.layout_principal.getContentsMargins()
        )

        ancho = (
            self.tabla.width()
            + margen_izq
            + margen_der
        )

        alto = (
            self.tabla.height()
            + self.btn_cerrar.height()
            + self.layout_principal.spacing()
            + margen_sup
            + margen_inf
        )

        self.setFixedSize(ancho, alto)

    def _llenar_tabla(self):
        fuente_negrita = self.font()
        fuente_negrita.setBold(True)

        for fila, (titulo, clave) in enumerate(self.FILAS):
            self.tabla.setItem(fila, 0, self._item(titulo, fuente_negrita))

            for columna, modelo in enumerate(self.modelos, start=1):
                self.tabla.setItem(
                    fila,
                    columna,
                    self._item(self._valor(modelo, clave)),
                )

    def _valor(self, modelo, clave):
        datos = self.parametros.get(modelo, {})

        if isinstance(clave, tuple):
            valor = datos.get(clave[0], {}).get(clave[1])
        else:
            valor = datos.get(clave)

        if valor is None:
            return "-"

        try:
            return f"{float(valor):.6g}"
        except Exception:
            return "-"

    def _item(self, texto, fuente=None):
        item = QTableWidgetItem(str(texto))
        item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)

        if fuente is not None:
            item.setFont(fuente)

        return item

class VentanaMostrarMC(QDialog):
    TEXTO_DEFAULT = " "

    MARGENES_FIGURA = {
        "left": 0.10,
        "right": 0.90,
        "top": 0.90,
        "bottom": 0.10,
    }

    ETIQUETAS = {
        "Hognestad": "Hognestad",
        "Mander confinado": "Mander confinado",
        "Mander no confinado": "Mander no confinado",
    }

    COLORES = {
        "Hognestad": "magenta",
        "Mander confinado": "blue",
        "Mander no confinado": "green",
    }

    def __init__(
        self,
        seccion_columna_data: dict,
        seccion_viga_data: dict,
        mc_series: dict,
        mc_parametros: dict,
        tipo_seccion,
        parent=None,
    ):
        super().__init__(parent)

        self.ui = Ui_mostrar_MC()
        self.ui.setupUi(self)
        self.setFixedSize(self.size())

        self.seccion_columna_data = seccion_columna_data or {}
        self.seccion_viga_data = seccion_viga_data or {}

        self._series = mc_series or {}
        self._parametros = mc_parametros or {}
        self._tipo_seccion = (tipo_seccion or "").strip().lower()

        # ------------------------------------------------------------------
        # ESTADO INTERNO
        # ------------------------------------------------------------------
        self._cerrando = False
        self._cid_motion = None
        self._cid_release = None
        self._cid_draw = None
        self._cid_leave_axes = None
        self._cid_leave_figure = None
        self._groupos = []

        self.highlight_ms = 7.5
        self.pix_tol = 10.0
        self.highlight_artist = None

        self.figure = None
        self.canvas = None
        self.ax = None
        self.toolbar = None
        self.label = None
        self.lbl_coordenadas = None

        self.x_hover = np.empty(0, dtype=float)
        self.y_hover = np.empty(0, dtype=float)
        self._curvas_mc = np.empty((0, 2), dtype=float)
        self._curvas_mc_px = np.empty((0, 2), dtype=float)

        self._visor_seccion = None
        self._seccion_widget = None

        self._configurar_checks()
        self._crear_canvas()
        self._montar_seccion()
        self._conectar_eventos()
        self._actualizar_grafica()

        self.canvas.draw_idle()

    # -------------------------------------------------------------------------
    # MODELOS
    # -------------------------------------------------------------------------
    def _modelos(self):
        if self._tipo_seccion == "viga":
            return (
                ("Hognestad", self.ui.checkBox_2),
                ("Mander no confinado", self.ui.checkBox_4),
            )

        return (
            ("Hognestad", self.ui.checkBox_2),
            ("Mander confinado", self.ui.checkBox_3),
            ("Mander no confinado", self.ui.checkBox_4),
        )

    def _modelos_activos(self, datos):
        return [
            clave
            for clave, check in self._modelos()
            if check.isChecked() and clave in datos
        ]

    def _checks_y_etiquetas(self):
        checks = {clave: check for clave, check in self._modelos()}
        etiquetas = {clave: self.ETIQUETAS[clave] for clave in checks}

        return checks, etiquetas

    def _configurar_checks(self):
        es_columna = self._tipo_seccion == "columna"

        with QSignalBlocker(self.ui.checkBox_2), QSignalBlocker(
            self.ui.checkBox_3
        ), QSignalBlocker(self.ui.checkBox_4):
            self.ui.checkBox_2.setChecked(True)
            self.ui.checkBox_4.setChecked(True)

            self.ui.checkBox_3.setChecked(es_columna)
            self.ui.checkBox_3.setVisible(es_columna)

    # -------------------------------------------------------------------------
    # CANVAS Y GRÁFICA MC
    # -------------------------------------------------------------------------
    def _crear_canvas(self):
        self.figure = Figure()
        self.figure.subplots_adjust(**self.MARGENES_FIGURA)

        self.canvas = FigureCanvas(self.figure)

        self.toolbar = CustomToolbar(self.canvas, self)
        self.toolbar.setMaximumHeight(28)
        self.toolbar.coordinates = False

        layout = self._obtener_layout(self.ui.cuadricula_MC)
        self._limpiar_layout(layout)

        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        layout.addWidget(self.toolbar)
        layout.addWidget(self.canvas)

        self.label = QLabel(" ", self)
        self.label.setObjectName("lbl_coordenadas_mc")
        self.label.setFixedHeight(24)
        self.label.setStyleSheet("font-size: 14px;")
        self.label.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        self.label.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)

        self.lbl_coordenadas = self.label
        layout.addWidget(self.label)

        self.ax = self.figure.add_subplot(111)

    def _actualizar_grafica(self):
        if self._cerrando or self.ax is None:
            return

        self.ax.clear()
        self.figure.subplots_adjust(**self.MARGENES_FIGURA)

        self._groupos = []
        self.highlight_artist = None
        self.x_hover = np.empty(0, dtype=float)
        self.y_hover = np.empty(0, dtype=float)
        self._curvas_mc = np.empty((0, 2), dtype=float)
        self._curvas_mc_px = np.empty((0, 2), dtype=float)

        puntos_curvas = []

        for clave in self._modelos_activos(self._series):
            x, y = self._series[clave]

            x = np.asarray(x, dtype=float)
            y = np.asarray(y, dtype=float)

            mascara = np.isfinite(x) & np.isfinite(y)
            x = x[mascara]
            y = y[mascara]

            if len(x) == 0:
                continue

            self.ax.plot(
                x,
                y,
                label=self.ETIQUETAS[clave],
                color=self.COLORES[clave],
                linewidth=1.7,
            )

            puntos_curvas.append(np.column_stack((x, y)))
            self.x_hover = np.concatenate((self.x_hover, x))
            self.y_hover = np.concatenate((self.y_hover, y))

        if puntos_curvas:
            self._curvas_mc = np.vstack(puntos_curvas)
        else:
            self._curvas_mc = np.empty((0, 2), dtype=float)

        self._formatear_ejes()
        self._fijar_limites_grafica()

        if len(self.x_hover):
            self.ax.legend(fontsize=9, loc="best", frameon=True)

        self.limpiar_coordenadas()
        self.canvas.draw_idle()

    def _formatear_ejes(self):
        self.ax.axhline(0, color="black", linewidth=1.0, linestyle="-")
        self.ax.axvline(0, color="black", linewidth=1.0, linestyle="-")

        self.ax.set_xlabel("Curvatura, Φ (1/m)", fontsize=10)
        self.ax.xaxis.set_label_position("top")

        self.ax.set_ylabel("Momento, M (Ton-m)", fontsize=10)
        self.ax.yaxis.set_label_position("right")

        self.ax.grid(True, linestyle="--", alpha=0.8)
        self.ax.tick_params(axis="both", labelsize=8)
        self.ax.format_coord = lambda x, y: ""

        x_formatter = mticker.ScalarFormatter(useMathText=True)
        y_formatter = mticker.ScalarFormatter(useMathText=True)

        x_formatter.set_scientific(True)
        y_formatter.set_scientific(False)

        self.ax.xaxis.set_major_formatter(x_formatter)
        self.ax.yaxis.set_major_formatter(y_formatter)

        self.ax.xaxis.get_offset_text().set_fontsize(8)
        self.ax.yaxis.get_offset_text().set_fontsize(8)

    def _fijar_limites_grafica(self):
        if len(self.x_hover) == 0:
            self.ax.set_xlim(0.0, 0.05)
            self.ax.set_ylim(0.0, 0.05)
            self.ax.set_autoscale_on(False)
            return

        xmin = min(float(np.nanmin(self.x_hover)), 0.0)
        xmax = max(float(np.nanmax(self.x_hover)), 0.0)

        ymin = min(float(np.nanmin(self.y_hover)), 0.0)
        ymax = max(float(np.nanmax(self.y_hover)), 0.0)

        dx = max((xmax - xmin) * 0.04, 1e-6)
        dy = max((ymax - ymin) * 0.06, 1.0)

        self.ax.set_xlim(0.0, xmax + dx)
        self.ax.set_ylim(0.0, ymax + dy)
        self.ax.set_autoscale_on(False)

    # -------------------------------------------------------------------------
    # EVENTOS MC
    # -------------------------------------------------------------------------
    def _conectar_eventos(self):
        self._cid_motion = self.canvas.mpl_connect(
            "motion_notify_event",
            self.on_mouse_move,
        )

        self._cid_release = self.canvas.mpl_connect(
            "button_release_event",
            self.desactivar_pan_zoom,
        )

        self._cid_draw = self.canvas.mpl_connect(
            "draw_event",
            self._on_draw,
        )

        self._cid_leave_axes = self.canvas.mpl_connect(
            "axes_leave_event",
            self.limpiar_coordenadas,
        )

        self._cid_leave_figure = self.canvas.mpl_connect(
            "figure_leave_event",
            self.limpiar_coordenadas,
        )

        self.ui.checkBox_2.toggled.connect(self._actualizar_grafica)
        self.ui.checkBox_3.toggled.connect(self._actualizar_grafica)
        self.ui.checkBox_4.toggled.connect(self._actualizar_grafica)

        self.ui.btn_mostrar_tablaMC.clicked.connect(self.mostrar_tabla)
        self.ui.btn_mostrar_parmetros.clicked.connect(self.mostrar_parametros)

    # -------------------------------------------------------------------------
    # EVENTO DRAW
    # -------------------------------------------------------------------------
    def _on_draw(self, event=None):
        if self._cerrando or self.ax is None:
            return

        trans = self.ax.transData.transform

        self._groupos = []

        group_names = [
            ("_curvas_mc", "_curvas_mc_px"),
        ]

        for real_name, px_name in group_names:
            real_pts = getattr(self, real_name, None)

            if real_pts is None:
                px_pts = np.empty((0, 2))
                setattr(self, px_name, px_pts)
                continue

            if real_pts.size:
                px_pts = trans(real_pts)
                self._groupos.append((px_pts, real_pts))
            else:
                px_pts = np.empty((0, 2))

            setattr(self, px_name, px_pts)

    # -------------------------------------------------------------------------
    # MOVIMIENTO DEL MOUSE
    # -------------------------------------------------------------------------
    def on_mouse_move(self, event):
        if self._cerrando or self.ax is None:
            return

        if not (event.inaxes and event.x is not None and event.y is not None):
            self.label.setText(" ")
            self.remove_highlight()
            return

        def nearest(px_pts):
            if len(px_pts) == 0:
                return None

            d = np.hypot(px_pts[:, 0] - event.x, px_pts[:, 1] - event.y)
            i = d.argmin()

            return i, d[i]

        best_p = None
        best_d = None

        for px_pts, real_pts in self._groupos:
            result = nearest(px_pts)

            if result is None:
                continue

            i, d = result

            if i is not None and d <= self.pix_tol:
                if best_d is None or d < best_d:
                    best_d = d
                    best_p = tuple(real_pts[i])

        if best_p is not None:
            self.add_highlight(best_p)
            self.label.setText(
                f"Φ = {best_p[0]:.5f} 1/m     M = {best_p[1]:.2f} Ton-m"
            )

        else:
            self.remove_highlight()

            if event.xdata is not None and event.ydata is not None:
                self.label.setText(
                    f"Φ = {event.xdata:.5f} 1/m     M = {event.ydata:.2f} Ton-m"
                )
            else:
                self.label.setText(" ")

    def limpiar_coordenadas(self, event=None):
        if self._cerrando:
            return

        if self.label is not None:
            self.label.setText(" ")

        self.remove_highlight()

    # -------------------------------------------------------------------------
    # RESALTADO
    # -------------------------------------------------------------------------
    def add_highlight(self, p):
        if self._cerrando or self.ax is None:
            return

        if self.highlight_artist is None:
            artist, = self.ax.plot(
                p[0],
                p[1],
                marker="o",
                ms=self.highlight_ms,
                mfc="red",
                mec="red",
                mew=0.5,
                alpha=0.8,
                zorder=21,
            )
            self.highlight_artist = artist

        else:
            self.highlight_artist.set_data([p[0]], [p[1]])
            self.highlight_artist.set_visible(True)

        self.canvas.draw_idle()

    def remove_highlight(self):
        if self._cerrando or self.ax is None:
            return

        if self.highlight_artist is not None and self.highlight_artist.get_visible():
            self.highlight_artist.set_visible(False)
            self.canvas.draw_idle()

    # -------------------------------------------------------------------------
    # SECCIÓN COMO REFERENCIA VISUAL
    # -------------------------------------------------------------------------
    def _montar_seccion(self):
        layout = self._obtener_layout(self.ui.cuadricula_seccionMC)
        self._limpiar_layout(layout)

        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        class UIProxy:
            pass

        class ComboProxy:
            def __init__(self, texto):
                self._texto = texto

            def currentText(self):
                return self._texto

        es_columna = self._tipo_seccion == "columna"

        ui_proxy = UIProxy()
        ui_proxy.cuadricula_seccion = self.ui.cuadricula_seccionMC
        ui_proxy.seccion_analisis = ComboProxy(
            "Columna" if es_columna else "Viga"
        )

        datos_seccion = (
            self.seccion_columna_data
            if es_columna
            else self.seccion_viga_data
        )

        visor = class_mostrar_seccion(
            ui_proxy,
            self.seccion_columna_data,
            self.seccion_viga_data,
            {
                "fibras_x": "10",
                "fibras_y": "10",
                "confinado": es_columna,
            },
            datos_seccion,
            config={
                "seccion": True,
                "armado": True,
                "rejilla": False,
                "ejes": False,
                "estribo": True,
                "confinado": es_columna,
            },
        )

        visor.mostrar()

        self._visor_seccion = visor
        self._seccion_widget = getattr(visor, "_fib_widget", None)

        self._seccion_widget.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        for attr in ("toolbar", "label", "lbl_coordenadas"):
            widget = getattr(self._seccion_widget, attr, None)

            if widget is not None:
                widget.setVisible(False)

        canvas = getattr(self._seccion_widget, "canvas", None)
        cid_motion = getattr(self._seccion_widget, "_cid_motion", None)

        if canvas is not None and cid_motion is not None:
            canvas.mpl_disconnect(cid_motion)
            self._seccion_widget._cid_motion = None

    # -------------------------------------------------------------------------
    # TABLA COMPLETA
    # -------------------------------------------------------------------------
    def mostrar_tabla(self):
        checks, etiquetas = self._checks_y_etiquetas()

        VentanaMostrarTabla(
            self._series,
            checks,
            etiquetas,
            titulo="Tabla de resultados Momento–Curvatura",
            subheaders=("Φ", "M"),
            parent=self,
            decimales=(8, 3),
            altura_fija=500,
            ancho_minimo=420,
            ancho_columna=120,
        ).exec()

    def mostrar_parametros(self):
        modelos = self._modelos_activos(self._parametros)

        if not modelos:
            QMessageBox.information(
                self,
                "Parámetros Característicos",
                "No hay parámetros seleccionados para mostrar.",
            )
            return

        VentanaMostrarParametrosMC(
            self._parametros,
            modelos,
            self.ETIQUETAS,
            parent=self,
        ).exec()

    # -------------------------------------------------------------------------
    # TOOLBAR
    # -------------------------------------------------------------------------
    def desactivar_pan_zoom(self, event=None):
        if not self._cerrando:
            QTimer.singleShot(0, self._desactivar_herramienta_toolbar)

    def _desactivar_herramienta_toolbar(self):
        if self._cerrando or self.toolbar is None:
            return

        modo = str(getattr(self.toolbar, "mode", "")).lower()

        if "pan" in modo:
            self.toolbar.pan()

        elif "zoom" in modo:
            self.toolbar.zoom()

        self.canvas.draw_idle()

    # -------------------------------------------------------------------------
    # LAYOUTS Y LIBERACIÓN
    # -------------------------------------------------------------------------
    def _obtener_layout(self, widget):
        layout = widget.layout()

        if layout is None:
            layout = QVBoxLayout(widget)
            widget.setLayout(layout)

        return layout

    def _limpiar_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()

            if widget is None:
                continue

            if hasattr(widget, "liberar_figura"):
                widget.liberar_figura()

            widget.setParent(None)
            widget.deleteLater()

    def liberar_figura(self):
        if self._cerrando:
            return

        self._cerrando = True

        if getattr(self, "canvas", None) is not None:
            try:
                if self._cid_motion is not None:
                    self.canvas.mpl_disconnect(self._cid_motion)

                if self._cid_release is not None:
                    self.canvas.mpl_disconnect(self._cid_release)

                if self._cid_draw is not None:
                    self.canvas.mpl_disconnect(self._cid_draw)

                if self._cid_leave_axes is not None:
                    self.canvas.mpl_disconnect(self._cid_leave_axes)

                if self._cid_leave_figure is not None:
                    self.canvas.mpl_disconnect(self._cid_leave_figure)

            except Exception:
                pass

        self._cid_motion = None
        self._cid_release = None
        self._cid_draw = None
        self._cid_leave_axes = None
        self._cid_leave_figure = None
        self._groupos = []

        if self._seccion_widget is not None and hasattr(
            self._seccion_widget,
            "liberar_figura",
        ):
            self._seccion_widget.liberar_figura()

        if self.figure is not None:
            try:
                self.figure.clear()
            except Exception:
                pass

        self.highlight_artist = None
        self.ax = None
        self.figure = None
        self._seccion_widget = None
        self._visor_seccion = None

    def closeEvent(self, event):
        self.liberar_figura()
        super().closeEvent(event)

    def deleteLater(self):
        self.liberar_figura()
        super().deleteLater()
