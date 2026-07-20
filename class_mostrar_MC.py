import numpy as np
from class_mostrar_tabla import VentanaMostrarTabla
from grafica_base import VentanaGraficaBase
from PySide6.QtCore import QSignalBlocker, Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QDialog,
    QHBoxLayout,
    QHeaderView,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)
from ui_mostrar_MC import Ui_mostrar_MC


class VentanaMostrarParametrosMC(QDialog):
    FILAS = (
        ("Rigidez inicial, Ki (T-m²)", "Rigidez"),
        ("Curvatura de fluencia, φy (1/m)", ("Fluencia", "phi")),
        ("Momento de fluencia, My (T-m)", ("Fluencia", "M")),
        ("Curvatura máxima, φmax (1/m)", ("Maximo", "phi")),
        ("Momento máximo, Mmax (T-m)", ("Maximo", "M")),
        ("Curvatura de falla, φf (1/m)", ("Ultimo", "phi")),
        ("Momento de falla, Mf (T-m)", ("Ultimo", "M")),
        ("Ductilidad, μφ (-)", "Ductilidad"),
    )
    ANCHO_PARAMETRO = 270
    ANCHO_MODELO = 145
    ALTO_FILA = 30
    ALTO_ENCABEZADO = 30

    def __init__(self, parametros, modelos, etiquetas, parent=None):
        super().__init__(parent)

        self._parametros = parametros if isinstance(parametros, dict) else {}
        self._modelos = tuple(modelos)
        self._etiquetas = etiquetas

        self.setWindowTitle("Parámetros Característicos")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        self.tabla = QTableWidget(
            len(self.FILAS),
            1 + len(self._modelos),
            self,
        )
        self.tabla.setHorizontalHeaderLabels(
            ["Parámetro"] + [self._etiquetas[modelo] for modelo in self._modelos]
        )
        self._configurar_tabla()
        self._llenar_tabla()

        boton_cerrar = QPushButton("Cerrar", self)
        boton_cerrar.setFixedHeight(28)
        boton_cerrar.clicked.connect(self.accept)

        fila_boton = QHBoxLayout()
        fila_boton.addStretch()
        fila_boton.addWidget(boton_cerrar)

        layout.addWidget(
            self.tabla,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )
        layout.addLayout(fila_boton)

        margen_izq, margen_sup, margen_der, margen_inf = layout.getContentsMargins()
        self.setFixedSize(
            self.tabla.width() + margen_izq + margen_der,
            self.tabla.height()
            + boton_cerrar.height()
            + layout.spacing()
            + margen_sup
            + margen_inf,
        )

    def _configurar_tabla(self):
        tabla = self.tabla
        tabla.verticalHeader().setVisible(False)
        tabla.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        tabla.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        tabla.setAlternatingRowColors(True)
        tabla.setWordWrap(False)
        tabla.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        tabla.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        encabezado = tabla.horizontalHeader()
        encabezado.setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        encabezado.setFixedHeight(self.ALTO_ENCABEZADO)

        tabla.setColumnWidth(0, self.ANCHO_PARAMETRO)
        for columna in range(1, tabla.columnCount()):
            tabla.setColumnWidth(columna, self.ANCHO_MODELO)

        for fila in range(tabla.rowCount()):
            tabla.setRowHeight(fila, self.ALTO_FILA)

        tabla.setFixedSize(
            tabla.frameWidth() * 2
            + self.ANCHO_PARAMETRO
            + len(self._modelos) * self.ANCHO_MODELO,
            tabla.frameWidth() * 2
            + self.ALTO_ENCABEZADO
            + len(self.FILAS) * self.ALTO_FILA,
        )

    def _llenar_tabla(self):
        fuente_negrita = self.font()
        fuente_negrita.setBold(True)

        for fila, (titulo, clave) in enumerate(self.FILAS):
            self.tabla.setItem(
                fila,
                0,
                self._crear_item(titulo, fuente_negrita),
            )

            for columna, modelo in enumerate(self._modelos, start=1):
                self.tabla.setItem(
                    fila,
                    columna,
                    self._crear_item(self._valor(modelo, clave)),
                )

    def _valor(self, modelo, clave):
        datos = self._parametros.get(modelo, {})
        valor = (
            datos.get(clave[0], {}).get(clave[1])
            if isinstance(clave, tuple)
            else datos.get(clave)
        )

        try:
            numero = float(valor)
        except (TypeError, ValueError):
            return "-"

        return f"{numero:.6g}" if np.isfinite(numero) else "-"

    @staticmethod
    def _crear_item(texto, fuente=None):
        item = QTableWidgetItem(str(texto))
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

        if fuente is not None:
            item.setFont(fuente)

        return item


