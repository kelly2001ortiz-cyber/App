from PySide6.QtCore import QEvent, QSignalBlocker
from PySide6.QtWidgets import QDialog, QMessageBox

from ui_material_hormigon import Ui_material_hormigon
from class_esfuerzo_deformacion_hormigon import VentanaEsfuerzoHormigon

from validation_utils2 import (
    ErrorFloatingLabel,
    corregir_y_normalizar,
    mostrar_mensaje_error_flotante,
    mostrar_numero,
    parsear_numero,
    validar_en_tiempo_real,
)


class VentanaMaterialHormigon(QDialog):
    """
    Ventana para editar propiedades del hormigón y mostrar su curva σ-ε

    """

    TITULO_VALIDACION = "Revisar el formato"
    MENSAJE_VALIDACION = (
        "Formato incorrecto\n"
        "Por favor, revisar los campos resaltados en rojo."
    )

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

        self.datos_hormigon = self._copiar_dict(datos_hormigon)
        self.datos_acero = self._copiar_dict(datos_acero)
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
            "nombre_hormigon": self.ui.input_nombre_material,
            "esfuerzo_fc": self.ui.input_esfuerzo_compresion_fc,
            "modulo_Ec": self.ui.input_modulo_elasticidad_ec,
            "def_max_sin_confinar": self.ui.input_def_compresion_sin_confinar_eco,
            "def_ultima_sin_confinar": self.ui.input_def_ultima_no_confinada_esp,
            "def_ultima_confinada": self.ui.input_def_ultima_confinada_ecu,
            "def_ultima_confinada_lim": self.ui.input_def_ultima_confinada_ecu_lim,
        }

    def _crear_campos_a_validar(self):
        return [
            self.ui.input_esfuerzo_compresion_fc,
            self.ui.input_modulo_elasticidad_ec,
            self.ui.input_def_compresion_sin_confinar_eco,
            self.ui.input_def_ultima_no_confinada_esp,
            self.ui.input_def_ultima_confinada_ecu_lim,
        ]

    def _hay_curvas_para_diagrama(self):
        if not isinstance(self.curvas_materiales, dict):
            return False

        return any(
            clave in self.curvas_materiales
            for clave in (
                "Hognestad",
                "Mander no confinado",
                "Mander confinado",
            )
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
            campo.setText(str(self.datos_hormigon.get(clave, "") or ""))

    def conectar_eventos(self):
        for campo in self.campos_a_validar:
            campo.textChanged.connect(
                lambda _, le=campo: self.marcar_modificado(le)
            )
            campo.editingFinished.connect(
                lambda le=campo: self._normalizar_campo(le)
            )
            campo.installEventFilter(self)

        self.ui.input_modulo_elasticidad_ec.editingFinished.connect(
            self.validar_modulo_ec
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
        with QSignalBlocker(campo):
            campo.setText(str(texto or ""))

    def _actualizar_ecu_calculada_en_ui(self):
        self._set_texto_sin_senal(
            self.ui.input_def_ultima_confinada_ecu,
            self.datos_hormigon.get("def_ultima_confinada", ""),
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

    def validar_modulo_ec(self):
        fc = parsear_numero(self.ui.input_esfuerzo_compresion_fc.text())
        ec0 = parsear_numero(
            self.ui.input_def_compresion_sin_confinar_eco.text()
        )
        ec = parsear_numero(self.ui.input_modulo_elasticidad_ec.text())

        if fc is None or ec0 is None or ec0 <= 0:
            return

        ec_minimo = 1.2 * fc / ec0

        if ec is None or ec < ec_minimo:
            self.ui.input_modulo_elasticidad_ec.setText(
                mostrar_numero(ec_minimo)
            )

    # -------------------------------------------------------------------------
    # GUARDAR
    # -------------------------------------------------------------------------
    def guardar(self):
        self._normalizar_campos()
        self.validar_modulo_ec()

        if not self.validar_campos():
            return

        self.datos_hormigon = self.obtener_datos()
        self._ejecutar_callback_guardado()
        self._actualizar_ecu_calculada_en_ui()

        self.cambios_pendientes = False
        self._actualizar_estado_boton_diagrama()

    def _ejecutar_callback_guardado(self):
        if self.datos_guardados_callback is None:
            return

        curvas_actualizadas = self.datos_guardados_callback(self.datos_hormigon)

        if curvas_actualizadas is not None:
            self.curvas_materiales = self._copiar_dict(curvas_actualizadas)

    # -------------------------------------------------------------------------
    # MOSTRAR DIAGRAMA
    # -------------------------------------------------------------------------
    def mostrar_diagrama_ed_hormigon(self):
        if not self._hay_curvas_para_diagrama():
            QMessageBox.warning(
                self,
                "Guardar datos",
                "Primero debe guardar los datos del hormigón.",
            )
            return

        ventana = VentanaEsfuerzoHormigon(
            datos_hormigon=self.datos_hormigon,
            datos_acero=self.datos_acero,
            datos_seccion=self.datos_seccion,
            curvas_hormigon=self.curvas_materiales,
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
