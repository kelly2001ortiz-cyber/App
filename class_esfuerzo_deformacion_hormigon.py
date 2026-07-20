import numpy as np
from class_mostrar_tabla import VentanaMostrarTabla
from grafica_base import VentanaGraficaBase
from PySide6.QtCore import QSignalBlocker
from PySide6.QtWidgets import QMessageBox
from ui_esfuerzo_deformacion_hormigon import Ui_esfuerzo_deformacion_hormigon


class VentanaEsfuerzoHormigon(VentanaGraficaBase):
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

        self.datos_hormigon = datos_hormigon or {}
        self.datos_acero = datos_acero or {}
        self.datos_seccion = datos_seccion or {}
        self.curvas_hormigon = curvas_hormigon or {}
        self._tipo_seccion = self._obtener_tipo_seccion()
        self._series = {}

        if not self.curvas_hormigon:
            QMessageBox.warning(
                self,
                "Curvas no calculadas",
                "Primero debe guardar los datos del hormigón.",
            )
            self.close()
            return

        self.modelos = self._modelos()

        self.cargar_datos()
        self._configurar_checks()
        self.crear_canvas()
        self.conectar_eventos()
        self.crear_grafica()

    # ------------------------------------------------------------------
    # Datos
    # ------------------------------------------------------------------
    def _obtener_tipo_seccion(self):
        tipo = str(self.datos_seccion.get("tipo", "")).strip().lower()
        if tipo:
            return tipo

        return (
            "viga"
            if any(str(clave).startswith("viga_") for clave in self.datos_seccion)
            else "columna"
        )

    def _modelos(self):
        modelos = [
            ("Hognestad", self.ui.check_modelo_hognestad, "magenta"),
            (
                "Mander no confinado",
                self.ui.check_modelo_mander_no_confinado,
                "blue",
            ),
        ]

        if self._tipo_seccion == "columna":
            modelos.append(
                (
                    "Mander confinado",
                    self.ui.check_modelo_mander_confinado,
                    "green",
                )
            )

        return tuple(modelos)

    def _configurar_checks(self):
        checks = (
            self.ui.check_modelo_hognestad,
            self.ui.check_modelo_mander_no_confinado,
            self.ui.check_modelo_mander_confinado,
        )

        with (
            QSignalBlocker(checks[0]),
            QSignalBlocker(checks[1]),
            QSignalBlocker(checks[2]),
        ):
            self.ui.check_modelo_hognestad.setChecked(True)
            self.ui.check_modelo_mander_no_confinado.setChecked(True)

            es_columna = self._tipo_seccion == "columna"
            self.ui.check_modelo_mander_confinado.setChecked(es_columna)
            self.ui.check_modelo_mander_confinado.setVisible(es_columna)

    def cargar_datos(self):
        campos = (
            (self.ui.input_nombre_material, "nombre_hormigon"),
            (self.ui.input_esfuerzo_compresion_fc, "esfuerzo_fc"),
            (self.ui.input_modulo_elasticidad_ec, "modulo_Ec"),
        )

        for widget, clave in campos:
            widget.setText(str(self.datos_hormigon.get(clave, "")))

    # ------------------------------------------------------------------
    # Gráfica
    # ------------------------------------------------------------------
    def crear_canvas(self):
        self._crear_canvas_grafica(
            self.ui.layout_contenedor_grafico,
            "lbl_coordenadas",
        )

    def crear_grafica(self):
        self.actualizar_grafica()

    def actualizar_grafica(self, *_):
        if self._cerrando or self.ax is None:
            return

        self._reiniciar_grafica()
        self._series.clear()

        for nombre, checkbox, color in self.modelos:
            if not checkbox.isChecked() or nombre not in self.curvas_hormigon:
                continue

            deformacion, esfuerzo = self.normalizar_xy(*self.curvas_hormigon[nombre])
            if deformacion.size == 0:
                continue

            puntos = np.column_stack((deformacion, esfuerzo))
            self._series[nombre] = (deformacion, esfuerzo)
            self._grupos_reales.append(puntos)

            self.ax.plot(
                deformacion,
                esfuerzo,
                color=color,
                label=nombre,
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

        for _, checkbox, _ in self.modelos:
            checkbox.toggled.connect(self.actualizar_grafica)

        self.ui.btn_mostrar_tabla.clicked.connect(self.mostrar_tabla)

    def mostrar_tabla(self):
        checks = {nombre: checkbox for nombre, checkbox, _color in self.modelos}

        VentanaMostrarTabla(
            self._series,
            checks,
            {nombre: nombre for nombre in checks},
            titulo="Tabla de resultados Esfuerzo–Deformación Hormigón",
            subheaders=("ε", "σ"),
            parent=self,
            altura_fija=486,
            ancho_minimo=300,
            ancho_columna=110,
        ).exec()
