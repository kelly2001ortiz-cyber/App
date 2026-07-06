from PySide6.QtCore import QCoreApplication, QMetaObject, QSize, Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QCheckBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)


class CardFrame(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.titulo = None
        self.contenido = None

    def setTitle(self, texto):
        if self.titulo is not None:
            self.titulo.setText(texto)

    def title(self):
        return self.titulo.text() if self.titulo is not None else ""


class Ui_mostrar_MC(object):
    def setupUi(self, mostrar_MC):
        if not mostrar_MC.objectName():
            mostrar_MC.setObjectName("mostrar_MC")

        mostrar_MC.resize(1000, 500)
        mostrar_MC.setMinimumSize(QSize(1000, 500))
        mostrar_MC.setMaximumSize(QSize(1000, 500))

        size_policy = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        mostrar_MC.setSizePolicy(size_policy)

        self.ancho_panel_izquierdo = 350
        self.alto_grupo_modelos = 210
        self.alto_grupo_seccion = 245
        self.ancho_boton_tabla = 120
        self.ancho_boton_parametros = 190
        self.alto_boton = 26
        self.tamano_seccion = 210

        self.layout_principal = QHBoxLayout(mostrar_MC)
        self.layout_principal.setObjectName("layout_principal")
        self.layout_principal.setContentsMargins(12, 12, 12, 12)
        self.layout_principal.setSpacing(14)

        self.panel_izquierdo = QWidget(mostrar_MC)
        self.panel_izquierdo.setObjectName("panel_izquierdo")
        self.panel_izquierdo.setFixedWidth(self.ancho_panel_izquierdo)

        self.layout_panel_izquierdo = QVBoxLayout(self.panel_izquierdo)
        self.layout_panel_izquierdo.setObjectName("layout_panel_izquierdo")
        self.layout_panel_izquierdo.setContentsMargins(0, 0, 0, 0)
        self.layout_panel_izquierdo.setSpacing(10)

        # ==========================================================
        # TARJETA: MODELOS IDEALIZADOS
        # ==========================================================
        self.groupBox_16 = self._crear_card(
            self.panel_izquierdo,
            "Modelos Idealizados",
            "groupBox_16",
            fixed_height=self.alto_grupo_modelos,
        )
        self.groupBox_16.setEnabled(True)

        self.layout_modelos = QVBoxLayout(self.groupBox_16.contenido)
        self.layout_modelos.setObjectName("layout_modelos")
        self.layout_modelos.setContentsMargins(12, 12, 12, 10)
        self.layout_modelos.setSpacing(6)

        self.lbl_nombre_material = QLabel(self.groupBox_16.contenido)
        self.lbl_nombre_material.setObjectName("lbl_nombre_material")

        self.checkBox = QCheckBox(self.groupBox_16.contenido)
        self.checkBox.setObjectName("checkBox")
        self.checkBox.setEnabled(False)
        self.checkBox.setCheckable(True)
        self.checkBox.setChecked(True)
        self.checkBox.setTristate(False)

        self.label_2 = QLabel(self.groupBox_16.contenido)
        self.label_2.setObjectName("label_2")

        self.checkBox_2 = QCheckBox(self.groupBox_16.contenido)
        self.checkBox_2.setObjectName("checkBox_2")
        self.checkBox_4 = QCheckBox(self.groupBox_16.contenido)
        self.checkBox_4.setObjectName("checkBox_4")
        self.checkBox_3 = QCheckBox(self.groupBox_16.contenido)
        self.checkBox_3.setObjectName("checkBox_3")

        self.layout_modelos.addWidget(self.lbl_nombre_material)
        self.layout_modelos.addWidget(self.checkBox, alignment=Qt.AlignmentFlag.AlignLeft)
        self.layout_modelos.addSpacing(4)
        self.layout_modelos.addWidget(self.label_2)
        self.layout_modelos.addWidget(self.checkBox_2, alignment=Qt.AlignmentFlag.AlignLeft)
        self.layout_modelos.addWidget(self.checkBox_4, alignment=Qt.AlignmentFlag.AlignLeft)
        self.layout_modelos.addWidget(self.checkBox_3, alignment=Qt.AlignmentFlag.AlignLeft)
        self.layout_modelos.addStretch()

        self.layout_botones = QHBoxLayout()
        self.layout_botones.setObjectName("layout_botones")
        self.layout_botones.setContentsMargins(0, 0, 0, 0)
        self.layout_botones.setSpacing(10)

        self.btn_mostrar_tablaMC = QPushButton(self.groupBox_16.contenido)
        self.btn_mostrar_tablaMC.setObjectName("btn_mostrar_tablaMC")
        self.btn_mostrar_tablaMC.setFixedSize(self.ancho_boton_tabla, self.alto_boton)

        self.btn_mostrar_parmetros = QPushButton(self.groupBox_16.contenido)
        self.btn_mostrar_parmetros.setObjectName("btn_mostrar_parmetros")
        self.btn_mostrar_parmetros.setFixedSize(self.ancho_boton_parametros, self.alto_boton)

        self.layout_botones.addWidget(self.btn_mostrar_tablaMC)
        self.layout_botones.addStretch()
        self.layout_botones.addWidget(self.btn_mostrar_parmetros)
        self.layout_modelos.addLayout(self.layout_botones)

        self.layout_panel_izquierdo.addWidget(self.groupBox_16)

        # ==========================================================
        # TARJETA: SECCIÓN
        # ==========================================================
        self.groupBox_17 = self._crear_card(
            self.panel_izquierdo,
            "Sección",
            "groupBox_17",
            fixed_height=self.alto_grupo_seccion,
        )

        self.layout_seccion = QVBoxLayout(self.groupBox_17.contenido)
        self.layout_seccion.setObjectName("layout_seccion")
        self.layout_seccion.setContentsMargins(10, 10, 10, 10)
        self.layout_seccion.setSpacing(0)

        self.cuadricula_seccionMC = QWidget(self.groupBox_17.contenido)
        self.cuadricula_seccionMC.setObjectName("cuadricula_seccionMC")
        self.cuadricula_seccionMC.setFixedSize(self.tamano_seccion, self.tamano_seccion)
        self.layout_seccion.addWidget(
            self.cuadricula_seccionMC,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )

        self.layout_panel_izquierdo.addWidget(self.groupBox_17)
        self.layout_panel_izquierdo.addStretch()
        self.layout_principal.addWidget(self.panel_izquierdo)

        # ==========================================================
        # PANEL DERECHO: GRÁFICO MOMENTO-CURVATURA
        # ==========================================================
        self.panel_derecho = QWidget(mostrar_MC)
        self.panel_derecho.setObjectName("panel_derecho")

        self.layout_panel_derecho = QVBoxLayout(self.panel_derecho)
        self.layout_panel_derecho.setObjectName("layout_panel_derecho")
        self.layout_panel_derecho.setContentsMargins(0, 0, 0, 0)
        self.layout_panel_derecho.setSpacing(0)

        self.frame_grafica_MC = QFrame(self.panel_derecho)
        self.frame_grafica_MC.setObjectName("frame_grafica_MC")
        self.frame_grafica_MC.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame_grafica_MC.setMinimumSize(QSize(610, 430))
        self.frame_grafica_MC.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        self.layout_frame_grafica_MC = QVBoxLayout(self.frame_grafica_MC)
        self.layout_frame_grafica_MC.setObjectName("layout_frame_grafica_MC")
        self.layout_frame_grafica_MC.setContentsMargins(8, 8, 8, 8)
        self.layout_frame_grafica_MC.setSpacing(0)

        self.cuadricula_MC = QWidget(self.frame_grafica_MC)
        self.cuadricula_MC.setObjectName("cuadricula_MC")
        self.cuadricula_MC.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )
        self.layout_frame_grafica_MC.addWidget(self.cuadricula_MC, 1)
        self.layout_panel_derecho.addWidget(self.frame_grafica_MC, 1)
        self.layout_principal.addWidget(self.panel_derecho, 1)

        self.retranslateUi(mostrar_MC)
        QMetaObject.connectSlotsByName(mostrar_MC)

    def _crear_card(self, parent, titulo, object_name, fixed_height=None):
        frame = CardFrame(parent)
        frame.setObjectName(object_name)
        frame.setFrameShape(QFrame.Shape.StyledPanel)
        frame.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        if fixed_height is not None:
            frame.setFixedHeight(fixed_height)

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
        contenido.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        layout.addWidget(contenido)

        frame.contenido = contenido
        frame.titulo = label_titulo
        return frame

    def retranslateUi(self, mostrar_MC):
        mostrar_MC.setWindowTitle(
            QCoreApplication.translate("mostrar_MC", "Diagrama Momento - Curvatura", None)
        )
        self.groupBox_16.titulo.setText(
            QCoreApplication.translate("mostrar_MC", "Modelos Idealizados", None)
        )
        self.lbl_nombre_material.setText(
            QCoreApplication.translate("mostrar_MC", "Acero", None)
        )
        self.checkBox.setText(
            QCoreApplication.translate("mostrar_MC", "Thompson - Park", None)
        )
        self.label_2.setText(
            QCoreApplication.translate("mostrar_MC", "Hormigón", None)
        )
        self.checkBox_2.setText(
            QCoreApplication.translate("mostrar_MC", "Hognestad", None)
        )
        self.checkBox_4.setText(
            QCoreApplication.translate("mostrar_MC", "Mander No Confinado", None)
        )
        self.checkBox_3.setText(
            QCoreApplication.translate("mostrar_MC", "Mander Confinado", None)
        )
        self.btn_mostrar_tablaMC.setText(
            QCoreApplication.translate("mostrar_MC", "Mostrar Tabla", None)
        )
        self.btn_mostrar_parmetros.setText(
            QCoreApplication.translate("mostrar_MC", "Parámetros Característicos", None)
        )
        self.groupBox_17.titulo.setText(
            QCoreApplication.translate("mostrar_MC", "Sección", None)
        )
