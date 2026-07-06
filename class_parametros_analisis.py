from PySide6.QtWidgets import QDialog, QMessageBox

from ui_parametros_analisis import Ui_parametros_analisis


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

        # Callback opcional asignado desde el main.
        # Se ejecuta al presionar Guardar para actualizar la base central.
        self.datos_guardados_callback = None

        self._crear_alias_widgets()
        self._cargar_datos()
        self._conectar_eventos()

    # ------------------------------------------------------------------
    # ALIAS
    # ------------------------------------------------------------------
    def _crear_alias_widgets(self):
        self.input_puntos_ed = self.ui.input_puntos_ed
        self.input_puntos_di = self.ui.input_puntos_di
        self.input_puntos_mc = self.ui.input_puntos_mc

        self.check_curvatura_auto = self.ui.check_curvatura_auto
        self.check_curvatura_manual = self.ui.check_curvatura_manual

        # Alias para compatibilidad con versiones anteriores que usaban radios.
        self.radio_curvatura_auto = self.check_curvatura_auto
        self.radio_curvatura_manual = self.check_curvatura_manual

        self.input_curvatura_manual = self.ui.input_curvatura_manual
        self.btn_guardar = self.ui.btn_guardar
        self.btn_cancelar = self.ui.btn_cancelar

    # ------------------------------------------------------------------
    # DATOS
    # ------------------------------------------------------------------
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
        self.input_puntos_ed.setText(
            str(self.datos_parametros.get("num_puntos_ed", "50"))
        )
        self.input_puntos_di.setText(
            str(self.datos_parametros.get("num_puntos_di", "50"))
        )
        self.input_puntos_mc.setText(
            str(self.datos_parametros.get("num_puntos_mc", "50"))
        )

        modo = str(
            self.datos_parametros.get("curvatura_max_modo", "auto")
        ).strip().lower()

        if modo in ("manual", "fija"):
            self.check_curvatura_manual.setChecked(True)
        else:
            self.check_curvatura_auto.setChecked(True)

        curvatura_manual = self.datos_parametros.get("curvatura_max_manual", "") or ""
        self.input_curvatura_manual.setText(str(curvatura_manual))

        self._actualizar_estado_curvatura()
        self.cambios_pendientes = False

    def _conectar_eventos(self):
        for campo in (
            self.input_puntos_ed,
            self.input_puntos_di,
            self.input_puntos_mc,
            self.input_curvatura_manual,
        ):
            campo.textEdited.connect(self._marcar_modificado)

        self.check_curvatura_auto.toggled.connect(self._on_curvatura_toggled)
        self.check_curvatura_manual.toggled.connect(self._on_curvatura_toggled)

        self.btn_guardar.clicked.connect(self.guardar)
        self.btn_cancelar.clicked.connect(self.cancelar)

    # ------------------------------------------------------------------
    # VALIDACIÓN Y ESTADO
    # ------------------------------------------------------------------
    def _marcar_modificado(self, *args):
        self.cambios_pendientes = True

    def _on_curvatura_toggled(self, *args):
        if not self.check_curvatura_auto.isChecked() and not self.check_curvatura_manual.isChecked():
            self.check_curvatura_auto.setChecked(True)

        self._actualizar_estado_curvatura()
        self._marcar_modificado()

    def _actualizar_estado_curvatura(self):
        usar_manual = self.check_curvatura_manual.isChecked()
        self.input_curvatura_manual.setEnabled(usar_manual)

        if not usar_manual:
            self.input_curvatura_manual.clear()

    def _texto_a_float(self, texto):
        texto = str(texto).strip().replace(",", ".")

        if texto == "":
            return None

        try:
            return float(texto)
        except ValueError:
            return None

    def _validar_entero_positivo(self, campo, nombre):
        texto = campo.text().strip()

        if texto == "":
            QMessageBox.warning(
                self,
                "Campo incompleto",
                f"Debe ingresar el valor de:\n{nombre}",
            )
            campo.setFocus()
            return False

        try:
            valor = int(texto)
        except ValueError:
            QMessageBox.warning(
                self,
                "Valor inválido",
                f"El valor de {nombre} debe ser un número entero.",
            )
            campo.setFocus()
            return False

        if valor <= 0:
            QMessageBox.warning(
                self,
                "Valor inválido",
                f"El valor de {nombre} debe ser mayor que cero.",
            )
            campo.setFocus()
            return False

        return True

    def validar_datos(self):
        validaciones = (
            (
                self.input_puntos_ed,
                "número de puntos para esfuerzo-deformación",
            ),
            (
                self.input_puntos_di,
                "número de puntos para diagrama de interacción",
            ),
            (
                self.input_puntos_mc,
                "número de puntos para momento-curvatura",
            ),
        )

        for campo, nombre in validaciones:
            if not self._validar_entero_positivo(campo, nombre):
                return False

        if self.check_curvatura_manual.isChecked():
            valor = self._texto_a_float(self.input_curvatura_manual.text())

            if valor is None or valor <= 0:
                QMessageBox.warning(
                    self,
                    "Curvatura inválida",
                    "La curvatura máxima manual debe ser un número mayor que cero.",
                )
                self.input_curvatura_manual.setFocus()
                return False

        return True

    # ------------------------------------------------------------------
    # GUARDAR / CANCELAR / CIERRE
    # ------------------------------------------------------------------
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

    def _preguntar_guardar_cambios(self):
        mensaje = QMessageBox(self)
        mensaje.setWindowTitle("Cambios sin guardar")
        mensaje.setText(
            "Se modificaron los parámetros de análisis.\n"
            "¿Desea guardar los cambios antes de salir?"
        )

        btn_guardar = mensaje.addButton(
            "Guardar",
            QMessageBox.ButtonRole.AcceptRole,
        )
        btn_salir = mensaje.addButton(
            "Salir sin guardar",
            QMessageBox.ButtonRole.DestructiveRole,
        )
        mensaje.addButton(
            "Cancelar",
            QMessageBox.ButtonRole.RejectRole,
        )

        mensaje.setDefaultButton(btn_guardar)
        mensaje.exec()

        boton = mensaje.clickedButton()

        if boton == btn_guardar:
            return "guardar"

        if boton == btn_salir:
            return "salir"

        return "cancelar"
