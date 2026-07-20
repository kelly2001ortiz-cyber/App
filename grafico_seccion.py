import numpy as np
import matplotlib

matplotlib.use("QtAgg")

import matplotlib.patches as patches
from matplotlib.path import Path
from matplotlib.collections import LineCollection
from matplotlib.figure import Figure

from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QSizePolicy
from PySide6.QtCore import Qt, QTimer

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT

from seccion import utilidades


class CustomToolbar(NavigationToolbar2QT):
    toolitems = [
        ("Home", "Reset original view", "home", "home"),
        ("Back", "Back to previous view", "back", "back"),
        ("Forward", "Forward to next view", "forward", "forward"),
        ("Pan", "Pan axes with left mouse, zoom with right", "move", "pan"),
        ("Zoom", "Zoom to rectangle", "zoom_to_rect", "zoom"),
        ("Save", "Save the figure", "filesave", "save_figure"),
    ]


class dibujar_seccion(QWidget):
    def __init__(self, data, tipo, config, *args, **kwargs):
        super().__init__(*args, **kwargs)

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

        self.data = data
        self.tipo = str(tipo).strip().lower()
        self.config = config

        self.highlight_ms = 7.5
        self.pix_tol = 10.0
        self.view_margin = 0.05

        self._cover_patch = None
        self._core_rect = None
        self.highlight_artist = None

        self.color_cover = '#BFEFF2'
        self.color_core = '#F3F1A8'
        self.color_contorno = '#444444'
        self.color_estribo = '#777777'

        # ------------------------------------------------------------------
        # FIGURA MATPLOTLIB SIN PYPLOT
        # ------------------------------------------------------------------
        self.figure = Figure()
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvas(self.figure)

        self.toolbar = CustomToolbar(self.canvas, self)
        self.toolbar.setMaximumHeight(28)
        self.toolbar.coordinates = False

        self.figure.subplots_adjust(left=0, right=1, top=1, bottom=0)
        self.ax.set_position([0, 0, 1, 1])
        self.ax.margins(0, 0)

        # ------------------------------------------------------------------
        # ETIQUETA DE COORDENADAS
        # ------------------------------------------------------------------
        self.label = QLabel(" ", self)
        self.label.setFixedHeight(24)
        self.label.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        self.label.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)

        # ------------------------------------------------------------------
        # LAYOUT
        # ------------------------------------------------------------------
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        layout.addWidget(self.toolbar)
        layout.addWidget(self.canvas)
        layout.addWidget(self.label)

        # ------------------------------------------------------------------
        # EVENTOS MATPLOTLIB
        # ------------------------------------------------------------------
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

        # ------------------------------------------------------------------
        # DIBUJO
        # ------------------------------------------------------------------
        self._leer_data()
        # print(self.config)
        if self.config[0]:
            self.seccion()

        if self.config[1]:
            self.armado()

        if self.config[2]:
            self.rejilla()

        if self.config[3]:
            self.ejes()

        if self.config[4]:
            self.estribo()

        self.espacio()
        self.canvas.draw_idle()

    # -------------------------------------------------------------------------
    # LECTURA DE DATOS
    # -------------------------------------------------------------------------
    def _leer_data(self):
        if self.tipo == "columna":
            (
                self.b,
                self.h,
                self.r,
                self.de,
                self.d_edge,
                self.d_corner,
                self.nb_x,
                self.nb_y,
                self.nf_x,
                self.nf_y,
                self.confinado,
            ) = self.data

            self.nb_x = int(self.nb_x)
            self.nb_y = int(self.nb_y)

        elif self.tipo == "viga":
            (
                self.b,
                self.h,
                self.r,
                self.de,
                self.d_sup,
                self.d_inf,
                self.nb_sup,
                self.nb_inf,
                self.nf_x,
                self.nf_y,
                self.confinado,
            ) = self.data

            self.nb_sup = int(self.nb_sup)
            self.nb_inf = int(self.nb_inf)

        else:
            raise ValueError(f"Tipo de sección no reconocido: {self.tipo}")

        if self.tipo == "columna":
            barras_2d = utilidades.barras_columna(
                self.b,
                self.h,
                self.r,
                self.de,
                self.nb_x,
                self.nb_y,
                self.d_corner,
                self.d_edge,
                "x",
                False,
            )

        else:
            barras_2d = utilidades.barras_viga(
                self.b,
                self.h,
                self.r,
                self.de,
                self.nb_sup,
                self.nb_inf,
                self.d_sup,
                self.d_inf,
                "x",
                False,
            )

        self.barras_2d = barras_2d

    # -------------------------------------------------------------------------
    # SECCIÓN
    # -------------------------------------------------------------------------
    def seccion(self):
        if self._cerrando or self.ax is None:
            return

        self.ax.cla()

        self._cover_patch = None
        self._core_rect = None
        self.highlight_artist = None

        x_min = -self.b / 2
        x_max = self.b / 2
        y_min = -self.h / 2
        y_max = self.h / 2

        rec_cl = self.r + self.de / 2

        x_core_min = x_min + rec_cl
        x_core_max = x_max - rec_cl
        y_core_min = y_min + rec_cl
        y_core_max = y_max - rec_cl

        verts = [
            (x_min, y_min),
            (x_max, y_min),
            (x_max, y_max),
            (x_min, y_max),
            (x_min, y_min),
            (x_core_min, y_core_min),
            (x_core_min, y_core_max),
            (x_core_max, y_core_max),
            (x_core_max, y_core_min),
            (x_core_min, y_core_min),
        ]

        codes = [
            Path.MOVETO,
            Path.LINETO,
            Path.LINETO,
            Path.LINETO,
            Path.CLOSEPOLY,
            Path.MOVETO,
            Path.LINETO,
            Path.LINETO,
            Path.LINETO,
            Path.CLOSEPOLY,
        ]

        path = Path(verts, codes)

        self._cover_patch = patches.PathPatch(
            path,
            facecolor=self.color_cover,
            linewidth=0,
            zorder=0.5,
        )
        self.ax.add_patch(self._cover_patch)

        if not self.confinado:
            self.color_core = self.color_cover

        self._core_rect = patches.Rectangle(
            (x_core_min, y_core_min),
            (x_core_max - x_core_min),
            (y_core_max - y_core_min),
            facecolor=self.color_core,
            linewidth=0,
            zorder=0,
        )
        self.ax.add_patch(self._core_rect)

        self._cover_ext = patches.Rectangle(
            (x_min, y_min),
            (x_max - x_min),
            (y_max - y_min),
            edgecolor=self.color_contorno,
            fill=False,
            linewidth=0.5,
            zorder=2,
        )
        self.ax.add_patch(self._cover_ext)

        if self.confinado:
            self._core_ext = patches.Rectangle(
                (x_core_min, y_core_min),
                (x_core_max - x_core_min),
                (y_core_max - y_core_min),
                edgecolor=self.color_contorno,
                fill=False,
                linewidth=0.5,
                zorder=2,
            )
            self.ax.add_patch(self._core_ext)

            seccion = np.vstack([verts])
            self._seccion = np.unique(seccion, axis=0)

        else:
            seccion = np.vstack([verts[0:5]])
            self._seccion = np.unique(seccion, axis=0)

    # -------------------------------------------------------------------------
    # ARMADO
    # -------------------------------------------------------------------------
    def armado(self):
        if self._cerrando or self.ax is None:
            return

        if self.barras_2d is None or len(self.barras_2d) == 0:
            self._armado = np.empty((0, 2))
            return

        radios = np.sqrt(self.barras_2d[:, 2] / np.pi)

        for (xs, ys, _), rb in zip(self.barras_2d, radios):
            self.ax.add_patch(
                patches.Circle(
                    (xs, ys),
                    rb,
                    facecolor='black',
                    edgecolor='black',
                    linewidth=0.0,
                    zorder=7,
                )
            )

        armado = np.vstack((self.barras_2d[:, :2]))
        self._armado = np.unique(armado, axis=0)

    # -------------------------------------------------------------------------
    # ESTRIBO
    # -------------------------------------------------------------------------
    def estribo(self):
        de = self.de
        x_min = -self.b / 2
        x_max = self.b / 2
        y_min = -self.h / 2
        y_max = self.h / 2

        rec_cl = self.r + de / 2

        x_core_min = x_min + rec_cl
        x_core_max = x_max - rec_cl
        y_core_min = y_min + rec_cl
        y_core_max = y_max - rec_cl

        de_med = de / 2

        self.ax.add_patch(
            patches.Rectangle(
                (x_core_min - de_med, y_core_min - de_med),
                (x_core_max - x_core_min) + de,
                (y_core_max - y_core_min) + de,
                fill=False,
                edgecolor=self.color_estribo,
                linewidth=0.8,
                linestyle='--',
                zorder=4
            )
        )

        self.ax.add_patch(
            patches.Rectangle(
                (x_core_min + de_med, y_core_min + de_med),
                (x_core_max - x_core_min) - de,
                (y_core_max - y_core_min) - de,
                fill=False,
                edgecolor=self.color_estribo,
                linewidth=0.8,
                linestyle='--',
                zorder=4
            )
        )

    # -------------------------------------------------------------------------
    # REJILLA
    # -------------------------------------------------------------------------
    def rejilla(self):
        if self._cerrando or self.ax is None:
            return

        cover_2d, core_2d = utilidades.malla(
            self.b,
            self.h,
            self.r,
            self.de,
            self.nf_x,
            self.nf_y,
            "x",
            self.barras_2d,
            self.confinado,
            False,
        )

        x_min = -self.b / 2
        x_max = self.b / 2
        y_min = -self.h / 2
        y_max = self.h / 2

        nf_x = int(self.nf_x)
        nf_y = int(self.nf_y)

        rec_cl = self.r + self.de / 2

        x_core_min = x_min + rec_cl
        x_core_max = x_max - rec_cl
        y_core_min = y_min + rec_cl
        y_core_max = y_max - rec_cl

        x_edges = np.linspace(x_min, x_max, nf_x + 1)
        y_edges = np.linspace(y_min, y_max, nf_y + 1)

        lineas_verticales = [((x, y_min), (x, y_max)) for x in x_edges]
        lineas_horizontales = [((x_min, y), (x_max, y)) for y in y_edges]

        self.ax.add_collection(
            LineCollection(
                lineas_verticales + lineas_horizontales,
                linewidths=0.50,
                colors="black",
                alpha=0.80,
                capstyle="butt",
                zorder=2,
            )
        )

        contorno_nucleo = [
            ((x_core_min, y_core_max), (x_core_max, y_core_max)),
            ((x_core_min, y_core_max), (x_core_min, y_core_min)),
            ((x_core_min, y_core_min), (x_core_max, y_core_min)),
            ((x_core_max, y_core_min), (x_core_max, y_core_max)),
        ]

        if self.confinado:
            self.ax.add_collection(
                LineCollection(
                    contorno_nucleo,
                    linewidths=0.50,
                    colors="black",
                    alpha=0.80,
                    capstyle="butt",
                    zorder=3,
                )
            )

        if cover_2d is not None and len(cover_2d) > 0:
            self.ax.scatter(
                cover_2d[:, 0],
                cover_2d[:, 1],
                s=20,
                color="red",
                marker="o",
                zorder=5,
                label="Cover",
            )

        if core_2d is not None and len(core_2d) > 0:
            self.ax.scatter(
                core_2d[:, 0],
                core_2d[:, 1],
                s=20,
                color="red",
                marker="o",
                zorder=5,
                label="Core",
            )

        centros_arrays = []

        if cover_2d is not None and len(cover_2d) > 0:
            centros_arrays.append(cover_2d[:, :2])

        if core_2d is not None and len(core_2d) > 0:
            centros_arrays.append(core_2d[:, :2])

        if centros_arrays:
            fibra = np.vstack(centros_arrays)
            self._fibra = np.unique(fibra, axis=0)
        else:
            self._fibra = np.empty((0, 2))

        Xv, Yv = np.meshgrid(x_edges, y_edges, indexing="xy")
        rejilla = np.column_stack((Xv.ravel(), Yv.ravel()))

        if self.confinado:
            x_en_nucleo = x_edges[
                (x_edges >= x_core_min) & (x_edges <= x_core_max)
            ]

            y_en_nucleo = y_edges[
                (y_edges >= y_core_min) & (y_edges <= y_core_max)
            ]

            inter_horizontales = np.column_stack((
                np.repeat(x_en_nucleo, 2),
                np.tile([y_core_min, y_core_max], len(x_en_nucleo))))

            inter_verticales = np.column_stack((
                np.tile([x_core_min, x_core_max], len(y_en_nucleo)),
                np.repeat(y_en_nucleo, 2)))

            interseccion_nucleo = np.vstack((
                inter_horizontales,
                inter_verticales))

            esquinas_nucleo = np.array(
                [
                    [x_core_min, y_core_min],
                    [x_core_max, y_core_min],
                    [x_core_max, y_core_max],
                    [x_core_min, y_core_max],
                ],
                dtype=float,
            )

            rejilla = np.vstack((
                rejilla,
                interseccion_nucleo,
                esquinas_nucleo,
                ))

        self._rejilla = np.unique(rejilla, axis=0)

    # -------------------------------------------------------------------------
    # EJES
    # -------------------------------------------------------------------------
    def ejes(self):
        if self._cerrando or self.ax is None:
            return

        lx = 0.10 * self.b
        ly = 0.10 * self.h

        # color_ejes = "#00AA00"
        color_ejes = '#22AA22'
        lw_ejes = 1.2

        flecha_x = patches.FancyArrowPatch(
            (0, 0),
            (lx, 0),
            arrowstyle="-|>",
            mutation_scale=14,
            linewidth=lw_ejes,
            color=color_ejes,
            shrinkA=0,
            shrinkB=0,
            zorder=20,
        )
        self.ax.add_patch(flecha_x)

        flecha_y = patches.FancyArrowPatch(
            (0, 0),
            (0, ly),
            arrowstyle="-|>",
            mutation_scale=14,
            linewidth=lw_ejes,
            color=color_ejes,
            shrinkA=0,
            shrinkB=0,
            zorder=20,
        )
        self.ax.add_patch(flecha_y)

        self.ax.text(
            lx + 0.015 * self.b,
            0,
            "X",
            color=color_ejes,
            fontsize=9,
            fontstyle='italic',
            va='center',
            ha='left',
            zorder=21,
        )

        self.ax.text(
            0,
            ly + 0.015 * self.h,
            "Y",
            color=color_ejes,
            fontsize=9,
            fontstyle='italic',
            va='bottom',
            ha='center',
            zorder=21,
        )

        ejes = np.vstack([(0, 0)])
        self._ejes = np.unique(ejes, axis=0)

    # -------------------------------------------------------------------------
    # ESPACIO DE DIBUJO
    # -------------------------------------------------------------------------
    def espacio(self):
        if self._cerrando or self.ax is None:
            return

        margen_y = self.view_margin * self.h
        y_min = -self.h / 2
        y_max = self.h / 2

        self.ax.set_aspect("equal", adjustable="datalim", anchor="C")

        self.ax.set_ylim(y_min - margen_y, y_max + margen_y)
        self.ax.autoscale(enable=True, axis="x", tight=True)

        self.ax.margins(0, 0)
        self.ax.set_xticks([])
        self.ax.set_yticks([])

        for spine in self.ax.spines.values():
            spine.set_visible(False)

        self.ax.set_facecolor("white")
        self.ax.set_axis_off()

    # -------------------------------------------------------------------------
    # EVENTO DRAW
    # -------------------------------------------------------------------------
    def _on_draw(self, event=None):
        if self._cerrando or self.ax is None:
            return

        trans = self.ax.transData.transform

        self._groupos = []

        group_names = [
            ("_armado", "_armado_px"),
            ("_seccion", "_seccion_px"),
            ("_ejes", "_ejes_px"),
            ("_fibra", "_fibre_px"),
            ("_rejilla", "_rejilla_px"),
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
            self.label.setText(f"X = {best_p[0]:.2f} cm     Y = {best_p[1]:.2f} cm")

        else:
            self.remove_highlight()

            if event.xdata is not None and event.ydata is not None:
                self.label.setText(
                    f"X = {event.xdata:.2f} cm     Y = {event.ydata:.2f} cm"
                )
            else:
                self.label.setText(" ")

    def limpiar_coordenadas(self, event=None):
        if self._cerrando:
            return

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

        self.canvas.draw_idle()

    # -------------------------------------------------------------------------
    # LIBERACIÓN SEGURA DE FIGURA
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

        if getattr(self, "figure", None) is not None:
            try:
                self.figure.clear()
            except Exception:
                pass

        self.highlight_artist = None
        self.ax = None
        self.figure = None

    def closeEvent(self, event):
        self.liberar_figura()
        super().closeEvent(event)

    def deleteLater(self):
        self.liberar_figura()
        super().deleteLater()