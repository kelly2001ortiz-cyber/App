from PySide6.QtCore import QEvent, QSignalBlocker
from PySide6.QtWidgets import QDialog, QMessageBox

from ui_parametros_analisis import Ui_parametros_analisis
from validation_utils2 import (
    ErrorFloatingLabel,
    aplicar_estado_campo,
    limpiar_estado_campo,
    mostrar_mensaje_error_flotante,
    parsear_numero,
    mostrar_numero,
)


class VentanaParametrosAnalisis(QDialog):
    def __init__(self, datos_parametros=None, parent=None):
        super().__init__(parent)

        self.ui = Ui_parametros_analisis()
        self.ui.setupUi(self)
        self.setModal(True)
        self.setFixedSize(self.size())

        self.datos_originales = (
            datos_parametros.copy()
            if isinstance(datos_parametros, dict)
            else {}
        )

        self.datos_parametros = self._datos_por_defecto()
        self.datos_parametros.update(self.datos_originales)

        self.cambios_pendientes = False
        self._cerrando_por_guardar = False
        self.datos_guardados_callback = None

        self._crear_alias_widgets()
        self._configurar_validacion()
        self._cargar_datos()
        self._conectar_eventos()
        self._validar_todos(mostrar_tooltip=False)

    def _crear_alias_widgets(self):
        self.input_puntos_ed = self.ui.input_puntos_ed
        self.input_puntos_di = self.ui.input_puntos_di
        self.input_puntos_mc = self.ui.input_puntos_mc
        self.check_curvatura_auto = self.ui.check_curvatura_auto
        self.check_curvatura_manual = self.ui.check_curvatura_manual
        self.radio_curvatura_auto = self.check_curvatura_auto
        self.radio_curvatura_manual = self.check_curvatura_manual
        self.input_curvatura_manual = self.ui.input_curvatura_manual
        self.btn_guardar = self.ui.btn_guardar
        self.btn_cancelar = self.ui.btn_cancelar

    def _configurar_validacion(self):
        self.error_label = ErrorFloatingLabel(self)
        self.campos_enteros = {
            self.input_puntos_ed: "número de puntos para esfuerzo-deformación",
            self.input_puntos_di: "número de puntos para diagrama de interacción",
            self.input_puntos_mc: "número de puntos para momento-curvatura",
        }
        self.campos_decimales = {
            self.input_curvatura_manual: "curvatura máxima manual",
        }
        self.campos_a_validar = list(self.campos_enteros) + list(self.campos_decimales)
        self.campos_invalidos = {campo: False for campo in self.campos_a_validar}
        self.mensajes_error = {}

    def _datos_por_defecto(self):
        return {
            "num_puntos_ed": "50",
            "num_puntos_di": "50",
            "num_puntos_mc": "50",
            "curvatura_max_modo": "auto",
            "curvatura_max_manual": "",
        }

    def obtener_datos(self):
        modo = "manual" if self.check_curvatura_manual.isChecked() else "auto"
        curvatura_manual = (
            self.input_curvatura_manual.text().strip()
            if modo == "manual"
            else ""
        )

        return {
            "num_puntos_ed": self.input_puntos_ed.text().strip(),
            "num_puntos_di": self.input_puntos_di.text().strip(),
            "num_puntos_mc": self.input_puntos_mc.text().strip(),
            "curvatura_max_modo": modo,
            "curvatura_max_manual": curvatura_manual,
        }

    def _cargar_datos(self):
        self.input_puntos_ed.setText(str(self.datos_parametros.get("num_puntos_ed", "50")))
        self.input_puntos_di.setText(str(self.datos_parametros.get("num_puntos_di", "50")))
        self.input_puntos_mc.setText(str(self.datos_parametros.get("num_puntos_mc", "50")))

        modo = str(self.datos_parametros.get("curvatura_max_modo", "auto")).strip().lower()

        with QSignalBlocker(self.check_curvatura_auto), QSignalBlocker(self.check_curvatura_manual):
            if modo in ("manual", "fija"):
                self.check_curvatura_auto.setChecked(False)
                self.check_curvatura_manual.setChecked(True)
            else:
                self.check_curvatura_auto.setChecked(True)
                self.check_curvatura_manual.setChecked(False)

        curvatura_manual = self.datos_parametros.get("curvatura_max_manual", "") or ""
        self.input_curvatura_manual.setText(str(curvatura_manual))

        self._actualizar_estado_curvatura(validar=False)
        self.cambios_pendientes = False

    def _conectar_eventos(self):
        for campo in self.campos_a_validar:
            campo.textEdited.connect(lambda _, c=campo: self._on_campo_modificado(c))
            campo.editingFinished.connect(lambda c=campo: self._finalizar_edicion(c))
            campo.installEventFilter(self)

        self.check_curvatura_auto.toggled.connect(self._on_curvatura_toggled)
        self.check_curvatura_manual.toggled.connect(self._on_curvatura_toggled)
        self.btn_guardar.clicked.connect(self.guardar)
        self.btn_cancelar.clicked.connect(self.cancelar)

    def _on_campo_modificado(self, campo):
        self.cambios_pendientes = True
        self._validar_campo(campo, mostrar_tooltip=False)

    def _on_curvatura_toggled(self, checked):
        sender = self.sender()

        if checked:
            otro = (
                self.check_curvatura_manual
                if sender is self.check_curvatura_auto
                else self.check_curvatura_auto
            )
            with QSignalBlocker(otro):
                otro.setChecked(False)

        elif not self.check_curvatura_auto.isChecked() and not self.check_curvatura_manual.isChecked():
            with QSignalBlocker(sender):
                sender.setChecked(True)

        self._actualizar_estado_curvatura(validar=True)
        self.cambios_pendientes = True

    def _actualizar_estado_curvatura(self, validar=True):
        usar_manual = self.check_curvatura_manual.isChecked()
        self.input_curvatura_manual.setEnabled(usar_manual)

        if not usar_manual:
            self.input_curvatura_manual.clear()
            self._limpiar_error_campo(self.input_curvatura_manual)

        if validar:
            self._validar_campo(self.input_curvatura_manual, mostrar_tooltip=False)

    def _texto_entero_valido(self, campo):
        texto = campo.text().strip()

        if not texto:
            return None, "El campo no puede estar vacío."

        valor = parsear_numero(texto)

        if valor is None or abs(valor - round(valor)) > 1e-9:
            return None, "Debe ingresar un número entero."

        valor = int(round(valor))

        if valor <= 0:
            return None, "El valor debe ser mayor que cero."

        return valor, ""

    def _texto_decimal_valido(self, campo):
        if campo is self.input_curvatura_manual and not self.check_curvatura_manual.isChecked():
            return None, ""

        texto = campo.text().strip()

        if not texto:
            return None, "El campo no puede estar vacío."

        valor = parsear_numero(texto)

        if valor is None:
            return None, "Debe ingresar un número válido."

        if valor <= 0:
            return None, "El valor debe ser mayor que cero."

        return float(valor), ""

    def _validar_campo(self, campo, mostrar_tooltip=False):
        if campo in self.campos_enteros:
            _, mensaje = self._texto_entero_valido(campo)
        elif campo in self.campos_decimales:
            _, mensaje = self._texto_decimal_valido(campo)
        else:
            mensaje = ""

        invalido = bool(mensaje)
        self.campos_invalidos[campo] = invalido

        if invalido:
            self.mensajes_error[campo] = mensaje
            campo.setProperty("_validation_error_message", mensaje)
            aplicar_estado_campo(campo, True)

            if mostrar_tooltip:
                mostrar_mensaje_error_flotante(campo, self.error_label, texto=mensaje)
        else:
            self._limpiar_error_campo(campo)

        return not invalido

    def _validar_todos(self, mostrar_tooltip=False):
        ok = True
        primer_error = None

        for campo in self.campos_a_validar:
            if not self._validar_campo(campo, mostrar_tooltip=False):
                ok = False
                if primer_error is None:
                    primer_error = campo

        if not ok and primer_error is not None:
            primer_error.setFocus()
            if hasattr(primer_error, "selectAll"):
                primer_error.selectAll()
            if mostrar_tooltip:
                mostrar_mensaje_error_flotante(
                    primer_error,
                    self.error_label,
                    texto=self.mensajes_error.get(primer_error, "Formato incorrecto"),
                )

        return ok

    def _limpiar_error_campo(self, campo):
        self.campos_invalidos[campo] = False
        self.mensajes_error.pop(campo, None)
        campo.setProperty("_validation_error_message", "")
        limpiar_estado_campo(campo)

        if self.error_label.isVisible() and getattr(self.error_label, "campo_actual", None) == campo:
            self.error_label.hide()
            self.error_label.campo_actual = None

    def _finalizar_edicion(self, campo):
        if campo in self.campos_enteros:
            valor, mensaje = self._texto_entero_valido(campo)
            if not mensaje:
                campo.setText(str(valor))
        elif campo in self.campos_decimales and campo.isEnabled():
            valor, mensaje = self._texto_decimal_valido(campo)
            if not mensaje:
                campo.setText(mostrar_numero(valor))

        self._validar_campo(campo, mostrar_tooltip=False)

    def validar_datos(self):
        return self._validar_todos(mostrar_tooltip=True)

    def guardar(self):
        if not self.validar_datos():
            return False

        self.datos_parametros = self.obtener_datos()

        if callable(self.datos_guardados_callback):
            self.datos_guardados_callback(self.datos_parametros.copy())

        self.cambios_pendientes = False
        self._cerrando_por_guardar = True
        self.accept()
        return True

    def cancelar(self):
        if not self.cambios_pendientes:
            self.reject()
            return

        respuesta = self._preguntar_guardar_cambios()

        if respuesta == "guardar":
            self.guardar()
        elif respuesta == "salir":
            self.reject()

    def closeEvent(self, event):
        if self._cerrando_por_guardar or not self.cambios_pendientes:
            event.accept()
            return

        respuesta = self._preguntar_guardar_cambios()

        if respuesta == "guardar":
            if self.guardar():
                event.accept()
            else:
                event.ignore()
        elif respuesta == "salir":
            event.accept()
        else:
            event.ignore()

    def eventFilter(self, obj, event):
        if obj in self.campos_a_validar:
            if event.type() == QEvent.Enter:
                if self.campos_invalidos.get(obj, False):
                    mensaje = self.mensajes_error.get(obj) or obj.property("_validation_error_message") or "Formato incorrecto"
                    mostrar_mensaje_error_flotante(obj, self.error_label, texto=mensaje)
            elif event.type() == QEvent.Leave:
                self.error_label.hide()

        return False

    def _preguntar_guardar_cambios(self):
        mensaje = QMessageBox(self)
        mensaje.setWindowTitle("Cambios sin guardar")
        mensaje.setText("¿Desea guardar los cambios?")

        btn_guardar = mensaje.addButton("Guardar", QMessageBox.ButtonRole.AcceptRole)
        btn_salir = mensaje.addButton("Descartar", QMessageBox.ButtonRole.DestructiveRole)
        mensaje.addButton("Cancelar", QMessageBox.ButtonRole.RejectRole)

        mensaje.setDefaultButton(btn_guardar)
        mensaje.exec()

        boton = mensaje.clickedButton()

        if boton == btn_guardar:
            return "guardar"

        if boton == btn_salir:
            return "salir"

        return "cancelar"
