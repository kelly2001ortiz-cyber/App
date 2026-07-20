from PySide6.QtCore import QCoreApplication, QMetaObject, QSize, Qt
from pathlib import Path
from PySide6.QtGui import QFont, QIntValidator, QIcon
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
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


class Ui_definir_fibras(object):
    CAMPO_ANCHO = 115
    ALTO_CAMPO = 24
    BOTON_ANCHO = 95
    BOTON_ALTO = 28

    def setupUi(self, definir_fibras):
        if not definir_fibras.objectName():
            definir_fibras.setObjectName("definir_fibras")

        ruta_icono = Path(__file__).resolve().parent / "New folder" / "definir_fibras.png"
        definir_fibras.setWindowIcon(QIcon(str(ruta_icono)))

        definir_fibras.resize(430, 260)
        definir_fibras.setMinimumSize(QSize(430, 260))
        definir_fibras.setMaximumSize(QSize(430, 260))
        definir_fibras.setModal(True)

        self.layout_principal = QVBoxLayout(definir_fibras)
        self.layout_principal.setObjectName("layout_principal")
        self.layout_principal.setContentsMargins(14, 14, 14, 14)
        self.layout_principal.setSpacing(10)

        self.grupo_informacion_general = self._crear_card(
            definir_fibras,
            "Distribución de fibras",
            "grupo_informacion_general",
        )
        self.layout_principal.addWidget(self.grupo_informacion_general)

        self._crear_campos_fibras()
        self._crear_checks_fibras()
        self._crear_botones(definir_fibras)

        self.retranslateUi(definir_fibras)
        QMetaObject.connectSlotsByName(definir_fibras)

    # ------------------------------------------------------------------
    # UI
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

    def _crear_campos_fibras(self):
        self.layout_campos = QGridLayout(self.grupo_informacion_general.contenido)
        self.layout_campos.setObjectName("layout_campos")
        self.layout_campos.setContentsMargins(22, 14, 22, 8)
        self.layout_campos.setHorizontalSpacing(12)
        self.layout_campos.setVerticalSpacing(10)
        self.layout_campos.setColumnStretch(0, 1)
        self.layout_campos.setColumnStretch(1, 0)

        self.lbl_fibras_x = QLabel(self.grupo_informacion_general.contenido)
        self.lbl_fibras_x.setObjectName("lbl_fibras_x")
        self.lbl_fibras_x.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        self.lbl_fibras_y = QLabel(self.grupo_informacion_general.contenido)
        self.lbl_fibras_y.setObjectName("lbl_fibras_y")
        self.lbl_fibras_y.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        self.fibras_x = self._line_edit("fibras_x", self.grupo_informacion_general.contenido)
        self.fibras_y = self._line_edit("fibras_y", self.grupo_informacion_general.contenido)

        self.layout_campos.addWidget(self.lbl_fibras_x, 0, 0)
        self.layout_campos.addWidget(self.fibras_x, 0, 1)
        self.layout_campos.addWidget(self.lbl_fibras_y, 1, 0)
        self.layout_campos.addWidget(self.fibras_y, 1, 1)

    def _crear_checks_fibras(self):
        self.layout_checks = QVBoxLayout()
        self.layout_checks.setObjectName("layout_checks")
        self.layout_checks.setContentsMargins(22, 8, 22, 16)
        self.layout_checks.setSpacing(8)

        self.check_fibras_confinadas = QCheckBox(self.grupo_informacion_general.contenido)
        self.check_fibras_confinadas.setObjectName("check_fibras_confinadas")

        self.check_fibras_no_confinadas = QCheckBox(self.grupo_informacion_general.contenido)
        self.check_fibras_no_confinadas.setObjectName("check_fibras_no_confinadas")
        self.check_fibras_no_confinadas.setChecked(True)

        self.layout_checks.addWidget(self.check_fibras_confinadas)
        self.layout_checks.addWidget(self.check_fibras_no_confinadas)
        self.layout_campos.addLayout(self.layout_checks, 2, 0, 1, 2)

    def _crear_botones(self, parent):
        self.btn_ok_fibras = QPushButton(parent)
        self.btn_ok_fibras.setObjectName("btn_ok_fibras")
        self.btn_ok_fibras.setFixedSize(self.BOTON_ANCHO, self.BOTON_ALTO)

        self.btn_cancelar_fibras = QPushButton(parent)
        self.btn_cancelar_fibras.setObjectName("btn_cancelar_fibras")
        self.btn_cancelar_fibras.setFixedSize(self.BOTON_ANCHO, self.BOTON_ALTO)

        self.layout_botones = QHBoxLayout()
        self.layout_botones.setObjectName("layout_botones")
        self.layout_botones.setContentsMargins(0, 0, 0, 0)
        self.layout_botones.setSpacing(10)
        self.layout_botones.addStretch(1)
        self.layout_botones.addWidget(self.btn_ok_fibras)
        self.layout_botones.addWidget(self.btn_cancelar_fibras)

        self.layout_principal.addLayout(self.layout_botones)

    def _line_edit(self, object_name, parent):
        campo = QLineEdit(parent)
        campo.setObjectName(object_name)
        campo.setMinimumWidth(self.CAMPO_ANCHO)
        campo.setMaximumWidth(self.CAMPO_ANCHO)
        campo.setMinimumHeight(self.ALTO_CAMPO)
        campo.setMaximumHeight(self.ALTO_CAMPO)
        campo.setAlignment(Qt.AlignCenter)
        campo.setValidator(QIntValidator(1, 9999, campo))
        return campo

    # ------------------------------------------------------------------
    # TEXTOS
    # ------------------------------------------------------------------
    def retranslateUi(self, definir_fibras):
        definir_fibras.setWindowTitle(
            QCoreApplication.translate(
                "definir_fibras",
                "Definir Capas de Fibras",
                None,
            )
        )

        self.grupo_informacion_general.titulo.setText(
            QCoreApplication.translate(
                "definir_fibras",
                "Distribución de fibras",
                None,
            )
        )

        self.lbl_fibras_x.setText(
            QCoreApplication.translate(
                "definir_fibras",
                "Número de fibras en dirección X",
                None,
            )
        )

        self.lbl_fibras_y.setText(
            QCoreApplication.translate(
                "definir_fibras",
                "Número de fibras en dirección Y",
                None,
            )
        )

        self.check_fibras_confinadas.setText(
            QCoreApplication.translate(
                "definir_fibras",
                "Dibujar fibras confinadas",
                None,
            )
        )

        self.check_fibras_no_confinadas.setText(
            QCoreApplication.translate(
                "definir_fibras",
                "Dibujar fibras no confinadas",
                None,
            )
        )

        self.btn_ok_fibras.setText(
            QCoreApplication.translate(
                "definir_fibras",
                "OK",
                None,
            )
        )

        self.btn_cancelar_fibras.setText(
            QCoreApplication.translate(
                "definir_fibras",
                "Cancelar",
                None,
            )
        )
