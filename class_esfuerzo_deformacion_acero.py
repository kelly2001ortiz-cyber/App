from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QTableWidgetItem
from PySide6.QtCore import Qt, QTimer

from ui_esfuerzo_deformacion_acero import Ui_esfuerzo_deformacion_acero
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


class CheckSiempreActivo:
    def isChecked(self):
        return True


class VentanaEsfuerzoAcero(QDialog):
    def __init__(
        self,
        datos_acero,
        curvas_materiales=None,
        ):
    
        super().__init__()

        self.ui = Ui_esfuerzo_deformacion_acero()
        self.ui.setupUi(self)
        self.setFixedSize(self.size())

        self.datos_acero = datos_acero
        self.curvas_materiales = curvas_materiales

        if "Park" not in self.curvas_materiales:
            raise ValueError("No se encontró la curva 'Park' en curvas_materiales.")

        self.es, self.fs = self.curvas_materiales["Park"]
        self.es = np.asarray(self.es, dtype=float)
        self.fs = np.asarray(self.fs, dtype=float)

        orden = np.argsort(self.es)
        self.es_hover = self.es[orden]
        self.fs_hover = self.fs[orden]
        self.px_hover = np.empty((0, 2), dtype=float)

        self._hover_key = None
        self._ultimo_pixel = None
        self._ultimo_texto_coord = ""

        self.marker = None
        self.texto_default = "Desplaza el mouse sobre la curva para ver coordenadas."

        self._cerrando = False
        self._cid_motion = None
        self._cid_release = None
        self._cid_draw = None

        self._background = None
        self._blit_activo = False

        self.cargar_datos()
        self.llenar_puntos_control()
        self.crear_canvas()
        self.crear_grafica()
        self.conectar_eventos()

        self.canvas.draw_idle()

    # -------------------------------------------------------------------------
    # DATOS SUPERIORES
    # -------------------------------------------------------------------------
    def cargar_datos(self):
        self.ui.input_nombre_material.setText(
            str(self.datos_acero.get("nombre_acero", "")))

        self.ui.input_esfuerzo_fluencia_fy.setText(
            str(self.datos_acero.get("esfuerzo_fy", "")))

        self.ui.input_modulo_elasticidad_es.setText(
            str(self.datos_acero.get("modulo_Es", "")))

    # -------------------------------------------------------------------------
    # TABLA DE PUNTOS CARACTERÍSTICOS
    # -------------------------------------------------------------------------
    def llenar_puntos_control(self):
        puntos = [
            (
                self.datos_acero.get("def_fluencia_acero", 0),
                self.datos_acero.get("esfuerzo_fy", 0)),
            (
                self.datos_acero.get("def_inicio_endurecimiento", 0),
                self.datos_acero.get("esfuerzo_fy", 0)),
            (
                self.datos_acero.get("def_ultima_acero", 0),
                self.datos_acero.get("esfuerzo_ultimo_acero", 0)),
        ]

        tabla = self.ui.tabla_puntos_caracteristicos

        for fila, (deformacion, esfuerzo) in enumerate(puntos):
            tabla.setItem(
                fila,
                0,
                self.crear_item_tabla(f"{float(deformacion):.5f}"))

            tabla.setItem(
                fila,
                1,
                self.crear_item_tabla(f"{float(esfuerzo):.2f}"))

    def crear_item_tabla(self, texto):
        item = QTableWidgetItem(str(texto))
        item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
        item.setFlags(Qt.ItemIsEnabled)
        return item

    # -------------------------------------------------------------------------
    # CANVAS
    # -------------------------------------------------------------------------
    def crear_canvas(self):
        self.figure = Figure()

        self.figure.subplots_adjust(
            left=0.10,
            right=0.92,
            top=0.92,
            bottom=0.10,
        )

        self.canvas = FigureCanvas(self.figure)

        self.toolbar = CustomToolbar(self.canvas, self)
        self.toolbar.setMaximumHeight(28)
        self.toolbar.coordinates = False

        if hasattr(self.ui, "layout_contenedor_grafico"):
            layout = self.ui.layout_contenedor_grafico
        else:
            layout = self.ui.contenedor_grafico_esfuerzo_deformacion.layout()

            if layout is None:
                layout = QVBoxLayout(self.ui.contenedor_grafico_esfuerzo_deformacion)

        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()

            if widget is not None:
                widget.setParent(None)
                widget.deleteLater()

        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        layout.addWidget(self.toolbar)
        layout.addWidget(self.canvas)

        self.lbl_coordenadas = QLabel(self.texto_default)
        self.lbl_coordenadas.setObjectName("lbl_coordenadas")
        self.lbl_coordenadas.setStyleSheet("font-size: 14px;")
        self.lbl_coordenadas.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        layout.addWidget(self.lbl_coordenadas)

    # -------------------------------------------------------------------------
    # GRÁFICA
    # -------------------------------------------------------------------------
    def crear_grafica(self):
        self.ax = self.figure.add_subplot(111)

        self.linea_acero, = self.ax.plot(
            self.es,
            self.fs,
            color="blue",
            label="Thompson y Park",
            linewidth=1.5,
            )

        self.ax.axhline(0, color="black", linewidth=1.0, linestyle="-")
        self.ax.axvline(0, color="black", linewidth=1.0, linestyle="-")

        self.ax.set_xlabel("Deformación, ε (mm/mm)", fontsize=10)
        self.ax.xaxis.set_label_position("top")

        self.ax.set_ylabel("Esfuerzo, σ (kg/cm²)", fontsize=10)
        self.ax.yaxis.set_label_position("right")

        self.ax.grid(True, linestyle="--", alpha=0.8)
        self.ax.tick_params(axis="both", labelsize=8)
        self.ax.format_coord = lambda x, y: ""
        self.ax.legend(fontsize=9)

        x_formatter = mticker.ScalarFormatter(useMathText=True)
        x_formatter.set_scientific(True)
        x_formatter.set_powerlimits((-3, -3))
        self.ax.xaxis.set_major_formatter(x_formatter)
        self.ax.xaxis.get_offset_text().set_fontsize(8)

        y_formatter = mticker.ScalarFormatter(useMathText=True)
        y_formatter.set_scientific(True)
        self.ax.yaxis.set_major_formatter(y_formatter)
        self.ax.yaxis.get_offset_text().set_visible(False)

        self.marker, = self.ax.plot(
            [],
            [],
            "ro",
            markersize=5,
            visible=False,
            animated=True,
            zorder=20,
            )

    # -------------------------------------------------------------------------
    # EVENTOS
    # -------------------------------------------------------------------------
    def conectar_eventos(self):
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

        self.ui.btn_mostrar_tabla.clicked.connect(self.mostrar_tabla)

    # -------------------------------------------------------------------------
    # DRAW EVENT / PIXELES / BLITTING
    # -------------------------------------------------------------------------
    def _on_draw(self, event=None):
        if self._cerrando or self.ax is None:
            return

        self.actualizar_pixeles_hover()
        self.guardar_fondo_blit()

    def actualizar_pixeles_hover(self):
        if self._cerrando or self.ax is None:
            return

        if len(self.es_hover) == 0:
            self.px_hover = np.empty((0, 2), dtype=float)
            return

        puntos = np.column_stack((self.es_hover, self.fs_hover))
        self.px_hover = self.ax.transData.transform(puntos)

    def guardar_fondo_blit(self):
        if self._cerrando or self.ax is None:
            return

        try:
            self._background = self.canvas.copy_from_bbox(self.ax.bbox)
            self._blit_activo = True

        except Exception:
            self._background = None
            self._blit_activo = False

    def redibujar_marker_blit(self):
        if (
            self._cerrando
            or self.ax is None
            or self.marker is None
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
    # TABLA COMPLETA DE DATOS
    # -------------------------------------------------------------------------
    def mostrar_tabla(self):
        series = {"Park": (self.es, self.fs)}
        checks = {"Park": CheckSiempreActivo()}
        etiquetas = {"Park": "Thompson y Park"}

        VentanaMostrarTabla(
            series,
            checks,
            etiquetas,
            titulo="Tabla de resultados Esfuerzo–Deformación Acero",
            subheaders=("ε", "σ"),
            parent=self,
            altura_fija=486,
            ancho_minimo=300,
            ancho_columna=110,
            ).exec()

    # -------------------------------------------------------------------------
    # HOVER
    # -------------------------------------------------------------------------
    def on_mouse_move(self, event):
        if self._cerrando or self.ax is None:
            return

        if getattr(self.toolbar, "mode", ""):
            self.limpiar_marker(redibujar=True)
            return

        if (
            event.inaxes != self.ax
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

        resultado = self.buscar_punto_cercano(event)

        if resultado is None:
            self.limpiar_marker(redibujar=True)
            return

        idx, x, y = resultado

        if idx == self._hover_key:
            return

        self._hover_key = idx

        self.marker.set_data([x], [y])
        self.marker.set_visible(True)

        texto_coord = f"ε = {x:.5f} mm/mm     σ = {y:.2f} kg/cm²"

        if texto_coord != self._ultimo_texto_coord:
            self.lbl_coordenadas.setText(texto_coord)
            self._ultimo_texto_coord = texto_coord

        self.redibujar_marker_blit()

    def buscar_punto_cercano(self, event):
        radio = 12.0
        radio2 = radio * radio

        if len(self.px_hover) == 0:
            return None

        idx = np.searchsorted(self.es_hover, event.xdata)

        ini = max(0, idx - 4)
        fin = min(len(self.es_hover), idx + 5)

        if ini >= fin:
            return None

        px = self.px_hover[ini:fin]

        dx = px[:, 0] - event.x
        dy = px[:, 1] - event.y
        d2 = dx * dx + dy * dy

        j = int(np.argmin(d2))

        if d2[j] > radio2:
            return None

        idx_real = ini + j

        return (
            idx_real,
            float(self.es_hover[idx_real]),
            float(self.fs_hover[idx_real]),
            )

    def limpiar_marker(self, redibujar=True):
        if self.marker is None:
            return

        if not self.marker.get_visible() and self._hover_key is None:
            return

        self.marker.set_data([], [])
        self.marker.set_visible(False)

        self._hover_key = None
        self._ultimo_pixel = None

        if self._ultimo_texto_coord != self.texto_default:
            self.lbl_coordenadas.setText(self.texto_default)
            self._ultimo_texto_coord = self.texto_default

        if redibujar:
            self.redibujar_marker_blit()

    # -------------------------------------------------------------------------
    # DESACTIVAR PAN / ZOOM
    # -------------------------------------------------------------------------
    def desactivar_pan_zoom(self, event=None):
        if self._cerrando:
            return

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
    # LIBERACIÓN
    # -------------------------------------------------------------------------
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

            except Exception:
                pass

        self._cid_motion = None
        self._cid_release = None
        self._cid_draw = None

        self._background = None
        self._blit_activo = False

        if getattr(self, "figure", None) is not None:
            try:
                self.figure.clear()
            except Exception:
                pass

        self.marker = None
        self.ax = None
        self.figure = None

    def closeEvent(self, event):
        self.liberar_figura()
        super().closeEvent(event)

    def deleteLater(self):
        self.liberar_figura()
        super().deleteLater()