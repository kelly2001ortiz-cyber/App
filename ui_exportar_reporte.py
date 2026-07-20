from PySide6.QtCore import QCoreApplication, QMetaObject, QSize, Qt
from PySide6.QtGui import QFont, QIcon
from PySide6.QtWidgets import (
    QComboBox,
    QDialogButtonBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)


class Ui_exportar_reporte(object):
    """UI de la ventana Exportar reporte.

    Esta clase solo construye la interfaz. La lógica de carga, validación y
    exportación se mantiene en class_exportar_reporte.py.
    """

    ANCHO_VENTANA = 500
    ALTO_VENTANA = 310
    CAMPO_ALTO = 28
    BOTON_ALTO = 28
    BOTON_ANCHO = 95
    BOTON_EXAMINAR_ANCHO = 110

    def setupUi(self, exportar_reporte):
        if not exportar_reporte.objectName():
            exportar_reporte.setObjectName("exportar_reporte")

        exportar_reporte.resize(self.ANCHO_VENTANA, self.ALTO_VENTANA)
        exportar_reporte.setMinimumSize(QSize(self.ANCHO_VENTANA, self.ALTO_VENTANA))
        exportar_reporte.setMaximumSize(QSize(self.ANCHO_VENTANA, self.ALTO_VENTANA))
        
        exportar_reporte.setModal(True)
        exportar_reporte.setWindowIcon(QIcon("New folder/exportar_reporte_pdf_alt.png"))

        self.layout_principal = QVBoxLayout(exportar_reporte)
        self.layout_principal.setObjectName("layout_principal")
        self.layout_principal.setContentsMargins(14, 14, 14, 14)
        self.layout_principal.setSpacing(10)

        self._crear_encabezado(exportar_reporte)
        self._crear_modelo(exportar_reporte)
        self._crear_informacion(exportar_reporte)
        self._crear_botones(exportar_reporte)

        self.retranslateUi(exportar_reporte)

        QMetaObject.connectSlotsByName(exportar_reporte)

    # ------------------------------------------------------------------
    # SECCIONES
    # ------------------------------------------------------------------
    def _crear_encabezado(self, parent):
        self.frame_encabezado = QFrame(parent)
        self.frame_encabezado.setObjectName("frame_encabezado")
        self.frame_encabezado.setFrameShape(QFrame.NoFrame)

        layout = QVBoxLayout(self.frame_encabezado)
        layout.setContentsMargins(4, 0, 4, 0)
        layout.setSpacing(4)

        self.lbl_titulo = QLabel(self.frame_encabezado)
        self.lbl_titulo.setObjectName("lbl_titulo")
        self.lbl_titulo.hide()

        self.lbl_descripcion = QLabel(self.frame_encabezado)
        self.lbl_descripcion.setObjectName("lbl_descripcion")
        self.lbl_descripcion.setWordWrap(True)
        self.lbl_descripcion.setMinimumHeight(34)

        layout.addWidget(self.lbl_descripcion)

        self.layout_principal.addWidget(self.frame_encabezado)

    def _crear_modelo(self, parent):
        self.card_modelo = self._crear_card(
            parent,
            "Modelo de análisis",
            "card_modelo",
        )
        self.layout_principal.addWidget(self.card_modelo)

        grid = self._form_layout(self.card_modelo.contenido)

        self.lbl_modelo = QLabel(self.card_modelo.contenido)
        self.lbl_modelo.setObjectName("lbl_modelo")

        self.combo_modelo = QComboBox(self.card_modelo.contenido)
        self.combo_modelo.setObjectName("combo_modelo")
        self.combo_modelo.setMinimumHeight(self.CAMPO_ALTO)

        self._add_form_row(grid, 0, self.lbl_modelo, self.combo_modelo)

    def _crear_informacion(self, parent):
        self.card_info = self._crear_card(
            parent,
            "Información general",
            "card_info",
        )
        self.layout_principal.addWidget(self.card_info)

        grid = self._form_layout(self.card_info.contenido)

        self.lbl_nombre = QLabel(self.card_info.contenido)
        self.lbl_nombre.setObjectName("lbl_nombre")

        self.txt_nombre = QLineEdit(self.card_info.contenido)
        self.txt_nombre.setObjectName("txt_nombre")
        self.txt_nombre.setMinimumHeight(self.CAMPO_ALTO)

        self.lbl_ubicacion = QLabel(self.card_info.contenido)
        self.lbl_ubicacion.setObjectName("lbl_ubicacion")

        self.txt_ubicacion = QLineEdit(self.card_info.contenido)
        self.txt_ubicacion.setObjectName("txt_ubicacion")
        self.txt_ubicacion.setMinimumHeight(self.CAMPO_ALTO)

        self.btn_examinar = QPushButton(self.card_info.contenido)
        self.btn_examinar.setObjectName("btn_examinar")
        self.btn_examinar.setMinimumHeight(self.BOTON_ALTO)
        self.btn_examinar.setMinimumWidth(self.BOTON_EXAMINAR_ANCHO)

        fila_ubicacion = QHBoxLayout()
        fila_ubicacion.setContentsMargins(0, 0, 0, 0)
        fila_ubicacion.setSpacing(8)
        fila_ubicacion.addWidget(self.txt_ubicacion, 1)
        fila_ubicacion.addWidget(self.btn_examinar)

        self._add_form_row(grid, 0, self.lbl_nombre, self.txt_nombre)
        self._add_form_row(grid, 1, self.lbl_ubicacion, fila_ubicacion)

    def _crear_botones(self, parent):
        self.botones = QDialogButtonBox(parent)
        self.botones.setObjectName("botones")

        self.btn_exportar = self.botones.addButton(
            "",
            QDialogButtonBox.ButtonRole.AcceptRole,
        )
        self.btn_exportar.setObjectName("btn_exportar")
        self.btn_exportar.setMinimumWidth(self.BOTON_ANCHO)
        self.btn_exportar.setMinimumHeight(self.BOTON_ALTO)

        self.btn_cancelar = self.botones.addButton(
            "",
            QDialogButtonBox.ButtonRole.RejectRole,
        )
        self.btn_cancelar.setObjectName("btn_cancelar")
        self.btn_cancelar.setMinimumWidth(self.BOTON_ANCHO)
        self.btn_cancelar.setMinimumHeight(self.BOTON_ALTO)

        self.layout_botones = QHBoxLayout()
        self.layout_botones.setObjectName("layout_botones")
        self.layout_botones.setContentsMargins(0, 0, 0, 0)
        self.layout_botones.setSpacing(10)
        self.layout_botones.addStretch(1)
        self.layout_botones.addWidget(self.botones)

        self.layout_principal.addLayout(self.layout_botones)

    # ------------------------------------------------------------------
    # HELPERS
    # ------------------------------------------------------------------
    def _crear_card(self, parent, titulo, object_name):
        frame = QFrame(parent)
        frame.setObjectName(object_name)
        frame.setFrameShape(QFrame.StyledPanel)
        frame.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)

        layout = QVBoxLayout(frame)
        layout.setObjectName(f"layout_{object_name}")
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        label_titulo = QLabel(titulo, frame)
        label_titulo.setObjectName(f"titulo_{object_name}")
        font = QFont()
        font.setBold(True)
        label_titulo.setFont(font)
        label_titulo.setMinimumHeight(26)
        label_titulo.setMaximumHeight(26)
        label_titulo.setContentsMargins(10, 0, 10, 0)
        layout.addWidget(label_titulo)

        contenido = QWidget(frame)
        contenido.setObjectName(f"contenido_{object_name}")
        contenido.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        layout.addWidget(contenido)

        frame.contenido = contenido
        frame.titulo = label_titulo
        return frame

    def _form_layout(self, parent):
        grid = QGridLayout(parent)
        grid.setContentsMargins(22, 14, 22, 14)
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(10)
        grid.setColumnStretch(0, 0)
        grid.setColumnStretch(1, 1)
        return grid

    def _add_form_row(self, grid, row, label, field):
        label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        label.setMinimumHeight(self.CAMPO_ALTO)
        label.setMinimumWidth(125)

        if hasattr(field, "setMinimumHeight"):
            field.setMinimumHeight(self.CAMPO_ALTO)
            grid.addWidget(label, row, 0)
            grid.addWidget(field, row, 1)
        else:
            grid.addWidget(label, row, 0)
            grid.addLayout(field, row, 1)

    # ------------------------------------------------------------------
    # TEXTOS
    # ------------------------------------------------------------------
    def retranslateUi(self, exportar_reporte):
        exportar_reporte.setWindowTitle(
            QCoreApplication.translate(
                "exportar_reporte",
                "Exportar reporte",
                None,
            )
        )

        self.lbl_titulo.setText(
            QCoreApplication.translate(
                "exportar_reporte",
                "Exportar reporte",
                None,
            )
        )

        self.lbl_descripcion.setText(
            QCoreApplication.translate(
                "exportar_reporte",
                "Seleccione el modelo de análisis y la ubicación donde desea guardar el reporte PDF.",
                None,
            )
        )

        self.card_modelo.titulo.setText(
            QCoreApplication.translate(
                "exportar_reporte",
                "Modelo de análisis",
                None,
            )
        )

        self.card_info.titulo.setText(
            QCoreApplication.translate(
                "exportar_reporte",
                "Información general",
                None,
            )
        )

        self.lbl_modelo.setText(
            QCoreApplication.translate(
                "exportar_reporte",
                "Modelo M-C",
                None,
            )
        )

        self.lbl_nombre.setText(
            QCoreApplication.translate(
                "exportar_reporte",
                "Nombre del archivo",
                None,
            )
        )

        self.lbl_ubicacion.setText(
            QCoreApplication.translate(
                "exportar_reporte",
                "Ubicación",
                None,
            )
        )

        self.txt_nombre.setPlaceholderText(
            QCoreApplication.translate(
                "exportar_reporte",
                "Nombre del archivo",
                None,
            )
        )

        self.txt_ubicacion.setPlaceholderText(
            QCoreApplication.translate(
                "exportar_reporte",
                "Ubicación del reporte",
                None,
            )
        )

        self.btn_examinar.setText(
            QCoreApplication.translate(
                "exportar_reporte",
                "Examinar...",
                None,
            )
        )

        self.btn_exportar.setText(
            QCoreApplication.translate(
                "exportar_reporte",
                "Exportar",
                None,
            )
        )

        self.btn_cancelar.setText(
            QCoreApplication.translate(
                "exportar_reporte",
                "Cancelar",
                None,
            )
        )
