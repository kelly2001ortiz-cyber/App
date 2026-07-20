from __future__ import annotations

from typing import Optional, Tuple, Dict, Any

from PySide6.QtCore import Qt, QEvent, QSignalBlocker, QTimer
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

from ui_definir_asce import Ui_definir_asce
from validation_utils2 import (
    ErrorFloatingLabel,
    aplicar_estado_campo,
    corregir_y_normalizar,
    mostrar_mensaje_error_flotante,
    parsear_numero,
)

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


class VentanaMostrarParametrosASCE(QDialog):
    FILAS = [
        ("Rigidez inicial, Ki (Ton-m²)", "rigidez_asce"),
        ("Momento de fluencia, My (Ton-m)", "m_fluencia_asce"),
        ("Curvatura de fluencia, φy (1/m)", "curv_fluencia_asce"),
        ("Momento máximo, Mmax (Ton-m)", "m_maximo_asce"),
        ("Curvatura máxima, φmax (1/m)", "curv_m_max_asce"),
        ("Momento último, Mu (Ton-m)", "m_ultimo_asce"),
        ("Curvatura última, φu (1/m)", "curv_ultima_asce"),
        ("Ductilidad, μφ (-)", "ductilidad_asce"),
    ]

    ANCHO_COLUMNA_PARAMETRO = 280
    ANCHO_COLUMNA_VALOR = 145
    ALTO_FILA = 30
    ALTO_HEADER = 30
    ALTO_BOTON = 28

    def __init__(self, parametros: dict, parent=None):
        super().__init__(parent)

        self.parametros = parametros or {}

        self.setWindowTitle("Parámetros Característicos")

        self.layout_principal = QVBoxLayout(self)
        self.layout_principal.setContentsMargins(14, 14, 14, 14)
        self.layout_principal.setSpacing(10)
        
        self.tabla = QTableWidget(len(self.FILAS), 2)
        self.tabla.setHorizontalHeaderLabels(["Parámetro", "ASCE"])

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
        self.tabla.setColumnWidth(1, self.ANCHO_COLUMNA_VALOR)

        for fila in range(self.tabla.rowCount()):
            self.tabla.setRowHeight(fila, self.ALTO_FILA)

        ancho_tabla = (
            self.tabla.frameWidth() * 2
            + self.ANCHO_COLUMNA_PARAMETRO
            + self.ANCHO_COLUMNA_VALOR
        )

        alto_tabla = (
            self.tabla.frameWidth() * 2
            + self.ALTO_HEADER
            + len(self.FILAS) * self.ALTO_FILA
        )

        self.tabla.setFixedSize(ancho_tabla, alto_tabla)

    def _llenar_tabla(self):
        fuente_negrita = self.font()
        fuente_negrita.setBold(True)

        for fila, (titulo, clave) in enumerate(self.FILAS):
            self.tabla.setItem(fila, 0, self._item(titulo, fuente_negrita))
            self.tabla.setItem(fila, 1, self._item(self._valor(clave)))

    def _valor(self, clave):
        valor = self.parametros.get(clave)

        if valor in (None, ""):
            return "-"

        try:
            return f"{float(valor):.3f}"
        except Exception:
            return str(valor)

    def _item(self, texto, fuente=None):
        item = QTableWidgetItem(str(texto))
        item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)

        if fuente is not None:
            item.setFont(fuente)

        return item

    def _ajustar_tamano_ventana(self):
        margen_izq, margen_sup, margen_der, margen_inf = (
            self.layout_principal.getContentsMargins()
        )

        ancho = self.tabla.width() + margen_izq + margen_der

        alto = (
            self.tabla.height()
            + self.btn_cerrar.height()
            + self.layout_principal.spacing()
            + margen_sup
            + margen_inf
        )

        self.setFixedSize(ancho, alto)


