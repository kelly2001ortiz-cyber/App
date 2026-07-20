from PySide6.QtCore import QEvent, QSignalBlocker
from PySide6.QtWidgets import QDialog

from ui_definir_fibras import Ui_definir_fibras
from validation_utils2 import (
    ErrorFloatingLabel,
    aplicar_estado_campo,
    limpiar_estado_campo,
    mostrar_mensaje_error_flotante,
    parsear_numero,
)


class VentanaDefinirFibras(QDialog):
    MENSAJE_VIGA = "En vigas solo se permiten fibras no confinadas."

    def __init__(
        self,
        datos_fibras=None,
        callback=None,
        parent=None,
        tipo_seccion=None,
    ):
        super().__init__(parent)

        self.ui = Ui_definir_fibras()
        self.ui.setupUi(self)
        self.setFixedSize(self.size())

        self.datos_fibras = (datos_fibras or {}).copy()
        self.callback = callback

        self.check_confinadas = self.ui.check_fibras_confinadas
        self.check_no_confinadas = self.ui.check_fibras_no_confinadas
        self._tipo_seccion = self._resolver_tipo_seccion(tipo_seccion)

        self._configurar_validacion()
        self.cargar_datos()
        self._aplicar_regla_confinamiento()
        self.conectar_eventos()
        self._conectar_cambio_seccion_parent()
        self._validar_todos(mostrar_tooltip=False)

    def _configurar_validacion(self):
        self.error_label = ErrorFloatingLabel(self)
        self.campos_a_validar = [self.ui.fibras_x, self.ui.fibras_y]
        self.campos_invalidos = {campo: False for campo in self.campos_a_validar}
        self.mensajes_error = {}

    def _resolver_tipo_seccion(self, tipo_seccion=None):
        texto = (
            tipo_seccion
            or self._tipo_seccion_desde_parent()
            or self.datos_fibras.get("tipo_seccion", "")
            or "Columna"
        )
        return self._normalizar_tipo_seccion(texto)

    def _tipo_seccion_desde_parent(self):
        parent = self.parent()
        ui_parent = getattr(parent, "ui", None)
        combo = getattr(ui_parent, "seccion_analisis", None)

        if combo is not None and hasattr(combo, "currentText"):
            return combo.currentText()

        return ""

    @staticmethod
    def _normalizar_tipo_seccion(texto):
        texto = str(texto or "").strip().lower()
        return "viga" if texto == "viga" else "columna"

    def _es_viga(self):
        return self._tipo_seccion == "viga"

    def _conectar_cambio_seccion_parent(self):
        parent = self.parent()
        ui_parent = getattr(parent, "ui", None)
        combo = getattr(ui_parent, "seccion_analisis", None)

        if combo is None or not hasattr(combo, "currentTextChanged"):
            return

        try:
            combo.currentTextChanged.connect(self._on_tipo_seccion_cambiado)
        except Exception:
            pass

    def _on_tipo_seccion_cambiado(self, texto):
        self._tipo_seccion = self._normalizar_tipo_seccion(texto)
        self._aplicar_regla_confinamiento()

    def cargar_datos(self):
        self.ui.fibras_x.setText(str(self.datos_fibras.get("fibras_x", "10")))
        self.ui.fibras_y.setText(str(self.datos_fibras.get("fibras_y", "10")))

        confinado = bool(self.datos_fibras.get("confinado", False))
        self._set_confinamiento(confinado)

    def conectar_eventos(self):
        self.check_confinadas.toggled.connect(self.cambiar_a_confinadas)
        self.check_no_confinadas.toggled.connect(self.cambiar_a_no_confinadas)

        for campo in self.campos_a_validar:
            campo.textEdited.connect(lambda _, c=campo: self._on_campo_modificado(c))
            campo.editingFinished.connect(lambda c=campo: self._finalizar_edicion(c))
            campo.installEventFilter(self)

        self.ui.btn_ok_fibras.clicked.connect(self.guardar)
        self.ui.btn_cancelar_fibras.clicked.connect(self.reject)

    def _set_confinamiento(self, confinado):
        confinado = bool(confinado)

        with QSignalBlocker(self.check_confinadas), QSignalBlocker(self.check_no_confinadas):
            self.check_confinadas.setChecked(confinado)
            self.check_no_confinadas.setChecked(not confinado)

    def _aplicar_regla_confinamiento(self):
        if self._es_viga():
            self._set_confinamiento(False)
            self.check_confinadas.setEnabled(False)
            self.check_no_confinadas.setEnabled(True)
            self.check_confinadas.setToolTip(self.MENSAJE_VIGA)
            self.check_no_confinadas.setToolTip(self.MENSAJE_VIGA)
            return

        self.check_confinadas.setEnabled(True)
        self.check_no_confinadas.setEnabled(True)
        self.check_confinadas.setToolTip("")
        self.check_no_confinadas.setToolTip("")

        if not self.check_confinadas.isChecked() and not self.check_no_confinadas.isChecked():
            self._set_confinamiento(False)

    def cambiar_a_confinadas(self, checked):
        if self._es_viga():
            self._aplicar_regla_confinamiento()
            return

        if checked:
            self._set_confinamiento(True)
        elif not self.check_no_confinadas.isChecked():
            self._set_confinamiento(True)

    def cambiar_a_no_confinadas(self, checked):
        if checked:
            self._set_confinamiento(False)
        elif not self.check_confinadas.isChecked():
            self._set_confinamiento(False)

    def _on_campo_modificado(self, campo):
        self._validar_campo(campo, mostrar_tooltip=False)

    def _leer_entero_positivo(self, campo):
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

    def _validar_campo(self, campo, mostrar_tooltip=False):
        _, mensaje = self._leer_entero_positivo(campo)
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
        valor, mensaje = self._leer_entero_positivo(campo)

        if not mensaje:
            campo.setText(str(valor))

        self._validar_campo(campo, mostrar_tooltip=False)

    def guardar(self):
        if not self._validar_todos(mostrar_tooltip=True):
            return

        fibras_x, _ = self._leer_entero_positivo(self.ui.fibras_x)
        fibras_y, _ = self._leer_entero_positivo(self.ui.fibras_y)
        confinado = False if self._es_viga() else self.check_confinadas.isChecked()

        self.datos_fibras = {
            "fibras_x": str(fibras_x),
            "fibras_y": str(fibras_y),
            "confinado": bool(confinado),
        }

        if callable(self.callback):
            self.callback(self.datos_fibras)

        self.accept()

    def eventFilter(self, obj, event):
        if obj in self.campos_a_validar:
            if event.type() == QEvent.Enter:
                if self.campos_invalidos.get(obj, False):
                    mensaje = self.mensajes_error.get(obj) or obj.property("_validation_error_message") or "Formato incorrecto"
                    mostrar_mensaje_error_flotante(obj, self.error_label, texto=mensaje)
            elif event.type() == QEvent.Leave:
                self.error_label.hide()

        return False
