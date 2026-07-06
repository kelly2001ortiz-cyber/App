from PySide6.QtCore import Qt, QSignalBlocker, QTimer
from PySide6.QtWidgets import (
    QDialog,
    QLabel,
    QSizePolicy,
    QTableWidgetItem,
    QVBoxLayout,
)

from ui_mostrar_DI import Ui_mostrar_DI
from class_mostrar_seccion import class_mostrar_seccion
from class_mostrar_tabla import VentanaMostrarTabla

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


class VentanaMostrarDI(QDialog):
    TEXTO_DEFAULT = "Desplaza el mouse sobre la curva para ver coordenadas."

    MARGENES_FIGURA = {
        "left": 0.10,
        "right": 0.90,
        "top": 0.90,
        "bottom": 0.10,
    }

    ETIQUETAS = {
        "con_phi": "Diagrama con φ",
        "sin_phi": "Diagrama sin φ",
    }

    COLORES = {
        "con_phi": "magenta",
        "sin_phi": "blue",
    }

    def __init__(
        self,
        seccion_columna_data: dict,
        di_matriz=None,
        di_series=None,
        parent=None,
    ):
        super().__init__(parent)

        self.ui = Ui_mostrar_DI()
        self.ui.setupUi(self)
        self.setFixedSize(self.size())

        self.seccion_columna_data = seccion_columna_data or {}

        self._series = {
            "sin_phi": (
                np.asarray(di_series["sin_phi"][0], dtype=float),
                np.asarray(di_series["sin_phi"][1], dtype=float),
            ),
            "con_phi": (
                np.asarray(di_series["con_phi"][0], dtype=float),
                np.asarray(di_series["con_phi"][1], dtype=float),
            ),
        }

        self._cerrando = False

        self.figure = None
        self.canvas = None
        self.ax = None
        self.toolbar = None
        self.marker = None
        self.lbl_coordenadas = None

        self._cid_motion = None
        self._cid_release = None
        self._cid_draw = None

        self._background = None
        self._blit_activo = False

        self._hover_key = None
        self._ultimo_pixel = None
        self._ultimo_texto_coord = ""

        self.x_hover = np.empty(0, dtype=float)
        self.y_hover = np.empty(0, dtype=float)
        self.px_hover = np.empty((0, 2), dtype=float)

        self._visor_seccion = None
        self._seccion_widget = None

        self._crear_canvas()
        self._montar_seccion()
        self._configurar_checks()
        self._conectar_eventos()
        self._actualizar_vista()

        self.canvas.draw_idle()

    # -------------------------------------------------------------------------
    # ESTADO ACTUAL
    # -------------------------------------------------------------------------
    def _clave_actual(self):
        return "con_phi" if self.ui.checkBox_conphi.isChecked() else "sin_phi"

    def _serie_actual(self):
        return self._series[self._clave_actual()]

    # -------------------------------------------------------------------------
    # TABLA
    # -------------------------------------------------------------------------
    def _actualizar_tabla(self):
        tabla = self.ui.tablePuntosControl
        tabla.setUpdatesEnabled(False)

        m, p = self._serie_actual()

        indices = (
            int(np.nanargmin(p)),
            int(np.nanargmax(np.abs(m))),
            int(np.nanargmax(p)),
        )

        for fila, idx in enumerate(indices):
            item_p = QTableWidgetItem(f"{p[idx]:.3f}")
            item_m = QTableWidgetItem(f"{m[idx]:.3f}")

            item_p.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            item_m.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)

            item_p.setFlags(Qt.ItemIsEnabled)
            item_m.setFlags(Qt.ItemIsEnabled)

            tabla.setItem(fila, 0, item_p)
            tabla.setItem(fila, 1, item_m)

        tabla.setUpdatesEnabled(True)

    # -------------------------------------------------------------------------
    # CANVAS Y GRÁFICA DI
    # -------------------------------------------------------------------------
    def _crear_canvas(self):
        self.figure = Figure()
        self.figure.subplots_adjust(**self.MARGENES_FIGURA)

        self.canvas = FigureCanvas(self.figure)

        self.toolbar = CustomToolbar(self.canvas, self)
        self.toolbar.setMaximumHeight(28)
        self.toolbar.coordinates = False

        layout = self._obtener_layout(self.ui.cuadricula_DI)
        self._limpiar_layout(layout)

        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        layout.addWidget(self.toolbar)
        layout.addWidget(self.canvas)

        self.lbl_coordenadas = QLabel(self.TEXTO_DEFAULT)
        self.lbl_coordenadas.setObjectName("lbl_coordenadas_di")
        self.lbl_coordenadas.setStyleSheet("font-size: 14px;")
        self.lbl_coordenadas.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        layout.addWidget(self.lbl_coordenadas)

        self.ax = self.figure.add_subplot(111)
        self._crear_marker()

    def _crear_marker(self):
        self.marker, = self.ax.plot(
            [],
            [],
            "ro",
            markersize=5,
            visible=False,
            animated=True,
            zorder=20,
        )

    def _dibujar_di(self):
        if self._cerrando:
            return

        self.ax.clear()
        self.figure.subplots_adjust(**self.MARGENES_FIGURA)

        self._hover_key = None
        self._ultimo_pixel = None
        self._background = None
        self._blit_activo = False

        clave = self._clave_actual()
        self.x_hover, self.y_hover = self._serie_actual()

        self.ax.plot(
            self.x_hover,
            self.y_hover,
            label=self.ETIQUETAS[clave],
            color=self.COLORES[clave],
            linewidth=1.7,
        )

        self._formatear_ejes()
        self._fijar_limites_grafica()

        self.ax.legend(fontsize=9, loc="best", frameon=True)

        self._crear_marker()
        self.limpiar_marker(redibujar=False)

        self.canvas.draw_idle()

    def _formatear_ejes(self):
        self.ax.axhline(0, color="black", linewidth=1.0, linestyle="-")
        self.ax.axvline(0, color="black", linewidth=1.0, linestyle="-")

        self.ax.set_xlabel("Momento, M (Ton-m)", fontsize=10)
        self.ax.xaxis.set_label_position("top")

        self.ax.set_ylabel("Carga Axial, P (Ton)", fontsize=10)
        self.ax.yaxis.set_label_position("right")

        self.ax.grid(True, linestyle="--", alpha=0.8)
        self.ax.tick_params(axis="both", labelsize=8)
        self.ax.format_coord = lambda x, y: ""

        x_formatter = mticker.ScalarFormatter(useMathText=True)
        x_formatter.set_scientific(False)

        y_formatter = mticker.ScalarFormatter(useMathText=True)
        y_formatter.set_scientific(False)

        self.ax.xaxis.set_major_formatter(x_formatter)
        self.ax.yaxis.set_major_formatter(y_formatter)

        self.ax.xaxis.get_offset_text().set_fontsize(8)
        self.ax.yaxis.get_offset_text().set_fontsize(8)

    def _fijar_limites_grafica(self):
        xmin = min(float(np.nanmin(self.x_hover)), 0.0)
        xmax = max(float(np.nanmax(self.x_hover)), 0.0)

        ymin = min(float(np.nanmin(self.y_hover)), 0.0)
        ymax = max(float(np.nanmax(self.y_hover)), 0.0)

        dx = max((xmax - xmin) * 0.04, 1.0)
        dy = max((ymax - ymin) * 0.06, 1.0)

        self.ax.set_xlim(0.0, xmax + dx)
        self.ax.set_ylim(ymin - dy, ymax + dy)
        self.ax.set_autoscale_on(False)

    # -------------------------------------------------------------------------
    # EVENTOS DI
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

        self.ui.btn_mostrar_tablaDI.clicked.connect(self.mostrar_tabla)
        self.ui.checkBox_conphi.toggled.connect(self._on_check_changed)
        self.ui.checkBox_sinphi.toggled.connect(self._on_check_changed)

    def _on_draw(self, event=None):
        if self._cerrando:
            return

        puntos = np.column_stack((self.x_hover, self.y_hover))
        self.px_hover = self.ax.transData.transform(puntos)

        try:
            self._background = self.canvas.copy_from_bbox(self.ax.bbox)
            self._blit_activo = True

        except Exception:
            self._background = None
            self._blit_activo = False

    def _redibujar_marker_blit(self):
        if (
            self._cerrando
            or not self._blit_activo
            or self._background is None
        ):
            self.canvas.draw_idle()
            return

        try:
            self.canvas.restore_region(self._background)

            if self.marker.get_visible():
                self.ax.draw_artist(self.marker)

            self.canvas.blit(self.ax.bbox)
            self.canvas.flush_events()

        except Exception:
            self._background = None
            self._blit_activo = False
            self.canvas.draw_idle()

    # -------------------------------------------------------------------------
    # HOVER SOLO DI
    # -------------------------------------------------------------------------
    def on_mouse_move(self, event):
        if self._cerrando:
            return

        if (
            getattr(self.toolbar, "mode", "")
            or event.inaxes != self.ax
            or event.x is None
            or event.y is None
            or event.xdata is None
            or event.ydata is None
        ):
            self._ultimo_pixel = None
            self.limpiar_marker(redibujar=True)
            return

        pixel_actual = (int(event.x), int(event.y))

        if self._ultimo_pixel is not None:
            dx = pixel_actual[0] - self._ultimo_pixel[0]
            dy = pixel_actual[1] - self._ultimo_pixel[1]

            if dx * dx + dy * dy < 4:
                return

        self._ultimo_pixel = pixel_actual

        dx = self.px_hover[:, 0] - event.x
        dy = self.px_hover[:, 1] - event.y
        d2 = dx * dx + dy * dy

        idx = int(np.argmin(d2))

        if d2[idx] > 12.0 * 12.0:
            self.limpiar_marker(redibujar=True)
            return

        if idx == self._hover_key:
            return

        x = float(self.x_hover[idx])
        y = float(self.y_hover[idx])

        self._hover_key = idx
        self.marker.set_data([x], [y])
        self.marker.set_visible(True)

        texto = f"M = {x:.2f} Ton-m     P = {y:.2f} Ton"

        if texto != self._ultimo_texto_coord:
            self.lbl_coordenadas.setText(texto)
            self._ultimo_texto_coord = texto

        self._redibujar_marker_blit()

    def limpiar_marker(self, redibujar=True):
        if self.marker is None:
            return

        if not self.marker.get_visible() and self._hover_key is None:
            return

        self.marker.set_data([], [])
        self.marker.set_visible(False)

        self._hover_key = None
        self._ultimo_pixel = None

        if self._ultimo_texto_coord != self.TEXTO_DEFAULT:
            self.lbl_coordenadas.setText(self.TEXTO_DEFAULT)
            self._ultimo_texto_coord = self.TEXTO_DEFAULT

        if redibujar:
            self._redibujar_marker_blit()

    # -------------------------------------------------------------------------
    # CHECKBOXES
    # -------------------------------------------------------------------------
    def _configurar_checks(self):
        with QSignalBlocker(self.ui.checkBox_conphi), QSignalBlocker(
            self.ui.checkBox_sinphi
        ):
            self.ui.checkBox_conphi.setChecked(True)
            self.ui.checkBox_sinphi.setChecked(False)

    def _on_check_changed(self, checked):
        sender = self.sender()

        if checked:
            otro = (
                self.ui.checkBox_sinphi
                if sender is self.ui.checkBox_conphi
                else self.ui.checkBox_conphi
            )

            with QSignalBlocker(otro):
                otro.setChecked(False)

        elif not self.ui.checkBox_conphi.isChecked() and not self.ui.checkBox_sinphi.isChecked():
            with QSignalBlocker(sender):
                sender.setChecked(True)

        self._actualizar_vista()

    def _actualizar_vista(self):
        self._actualizar_tabla()
        self._dibujar_di()

    # -------------------------------------------------------------------------
    # SECCIÓN COMO REFERENCIA VISUAL
    # -------------------------------------------------------------------------
    def _montar_seccion(self):
        layout = self._obtener_layout(self.ui.cuadricula_seccionDI)
        self._limpiar_layout(layout)

        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        class UIProxy:
            pass

        class ComboProxy:
            def currentText(self):
                return "Columna"

        ui_proxy = UIProxy()
        ui_proxy.cuadricula_seccion = self.ui.cuadricula_seccionDI
        ui_proxy.seccion_analisis = ComboProxy()

        visor = class_mostrar_seccion(
            ui_proxy,
            self.seccion_columna_data,
            {},
            {
                "fibras_x": "10",
                "fibras_y": "10",
                "confinado": True,
            },
            self.seccion_columna_data,
            config={
                "seccion": True,
                "armado": True,
                "rejilla": False,
                "ejes": False,
                "confinado": True,
                "estribos": False,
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
        VentanaMostrarTabla(
            self._series,
            {
                "con_phi": self.ui.checkBox_conphi,
                "sin_phi": self.ui.checkBox_sinphi,
            },
            self.ETIQUETAS,
            titulo="Tabla de resultados Diagrama de Interacción",
            subheaders=("M", "P"),
            parent=self,
            decimales=(3, 3),
            altura_fija=486,
            ancho_minimo=360,
            ancho_columna=120,
        ).exec()

    # -------------------------------------------------------------------------
    # TOOLBAR
    # -------------------------------------------------------------------------
    def desactivar_pan_zoom(self, event=None):
        if not self._cerrando:
            QTimer.singleShot(0, self._desactivar_herramienta_toolbar)

    def _desactivar_herramienta_toolbar(self):
        if self._cerrando:
            return

        modo = str(getattr(self.toolbar, "mode", "")).lower()

        if "pan" in modo:
            self.toolbar.pan()

        elif "zoom" in modo:
            self.toolbar.zoom()

        self._background = None
        self._blit_activo = False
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

        for cid in (self._cid_motion, self._cid_release, self._cid_draw):
            if cid is not None and self.canvas is not None:
                self.canvas.mpl_disconnect(cid)

        self._background = None
        self._blit_activo = False

        if self._seccion_widget is not None and hasattr(
            self._seccion_widget,
            "liberar_figura",
        ):
            self._seccion_widget.liberar_figura()

        if self.figure is not None:
            self.figure.clear()

        self.marker = None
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