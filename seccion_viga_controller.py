# seccion_viga_controller.py

from PySide6.QtCore import QObject, QEvent
from PySide6.QtWidgets import QComboBox, QMessageBox
from validation_utils2 import (
    ErrorFloatingLabel,
    validar_en_tiempo_real,
    corregir_y_normalizar,
    mostrar_mensaje_error_flotante,
)

class SeccionVigaController(QObject):  # <--- Ahora hereda de QObject
    def __init__(self, ui, datos_iniciales, datos_guardados_callback=None):
        super().__init__()   # <--- Llama al init de QObject
        self.ui = ui  # instancia de Ui_ventana_principal
        self.datos_guardados_callback = datos_guardados_callback

        self.campos_a_validar = [
            self.ui.disenar_viga_base,
            self.ui.disenar_viga_altura,
            self.ui.disenar_viga_recubrimiento,
            self.ui.disenar_viga_varillas_inferior,
            self.ui.disenar_viga_diametro_inferior,
            self.ui.disenar_viga_varillas_superior,
            self.ui.disenar_viga_diametro_superior,
            self.ui.disenar_viga_diametro_transversal,
            self.ui.disenar_viga_espaciamiento,
        ]
        self.campos_invalidos = {c: False for c in self.campos_a_validar}
        self.error_label = ErrorFloatingLabel(self.ui.pg_viga)
        self._conectar_senales()
        self.llenar_campos(datos_iniciales)

    def _editor_para_campo(self, campo):
        if isinstance(campo, QComboBox) and campo.isEditable():
            return campo.lineEdit()
        return campo

    def _texto_de_campo(self, campo):
        if isinstance(campo, QComboBox):
            return campo.currentText()
        return campo.text()

    def _set_text_en_campo(self, campo, texto):
        if isinstance(campo, QComboBox):
            campo.setEditText(texto)
        else:
            campo.setText(texto)

    def _conectar_senales(self):
        try:
            self.ui.btn_calcular_viga.clicked.disconnect()
        except Exception:
            pass
        self.ui.btn_calcular_viga.clicked.connect(self.calcular)

        for campo in self.campos_a_validar:
            editor = self._editor_para_campo(campo)
            try:
                editor.textChanged.disconnect()
            except Exception:
                pass
            editor.textChanged.connect(lambda _, le=campo: self.on_modificacion(le))
            try:
                editor.editingFinished.disconnect()
            except Exception:
                pass
            editor.editingFinished.connect(lambda le=campo: self._finalizar_edicion(le))
            campo.installEventFilter(self)  # <-- ¡Ya funciona!

    def _finalizar_edicion(self, line_edit):
        corregir_y_normalizar(line_edit)

        owner = getattr(self.ui, "_owner", None)
        if owner is not None and hasattr(owner, "redibujar_viga_desde_ui"):
            owner.redibujar_viga_desde_ui()
            
    def eventFilter(self, obj, event):
        if obj in self.campos_a_validar:
            if event.type() == QEvent.Enter:
                if self.campos_invalidos.get(obj, False):
                    mostrar_mensaje_error_flotante(obj, self.error_label)
            elif event.type() == QEvent.Leave:
                self.error_label.hide()
        return False

    def llenar_campos(self, datos):
        self._set_text_en_campo(self.ui.disenar_viga_nombre, datos.get("disenar_viga_nombre", ""))
        self._set_text_en_campo(self.ui.disenar_viga_base, datos.get("disenar_viga_base", ""))
        self._set_text_en_campo(self.ui.disenar_viga_altura, datos.get("disenar_viga_altura", ""))
        self._set_text_en_campo(self.ui.disenar_viga_recubrimiento, datos.get("disenar_viga_recubrimiento", ""))
        self._set_text_en_campo(self.ui.disenar_viga_varillas_inferior, datos.get("disenar_viga_varillas_inferior", ""))
        self._set_text_en_campo(self.ui.disenar_viga_diametro_inferior, datos.get("disenar_viga_diametro_inferior", ""))
        self._set_text_en_campo(self.ui.disenar_viga_varillas_superior, datos.get("disenar_viga_varillas_superior", ""))
        self._set_text_en_campo(self.ui.disenar_viga_diametro_superior, datos.get("disenar_viga_diametro_superior", ""))
        self._set_text_en_campo(self.ui.disenar_viga_diametro_transversal, datos.get("disenar_viga_diametro_transversal", ""))
        self._set_text_en_campo(self.ui.disenar_viga_espaciamiento, datos.get("disenar_viga_espaciamiento", ""))

    def on_modificacion(self, campo):
        validar_en_tiempo_real(self._editor_para_campo(campo), self.campos_invalidos, self.error_label)

    def obtener_datos(self):
        return {
            "disenar_viga_nombre": self._texto_de_campo(self.ui.disenar_viga_nombre),
            "disenar_viga_base": self._texto_de_campo(self.ui.disenar_viga_base),
            "disenar_viga_altura": self._texto_de_campo(self.ui.disenar_viga_altura),
            "disenar_viga_recubrimiento": self._texto_de_campo(self.ui.disenar_viga_recubrimiento),
            "disenar_viga_varillas_inferior": self._texto_de_campo(self.ui.disenar_viga_varillas_inferior),
            "disenar_viga_diametro_inferior": self._texto_de_campo(self.ui.disenar_viga_diametro_inferior),
            "disenar_viga_varillas_superior": self._texto_de_campo(self.ui.disenar_viga_varillas_superior),
            "disenar_viga_diametro_superior": self._texto_de_campo(self.ui.disenar_viga_diametro_superior),
            "disenar_viga_diametro_transversal": self._texto_de_campo(self.ui.disenar_viga_diametro_transversal),
            "disenar_viga_espaciamiento": self._texto_de_campo(self.ui.disenar_viga_espaciamiento),
        }

    def validar_campos(self):
        for campo in self.campos_a_validar:
            validar_en_tiempo_real(self._editor_para_campo(campo), self.campos_invalidos, self.error_label)
            if self.campos_invalidos[campo]:
                campo.setFocus()
                QMessageBox.warning(
                    self.ui.pg_viga,
                    "Revisar el formato",
                    "Formato incorrecto\nPor favor, revisar los campos resaltados en rojo"
                )
                return False
        return True

    def calcular(self):
        if not self.validar_campos():
            return
        datos = self.obtener_datos()
        QMessageBox.information(
                    self.ui.pg_viga,
                    "Cálculo terminado",
                    "Puede continuar"
                )
        if self.datos_guardados_callback:
            self.datos_guardados_callback(datos)
