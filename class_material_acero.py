from PySide6.QtWidgets import QDialog, QMessageBox
from PySide6.QtCore import QEvent

from ui_material_acero import Ui_material_acero
from class_esfuerzo_deformacion_acero import VentanaEsfuerzoAcero

from validation_utils2 import (
    ErrorFloatingLabel,
    validar_en_tiempo_real,
    mostrar_mensaje_error_flotante,
    corregir_y_normalizar,
)


class VentanaMaterialAcero(QDialog):
    def __init__(
        self,
        datos_acero=None,
        datos_hormigon=None,
        datos_seccion=None,
        curvas_materiales=None,
        ):
    
        super().__init__()

        self.ui = Ui_material_acero()
        self.ui.setupUi(self)

        self.datos_guardados_callback = None

        self.datos_guardados = datos_acero.copy() if isinstance(datos_acero, dict) else {}
        self.datos_hormigon = datos_hormigon.copy() if isinstance(datos_hormigon, dict) else {}
        self.datos_seccion = datos_seccion.copy() if isinstance(datos_seccion, dict) else {}
        self.curvas_materiales = curvas_materiales.copy() if isinstance(curvas_materiales, dict) else curvas_materiales

        self.cambios_pendientes = False

        self.campos = {
            "nombre_acero": self.ui.input_nombre_material,
            "esfuerzo_fy": self.ui.input_esfuerzo_fluencia_fy,
            "modulo_Es": self.ui.input_modulo_elasticidad_es,
            "esfuerzo_ultimo_acero": self.ui.input_esfuerzo_ultimo_acero_fsu,
            "def_fluencia_acero": self.ui.input_def_fluencia_acero_ey,
            "def_inicio_endurecimiento": self.ui.input_def_inicio_endurecimiento_esh,
            "def_ultima_acero": self.ui.input_def_ultima_acero_esu,
            }

        self.campos_a_validar = [
            self.ui.input_esfuerzo_fluencia_fy,
            self.ui.input_modulo_elasticidad_es,
            self.ui.input_esfuerzo_ultimo_acero_fsu,
            self.ui.input_def_fluencia_acero_ey,
            self.ui.input_def_inicio_endurecimiento_esh,
            self.ui.input_def_ultima_acero_esu,
            ]

        self.campos_invalidos = {
            campo: False
            for campo in self.campos_a_validar
            }

        self.error_label = ErrorFloatingLabel(self)

        self.cargar_datos()
        self.conectar_eventos()

        self.ui.btn_mostrar_diagrama_esfuerzo_deformacion.setEnabled(
            self.curvas_materiales is not None and "Park" in self.curvas_materiales
            )

    # -------------------------------------------------------------------------
    # CARGA Y CONEXIONES
    # -------------------------------------------------------------------------
    def cargar_datos(self):
        for clave, campo in self.campos.items():
            campo.setText(str(self.datos_guardados.get(clave, "") or ""))

    def conectar_eventos(self):
        for campo in self.campos_a_validar:
            campo.textChanged.connect(
                lambda _, le=campo: self.marcar_modificado(le)
                )

            campo.editingFinished.connect(
                lambda le=campo: corregir_y_normalizar(le)
                )

            campo.installEventFilter(self)

        self.ui.input_nombre_material.textChanged.connect(
            lambda _: self.marcar_modificado()
            )

        self.ui.btn_cancelar_material.clicked.connect(self.close)
        self.ui.btn_guardar_material.clicked.connect(self.guardar)

        self.ui.btn_mostrar_diagrama_esfuerzo_deformacion.clicked.connect(
            self.mostrar_diagrama_ed_acero
            )

    # -------------------------------------------------------------------------
    # DATOS
    # -------------------------------------------------------------------------
    def obtener_datos(self):
        return {
            clave: campo.text().strip()
            for clave, campo in self.campos.items()
            }

    # -------------------------------------------------------------------------
    # VALIDACIÓN
    # -------------------------------------------------------------------------
    def marcar_modificado(self, campo=None):
        if campo is not None:
            validar_en_tiempo_real(
                campo,
                self.campos_invalidos,
                self.error_label,
                )

        self.cambios_pendientes = True
        self.ui.btn_mostrar_diagrama_esfuerzo_deformacion.setEnabled(False)

    def validar_campos(self):
        for campo in self.campos_a_validar:
            validar_en_tiempo_real(
                campo,
                self.campos_invalidos,
                self.error_label,
                )

            if self.campos_invalidos[campo]:
                campo.setFocus()

                QMessageBox.warning(
                    self,
                    "Revisar el formato",
                    "Formato incorrecto\n"
                    "Por favor, revisar los campos resaltados en rojo.",
                    )

                return False

        return True

    # -------------------------------------------------------------------------
    # GUARDAR
    # -------------------------------------------------------------------------
    def guardar(self):
        for campo in self.campos_a_validar:
            corregir_y_normalizar(campo)

        if not self.validar_campos():
            return

        self.datos_guardados = self.obtener_datos()

        if self.datos_guardados_callback:
            curvas_actualizadas = self.datos_guardados_callback(
                self.datos_guardados
                )

            if curvas_actualizadas is not None:
                self.curvas_materiales = curvas_actualizadas

        self.cambios_pendientes = False
        self.ui.btn_mostrar_diagrama_esfuerzo_deformacion.setEnabled(True)

    # -------------------------------------------------------------------------
    # MOSTRAR DIAGRAMA
    # -------------------------------------------------------------------------
    def mostrar_diagrama_ed_acero(self):
        if not self.curvas_materiales or "Park" not in self.curvas_materiales:
            QMessageBox.warning(
                self,
                "Guardar datos",
                "Primero debe guardar los datos del acero.",
                )
            return

        ventana = VentanaEsfuerzoAcero(
            self.datos_guardados,
            self.curvas_materiales,
            )

        ventana.exec()

    # -------------------------------------------------------------------------
    # EVENTOS
    # -------------------------------------------------------------------------
    def eventFilter(self, obj, event):
        if obj in self.campos_a_validar:
            if event.type() == QEvent.Enter:
                if self.campos_invalidos.get(obj, False):
                    mostrar_mensaje_error_flotante(
                        obj,
                        self.error_label,
                        )

            elif event.type() == QEvent.Leave:
                self.error_label.hide()

        return super().eventFilter(obj, event)
