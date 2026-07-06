import os
import re

from PySide6.QtWidgets import (
    QDialog,
    QFileDialog,
    QMessageBox,
)

from adaptador_reporte import datos_reporte
from generar_reporte import crear_reporte
from ui_exportar_reporte import Ui_exportar_reporte


# =============================================================================
# LISTA MANUAL DE MODELOS PARA EL COMBOBOX
# =============================================================================

MODELOS_COMBO = [
    {
        "clave": "Hognestad",
        "texto": "Hognestad",
    },
    {
        "clave": "Mander no confinado",
        "texto": "Mander no confinado",
    },
    {
        "clave": "Mander confinado",
        "texto": "Mander confinado",
    },
]


def limpiar_nombre_archivo(texto):
    texto = str(texto or "").strip()

    if not texto:
        texto = "Reporte_MC"

    texto = re.sub(r'[\\/:*?"<>|]+', "_", texto)
    texto = texto.replace(" ", "_")

    return texto


# =============================================================================
# VENTANA EXPORTAR REPORTE
# =============================================================================
class VentanaExportarReporte(QDialog):
    def __init__(self, main_window, parent=None):
        super().__init__(parent)

        self.main_window = main_window

        self.ui = Ui_exportar_reporte()
        self.ui.setupUi(self)

        self._crear_aliases_ui()
        self._cargar_datos_iniciales()
        self._conectar_eventos()

    # =========================================================================
    # ALIASES DE UI
    # =========================================================================
    def _crear_aliases_ui(self):
        """Mantiene la clase con los mismos nombres que tenía antes.

        Así el resto de la lógica puede seguir usando self.combo_modelo,
        self.txt_nombre, self.btn_exportar, etc.
        """
        self.lbl_titulo = self.ui.lbl_titulo
        self.lbl_descripcion = self.ui.lbl_descripcion

        self.combo_modelo = self.ui.combo_modelo

        self.txt_nombre = self.ui.txt_nombre
        self.txt_ubicacion = self.ui.txt_ubicacion
        self.btn_examinar = self.ui.btn_examinar

        self.botones = self.ui.botones
        self.btn_exportar = self.ui.btn_exportar
        self.btn_cancelar = self.ui.btn_cancelar

    # =========================================================================
    # DATOS INICIALES
    # =========================================================================
    def _cargar_datos_iniciales(self):
        self._cargar_modelos_combo()
        self._configurar_ruta_inicial()
        self._actualizar_estado()

    def _cargar_modelos_combo(self):
        self.combo_modelo.clear()

        es_columna = self.main_window.ui.seccion_analisis.currentText() == "Columna"

        for item in MODELOS_COMBO:
            if not es_columna and item["clave"] == "Mander confinado":
                continue

            self.combo_modelo.addItem(
                item["texto"],
                item["clave"],
            )

        if self.combo_modelo.count() > 0:
            self.combo_modelo.setCurrentIndex(0)

    def _configurar_ruta_inicial(self):
        nombre = self.main_window.proyecto_data.get(
            "proyecto_seccion",
            "Reporte_MC",
        )

        nombre = limpiar_nombre_archivo(nombre)

        self.txt_nombre.setText(f"{nombre}_reporte")

        carpeta_base = ""

        if getattr(self.main_window, "_project_path", None):
            carpeta_base = os.path.dirname(self.main_window._project_path)

        if not carpeta_base:
            carpeta_base = os.getcwd()

        self.txt_ubicacion.setText(carpeta_base)

    # =========================================================================
    # EVENTOS
    # =========================================================================
    def _conectar_eventos(self):
        self.btn_examinar.clicked.connect(self.seleccionar_carpeta)
        self.btn_cancelar.clicked.connect(self.reject)
        self.btn_exportar.clicked.connect(self.exportar)

        self.txt_nombre.textChanged.connect(self._actualizar_estado)
        self.txt_ubicacion.textChanged.connect(self._actualizar_estado)
        self.combo_modelo.currentIndexChanged.connect(self._actualizar_estado)

    def seleccionar_carpeta(self):
        carpeta_actual = self.txt_ubicacion.text().strip()

        if not carpeta_actual:
            carpeta_actual = os.getcwd()

        carpeta = QFileDialog.getExistingDirectory(
            self,
            "Seleccionar ubicación del reporte",
            carpeta_actual,
        )

        if not carpeta:
            return

        self.txt_ubicacion.setText(carpeta)

    def _actualizar_estado(self):
        nombre = self.txt_nombre.text().strip()
        carpeta = self.txt_ubicacion.text().strip()
        modelo = self.combo_modelo.currentData()

        self.btn_exportar.setEnabled(bool(nombre and carpeta and modelo))

    # =========================================================================
    # DATOS DE LA VENTANA
    # =========================================================================
    def _modelo_seleccionado(self):
        modelo_hormigon = self.combo_modelo.currentData()

        if not modelo_hormigon:
            raise ValueError("Debe seleccionar un modelo momento-curvatura válido.")

        return modelo_hormigon

    def _ruta_pdf(self):
        carpeta = self.txt_ubicacion.text().strip()
        nombre = limpiar_nombre_archivo(self.txt_nombre.text())

        if not nombre.lower().endswith(".pdf"):
            nombre += ".pdf"

        return os.path.join(carpeta, nombre)

    def _obtener_datos_ventana(self):
        modelo_hormigon = self._modelo_seleccionado()
        ruta_pdf = self._ruta_pdf()

        tipo_seccion = (
            self.main_window.ui.seccion_analisis.currentText()
            or ""
        ).strip().lower()

        incluir_diagrama_interaccion = (
            tipo_seccion == "columna"
            and bool(getattr(self.main_window, "di_series", None))
        )

        return {
            "modelo_hormigon": modelo_hormigon,
            "modelo_acero": "Park",
            "ruta_salida": ruta_pdf,
            "nombre_archivo": os.path.basename(ruta_pdf),
            "carpeta_salida": os.path.dirname(ruta_pdf),
            "tipo_seccion": tipo_seccion,
            "configuracion": {
                "include_curvas_materiales": True,
                "include_formulas": True,
                "include_asce": True,
                "include_diagrama_interaccion": incluir_diagrama_interaccion,
            },
        }

    # =========================================================================
    # DATOS PDF
    # =========================================================================
    def _crear_datos_pdf(self):
        opciones_exportacion = self._obtener_datos_ventana()

        datos_pdf = datos_reporte(
            self.main_window,
            opciones_exportacion,
        )

        return datos_pdf

    # =========================================================================
    # VALIDACIONES DE EXPORTACIÓN
    # =========================================================================
    def _validar_antes_de_exportar(self):
        if not getattr(self.main_window, "mc_series", None):
            QMessageBox.warning(
                self,
                "Sin resultados",
                "Primero debe calcular el diagrama momento-curvatura.",
            )
            return False

        nombre = self.txt_nombre.text().strip()
        carpeta = self.txt_ubicacion.text().strip()
        modelo_hormigon = self.combo_modelo.currentData()

        if not nombre:
            QMessageBox.warning(
                self,
                "Nombre requerido",
                "Debe ingresar el nombre del archivo.",
            )
            self.txt_nombre.setFocus()
            return False

        if not carpeta:
            QMessageBox.warning(
                self,
                "Ubicación requerida",
                "Debe seleccionar una ubicación para guardar el reporte.",
            )
            self.txt_ubicacion.setFocus()
            return False

        if not modelo_hormigon:
            QMessageBox.warning(
                self,
                "Modelo requerido",
                "Debe seleccionar el modelo de hormigón para el reporte.",
            )
            self.combo_modelo.setFocus()
            return False

        mc_series = getattr(self.main_window, "mc_series", {}) or {}
        mc_parametros = getattr(self.main_window, "mc_parametros", {}) or {}

        if modelo_hormigon not in mc_series:
            QMessageBox.warning(
                self,
                "Modelo no calculado",
                f"El modelo '{modelo_hormigon}' no existe en los resultados M-C.\n"
                "Vuelve a calcular antes de exportar.",
            )
            return False

        if modelo_hormigon not in mc_parametros:
            QMessageBox.warning(
                self,
                "Parámetros incompletos",
                f"No existen puntos característicos para el modelo '{modelo_hormigon}'.\n"
                "Vuelve a calcular antes de exportar.",
            )
            return False

        return True

    def _confirmar_reemplazo_si_existe(self, ruta_pdf):
        if not os.path.exists(ruta_pdf):
            return True

        respuesta = QMessageBox.question(
            self,
            "Reemplazar archivo",
            "Ya existe un archivo con ese nombre.\n\n"
            "¿Desea reemplazarlo?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        return respuesta == QMessageBox.StandardButton.Yes

    # =========================================================================
    # EXPORTAR
    # =========================================================================
    def exportar(self):
        if not self._validar_antes_de_exportar():
            return

        ruta_pdf = self._ruta_pdf()

        if not self._confirmar_reemplazo_si_existe(ruta_pdf):
            return

        try:
            carpeta = os.path.dirname(ruta_pdf)

            if carpeta and not os.path.exists(carpeta):
                os.makedirs(carpeta, exist_ok=True)

            datos_pdf = self._crear_datos_pdf()

            crear_reporte(
                datos=datos_pdf,
                archivo_salida=ruta_pdf,
            )

            QMessageBox.information(
                self,
                "Reporte exportado",
                f"El reporte se exportó correctamente en:\n{ruta_pdf}",
            )

            self.accept()

        except Exception as e:
            QMessageBox.critical(
                self,
                "Error al exportar",
                f"No se pudo generar el reporte.\n\n{e}",
            )
