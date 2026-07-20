import numpy as np
from class_mostrar_tabla import VentanaMostrarTabla
from grafica_base import VentanaGraficaBase
from PySide6.QtCore import QSignalBlocker, Qt
from PySide6.QtWidgets import QMessageBox, QTableWidgetItem
from ui_mostrar_DI import Ui_mostrar_DI

class VentanaMostrarDI(VentanaGraficaBase):
    ETIQUETAS = {
        "con_phi": "Diagrama con φ",
        "sin_phi": "Diagrama sin φ",
    }
    COLORES = {
        "con_phi": "magenta",
        "sin_phi": "blue",
    }

    def __init__(self, di_series=None, parent=None):
        super().__init__(parent)

        self.ui = Ui_mostrar_DI()
        self.ui.setupUi(self)

        self._series = self._normalizar_series(di_series)
        self._limites_compresion = self._normalizar_limites_compresion(di_series)
        self._puntos_manuales = np.empty((0, 2), dtype=float)

        self._crear_canvas()
        self._configurar_checks()
        self._preparar_tabla_manual()
        self._conectar_eventos()
        self._actualizar_vista()

    # ------------------------------------------------------------------
    # Datos
    # ------------------------------------------------------------------
    @classmethod
    def _normalizar_serie(cls, serie):
        if not isinstance(serie, (tuple, list)) or len(serie) < 2:
            return np.empty(0), np.empty(0)

        return cls.normalizar_xy(serie[0], serie[1])

    def _normalizar_series(self, di_series):
        datos = di_series if isinstance(di_series, dict) else {}
        return {
            clave: self._normalizar_serie(datos.get(clave)) for clave in self.ETIQUETAS
        }

    def _normalizar_limites_compresion(cls, di_series):
        datos = di_series if isinstance(di_series, dict) else {}
        limites = datos.get("limites_compresion", {})

        if not isinstance(limites, dict):
            return {}

        resultado = {}

        for clave in cls.ETIQUETAS:
            try:
                valor = float(limites.get(clave))
            except (TypeError, ValueError):
                continue

            if np.isfinite(valor):
                resultado[clave] = valor

        return resultado

    def _series_visibles(self):
        for clave, checkbox in (
            ("con_phi", self.ui.checkBox_conphi),
            ("sin_phi", self.ui.checkBox_sinphi),
        ):
            if checkbox.isChecked():
                momento, carga = self._series[clave]
                yield clave, momento, carga

    def _limites_visibles(self):
        for clave, checkbox in (
            ("con_phi", self.ui.checkBox_conphi),
            ("sin_phi", self.ui.checkBox_sinphi),
        ):
            if checkbox.isChecked() and clave in self._limites_compresion:
                yield clave, self._limites_compresion[clave]

    @staticmethod
    def _momento_interseccion_limite(
        momento,
        carga,
        limite,
    ):
        """Interpola el momento donde el límite horizontal corta la curva."""
        if momento.size < 2 or carga.size < 2:
            return None

        intersecciones = []

        for indice in range(carga.size - 1):
            m1 = float(momento[indice])
            m2 = float(momento[indice + 1])
            p1 = float(carga[indice])
            p2 = float(carga[indice + 1])

            if not np.all(np.isfinite((m1, m2, p1, p2))):
                continue

            # El segmento es horizontal y no permite una intersección única.
            if np.isclose(p1, p2):
                if np.isclose(p1, limite):
                    intersecciones.extend((m1, m2))
                continue

            # El límite debe estar comprendido entre las cargas del segmento.
            if (limite - p1) * (limite - p2) > 0.0:
                continue

            proporcion = (limite - p1) / (p2 - p1)

            if 0.0 <= proporcion <= 1.0:
                m_interseccion = m1 + proporcion * (m2 - m1)

                if np.isfinite(m_interseccion):
                    intersecciones.append(float(m_interseccion))

        if not intersecciones:
            return None

        return max(intersecciones)

    # ------------------------------------------------------------------
    # Resumen de puntos clave
    # ------------------------------------------------------------------
    @staticmethod
    def _indices_traccion_balanceado(
        momento,
        carga,
    ):
        if momento.size == 0 or carga.size == 0:
            return None

        return (
            int(np.nanargmin(carga)),
            int(np.nanargmax(np.abs(momento))),
        )

    @staticmethod
    def _crear_item(texto="", editable=False):
        item = QTableWidgetItem(str(texto))
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

        if not editable:
            item.setFlags(Qt.ItemFlag.ItemIsEnabled)

        return item

    def _actualizar_tabla(self):
        tabla = self.ui.tablePuntosControl
        tabla.setUpdatesEnabled(False)

        try:
            for fila in range(tabla.rowCount()):
                for columna in range(tabla.columnCount()):
                    tabla.setItem(fila, columna, self._crear_item())

            configuracion = (
                ("con_phi", 0, 1),
                ("sin_phi", 2, 3),
            )

            for clave, columna_p, columna_m in configuracion:
                momento, carga = self._series[clave]
                indices = self._indices_traccion_balanceado(
                    momento,
                    carga,
                )

                if indices is not None:
                    for fila, indice in enumerate(indices):
                        tabla.setItem(
                            fila,
                            columna_p,
                            self._crear_item(f"{carga[indice]:.2f}"),
                        )
                        tabla.setItem(
                            fila,
                            columna_m,
                            self._crear_item(f"{momento[indice]:.2f}"),
                        )

                limite = self._limites_compresion.get(clave)

                if limite is not None:
                    tabla.setItem(
                        2,
                        columna_p,
                        self._crear_item(f"{limite:.2f}"),
                    )
                    tabla.setItem(
                        2,
                        columna_m,
                        self._crear_item("0.00"),
                    )
        finally:
            tabla.setUpdatesEnabled(True)

    # ------------------------------------------------------------------
    # Ingreso manual de puntos
    # ------------------------------------------------------------------
    def _preparar_tabla_manual(self):
        tabla = self.ui.tablePuntosManuales

        for fila in range(tabla.rowCount()):
            self._inicializar_fila_manual(fila)

    def _inicializar_fila_manual(self, fila):
        tabla = self.ui.tablePuntosManuales
        tabla.setVerticalHeaderItem(fila, QTableWidgetItem(str(fila + 1)))

        for columna in range(tabla.columnCount()):
            if tabla.item(fila, columna) is None:
                tabla.setItem(fila, columna, self._crear_item(editable=True))

    def _actualizar_numeracion_manual(self):
        tabla = self.ui.tablePuntosManuales
        for fila in range(tabla.rowCount()):
            tabla.setVerticalHeaderItem(fila, QTableWidgetItem(str(fila + 1)))

    def agregar_fila_manual(self):
        tabla = self.ui.tablePuntosManuales
        fila = tabla.rowCount()

        tabla.insertRow(fila)
        self._inicializar_fila_manual(fila)
        tabla.setCurrentCell(fila, 0)
        tabla.editItem(tabla.item(fila, 0))

    def eliminar_fila_manual(self):
        tabla = self.ui.tablePuntosManuales
        fila = tabla.currentRow()

        if fila < 0:
            QMessageBox.information(
                self,
                "Ingreso manual de puntos",
                "Selecciona la fila que deseas eliminar.",
            )
            return

        if tabla.rowCount() == 1:
            for columna in range(tabla.columnCount()):
                tabla.setItem(0, columna, self._crear_item(editable=True))
        else:
            tabla.removeRow(fila)

        self._actualizar_numeracion_manual()

    @staticmethod
    def _convertir_numero(texto):
        numero = float(str(texto or "").strip().replace(",", "."))

        if not np.isfinite(numero):
            raise ValueError("El valor debe ser finito.")

        return numero

    def _leer_puntos_manuales(self):
        tabla = self.ui.tablePuntosManuales
        puntos = []

        for fila in range(tabla.rowCount()):
            valores = []
            for columna in range(tabla.columnCount()):
                item = tabla.item(fila, columna)
                valores.append(item.text().strip() if item else "")

            texto_p, texto_m = valores

            if not texto_p and not texto_m:
                continue

            if not texto_p or not texto_m:
                raise ValueError(
                    f"Completa los valores de P y M en la fila {fila + 1}."
                )

            try:
                carga = self._convertir_numero(texto_p)
                momento = self._convertir_numero(texto_m)
            except ValueError as error:
                raise ValueError(
                    f"La fila {fila + 1} contiene un valor no válido."
                ) from error

            puntos.append((momento, carga))

        return (
            np.asarray(puntos, dtype=float) if puntos else np.empty((0, 2), dtype=float)
        )

    def anadir_puntos_al_grafico(self):
        try:
            puntos = self._leer_puntos_manuales()
        except ValueError as error:
            QMessageBox.warning(
                self,
                "Ingreso manual de puntos",
                str(error),
            )
            return

        self._puntos_manuales = puntos

        with QSignalBlocker(self.ui.checkBox_puntos_manuales):
            self.ui.checkBox_puntos_manuales.setChecked(puntos.size > 0)

        self._dibujar_di()

    # ------------------------------------------------------------------
    # Gráfica
    # ------------------------------------------------------------------
    def _crear_canvas(self):
        self._crear_canvas_grafica(
            self.ui.layout_cuadricula_DI,
            "lbl_coordenadas_di",
        )
    def _dibujar_di(self):
        if self._cerrando or self.ax is None:
            return

        self._reiniciar_grafica()

        for clave, momento, carga in self._series_visibles():
            if momento.size == 0 or carga.size == 0:
                continue

            puntos = np.column_stack((momento, carga))
            self._grupos_reales.append(puntos)

            self.ax.plot(
                momento,
                carga,
                label=self.ETIQUETAS[clave],
                color=self.COLORES[clave],
                linewidth=1.0,
                zorder=6,
            )

        for clave, limite in self._limites_visibles():
            momento, carga = self._series[clave]
            momento_corte = self._momento_interseccion_limite(
                momento,
                carga,
                limite,
            )
            if momento_corte is None:
                continue

            self.ax.plot(
                [0.0, momento_corte],
                [limite, limite],
                color=self.COLORES[clave],
                linestyle=(0, (5, 4)),
                linewidth=1.0,
                alpha=0.75,
                zorder=6,
            )
            self._grupos_reales.append(
                np.array(
                    [
                        [0.0, limite],
                        [momento_corte, limite],
                    ],
                    dtype=float,
                )
            )

        if self.ui.checkBox_puntos_manuales.isChecked() and self._puntos_manuales.size:
            puntos = self._puntos_manuales
            self.ax.scatter(
                puntos[:, 0],
                puntos[:, 1],
                label="Puntos manuales",
                color="black",
                s=20,
                zorder=6,
            )
            self._grupos_reales.append(puntos)

        self._formatear_ejes()
        self._fijar_limites_grafica(self._grupos_reales)
        self._crear_leyenda_grafica()
        self.limpiar_coordenadas()
        self.canvas.draw_idle()

    def _formatear_ejes(self):
        self._configurar_ejes_grafica(
            "Momento, M (Ton-m)",
            "Carga Axial, P (Ton)",
        )

    def _texto_coordenadas(self, x, y):
        return f"M = {x:.2f} Ton-m     P = {y:.2f} Ton"

    # ------------------------------------------------------------------
    # Eventos y controles
    # ------------------------------------------------------------------
    def _conectar_eventos(self):
        self._conectar_eventos_grafica()

        self.ui.btn_mostrar_tablaDI.clicked.connect(self.mostrar_tabla)
        self.ui.checkBox_conphi.toggled.connect(self._on_check_changed)
        self.ui.checkBox_sinphi.toggled.connect(self._on_check_changed)
        self.ui.btn_agregar_punto.clicked.connect(self.agregar_fila_manual)
        self.ui.btn_eliminar_punto.clicked.connect(self.eliminar_fila_manual)
        self.ui.btn_anadir_puntos_grafico.clicked.connect(self.anadir_puntos_al_grafico)
        self.ui.checkBox_puntos_manuales.toggled.connect(self._on_check_changed)

    def _configurar_checks(self):
        checks = (
            self.ui.checkBox_conphi,
            self.ui.checkBox_sinphi,
            self.ui.checkBox_puntos_manuales,
        )

        bloqueadores = [QSignalBlocker(check) for check in checks]
        try:
            for check in checks:
                check.setChecked(True)
        finally:
            del bloqueadores

    def _on_check_changed(self, _checked):
        self._dibujar_di()

    def _actualizar_vista(self):
        self._actualizar_tabla()
        self._dibujar_di()

    def mostrar_tabla(self):
        if not (
            self.ui.checkBox_conphi.isChecked() or self.ui.checkBox_sinphi.isChecked()
        ):
            QMessageBox.information(
                self,
                "Tabla de resultados",
                "Selecciona al menos una curva para mostrar su tabla.",
            )
            return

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
