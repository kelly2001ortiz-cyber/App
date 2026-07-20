import matplotlib.ticker as mticker
import numpy as np
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT
from matplotlib.figure import Figure
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QDialog, QLabel, QSizePolicy


class ToolbarGrafica(NavigationToolbar2QT):
    """Barra de herramientas común para las ventanas gráficas."""

    toolitems = [
        ("Home", "Reset original view", "home", "home"),
        ("Back", "Back to previous view", "back", "back"),
        ("Forward", "Forward to next view", "forward", "forward"),
        ("Pan", "Pan axes with left mouse, zoom with right", "move", "pan"),
        ("Zoom", "Zoom to rectangle", "zoom_to_rect", "zoom"),
        ("Save", "Save the figure", "filesave", "save_figure"),
    ]


class VentanaGraficaBase(QDialog):
    """Estilo y comportamiento compartido de las ventanas gráficas."""

    MARGENES_FIGURA = {
        "left": 0.10,
        "right": 0.90,
        "top": 0.90,
        "bottom": 0.10,
    }
    TOLERANCIA_CURSOR_PX = 10.0
    TAMANO_RESALTADO = 7.5

    def __init__(self, parent=None):
        super().__init__(parent)

        self._cerrando = False
        self._ids_eventos = []
        self._grupos_reales = []
        self._grupos_hover = []

        self.figure = None
        self.canvas = None
        self.ax = None
        self.toolbar = None
        self.lbl_coordenadas = None
        self.highlight_artist = None

    # ------------------------------------------------------------------
    # Datos comunes
    # ------------------------------------------------------------------
    @staticmethod
    def normalizar_xy(x, y):
        try:
            x = np.asarray(x, dtype=float).reshape(-1)
            y = np.asarray(y, dtype=float).reshape(-1)
        except (TypeError, ValueError):
            return np.empty(0), np.empty(0)

        cantidad = min(x.size, y.size)
        if cantidad == 0:
            return np.empty(0), np.empty(0)

        x = x[:cantidad]
        y = y[:cantidad]
        mascara = np.isfinite(x) & np.isfinite(y)
        return x[mascara], y[mascara]

    # ------------------------------------------------------------------
    # Figura y canvas
    # ------------------------------------------------------------------
    def _crear_canvas_grafica(self, layout, nombre_etiqueta):
        self.figure = Figure()
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvas(self.figure)

        self.toolbar = ToolbarGrafica(self.canvas, self)
        self.toolbar.setMaximumHeight(28)
        self.toolbar.coordinates = False

        self.figure.subplots_adjust(**self.MARGENES_FIGURA)

        self.lbl_coordenadas = QLabel(" ", self)
        self.lbl_coordenadas.setObjectName(nombre_etiqueta)
        self.lbl_coordenadas.setFixedHeight(24)
        self.lbl_coordenadas.setStyleSheet("font-size: 14px;")
        self.lbl_coordenadas.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        self.lbl_coordenadas.setSizePolicy(
            QSizePolicy.Policy.Preferred,
            QSizePolicy.Policy.Fixed,
        )

        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        layout.addWidget(self.toolbar)
        layout.addWidget(self.canvas)
        layout.addWidget(self.lbl_coordenadas)

    def _reiniciar_grafica(self):
        if self.ax is None:
            return

        self.ax.clear()
        self._grupos_reales.clear()
        self._grupos_hover.clear()
        self.highlight_artist = None

    # ------------------------------------------------------------------
    # Estética
    # ------------------------------------------------------------------
    def _configurar_ejes_grafica(
        self,
        etiqueta_x,
        etiqueta_y,
        *,
        x_cientifico=False,
        x_limites_potencia=None,
        y_cientifico=False,
        y_limites_potencia=None,
        max_divisiones=None,
    ):
        if self.ax is None:
            return

        self.ax.set_axisbelow(True)

        for spine in self.ax.spines.values():
            spine.set_visible(False)

        self.ax.grid(
            visible=True,
            which="major",
            axis="both",
            color="#C4C4C4",
            linestyle=(0, (4, 4)),
            linewidth=0.65,
            alpha=0.75,
            zorder=0,
        )
        self.ax.axvline(
            0.0,
            color="black",
            linewidth=0.65,
            alpha=0.95,
            zorder=5,
        )
        self.ax.axhline(
            0.0,
            color="black",
            linewidth=0.65,
            alpha=0.95,
            zorder=5,
        )

        if etiqueta_x:
            self.ax.set_xlabel(etiqueta_x, fontsize=10)
            self.ax.xaxis.set_label_position("top")

        self.ax.set_ylabel(etiqueta_y, fontsize=10)
        self.ax.yaxis.set_label_position("right")
        self.ax.tick_params(axis="both", labelsize=8, length=0)
        self.ax.format_coord = lambda _x, _y: ""

        self._configurar_formato_eje(
            self.ax.xaxis,
            cientifico=x_cientifico,
            limites_potencia=x_limites_potencia,
        )
        self._configurar_formato_eje(
            self.ax.yaxis,
            cientifico=y_cientifico,
            limites_potencia=y_limites_potencia,
        )

        if max_divisiones is not None:
            self.ax.xaxis.set_major_locator(
                mticker.MaxNLocator(nbins=max_divisiones)
            )
            self.ax.yaxis.set_major_locator(
                mticker.MaxNLocator(nbins=max_divisiones)
            )

    @staticmethod
    def _configurar_formato_eje(eje, *, cientifico, limites_potencia):
        formato = mticker.ScalarFormatter(useMathText=True)
        formato.set_scientific(cientifico)

        if limites_potencia is not None:
            formato.set_powerlimits(limites_potencia)

        eje.set_major_formatter(formato)
        eje.get_offset_text().set_fontsize(8)

    def _crear_leyenda_grafica(self, *, posicion="best"):
        if self.ax is None:
            return

        manejadores, etiquetas = self.ax.get_legend_handles_labels()
        if not etiquetas:
            return

        leyenda = self.ax.legend(
            manejadores,
            etiquetas,
            fontsize=8,
            loc=posicion,
            frameon=True,
            fancybox=True,
            framealpha=0.75,
            borderpad=0.6,
        )
        marco = leyenda.get_frame()
        marco.set_facecolor("white")
        marco.set_edgecolor("#CFCFCF")
        marco.set_linewidth(0.8)

    def _fijar_limites_grafica(self, grupos):
        if self.ax is None:
            return

        grupos_validos = []

        for grupo in grupos:
            puntos = np.asarray(grupo, dtype=float)
            if puntos.size:
                grupos_validos.append(puntos)

        if not grupos_validos:
            self.ax.set_xlim(-1.0, 1.0)
            self.ax.set_ylim(-1.0, 1.0)
            self.ax.set_autoscale_on(False)
            return

        puntos = np.vstack(grupos_validos)
        xmin, ymin = np.nanmin(puntos, axis=0)
        xmax, ymax = np.nanmax(puntos, axis=0)

        xmin = min(float(xmin), 0.0)
        xmax = max(float(xmax), 0.0)
        ymin = min(float(ymin), 0.0)
        ymax = max(float(ymax), 0.0)

        escala_x = max(abs(xmin), abs(xmax), 1e-12)
        escala_y = max(abs(ymin), abs(ymax), 1e-12)
        margen_x = max((xmax - xmin) * 0.02, escala_x * 0.04)
        margen_y = max((ymax - ymin) * 0.04, escala_y * 0.04)

        self.ax.set_xlim(xmin - margen_x, xmax + margen_x)
        self.ax.set_ylim(ymin - margen_y, ymax + margen_y)
        self.ax.set_autoscale_on(False)

    # ------------------------------------------------------------------
    # Eventos: mismo funcionamiento que grafico_seccion.py
    # ------------------------------------------------------------------
    def _conectar_eventos_grafica(self):
        eventos = (
            ("motion_notify_event", self.on_mouse_move),
            ("button_release_event", self.desactivar_pan_zoom),
            ("draw_event", self._on_draw),
            ("axes_leave_event", self.limpiar_coordenadas),
            ("figure_leave_event", self.limpiar_coordenadas),
        )

        self._ids_eventos.extend(
            self.canvas.mpl_connect(nombre, manejador)
            for nombre, manejador in eventos
        )

    def _on_draw(self, _event=None):
        if self._cerrando or self.ax is None:
            return

        transformar = self.ax.transData.transform
        self._grupos_hover = []

        for puntos_reales in self._grupos_reales:
            if puntos_reales is None or not puntos_reales.size:
                continue

            puntos_pantalla = transformar(puntos_reales)
            self._grupos_hover.append(
                (puntos_pantalla, puntos_reales)
            )

    def on_mouse_move(self, event):
        if self._cerrando or self.ax is None:
            return

        if (
            event.inaxes is not self.ax
            or event.x is None
            or event.y is None
        ):
            if self.lbl_coordenadas is not None:
                self.lbl_coordenadas.setText(" ")

            self.remove_highlight()
            return

        mejor_punto = None
        mejor_distancia_cuadrada = None
        tolerancia_cuadrada = self.TOLERANCIA_CURSOR_PX**2
        x_cursor = event.x
        y_cursor = event.y

        for puntos_pantalla, puntos_reales in self._grupos_hover:
            if not puntos_pantalla.size:
                continue

            dx = puntos_pantalla[:, 0] - x_cursor
            dy = puntos_pantalla[:, 1] - y_cursor
            distancias_cuadradas = dx * dx + dy * dy

            indice = int(distancias_cuadradas.argmin())
            distancia_cuadrada = float(
                distancias_cuadradas[indice]
            )

            if distancia_cuadrada > tolerancia_cuadrada:
                continue

            if (
                mejor_distancia_cuadrada is None
                or distancia_cuadrada < mejor_distancia_cuadrada
            ):
                mejor_distancia_cuadrada = distancia_cuadrada
                mejor_punto = puntos_reales[indice]

        if mejor_punto is not None:
            x = float(mejor_punto[0])
            y = float(mejor_punto[1])
            self.add_highlight((x, y))
            texto = self._texto_coordenadas(x, y)
        else:
            self.remove_highlight()

            if event.xdata is not None and event.ydata is not None:
                texto = self._texto_coordenadas(
                    float(event.xdata),
                    float(event.ydata),
                )
            else:
                texto = " "

        if self.lbl_coordenadas is not None:
            self.lbl_coordenadas.setText(texto)

    def _texto_coordenadas(self, x, y):
        return f"x = {x:.5f}     y = {y:.5f}"

    def limpiar_coordenadas(self, _event=None):
        if self._cerrando:
            return

        if self.lbl_coordenadas is not None:
            self.lbl_coordenadas.setText(" ")

        self.remove_highlight()

    # ------------------------------------------------------------------
    # Resaltado: draw_idle igual que grafico_seccion.py
    # ------------------------------------------------------------------
    def add_highlight(self, punto):
        if self._cerrando or self.ax is None:
            return

        if self.highlight_artist is None:
            (self.highlight_artist,) = self.ax.plot(
                punto[0],
                punto[1],
                marker="o",
                ms=self.TAMANO_RESALTADO,
                mfc="red",
                mec="red",
                mew=0.5,
                alpha=0.8,
                zorder=21,
            )
        else:
            self.highlight_artist.set_data(
                [punto[0]],
                [punto[1]],
            )
            self.highlight_artist.set_visible(True)

        self.canvas.draw_idle()

    def remove_highlight(self):
        if self._cerrando or self.ax is None:
            return

        if (
            self.highlight_artist is not None
            and self.highlight_artist.get_visible()
        ):
            self.highlight_artist.set_visible(False)
            self.canvas.draw_idle()

    # ------------------------------------------------------------------
    # Pan y zoom
    # ------------------------------------------------------------------
    def desactivar_pan_zoom(self, _event=None):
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

        self.canvas.draw_idle()

    # ------------------------------------------------------------------
    # Liberación
    # ------------------------------------------------------------------
    def liberar_figura(self):
        if self._cerrando:
            return

        self._cerrando = True

        if self.canvas is not None:
            for identificador in self._ids_eventos:
                try:
                    self.canvas.mpl_disconnect(identificador)
                except Exception:
                    pass

        self._ids_eventos.clear()
        self._grupos_reales.clear()
        self._grupos_hover.clear()

        if self.figure is not None:
            try:
                self.figure.clear()
            except Exception:
                pass

        self.highlight_artist = None
        self.ax = None
        self.figure = None
        self.lbl_coordenadas = None
        self.canvas = None
        self.toolbar = None

    def closeEvent(self, event):
        self.liberar_figura()
        super().closeEvent(event)

    def deleteLater(self):
        self.liberar_figura()
        super().deleteLater()
