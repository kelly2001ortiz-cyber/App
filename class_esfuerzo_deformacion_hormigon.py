from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QMessageBox
from PySide6.QtCore import Qt, QTimer, QSignalBlocker

from ui_esfuerzo_deformacion_hormigon import Ui_esfuerzo_deformacion_hormigon
from class_mostrar_tabla import VentanaMostrarTabla

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure
import matplotlib.ticker as mticker

import numpy as np


class CustomToolbar(NavigationToolbar):
    toolitems = [
        ("Home", "Reset original view", "home", "home"),
        ("Back", "Back to previous view", "back", "back"),
        ("Forward", "Forward to next view", "forward", "forward"),
        ("Pan", "Pan axes with left mouse, zoom with right", "move", "pan"),
        ("Zoom", "Zoom to rectangle", "zoom_to_rect", "zoom"),
        ("Save", "Save the figure", "filesave", "save_figure"),
    ]


class VentanaEsfuerzoHormigon(QDialog):
    def __init__(
        self,
        datos_hormigon=None,
        datos_acero=None,
        datos_seccion=None,
        curvas_hormigon=None,
    ):
        super().__init__()

        self.ui = Ui_esfuerzo_deformacion_hormigon()
        self.ui.setupUi(self)
        self.setFixedSize(self.size())

        self.datos_hormigon = datos_hormigon or {}
        self.datos_seccion = datos_seccion or {}
        self.curvas_hormigon = curvas_hormigon or {}
        self._tipo_seccion = self._obtener_tipo_seccion()

        if not self.curvas_hormigon:
            QMessageBox.warning(
                self,
                "Curvas no calculadas",
                "Primero debe guardar los datos del hormigón.",
            )
            self.close()
            return

        self.modelos = self._modelos()

        self.lineas = {}
        self._series = {}
        self._hover_curvas = []

        self._hover_key = None
        self._ultimo_pixel = None
        self._ultimo_texto_coord = ""

        self.marker = None
        self.texto_default = "Desplaza el mouse sobre la curva para ver coordenadas."

        self._cerrando = False
        self._cid_motion = None
        self._cid_release = None
        self._cid_draw = None

        # Fondo usado por blitting
        self._background = None
        self._blit_activo = False

        self.cargar_datos()
        self._configurar_checks()
        self.crear_canvas()
        self.crear_grafica()
        self.conectar_eventos()
        self.actualizar_grafica()

    # -------------------------------------------------------------------------
    # MODELOS SEGÚN TIPO DE SECCIÓN
    # -------------------------------------------------------------------------
    def _obtener_tipo_seccion(self):
        tipo = str(self.datos_seccion.get("tipo", "")).strip().lower()

        if tipo:
            return tipo

        if any(str(k).startswith("viga_") for k in self.datos_seccion.keys()):
            return "viga"

        return "columna"

    def _modelos(self):
        if self._tipo_seccion == "viga":
            return (
                ("Hognestad", self.ui.check_modelo_hognestad, "magenta"),
                (
                    "Mander no confinado",
                    self.ui.check_modelo_mander_no_confinado,
                    "blue",
                ),
            )

        return (
            ("Hognestad", self.ui.check_modelo_hognestad, "magenta"),
            (
                "Mander no confinado",
                self.ui.check_modelo_mander_no_confinado,
                "blue",
            ),
            (
                "Mander confinado",
                self.ui.check_modelo_mander_confinado,
                "green",
            ),
        )

    def _checks_y_etiquetas(self):
        checks = {
            nombre: checkbox
            for nombre, checkbox, _ in self.modelos
        }

        etiquetas = {
            nombre: nombre
            for nombre in checks
        }

        return checks, etiquetas

    def _configurar_checks(self):
        es_columna = self._tipo_seccion == "columna"

        with QSignalBlocker(self.ui.check_modelo_hognestad), QSignalBlocker(
            self.ui.check_modelo_mander_no_confinado
        ), QSignalBlocker(self.ui.check_modelo_mander_confinado):
            self.ui.check_modelo_hognestad.setChecked(True)
            self.ui.check_modelo_mander_no_confinado.setChecked(True)

            self.ui.check_modelo_mander_confinado.setChecked(es_columna)
            self.ui.check_modelo_mander_confinado.setVisible(es_columna)

    # -------------------------------------------------------------------------
    # DATOS SUPERIORES
    # -------------------------------------------------------------------------
    def cargar_datos(self):
        self.ui.input_nombre_material.setText(
            str(self.datos_hormigon.get("nombre_hormigon", "")))

        self.ui.input_esfuerzo_compresion_fc.setText(
            str(self.datos_hormigon.get("esfuerzo_fc", "")))

        self.ui.input_modulo_elasticidad_ec.setText(
            str(self.datos_hormigon.get("modulo_Ec", "")))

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
                layout = QVBoxLayout(
                    self.ui.contenedor_grafico_esfuerzo_deformacion
                )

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

        self.ax.axhline(0, color="black", linewidth=1.0, linestyle="-")
        self.ax.axvline(0, color="black", linewidth=1.0, linestyle="-")

        self.ax.set_xlabel("Deformación, ε (mm/mm)", fontsize=10)
        self.ax.xaxis.set_label_position("top")

        self.ax.set_ylabel("Esfuerzo, σ (kg/cm²)", fontsize=10)
        self.ax.yaxis.set_label_position("right")

        self.ax.grid(True, linewidth=0.5, linestyle="--", alpha=0.8)
        self.ax.tick_params(axis="both", labelsize=8)
        self.ax.format_coord = lambda x, y: ""

        x_formatter = mticker.ScalarFormatter(useMathText=True)
        x_formatter.set_scientific(True)
        x_formatter.set_powerlimits((-3, -3))
        self.ax.xaxis.set_major_formatter(x_formatter)
        self.ax.xaxis.get_offset_text().set_fontsize(8)

        y_formatter = mticker.ScalarFormatter(useMathText=True)
        y_formatter.set_scientific(True)
        self.ax.yaxis.set_major_formatter(y_formatter)
        self.ax.yaxis.get_offset_text().set_fontsize(8)

        for nombre, _, color in self.modelos:
            if nombre not in self.curvas_hormigon:
                continue

            x, y = self.curvas_hormigon[nombre]

            x = np.asarray(x, dtype=float)
            y = np.asarray(y, dtype=float)

            linea, = self.ax.plot(
                x,
                y,
                color=color,
                label=nombre,
                linewidth=1.5,
            )

            orden = np.argsort(x)

            x_hover = x[orden]
            y_hover = y[orden]

            self.lineas[nombre] = {
                "linea": linea,
                "x": x,
                "y": y,
                "x_hover": x_hover,
                "y_hover": y_hover,
                "px_hover": np.empty((0, 2), dtype=float),
            }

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
        for _, checkbox, _ in self.modelos:
            checkbox.setChecked(True)
            checkbox.stateChanged.connect(self.actualizar_grafica)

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
    # ACTUALIZACIÓN DE GRÁFICA
    # -------------------------------------------------------------------------
    def actualizar_grafica(self, *_):
        if self._cerrando:
            return

        self._series = {}
        self._hover_curvas = []
        self._hover_key = None
        self._ultimo_pixel = None
        self._background = None
        self._blit_activo = False

        for nombre, checkbox, _ in self.modelos:
            datos = self.lineas.get(nombre)

            if datos is None:
                continue

            visible = checkbox.isChecked()
            datos["linea"].set_visible(visible)

            if visible:
                x = datos["x"]
                y = datos["y"]

                self._series[nombre] = (x, y)
                self._hover_curvas.append(nombre)

        self.actualizar_limites()
        self.actualizar_leyenda()
        self.limpiar_marker(redibujar=False)

        self.canvas.draw_idle()

    def actualizar_limites(self):
        if not self._series:
            return

        x = np.concatenate([datos[0] for datos in self._series.values()])
        y = np.concatenate([datos[1] for datos in self._series.values()])

        x_max = float(np.max(x))
        y_max = float(np.max(y))

        margen_x = x_max * 0.05 if x_max > 0 else 0.01
        margen_y = y_max * 0.08 if y_max > 0 else 1.0

        self.ax.set_xlim(0, x_max + margen_x)
        self.ax.set_ylim(0, y_max + margen_y)

    def actualizar_leyenda(self):
        handles = []
        labels = []

        for nombre, datos in self.lineas.items():
            linea = datos["linea"]

            if linea.get_visible():
                handles.append(linea)
                labels.append(nombre)

        leyenda = self.ax.get_legend()

        if handles:
            self.ax.legend(handles, labels, fontsize=9)
        elif leyenda:
            leyenda.remove()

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

        trans = self.ax.transData.transform

        for nombre, datos in self.lineas.items():
            if nombre not in self._hover_curvas:
                datos["px_hover"] = np.empty((0, 2), dtype=float)
                continue

            x = datos["x_hover"]
            y = datos["y_hover"]

            if len(x) == 0:
                datos["px_hover"] = np.empty((0, 2), dtype=float)
                continue

            puntos = np.column_stack((x, y))
            datos["px_hover"] = trans(puntos)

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
    # HOVER
    # -------------------------------------------------------------------------
    def on_mouse_move(self, event):
        if self._cerrando or self.ax is None:
            return

        if getattr(self.toolbar, "mode", ""):
            self.limpiar_marker(redibujar=True)
            return

        if (
            not self._hover_curvas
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

        resultado = self.buscar_punto_cercano(event)

        if resultado is None:
            self.limpiar_marker(redibujar=True)
            return

        nombre, idx, x, y = resultado
        hover_key = (nombre, idx)

        if hover_key == self._hover_key:
            return

        self._hover_key = hover_key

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

        mejor = None
        mejor_d2 = radio2

        for nombre in self._hover_curvas:
            datos = self.lineas.get(nombre)

            if datos is None:
                continue

            px = datos.get("px_hover", None)

            if px is None or len(px) == 0:
                continue

            dx = px[:, 0] - event.x
            dy = px[:, 1] - event.y
            d2 = dx * dx + dy * dy

            j = int(np.argmin(d2))
            distancia = float(d2[j])

            if distancia <= mejor_d2:
                mejor_d2 = distancia
                mejor = (
                    nombre,
                    j,
                    float(datos["x_hover"][j]),
                    float(datos["y_hover"][j]),
                )

        return mejor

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
    # TABLA
    # -------------------------------------------------------------------------
    def mostrar_tabla(self):
        checks, etiquetas = self._checks_y_etiquetas()

        VentanaMostrarTabla(
            self._series,
            checks,
            etiquetas,
            titulo="Tabla de resultados Esfuerzo–Deformación Hormigón",
            subheaders=("ε", "σ"),
            parent=self,
            altura_fija=486,
            ancho_minimo=300,
            ancho_columna=110,
        ).exec()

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