class VentanaDefinirASCE(QDialog):
    TEXTO_DEFAULT = " "

    MARGENES_FIGURA = {
        "left": 0.10,
        "right": 0.90,
        "top": 0.90,
        "bottom": 0.10,
    }

    _K_PLOT_KIND = "_asce_plot_kind"
    _K_PLOT_X = "_asce_plot_x"
    _K_PLOT_Y = "_asce_plot_y"
    _K_PLOT_XLABEL = "_asce_plot_xlabel"
    _K_PLOT_YLABEL = "_asce_plot_ylabel"
    _K_MAT_SIG = "_asce_mat_signature"
    _K_CORTE_MANUAL = "_asce_corte_manual"
    _K_CORTE_LIBRE = "_asce_corte_habilitado"
    _K_CHECK_CURV = "_asce_check_curvatura"

    _COLOR_ROT = "magenta"
    _COLOR_CURV = "blue"

    _CAMPOS_EDITABLES = (
        "def_max_asce",
        "def_ultima_asce",
        "def_fluencia_asce",
        "axial_columna_asce",
        "long_viga_asce",
        "corte_viga_asce",
    )

    _CAMPOS_RESULTADO = (
        "rigidez_asce",
        "m_fluencia_asce",
        "curv_fluencia_asce",
        "m_maximo_asce",
        "curv_m_max_asce",
        "m_ultimo_asce",
        "curv_ultima_asce",
        "ductilidad_asce",
    )

    _NOMBRES_CAMPOS = {
        "def_max_asce": "deformación máxima",
        "def_ultima_asce": "deformación última",
        "def_fluencia_asce": "deformación de fluencia",
        "axial_columna_asce": "carga axial",
        "long_viga_asce": "longitud",
        "corte_viga_asce": "cortante",
    }

    def __init__(
        self,
        seccion_actual: str,
        datos_iniciales: Optional[dict] = None,
        parent=None,
    ):
        super().__init__(parent)

        self.ui = Ui_definir_asce()
        self.ui.setupUi(self)
        self.setFixedSize(self.size())

        self.cambios_pendientes = False
        self.error_label = ErrorFloatingLabel(self)

        self._asce_data: Dict[str, Any] = (
            datos_iniciales if isinstance(datos_iniciales, dict) else {}
        )

        self._tipo_seccion = seccion_actual
        self._grafica_actual = None

        self._cerrando = False

        self._corte_asce_habilitado = False
        self._corte_viga_editado_manualmente = False

        self._hidratando = False
        self._snapshot_ui = {}

        self.series_asce = None

        # ------------------------------------------------------------------
        # ESTADO INTERNO DE GRÁFICA
        # ------------------------------------------------------------------
        self.figure = None
        self.canvas = None
        self.toolbar = None
        self.ax_asce = None
        self.label = None
        self.lbl_coordenadas_asce = None

        self._cid_motion = None
        self._cid_release = None
        self._cid_draw = None
        self._cid_leave_axes = None
        self._cid_leave_figure = None
        self._groupos = []

        self.highlight_ms = 7.5
        self.pix_tol = 10.0
        self.highlight_artist = None

        self.x_hover = np.empty(0, dtype=float)
        self.y_hover = np.empty(0, dtype=float)
        self._curva_asce = np.empty((0, 2), dtype=float)
        self._curva_asce_px = np.empty((0, 2), dtype=float)

        self.campos_a_validar = [
            getattr(self.ui, nombre)
            for nombre in self._CAMPOS_EDITABLES
            if hasattr(self.ui, nombre)
        ]
        self.campos_invalidos = {campo: False for campo in self.campos_a_validar}
        self.mensajes_validacion = {}

        self._map_le_to_key = {
            getattr(self.ui, nombre): nombre
            for nombre in self._CAMPOS_EDITABLES
            if hasattr(self.ui, nombre)
        }

        self._conectar_campos()
        self._crear_canvas()
        self._conectar_eventos()

        self._hidratando = True
        self._refrescar_campos_materiales_desde_dicts()
        self._cargar_datos(self._asce_data)
        self._configurar_check_curvatura()
        self._snapshot_ui = self._obtener_datos()
        self._hidratando = False

        if self._firma_guardada_invalida():
            self._borrar_persistencia_grafica()

        restaurada = self._restaurar_grafica_si_hay()

        if not restaurada:
            self._grafica_actual = None
            self._limpiar_cuadricula()

        self._configurar_corte_inicial(restaurada)
        self._snapshot_ui = self._obtener_datos()

    # -------------------------------------------------------------------------
    # CONFIGURACIÓN INICIAL
    # -------------------------------------------------------------------------
    def _tipo_calculo(self):
        return (
            "Columna"
            if str(self._tipo_seccion).strip().lower() == "columna"
            else "Viga"
        )

    def _conectar_campos(self):
        for campo in self.campos_a_validar:
            campo.textChanged.connect(
                lambda _, le=campo: self.on_modificacion(le)
            )
            campo.editingFinished.connect(
                lambda le=campo: self._normalizar_y_actualizar(le)
            )
            campo.installEventFilter(self)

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

        self.ui.btn_calcular_rotacion.clicked.connect(
            self._calc_y_plot_rotacion
        )

        self.ui.btn_calcular_curvatura.clicked.connect(
            self._calc_y_plot_curvatura
        )

        if hasattr(self.ui, "btn_mostrar_parametros_asce"):
            self.ui.btn_mostrar_parametros_asce.clicked.connect(
                self.mostrar_parametros_asce
            )

    def _configurar_check_curvatura(self):
        if not hasattr(self.ui, "checkBox_curvatura"):
            return

        estado = bool(
            self._asce_data.get(
                self._K_CHECK_CURV,
                self.ui.checkBox_curvatura.isChecked(),
            )
        )

        self.ui.checkBox_curvatura.setChecked(estado)

        if hasattr(self.ui, "groupBox_3"):
            self.ui.groupBox_3.setEnabled(estado)

        self.ui.checkBox_curvatura.stateChanged.connect(
            self._on_toggle_curvatura
        )

    # -------------------------------------------------------------------------
    # CANVAS Y GRÁFICA
    # -------------------------------------------------------------------------
    def _crear_canvas(self):
        self.figure = Figure()
        self.figure.subplots_adjust(**self.MARGENES_FIGURA)

        self.canvas = FigureCanvas(self.figure)

        self.toolbar = CustomToolbar(self.canvas, self)
        self.toolbar.setMaximumHeight(28)
        self.toolbar.coordinates = False

        layout = self._obtener_layout(self.ui.cuadricula_ASCE)
        self._limpiar_layout(layout)

        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        layout.addWidget(self.toolbar)
        layout.addWidget(self.canvas)

        self.label = QLabel(" ", self)
        self.label.setObjectName("lbl_coordenadas_asce")
        self.label.setFixedHeight(24)
        self.label.setStyleSheet("font-size: 14px;")
        self.label.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        self.label.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)

        self.lbl_coordenadas_asce = self.label
        layout.addWidget(self.label)

        self.ax_asce = self.figure.add_subplot(111)

    def _setup_axes(
        self,
        etiqueta_x="",
        etiqueta_y="Momento, M (Ton-m)",
        titulo=None,
    ):
        self.ax_asce.clear()
        self.highlight_artist = None
        self.figure.subplots_adjust(**self.MARGENES_FIGURA)

        self.ax_asce.axhline(0, color="black", linewidth=1.0, linestyle="-")
        self.ax_asce.axvline(0, color="black", linewidth=1.0, linestyle="-")

        if etiqueta_x:
            self.ax_asce.set_xlabel(etiqueta_x, fontsize=10)
            self.ax_asce.xaxis.set_label_position("top")

        if etiqueta_y:
            self.ax_asce.set_ylabel(etiqueta_y, fontsize=10)
            self.ax_asce.yaxis.set_label_position("right")

        if titulo:
            self.ax_asce.set_title(titulo, fontsize=11)

        self.ax_asce.grid(True, linestyle="--", alpha=0.8)
        self.ax_asce.tick_params(axis="both", labelsize=8)
        self.ax_asce.format_coord = lambda x, y: ""

        x_formatter = mticker.ScalarFormatter(useMathText=True)
        y_formatter = mticker.ScalarFormatter(useMathText=True)

        x_formatter.set_scientific(True)
        y_formatter.set_scientific(False)

        self.ax_asce.xaxis.set_major_formatter(x_formatter)
        self.ax_asce.yaxis.set_major_formatter(y_formatter)

        self.ax_asce.xaxis.get_offset_text().set_fontsize(8)
        self.ax_asce.yaxis.get_offset_text().set_fontsize(8)

        self.ax_asce.xaxis.set_major_locator(mticker.MaxNLocator(nbins=6))
        self.ax_asce.yaxis.set_major_locator(mticker.MaxNLocator(nbins=6))

    def _dibujar_asce(self, x, y, etiqueta_x, titulo, color):
        if self._cerrando or self.ax_asce is None:
            return

        x = np.asarray(x, dtype=float)
        y = np.asarray(y, dtype=float)

        mascara = np.isfinite(x) & np.isfinite(y)
        x = x[mascara]
        y = y[mascara]

        self._reset_hover()

        self.x_hover = x
        self.y_hover = y

        if len(self.x_hover):
            self._curva_asce = np.column_stack((self.x_hover, self.y_hover))
        else:
            self._curva_asce = np.empty((0, 2), dtype=float)

        self._setup_axes(etiqueta_x, "Momento, M (Ton-m)", titulo)

        if len(self.x_hover):
            self.ax_asce.plot(
                self.x_hover,
                self.y_hover,
                linewidth=1.8,
                color=color,
                label=titulo,
            )

        self._fijar_limites_grafica()

        if len(self.x_hover):
            self.ax_asce.legend(fontsize=9, loc="best", frameon=True)

        self.limpiar_coordenadas()
        self.canvas.draw_idle()

    def _fijar_limites_grafica(self):
        if len(self.x_hover) == 0:
            self.ax_asce.set_xlim(0.0, 1.0)
            self.ax_asce.set_ylim(0.0, 1.0)
            self.ax_asce.set_autoscale_on(False)
            return

        xmin = min(float(np.nanmin(self.x_hover)), 0.0)
        xmax = max(float(np.nanmax(self.x_hover)), 0.0)

        ymin = min(float(np.nanmin(self.y_hover)), 0.0)
        ymax = max(float(np.nanmax(self.y_hover)), 0.0)

        dx = max((xmax - xmin) * 0.04, 1e-6)
        dy = max((ymax - ymin) * 0.06, 1.0)

        self.ax_asce.set_xlim(0.0, xmax + dx)
        self.ax_asce.set_ylim(0.0, ymax + dy)
        self.ax_asce.set_autoscale_on(False)

    def _limpiar_cuadricula(self, etiqueta_x=""):
        self._reset_hover()
        self._setup_axes(etiqueta_x, "Momento, M (Ton-m)")
        self._fijar_limites_grafica()
        self._set_status(
            "Parámetros modificados. Presiona 'Mostrar' para actualizar la curva."
        )
        self.canvas.draw_idle()

    def _reset_hover(self):
        self._groupos = []
        self.highlight_artist = None

        self.x_hover = np.empty(0, dtype=float)
        self.y_hover = np.empty(0, dtype=float)
        self._curva_asce = np.empty((0, 2), dtype=float)
        self._curva_asce_px = np.empty((0, 2), dtype=float)

    # -------------------------------------------------------------------------
    # HOVER Y COORDENADAS
    # -------------------------------------------------------------------------
    def _on_draw(self, event=None):
        if self._cerrando or self.ax_asce is None:
            return

        trans = self.ax_asce.transData.transform

        self._groupos = []

        group_names = [
            ("_curva_asce", "_curva_asce_px"),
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

    def on_mouse_move(self, event):
        if self._cerrando or self.ax_asce is None:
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
            self.label.setText(self._texto_coordenadas(best_p[0], best_p[1]))

        else:
            self.remove_highlight()

            if event.xdata is not None and event.ydata is not None:
                self.label.setText(
                    self._texto_coordenadas(event.xdata, event.ydata)
                )
            else:
                self.label.setText(" ")

    def limpiar_coordenadas(self, event=None):
        if self._cerrando:
            return

        if self.label is not None:
            self.label.setText(" ")

        self.remove_highlight()

    def limpiar_marker(self, redibujar=True):
        self.limpiar_coordenadas()

    # -------------------------------------------------------------------------
    # RESALTADO
    # -------------------------------------------------------------------------
    def add_highlight(self, p):
        if self._cerrando or self.ax_asce is None:
            return

        if self.highlight_artist is None:
            artist, = self.ax_asce.plot(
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
        if self._cerrando or self.ax_asce is None:
            return

        if self.highlight_artist is not None and self.highlight_artist.get_visible():
            self.highlight_artist.set_visible(False)
            self.canvas.draw_idle()

    def _texto_coordenadas(self, x, y):
        if self._grafica_actual == "rotacion":
            return f"θ = {float(x):.5f} rad     M = {float(y):.2f} Ton-m"

        if self._grafica_actual == "curvatura":
            return f"Φ = {float(x):.5f} 1/m     M = {float(y):.2f} Ton-m"

        return f"Φ = {float(x):.5f}     M = {float(y):.2f} Ton-m"

    def _set_status(self, texto):
        if self.label is not None:
            self.label.setText(texto)

    # -------------------------------------------------------------------------
    # EDICIÓN Y VALIDACIÓN
    # -------------------------------------------------------------------------
    def eventFilter(self, obj, event):
        if obj in self.campos_a_validar:
            if event.type() == QEvent.FocusIn:
                self.error_label.hide()

            elif event.type() == QEvent.Enter:
                if self.campos_invalidos.get(obj, False):
                    self._mostrar_error(
                        obj,
                        self.mensajes_validacion.get(
                            obj,
                            "Formato incorrecto",
                        ),
                    )

            elif event.type() == QEvent.Leave:
                self.error_label.hide()

        return super().eventFilter(obj, event)

    def on_modificacion(self, line_edit):
        if self._hidratando:
            return

        key = self._map_le_to_key.get(line_edit)

        if key == "corte_viga_asce" and not self._corte_asce_habilitado:
            self._limpiar_error_campo(line_edit)
            return

        if key == "corte_viga_asce":
            self._set_corte_manual_desde_ui()

        self._validar_campo_asce(line_edit)

        if key and line_edit.text().strip() == self._snapshot_ui.get(key, ""):
            return

        self.cambios_pendientes = True
        self._actualizar_asce_data()
        self._post_edicion_lineedit()

        if key:
            self._snapshot_ui[key] = line_edit.text().strip()

    def _normalizar_y_actualizar(self, line_edit):
        if self._hidratando:
            return

        key = self._map_le_to_key.get(line_edit)

        if key == "corte_viga_asce" and not self._corte_asce_habilitado:
            self._limpiar_error_campo(line_edit)
            return

        corregir_y_normalizar(line_edit)

        if key == "corte_viga_asce":
            self._set_corte_manual_desde_ui()

        self._validar_campo_asce(line_edit)
        self._actualizar_asce_data()
        self.cambios_pendientes = True
        self._post_edicion_lineedit()

        if key:
            self._snapshot_ui[key] = line_edit.text().strip()

    def _post_edicion_lineedit(self):
        etiqueta_x = {
            "rotacion": "Rotación, θ (rad)",
            "curvatura": "Curvatura, Φ (1/m)",
        }.get(self._grafica_actual, "")

        self._limpiar_cuadricula(etiqueta_x)
        self._borrar_persistencia_grafica()

    def _campo_activo_para_validar(self, line_edit):
        if line_edit is None:
            return False

        if not line_edit.isEnabled() or not line_edit.isVisible():
            return False

        key = self._map_le_to_key.get(line_edit)

        if key == "axial_columna_asce" and self._tipo_calculo() != "Columna":
            return False

        if key == "corte_viga_asce":
            return self._corte_asce_habilitado

        return True

    def _limpiar_error_campo(self, line_edit):
        aplicar_estado_campo(line_edit, False)
        self.campos_invalidos[line_edit] = False
        self.mensajes_validacion.pop(line_edit, None)

        if (
            self.error_label.isVisible()
            and getattr(self.error_label, "campo_actual", None) == line_edit
        ):
            self.error_label.hide()
            self.error_label.campo_actual = None

    def _mensaje_campo_asce(self, line_edit, texto, valor):
        key = self._map_le_to_key.get(line_edit, "")
        nombre = self._NOMBRES_CAMPOS.get(key, "campo")

        if not texto:
            return "El campo no puede estar vacío."

        if valor is None:
            return f"El valor de {nombre} debe ser numérico."

        if valor <= 0:
            return f"El valor de {nombre} no puede ser cero ni menor que cero."

        return "Formato incorrecto"

    def _validar_campo_asce(self, line_edit, mostrar_tooltip=False):
        if not self._campo_activo_para_validar(line_edit):
            self._limpiar_error_campo(line_edit)
            return True

        texto = line_edit.text().strip()
        valor = parsear_numero(texto)
        valido = bool(texto) and valor is not None and valor > 0

        if valido:
            self._limpiar_error_campo(line_edit)
            return True

        mensaje = self._mensaje_campo_asce(line_edit, texto, valor)
        self.campos_invalidos[line_edit] = True
        self.mensajes_validacion[line_edit] = mensaje
        aplicar_estado_campo(line_edit, True)

        if mostrar_tooltip:
            self._mostrar_error(line_edit, mensaje)

        return False

    def validar_campos(self):
        primer_error = None

        for campo in self.campos_a_validar:
            if not self._validar_campo_asce(campo):
                primer_error = primer_error or campo

        if primer_error is not None:
            self._mostrar_error(
                primer_error,
                self.mensajes_validacion.get(
                    primer_error,
                    "Formato incorrecto",
                ),
            )
            primer_error.setFocus()
            return False

        return True

    def _mostrar_error(self, line_edit, mensaje):
        self.error_label.setText(mensaje)
        mostrar_mensaje_error_flotante(line_edit, self.error_label)

    # -------------------------------------------------------------------------
    # CÁLCULO
    # -------------------------------------------------------------------------
    def preparar_al_abrir(self, auto_graficar_rotacion=True):
        self._hidratando = True

        self._refrescar_campos_materiales_desde_dicts()
        self._cargar_datos(self._asce_data)
        self._snapshot_ui = self._obtener_datos()

        self._hidratando = False

        if auto_graficar_rotacion and self._grafica_actual is None:
            self._calc_y_plot_rotacion()

    def _calcular_series(self):
        self._actualizar_asce_data()

        calc = getattr(self, "_calc_asce", None)

        if calc is None:
            QMessageBox.warning(
                self,
                "ASCE",
                "No se ha inicializado el calculador ASCE.",
            )
            return None

        p = self._paquete_datos()

        tipo_seccion = p.get("tipo_seccion", "Viga")
        direccion = p.get("direccion", "")

        datos_hormigon = p.get("datos_hormigon", {}) or {}
        datos_acero = p.get("datos_acero", {}) or {}
        datos_seccion = p.get("datos_seccion", {}) or {}

        datos_asce = {
            key: p.get(key)
            for key in self._CAMPOS_EDITABLES
            if key in p
        }

        if not self._corte_usuario_activo():
            datos_asce["corte_viga_asce"] = ""

        try:
            if hasattr(calc, "calcular"):
                return calc.calcular(
                    tipo_seccion,
                    direccion,
                    datos_hormigon,
                    datos_acero,
                    datos_seccion,
                    datos_asce,
                )

            if hasattr(calc, "calcular_series"):
                return calc.calcular_series(
                    {
                        "tipo_seccion": tipo_seccion,
                        "direccion": direccion,
                        "datos_hormigon": datos_hormigon,
                        "datos_acero": datos_acero,
                        "datos_seccion": datos_seccion,
                        **datos_asce,
                    }
                )

            QMessageBox.warning(
                self,
                "ASCE",
                "El calculador no expone 'calcular' ni 'calcular_series'.",
            )
            return None

        except Exception as e:
            QMessageBox.warning(
                self,
                "ASCE",
                f"Error de cálculo: {e}",
            )
            return None

    def _calc_y_plot_rotacion(self):
        if not self.validar_campos():
            return

        series = self._calcular_series()

        if not series or "rotacion" not in series:
            return

        self.series_asce = series

        self._llenar_parametros_asce(series.get("parametros", {}))
        self._actualizar_asce_data()

        x, y = series["rotacion"]

        self._grafica_actual = "rotacion"
        self._dibujar_asce(
            x,
            y,
            "Rotación, θ (rad)",
            "Momento–Rotación",
            self._COLOR_ROT,
        )

        self.cambios_pendientes = False
        self._persistir_grafica(
            "rotacion",
            x,
            y,
            "Rotación, θ (rad)",
        )

    def _calc_y_plot_curvatura(self):
        if not self.validar_campos():
            return

        series = self._calcular_series()

        if not series or "curvatura" not in series:
            return

        self.series_asce = series

        self._llenar_parametros_asce(series.get("parametros", {}))
        self._actualizar_asce_data()

        x, y = series["curvatura"]

        self._grafica_actual = "curvatura"
        self._dibujar_asce(
            x,
            y,
            "Curvatura, Φ (1/m)",
            "Momento–Curvatura",
            self._COLOR_CURV,
        )

        self.cambios_pendientes = False
        self._persistir_grafica(
            "curvatura",
            x,
            y,
            "Curvatura, Φ (1/m)",
        )

    # -------------------------------------------------------------------------
    # PARÁMETROS CARACTERÍSTICOS
    # -------------------------------------------------------------------------
    def mostrar_parametros_asce(self):
        parametros = self._parametros_para_tabla()

        if not any(str(v).strip() for v in parametros.values()):
            QMessageBox.information(
                self,
                "Parámetros Característicos",
                "No hay parámetros calculados para mostrar.",
            )
            return

        VentanaMostrarParametrosASCE(
            parametros,
            parent=self,
        ).exec()

    def _parametros_para_tabla(self):
        parametros = {}

        if isinstance(self.series_asce, dict):
            parametros.update(self.series_asce.get("parametros", {}) or {})

        for nombre in self._CAMPOS_RESULTADO:
            if hasattr(self.ui, nombre):
                parametros[nombre] = getattr(self.ui, nombre).text().strip()

        return parametros

    def _llenar_parametros_asce(self, parametros):
        if not isinstance(parametros, dict):
            return

        for nombre in self._CAMPOS_RESULTADO:
            if nombre in parametros and hasattr(self.ui, nombre):
                self._set_lineedit_text(nombre, parametros.get(nombre))

        valor_corte = self._valor_corte_parametros(parametros)

        if valor_corte is not None:
            self._set_corte_texto_programatico(valor_corte)
            self._habilitar_edicion_corte(True)
            self._asce_data[self._K_CORTE_MANUAL] = (
                self._corte_viga_editado_manualmente
            )

    # -------------------------------------------------------------------------
    # DATOS Y PERSISTENCIA
    # -------------------------------------------------------------------------
    def _obtener_datos(self):
        claves = self._CAMPOS_EDITABLES + self._CAMPOS_RESULTADO

        return {
            clave: getattr(self.ui, clave).text().strip()
            for clave in claves
            if hasattr(self.ui, clave)
        }

    def _cargar_datos(self, datos):
        if not isinstance(datos, dict):
            return

        for clave in self._CAMPOS_EDITABLES + self._CAMPOS_RESULTADO:
            if clave in datos and hasattr(self.ui, clave):
                getattr(self.ui, clave).setText(str(datos.get(clave, "")))

    def _actualizar_asce_data(self):
        self._asce_data.update(self._obtener_datos())

        if hasattr(self.ui, "checkBox_curvatura"):
            self._asce_data[self._K_CHECK_CURV] = bool(
                self.ui.checkBox_curvatura.isChecked()
            )

    def _paquete_datos(self):
        tipo = self._tipo_calculo()

        direccion = ""

        if tipo == "Columna":
            try:
                direccion = self._direccion.currentText()
            except Exception:
                direccion = str(getattr(self, "_direccion", "")) or ""

        datos = {
            "tipo_seccion": tipo,
            "direccion": direccion,
        }

        datos.update(self._obtener_datos())

        for attr in ("_datos_hormigon", "_datos_acero", "_datos_seccion"):
            if hasattr(self, attr):
                datos[attr[1:]] = getattr(self, attr)

        return datos

    def _refrescar_campos_materiales_desde_dicts(self):
        if hasattr(self, "_datos_hormigon") and isinstance(
            self._datos_hormigon,
            dict,
        ):
            self._asce_data["def_max_asce"] = str(
                self._datos_hormigon.get(
                    "def_max_sin_confinar",
                    self._asce_data.get("def_max_asce", ""),
                )
            )

            self._asce_data["def_ultima_asce"] = str(
                self._datos_hormigon.get(
                    "def_ultima_sin_confinar",
                    self._asce_data.get("def_ultima_asce", ""),
                )
            )

        if hasattr(self, "_datos_acero") and isinstance(
            self._datos_acero,
            dict,
        ):
            self._asce_data["def_fluencia_asce"] = str(
                self._datos_acero.get(
                    "def_fluencia_acero",
                    self._asce_data.get("def_fluencia_asce", ""),
                )
            )

        if hasattr(self, "_datos_seccion") and isinstance(
            self._datos_seccion,
            dict,
        ):
            if self._tipo_calculo() == "Columna":
                self._asce_data["axial_columna_asce"] = str(
                    self._datos_seccion.get(
                        "columna_carga_axial",
                        self._asce_data.get("axial_columna_asce", ""),
                    )
                )
            else:
                self._asce_data["axial_columna_asce"] = "0"

    def _firma_materiales_actual(self) -> Tuple[str, str, str, str]:
        datos = self._asce_data

        return (
            str(datos.get("def_max_asce", "")),
            str(datos.get("def_ultima_asce", "")),
            str(datos.get("def_fluencia_asce", "")),
            str(datos.get("axial_columna_asce", "")),
        )

    def _firma_guardada_invalida(self):
        firma_guardada = self._asce_data.get(self._K_MAT_SIG)

        return (
            firma_guardada is not None
            and firma_guardada != self._firma_materiales_actual()
        )

    def _persistir_grafica(self, kind, x, y, xlabel, ylabel="Momento, M (Ton-m)"):
        self._asce_data.update(
            {
                self._K_PLOT_KIND: kind,
                self._K_PLOT_X: list(map(float, x)) if x is not None else None,
                self._K_PLOT_Y: list(map(float, y)) if y is not None else None,
                self._K_PLOT_XLABEL: xlabel,
                self._K_PLOT_YLABEL: ylabel,
                self._K_MAT_SIG: self._firma_materiales_actual(),
            }
        )

    def _borrar_persistencia_grafica(self):
        self._asce_data[self._K_PLOT_KIND] = None
        self._asce_data[self._K_PLOT_X] = None
        self._asce_data[self._K_PLOT_Y] = None

    def _restaurar_grafica_si_hay(self):
        kind = self._asce_data.get(self._K_PLOT_KIND)
        x = self._asce_data.get(self._K_PLOT_X)
        y = self._asce_data.get(self._K_PLOT_Y)
        xlabel = self._asce_data.get(self._K_PLOT_XLABEL) or ""

        if not kind or not x or not y or len(x) != len(y) or len(x) <= 1:
            return False

        color = self._COLOR_ROT if kind == "rotacion" else self._COLOR_CURV
        titulo = "Momento–Rotación" if kind == "rotacion" else "Momento–Curvatura"

        self._grafica_actual = kind
        self._dibujar_asce(x, y, xlabel, titulo, color)

        return True

    # -------------------------------------------------------------------------
    # CORTE
    # -------------------------------------------------------------------------
    def _lineedit_corte(self):
        return self.ui.corte_viga_asce

    def _habilitar_edicion_corte(self, habilitar):
        self._corte_asce_habilitado = bool(habilitar)
        self._asce_data[self._K_CORTE_LIBRE] = bool(habilitar)

        self.ui.corte_viga_asce.setEnabled(bool(habilitar))
        self.ui.corte_viga_asce.setReadOnly(not bool(habilitar))

    def _set_corte_texto_programatico(self, valor, fmt=".3f"):
        line_edit = self._lineedit_corte()
        bloqueador = QSignalBlocker(line_edit)

        try:
            if valor is None:
                line_edit.setText("")
            else:
                line_edit.setText(format(float(valor), fmt))
        except Exception:
            line_edit.setText(str(valor))

        del bloqueador

        self._asce_data["corte_viga_asce"] = line_edit.text().strip()
        self._snapshot_ui["corte_viga_asce"] = line_edit.text().strip()

    def _configurar_corte_inicial(self, hay_curva_restaurada):
        texto_guardado = str(
            self._asce_data.get("corte_viga_asce", "")
        ).strip()

        corte_habilitado = bool(
            self._asce_data.get(self._K_CORTE_LIBRE, False)
        )

        corte_manual = (
            bool(self._asce_data.get(self._K_CORTE_MANUAL, False))
            and bool(texto_guardado)
        )

        if hay_curva_restaurada or corte_habilitado or corte_manual:
            self._habilitar_edicion_corte(True)
            self._corte_viga_editado_manualmente = corte_manual
            self._asce_data[self._K_CORTE_MANUAL] = corte_manual
            return

        self._corte_viga_editado_manualmente = False
        self._asce_data[self._K_CORTE_MANUAL] = False
        self._habilitar_edicion_corte(False)
        self._set_corte_texto_programatico("")

    def _corte_usuario_activo(self):
        return (
            self._corte_asce_habilitado
            and self._corte_viga_editado_manualmente
            and bool(self.ui.corte_viga_asce.text().strip())
        )

    def _set_corte_manual_desde_ui(self):
        texto = self.ui.corte_viga_asce.text().strip()

        self._corte_viga_editado_manualmente = (
            bool(texto) and self._corte_asce_habilitado
        )

        self._asce_data[self._K_CORTE_MANUAL] = (
            self._corte_viga_editado_manualmente
        )

    def _valor_corte_parametros(self, parametros):
        if not isinstance(parametros, dict):
            return None

        if self._corte_usuario_activo():
            for clave in (
                "corte_viga_asce_usado",
                "corte_columna_asce_usado",
            ):
                if clave in parametros:
                    return parametros[clave]

        for clave in (
            "corte_viga_asce_calculado",
            "corte_columna_asce_calculado",
            "corte_viga_asce_usado",
            "corte_columna_asce_usado",
        ):
            if clave in parametros:
                return parametros[clave]

        return None

    # -------------------------------------------------------------------------
    # CHECK MOMENTO-CURVATURA
    # -------------------------------------------------------------------------
    def _on_toggle_curvatura(self, _state):
        if hasattr(self.ui, "groupBox_3"):
            self.ui.groupBox_3.setEnabled(
                self.ui.checkBox_curvatura.isChecked()
            )

        self._actualizar_asce_data()

        if not self._hidratando:
            self.cambios_pendientes = True

    # -------------------------------------------------------------------------
    # UTILIDADES
    # -------------------------------------------------------------------------
    def _set_lineedit_text(self, nombre, valor, fmt=".5f"):
        if not hasattr(self.ui, nombre):
            return

        widget = getattr(self.ui, nombre)

        try:
            if valor is None:
                widget.setText("")
            else:
                widget.setText(format(float(valor), fmt))
        except Exception:
            widget.setText(str(valor))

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

    # -------------------------------------------------------------------------
    # TOOLBAR
    # -------------------------------------------------------------------------
    def desactivar_pan_zoom(self, event=None):
        if not getattr(self, "_cerrando", False):
            QTimer.singleShot(0, self._desactivar_herramienta_toolbar)

    def _desactivar_herramienta_toolbar(self):
        if getattr(self, "_cerrando", False):
            return

        modo = str(getattr(self.toolbar, "mode", "")).lower()

        if "pan" in modo:
            self.toolbar.pan()

        elif "zoom" in modo:
            self.toolbar.zoom()

        self.canvas.draw_idle()

    # -------------------------------------------------------------------------
    # CIERRE
    # -------------------------------------------------------------------------
    def liberar_figura(self):
        if getattr(self, "_cerrando", False):
            return

        self._cerrando = True

        for cid in (
            self._cid_motion,
            self._cid_release,
            self._cid_draw,
            self._cid_leave_axes,
            self._cid_leave_figure,
        ):
            if cid is not None and self.canvas is not None:
                self.canvas.mpl_disconnect(cid)

        self._groupos = []

        if self.figure is not None:
            self.figure.clear()

        self.highlight_artist = None
        self.ax_asce = None
        self.figure = None

    def closeEvent(self, event):
        self.liberar_figura()
        super().closeEvent(event)

    def deleteLater(self):
        self.liberar_figura()
        super().deleteLater()