class VentanaMostrarMC(VentanaGraficaBase):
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
        mc_series=None,
        mc_parametros=None,
        tipo_seccion="",
        parent=None,
    ):
        super().__init__(parent)

        self.ui = Ui_mostrar_MC()
        self.ui.setupUi(self)

        self._series = self._normalizar_series(mc_series)
        self._parametros = mc_parametros if isinstance(mc_parametros, dict) else {}
        self._tipo_seccion = str(tipo_seccion or "").strip().lower()

        self._configurar_checks()
        self._crear_canvas()
        self._conectar_eventos()
        self._actualizar_grafica()

    # ------------------------------------------------------------------
    # Datos y controles
    # ------------------------------------------------------------------
    @classmethod
    def _normalizar_serie(cls, serie):
        if not isinstance(serie, (tuple, list)) or len(serie) < 2:
            return np.empty(0), np.empty(0)

        return cls.normalizar_xy(serie[0], serie[1])

    def _normalizar_series(self, mc_series):
        datos = mc_series if isinstance(mc_series, dict) else {}
        return {
            clave: self._normalizar_serie(datos.get(clave)) for clave in self.ETIQUETAS
        }

    def _modelos(self):
        modelos = [
            ("Hognestad", self.ui.check_hognestad),
            (
                "Mander no confinado",
                self.ui.check_mander_no_confinado,
            ),
        ]

        if self._tipo_seccion != "viga":
            modelos.insert(
                1,
                ("Mander confinado", self.ui.check_mander_confinado),
            )

        return tuple(modelos)

    def _modelos_activos(self, datos):
        return [
            clave
            for clave, checkbox in self._modelos()
            if checkbox.isChecked() and clave in datos
        ]

    def _series_visibles(self):
        for clave, checkbox in self._modelos():
            if not checkbox.isChecked():
                continue

            curvatura, momento = self._series[clave]
            if curvatura.size and momento.size:
                yield clave, curvatura, momento

    def _checks_y_etiquetas(self):
        checks = {clave: checkbox for clave, checkbox in self._modelos()}
        return checks, {clave: self.ETIQUETAS[clave] for clave in checks}

    def _configurar_checks(self):
        es_columna = self._tipo_seccion == "columna"

        with QSignalBlocker(self.ui.check_hognestad), QSignalBlocker(
            self.ui.check_mander_confinado
        ), QSignalBlocker(self.ui.check_mander_no_confinado):
            self.ui.check_hognestad.setChecked(True)
            self.ui.check_mander_no_confinado.setChecked(True)
            self.ui.check_mander_confinado.setChecked(es_columna)
            self.ui.check_mander_confinado.setVisible(es_columna)

    # ------------------------------------------------------------------
    # Gráfica
    # ------------------------------------------------------------------
    def _crear_canvas(self):
        self._crear_canvas_grafica(
            self.ui.layout_cuadricula_MC,
            "lbl_coordenadas_mc",
        )
    def _actualizar_grafica(self):
        if self._cerrando or self.ax is None:
            return

        self._reiniciar_grafica()

        for clave, curvatura, momento in self._series_visibles():
            puntos = np.column_stack((curvatura, momento))
            self._grupos_reales.append(puntos)

            self.ax.plot(
                curvatura,
                momento,
                label=self.ETIQUETAS[clave],
                color=self.COLORES[clave],
                linewidth=1.0,
                zorder=6,
            )

        self._formatear_ejes()
        self._fijar_limites_grafica(self._grupos_reales)
        self._crear_leyenda_grafica()
        self.limpiar_coordenadas()
        self.canvas.draw_idle()

    def _formatear_ejes(self):
        self._configurar_ejes_grafica(
            "Curvatura, Φ (1/m)",
            "Momento, M (Ton-m)",
            x_cientifico=True,
            x_limites_potencia=(-3, -3),
        )

    def _texto_coordenadas(self, x, y):
        return f"Φ = {x:.5f} 1/m     M = {y:.2f} Ton-m"

    # ------------------------------------------------------------------
    # Eventos y resultados
    # ------------------------------------------------------------------
    def _conectar_eventos(self):
        self._conectar_eventos_grafica()

        for _, checkbox in self._modelos():
            checkbox.toggled.connect(self._actualizar_grafica)

        self.ui.btn_mostrar_tablaMC.clicked.connect(self.mostrar_tabla)
        self.ui.btn_mostrar_parametros.clicked.connect(self.mostrar_parametros)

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
