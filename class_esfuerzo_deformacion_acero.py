import numpy as np
from class_mostrar_tabla import VentanaMostrarTabla
from grafica_base import VentanaGraficaBase
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QTableWidgetItem
from ui_esfuerzo_deformacion_acero import Ui_esfuerzo_deformacion_acero


class VentanaEsfuerzoAcero(VentanaGraficaBase):
    def __init__(self, datos_acero, curvas_materiales=None):
        super().__init__()

        self.ui = Ui_esfuerzo_deformacion_acero()
        self.ui.setupUi(self)

        self.datos_acero = datos_acero or {}
        self.curvas_materiales = curvas_materiales or {}

        if "Park" not in self.curvas_materiales:
            raise ValueError("No se encontró la curva 'Park' en curvas_materiales.")

        self.es, self.fs = self.normalizar_xy(*self.curvas_materiales["Park"])
        self._puntos_caracteristicos = np.empty((0, 2), dtype=float)

        self.cargar_datos()
        self.llenar_puntos_control()
        self.crear_canvas()
        self.crear_grafica()
        self.conectar_eventos()

    # ------------------------------------------------------------------
    # Datos
    # ------------------------------------------------------------------
    @staticmethod
    def _numero_finito(valor):
        try:
            numero = float(valor)
        except (TypeError, ValueError):
            return None

        return numero if np.isfinite(numero) else None

    def _normalizar_puntos(self, puntos):
        resultado = []

        for deformacion, esfuerzo in puntos:
            deformacion = self._numero_finito(deformacion)
            esfuerzo = self._numero_finito(esfuerzo)

            if deformacion is not None and esfuerzo is not None:
                resultado.append((deformacion, esfuerzo))

        return (
            np.asarray(resultado, dtype=float)
            if resultado
            else np.empty((0, 2), dtype=float)
        )

    def cargar_datos(self):
        campos = (
            (self.ui.input_nombre_material, "nombre_acero"),
            (self.ui.input_esfuerzo_fluencia_fy, "esfuerzo_fy"),
            (self.ui.input_modulo_elasticidad_es, "modulo_Es"),
        )

        for widget, clave in campos:
            widget.setText(str(self.datos_acero.get(clave, "")))

    def llenar_puntos_control(self):
        puntos = (
            (
                self.datos_acero.get("def_fluencia_acero", 0),
                self.datos_acero.get("esfuerzo_fy", 0),
            ),
            (
                self.datos_acero.get("def_inicio_endurecimiento", 0),
                self.datos_acero.get("esfuerzo_fy", 0),
            ),
            (
                self.datos_acero.get("def_ultima_acero", 0),
                self.datos_acero.get("esfuerzo_ultimo_acero", 0),
            ),
        )

        self._puntos_caracteristicos = self._normalizar_puntos(puntos)
        tabla = self.ui.tabla_puntos_caracteristicos

        for fila, (deformacion, esfuerzo) in enumerate(puntos):
            deformacion = self._numero_finito(deformacion) or 0.0
            esfuerzo = self._numero_finito(esfuerzo) or 0.0
            tabla.setItem(
                fila,
                0,
                self.crear_item_tabla(f"{deformacion:.5f}"),
            )
            tabla.setItem(
                fila,
                1,
                self.crear_item_tabla(f"{esfuerzo:.2f}"),
            )

    @staticmethod
    def crear_item_tabla(texto):
        item = QTableWidgetItem(str(texto))
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        item.setFlags(Qt.ItemFlag.ItemIsEnabled)
        return item

    # ------------------------------------------------------------------
    # Gráfica
    # ------------------------------------------------------------------
    def crear_canvas(self):
        self._crear_canvas_grafica(
            self.ui.layout_contenedor_grafico,
            "lbl_coordenadas",
        )

    def crear_grafica(self):
        if self._cerrando or self.ax is None:
            return

        self._reiniciar_grafica()

        curva = np.column_stack((self.es, self.fs))
        if curva.size:
            self._grupos_reales.append(curva)
            self.ax.plot(
                self.es,
                self.fs,
                color="blue",
                label="Thompson y Park",
                linewidth=1.0,
                zorder=6,
            )

        if self._puntos_caracteristicos.size:
            self._grupos_reales.append(self._puntos_caracteristicos)

        self._formatear_ejes()
        self._fijar_limites_grafica(self._grupos_reales)
        self._crear_leyenda_grafica()
        self.limpiar_coordenadas()
        self.canvas.draw_idle()

    def _formatear_ejes(self):
        self._configurar_ejes_grafica(
            "Deformación, ε (mm/mm)",
            "Esfuerzo, σ (kg/cm²)",
            x_cientifico=True,
            x_limites_potencia=(-3, -3),
        )

    def _texto_coordenadas(self, x, y):
        return f"ε = {x:.5f} mm/mm     σ = {y:.2f} kg/cm²"

    # ------------------------------------------------------------------
    # Eventos y tabla
    # ------------------------------------------------------------------
    def conectar_eventos(self):
        self._conectar_eventos_grafica()
        self.ui.btn_mostrar_tabla.clicked.connect(self.mostrar_tabla)

    def mostrar_tabla(self):
        VentanaMostrarTabla(
            {"Park": (self.es, self.fs)},
            {"Park": self.ui.check_modelo_thompson_park},
            {"Park": "Thompson y Park"},
            titulo="Tabla de resultados Esfuerzo–Deformación Acero",
            subheaders=("ε", "σ"),
            parent=self,
            altura_fija=486,
            ancho_minimo=300,
            ancho_columna=110,
        ).exec()
