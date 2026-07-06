from PySide6.QtWidgets import QDialog, QMessageBox

from ui_definir_fibras import Ui_definir_fibras


class VentanaDefinirFibras(QDialog):
    def __init__(self, datos_fibras=None, callback=None, parent=None):
        super().__init__(parent)

        self.ui = Ui_definir_fibras()
        self.ui.setupUi(self)
        self.setFixedSize(self.size())

        self.datos_fibras = (datos_fibras or {}).copy()

        self.callback = callback

        self.check_confinadas = self._obtener_widget(
            "check_fibras_confinadas",
            "checkBox",
        )

        self.check_no_confinadas = self._obtener_widget(
            "check_fibras_no_confinadas",
            "checkBox_2",
        )

        self.cargar_datos()
        self.conectar_eventos()

    def _obtener_widget(self, nombre_nuevo, nombre_antiguo):
        widget = getattr(self.ui, nombre_nuevo, None)

        if widget is None:
            widget = getattr(self.ui, nombre_antiguo, None)

        if widget is None:
            raise AttributeError(
                f"No se encontró el widget '{nombre_nuevo}' ni '{nombre_antiguo}' en ui_definir_fibras."
            )

        return widget

    def cargar_datos(self):
        self.ui.fibras_x.setText(
            str(self.datos_fibras.get("fibras_x", "10"))
        )

        self.ui.fibras_y.setText(
            str(self.datos_fibras.get("fibras_y", "10"))
        )

        confinado = bool(self.datos_fibras.get("confinado", False))

        self.check_confinadas.blockSignals(True)
        self.check_no_confinadas.blockSignals(True)

        self.check_confinadas.setChecked(confinado)
        self.check_no_confinadas.setChecked(not confinado)

        self.check_confinadas.blockSignals(False)
        self.check_no_confinadas.blockSignals(False)

    def conectar_eventos(self):
        self.check_confinadas.toggled.connect(self.cambiar_a_confinadas)
        self.check_no_confinadas.toggled.connect(self.cambiar_a_no_confinadas)

        self.ui.btn_ok_fibras.clicked.connect(self.guardar)
        self.ui.btn_cancelar_fibras.clicked.connect(self.reject)

    def cambiar_a_confinadas(self, checked):
        if checked:
            self.check_no_confinadas.blockSignals(True)
            self.check_no_confinadas.setChecked(False)
            self.check_no_confinadas.blockSignals(False)

        elif not self.check_no_confinadas.isChecked():
            self.check_confinadas.blockSignals(True)
            self.check_confinadas.setChecked(True)
            self.check_confinadas.blockSignals(False)

    def cambiar_a_no_confinadas(self, checked):
        if checked:
            self.check_confinadas.blockSignals(True)
            self.check_confinadas.setChecked(False)
            self.check_confinadas.blockSignals(False)

        elif not self.check_confinadas.isChecked():
            self.check_no_confinadas.blockSignals(True)
            self.check_no_confinadas.setChecked(True)
            self.check_no_confinadas.blockSignals(False)

    def guardar(self):
        fibras_x = self.ui.fibras_x.text().strip()
        fibras_y = self.ui.fibras_y.text().strip()

        if not fibras_x or not fibras_y:
            QMessageBox.warning(
                self,
                "Datos incompletos",
                "Debes ingresar el número de fibras en X y en Y.",
            )
            return

        try:
            fibras_x_int = int(fibras_x)
            fibras_y_int = int(fibras_y)

        except ValueError:
            QMessageBox.warning(
                self,
                "Datos inválidos",
                "El número de fibras debe ser un valor entero.",
            )
            return

        if fibras_x_int <= 0 or fibras_y_int <= 0:
            QMessageBox.warning(
                self,
                "Datos inválidos",
                "El número de fibras debe ser mayor que cero.",
            )
            return

        self.datos_fibras = {
            "fibras_x": str(fibras_x_int),
            "fibras_y": str(fibras_y_int),
            "confinado": self.check_confinadas.isChecked(),
        }

        self.accept()