from PySide6.QtCore import QEvent
from PySide6.QtWidgets import QDialog, QMessageBox

from ui_material_acero import Ui_material_acero
from class_esfuerzo_deformacion_acero import VentanaEsfuerzoAcero

from validation_utils2 import (
    ErrorFloatingLabel,
    corregir_y_normalizar,
    mostrar_mensaje_error_flotante,
    validar_en_tiempo_real,
)


class VentanaMaterialAcero(QDialog):
    """
    Ventana para editar propiedades del acero y mostrar su curva σ-ε

    """

    TITULO_VALIDACION = "Revisar el formato"
    MENSAJE_VALIDACION = (
        "Formato incorrecto\n"
        "Por favor, revisar los campos resaltados en rojo."
    )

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

        self.datos_acero = self._copiar_dict(datos_acero)
        self.datos_hormigon = self._copiar_dict(datos_hormigon)
        self.datos_seccion = self._copiar_dict(datos_seccion)
        self.curvas_materiales = self._copiar_dict(curvas_materiales)

        self.cambios_pendientes = False
        self.error_label = ErrorFloatingLabel(self)

        self.campos = self._crear_mapa_campos()
        self.campos_a_validar = self._crear_campos_a_validar()
        self.campos_invalidos = {campo: False for campo in self.campos_a_validar}

        self.cargar_datos()
        self.conectar_eventos()
        self._actualizar_estado_boton_diagrama()

    # -------------------------------------------------------------------------
    # CONFIGURACIÓN
    # -------------------------------------------------------------------------
    @staticmethod
    def _copiar_dict(datos):
        return datos.copy() if isinstance(datos, dict) else {}

    def _crear_mapa_campos(self):
        return {
            "nombre_acero": self.ui.input_nombre_material,
            "esfuerzo_fy": self.ui.input_esfuerzo_fluencia_fy,
            "modulo_Es": self.ui.input_modulo_elasticidad_es,
            "esfuerzo_ultimo_acero": self.ui.input_esfuerzo_ultimo_acero_fsu,
            "def_fluencia_acero": self.ui.input_def_fluencia_acero_ey,
            "def_inicio_endurecimiento": self.ui.input_def_inicio_endurecimiento_esh,
            "def_ultima_acero": self.ui.input_def_ultima_acero_esu,
        }

    def _crear_campos_a_validar(self):
        return [
            self.ui.input_esfuerzo_fluencia_fy,
            self.ui.input_modulo_elasticidad_es,
            self.ui.input_esfuerzo_ultimo_acero_fsu,
            self.ui.input_def_fluencia_acero_ey,
            self.ui.input_def_inicio_endurecimiento_esh,
            self.ui.input_def_ultima_acero_esu,
        ]

    def _hay_curvas_para_diagrama(self):
        return (
            isinstance(self.curvas_materiales, dict)
            and "Park" in self.curvas_materiales
        )

    def _actualizar_estado_boton_diagrama(self):
        self.ui.btn_mostrar_diagrama_esfuerzo_deformacion.setEnabled(
            self._hay_curvas_para_diagrama()
        )

    # -------------------------------------------------------------------------
    # CARGA Y CONEXIONES
    # -------------------------------------------------------------------------
    def cargar_datos(self):
        for clave, campo in self.campos.items():
            campo.setText(str(self.datos_acero.get(clave, "") or ""))

    def conectar_eventos(self):
        for campo in self.campos_a_validar:
            campo.textChanged.connect(
                lambda _, le=campo: self.marcar_modificado(le)
            )
            campo.editingFinished.connect(
                lambda le=campo: self._normalizar_campo(le)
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

    def _normalizar_campo(self, campo):
        corregir_y_normalizar(campo)

    def _normalizar_campos(self):
        for campo in self.campos_a_validar:
            self._normalizar_campo(campo)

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
                    self.TITULO_VALIDACION,
                    self.MENSAJE_VALIDACION,
                )
                return False

        return True

    # -------------------------------------------------------------------------
    # GUARDAR
    # -------------------------------------------------------------------------
    def guardar(self):
        self._normalizar_campos()

        if not self.validar_campos():
            return

        self.datos_acero = self.obtener_datos()
        self._ejecutar_callback_guardado()

        self.cambios_pendientes = False
        self._actualizar_estado_boton_diagrama()

    def _ejecutar_callback_guardado(self):
        if self.datos_guardados_callback is None:
            return

        curvas_actualizadas = self.datos_guardados_callback(self.datos_acero)

        if curvas_actualizadas is not None:
            self.curvas_materiales = self._copiar_dict(curvas_actualizadas)

    # -------------------------------------------------------------------------
    # MOSTRAR DIAGRAMA
    # -------------------------------------------------------------------------
    def mostrar_diagrama_ed_acero(self):
        if not self._hay_curvas_para_diagrama():
            QMessageBox.warning(
                self,
                "Guardar datos",
                "Primero debe guardar los datos del acero.",
            )
            return

        ventana = VentanaEsfuerzoAcero(
            datos_acero=self.datos_acero,
            curvas_materiales=self.curvas_materiales,
        )
        ventana.exec()

    # -------------------------------------------------------------------------
    # EVENTOS
    # -------------------------------------------------------------------------
    def eventFilter(self, obj, event):
        if obj in self.campos_a_validar:
            if event.type() == QEvent.Enter:
                if self.campos_invalidos.get(obj, False):
                    mostrar_mensaje_error_flotante(obj, self.error_label)

            elif event.type() == QEvent.Leave:
                self.error_label.hide()

        return super().eventFilter(obj, event)
