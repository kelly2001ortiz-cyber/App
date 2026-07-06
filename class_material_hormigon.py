from PySide6.QtWidgets import QDialog, QMessageBox
from PySide6.QtCore import QEvent

from ui_material_hormigon import Ui_material_hormigon
from class_esfuerzo_deformacion_hormigon import VentanaEsfuerzoHormigon

from validation_utils2 import (
    ErrorFloatingLabel,
    validar_en_tiempo_real,
    mostrar_mensaje_error_flotante,
    corregir_y_normalizar,
    parsear_numero,
    mostrar_numero,
)


class VentanaMaterialHormigon(QDialog):
    def __init__(
        self,
        datos_hormigon=None,
        datos_acero=None,
        datos_seccion=None,
        curvas_materiales=None,
    ):
        super().__init__()

        self.ui = Ui_material_hormigon()
        self.ui.setupUi(self)

        self.datos_guardados_callback = None

        self.datos_hormigon = datos_hormigon.copy() if isinstance(datos_hormigon, dict) else {}
        self.datos_acero = datos_acero.copy() if isinstance(datos_acero, dict) else {}
        self.datos_seccion = datos_seccion.copy() if isinstance(datos_seccion, dict) else {}
        self.curvas_materiales = curvas_materiales.copy() if isinstance(curvas_materiales, dict) else curvas_materiales

        self.cambios_pendientes = False

        self.campos = {
            "nombre_hormigon": self.ui.input_nombre_material,
            "esfuerzo_fc": self.ui.input_esfuerzo_compresion_fc,
            "modulo_Ec": self.ui.input_modulo_elasticidad_ec,
            "def_max_sin_confinar": self.ui.input_def_compresion_sin_confinar_eco,
            "def_ultima_sin_confinar": self.ui.input_def_ultima_no_confinada_esp,
            "def_ultima_confinada": self.ui.input_def_ultima_confinada_ecu,
            "def_ultima_confinada_lim": self.ui.input_def_ultima_confinada_ecu_lim,
        }

        self.campos_a_validar = [
            self.ui.input_esfuerzo_compresion_fc,
            self.ui.input_modulo_elasticidad_ec,
            self.ui.input_def_compresion_sin_confinar_eco,
            self.ui.input_def_ultima_no_confinada_esp,
            self.ui.input_def_ultima_confinada_ecu_lim,
        ]

        self.campos_invalidos = {
            campo: False
            for campo in self.campos_a_validar
        }

        self.error_label = ErrorFloatingLabel(self)

        self.cargar_datos()
        self.conectar_eventos()

        self.ui.btn_mostrar_diagrama_esfuerzo_deformacion.setEnabled(
            self.curvas_materiales is not None
        )

    # -------------------------------------------------------------------------
    # CARGA Y CONEXIONES
    # -------------------------------------------------------------------------
    def cargar_datos(self):
        for clave, campo in self.campos.items():
            campo.setText(str(self.datos_hormigon.get(clave, "") or ""))

    def conectar_eventos(self):
        for campo in self.campos_a_validar:
            campo.textChanged.connect(
                lambda _, le=campo: self.marcar_modificado(le)
            )

            campo.editingFinished.connect(
                lambda le=campo: corregir_y_normalizar(le)
            )

            campo.installEventFilter(self)

        self.ui.input_modulo_elasticidad_ec.editingFinished.connect(
            self.validar_modulo_Ec
        )

        self.ui.input_nombre_material.textChanged.connect(
            lambda _: self.marcar_modificado()
        )

        self.ui.btn_cancelar_material.clicked.connect(self.close)
        self.ui.btn_guardar_material.clicked.connect(self.guardar)

        self.ui.btn_mostrar_diagrama_esfuerzo_deformacion.clicked.connect(
            self.mostrar_diagrama_ed_hormigon
        )

    # -------------------------------------------------------------------------
    # DATOS
    # -------------------------------------------------------------------------
    def obtener_datos(self):
        return {
            clave: campo.text().strip()
            for clave, campo in self.campos.items()
        }

    def _set_texto_sin_senal(self, campo, texto):
        bloqueado = campo.blockSignals(True)
        campo.setText(str(texto))
        campo.blockSignals(bloqueado)

    def _actualizar_ecu_en_ventana(self):
        ecu = self.datos_hormigon.get("def_ultima_confinada", "")

        self._set_texto_sin_senal(
            self.ui.input_def_ultima_confinada_ecu,
            ecu,
        )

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

    def validar_modulo_Ec(self):
        fc = parsear_numero(
            self.ui.input_esfuerzo_compresion_fc.text()
        )

        def_max = parsear_numero(
            self.ui.input_def_compresion_sin_confinar_eco.text()
        )

        Ec = parsear_numero(
            self.ui.input_modulo_elasticidad_ec.text()
        )

        if fc is None or def_max is None or def_max <= 0:
            return

        minimo = 1.2 * fc / def_max

        if Ec is None or Ec < minimo:
            self.ui.input_modulo_elasticidad_ec.setText(
                mostrar_numero(minimo)
            )

    # -------------------------------------------------------------------------
    # GUARDAR
    # -------------------------------------------------------------------------
    def guardar(self):
        for campo in self.campos_a_validar:
            corregir_y_normalizar(campo)

        self.validar_modulo_Ec()

        if not self.validar_campos():
            return

        self.datos_hormigon = self.obtener_datos()

        if self.datos_guardados_callback:
            curvas_actualizadas = self.datos_guardados_callback(
                self.datos_hormigon
            )

            if curvas_actualizadas is not None:
                self.curvas_materiales = curvas_actualizadas

        self._actualizar_ecu_en_ventana()

        self.cambios_pendientes = False
        self.ui.btn_mostrar_diagrama_esfuerzo_deformacion.setEnabled(True)

    # -------------------------------------------------------------------------
    # MOSTRAR DIAGRAMA
    # -------------------------------------------------------------------------
    def mostrar_diagrama_ed_hormigon(self):
        if self.curvas_materiales is None:
            QMessageBox.warning(
                self,
                "Guardar datos",
                "Primero debe guardar los datos del hormigón.",
            )
            return

        ventana = VentanaEsfuerzoHormigon(
            self.datos_hormigon,
            self.datos_acero,
            self.datos_seccion,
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
