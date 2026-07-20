from pathlib import Path

from PySide6.QtCore import QSize
from PySide6.QtGui import QFont, QIcon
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
    """Tarjeta con encabezado y área interna para controles."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.titulo = None
        self.contenido = None


class Ui_mostrar_MC:
    def setupUi(self, mostrar_MC):
        if not mostrar_MC.objectName():
            mostrar_MC.setObjectName("mostrar_MC")

        ruta_icono = (
            Path(__file__).resolve().parent / "New folder" / "momento_curvatura.png"
        )

        mostrar_MC.setWindowTitle("Diagrama Momento - Curvatura")
        mostrar_MC.setWindowIcon(QIcon(str(ruta_icono)))
        mostrar_MC.resize(1000, 500)
        mostrar_MC.setMinimumSize(QSize(1000, 500))
        mostrar_MC.setMaximumSize(QSize(1000, 500))

        self.ancho_panel_izquierdo = 350
        self.alto_boton = 26

        self.layout_principal = QHBoxLayout(mostrar_MC)
        self.layout_principal.setObjectName("layout_principal")
        self.layout_principal.setContentsMargins(14, 14, 14, 14)
        self.layout_principal.setSpacing(14)

        self._crear_panel_izquierdo(mostrar_MC)
        self._crear_panel_derecho(mostrar_MC)

    def _crear_panel_izquierdo(self, parent):
        self.panel_izquierdo = QWidget(parent)
        self.panel_izquierdo.setObjectName("panel_izquierdo")
        self.panel_izquierdo.setFixedWidth(self.ancho_panel_izquierdo)

        self.layout_panel_izquierdo = QVBoxLayout(self.panel_izquierdo)
        self.layout_panel_izquierdo.setObjectName("layout_panel_izquierdo")
        self.layout_panel_izquierdo.setContentsMargins(0, 0, 0, 0)
        self.layout_panel_izquierdo.setSpacing(10)

        self._crear_tarjeta_modelos()
        self._crear_botones_resultados()

        self.layout_panel_izquierdo.addStretch()
        self.layout_principal.addWidget(self.panel_izquierdo)

    def _crear_tarjeta_modelos(self):
        self.tarjeta_modelos = self._crear_card(
            self.panel_izquierdo,
            "Modelos Idealizados",
            "tarjeta_modelos",
        )
        self.tarjeta_modelos.setFixedHeight(230)
        self.layout_panel_izquierdo.addWidget(self.tarjeta_modelos)

        layout = QVBoxLayout(self.tarjeta_modelos.contenido)
        layout.setObjectName("layout_modelos")
        layout.setContentsMargins(35, 10, 14, 12)
        layout.setSpacing(7)

        fuente_seccion = QFont()
        fuente_seccion.setBold(True)

        self.lbl_acero = QLabel("Acero", self.tarjeta_modelos.contenido)
        self.lbl_acero.setObjectName("lbl_acero")
        self.lbl_acero.setFont(fuente_seccion)

        self.check_modelo_acero = QCheckBox(
            "Thompson - Park",
            self.tarjeta_modelos.contenido,
        )
        self.check_modelo_acero.setObjectName("check_modelo_acero")
        self.check_modelo_acero.setChecked(True)
        self.check_modelo_acero.setEnabled(False)

        self.lbl_hormigon = QLabel("Hormigón", self.tarjeta_modelos.contenido)
        self.lbl_hormigon.setObjectName("lbl_hormigon")
        self.lbl_hormigon.setFont(fuente_seccion)

        self.check_hognestad = QCheckBox(
            "Hognestad",
            self.tarjeta_modelos.contenido,
        )
        self.check_hognestad.setObjectName("check_hognestad")
        self.check_hognestad.setChecked(True)

        self.check_mander_no_confinado = QCheckBox(
            "Mander No Confinado",
            self.tarjeta_modelos.contenido,
        )
        self.check_mander_no_confinado.setObjectName("check_mander_no_confinado")
        self.check_mander_no_confinado.setChecked(True)

        self.check_mander_confinado = QCheckBox(
            "Mander Confinado",
            self.tarjeta_modelos.contenido,
        )
        self.check_mander_confinado.setObjectName("check_mander_confinado")
        self.check_mander_confinado.setChecked(True)

        layout.addWidget(self.lbl_acero)
        layout.addWidget(self.check_modelo_acero)
        layout.addSpacing(4)
        layout.addWidget(self.lbl_hormigon)
        layout.addWidget(self.check_hognestad)
        layout.addWidget(self.check_mander_no_confinado)
        layout.addWidget(self.check_mander_confinado)
        layout.addStretch()

    def _crear_botones_resultados(self):
        self.btn_mostrar_tablaMC = QPushButton(
            "Mostrar Tabla",
            self.panel_izquierdo,
        )
        self.btn_mostrar_tablaMC.setObjectName("btn_mostrar_tablaMC")
        self.btn_mostrar_tablaMC.setFixedSize(120, self.alto_boton)

        self.btn_mostrar_parametros = QPushButton(
            "Parámetros Característicos",
            self.panel_izquierdo,
        )
        self.btn_mostrar_parametros.setObjectName("btn_mostrar_parametros")
        self.btn_mostrar_parametros.setFixedSize(188, self.alto_boton)

        self.layout_botones = QHBoxLayout()
        self.layout_botones.setObjectName("layout_botones")
        self.layout_botones.setContentsMargins(2, 0, 0, 0)
        self.layout_botones.setSpacing(10)
        self.layout_botones.addWidget(self.btn_mostrar_tablaMC)
        self.layout_botones.addWidget(self.btn_mostrar_parametros)
        self.layout_botones.addStretch()

        self.layout_panel_izquierdo.addLayout(self.layout_botones)

    def _crear_panel_derecho(self, parent):
        self.panel_derecho = QWidget(parent)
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

        self.layout_cuadricula_MC = QVBoxLayout(self.cuadricula_MC)
        self.layout_cuadricula_MC.setObjectName("layout_cuadricula_MC")
        self.layout_cuadricula_MC.setContentsMargins(0, 0, 0, 0)
        self.layout_cuadricula_MC.setSpacing(0)

        self.layout_frame_grafica_MC.addWidget(self.cuadricula_MC, 1)
        self.layout_panel_derecho.addWidget(self.frame_grafica_MC, 1)
        self.layout_principal.addWidget(self.panel_derecho, 1)

    @staticmethod
    def _crear_card(parent, titulo, object_name):
        frame = CardFrame(parent)
        frame.setObjectName(object_name)
        frame.setFrameShape(QFrame.Shape.StyledPanel)
        frame.setSizePolicy(
            QSizePolicy.Policy.Preferred,
            QSizePolicy.Policy.Fixed,
        )

        layout = QVBoxLayout(frame)
        layout.setObjectName(f"layout_{object_name}")
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        label_titulo = QLabel(titulo, frame)
        label_titulo.setObjectName(f"titulo_{object_name}")

        fuente = QFont()
        fuente.setBold(True)
        label_titulo.setFont(fuente)
        label_titulo.setMinimumHeight(26)
        label_titulo.setMaximumHeight(26)
        label_titulo.setContentsMargins(10, 0, 10, 0)

        contenido = QWidget(frame)
        contenido.setObjectName(f"contenido_{object_name}")
        contenido.setSizePolicy(
            QSizePolicy.Policy.Preferred,
            QSizePolicy.Policy.Fixed,
        )

        layout.addWidget(label_titulo)
        layout.addWidget(contenido)

        frame.titulo = label_titulo
        frame.contenido = contenido
        return frame
