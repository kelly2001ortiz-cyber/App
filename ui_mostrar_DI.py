from PySide6.QtCore import QCoreApplication, QMetaObject, QSize, Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


class CardFrame(QFrame):
    """Tarjeta tipo ui_definir_fibras con compatibilidad setTitle()."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.titulo = None
        self.contenido = None

    def setTitle(self, texto):
        if self.titulo is not None:
            self.titulo.setText(texto)

    def title(self):
        return self.titulo.text() if self.titulo is not None else ""


class Ui_mostrar_DI(object):
    def setupUi(self, mostrar_DI):
        if not mostrar_DI.objectName():
            mostrar_DI.setObjectName("mostrar_DI")

        mostrar_DI.resize(1000, 500)
        mostrar_DI.setMinimumSize(QSize(1000, 500))
        mostrar_DI.setMaximumSize(QSize(1000, 500))

        self.ancho_panel_izquierdo = 350
        self.ancho_boton_tabla = 120
        self.alto_boton_tabla = 26
        self.ancho_tabla = 320
        self.alto_tabla = 120
        self.ancho_header_vertical = 140
        self.ancho_columna_tabla = 90
        self.alto_fila_tabla = 30
        self.alto_header_horizontal = 30
        self.tamano_seccion = 210

        self.layout_principal = QHBoxLayout(mostrar_DI)
        self.layout_principal.setObjectName("layout_principal")
        self.layout_principal.setContentsMargins(12, 12, 12, 12)
        self.layout_principal.setSpacing(14)

        self.panel_izquierdo = QWidget(mostrar_DI)
        self.panel_izquierdo.setObjectName("panel_izquierdo")
        self.panel_izquierdo.setFixedWidth(self.ancho_panel_izquierdo)

        self.layout_panel_izquierdo = QVBoxLayout(self.panel_izquierdo)
        self.layout_panel_izquierdo.setObjectName("layout_panel_izquierdo")
        self.layout_panel_izquierdo.setContentsMargins(0, 0, 0, 0)
        self.layout_panel_izquierdo.setSpacing(10)

        # ==========================================================
        # TARJETA: PUNTOS DE CONTROL
        # ==========================================================
        self.groupBox_15 = self._crear_card(
            self.panel_izquierdo,
            "Puntos de Control",
            "groupBox_15",
            fixed_height=210,
        )

        self.layout_puntos_control = QVBoxLayout(self.groupBox_15.contenido)
        self.layout_puntos_control.setObjectName("layout_puntos_control")
        self.layout_puntos_control.setContentsMargins(10, 10, 10, 10)
        self.layout_puntos_control.setSpacing(8)

        self.tablePuntosControl = QTableWidget(self.groupBox_15.contenido)
        self.tablePuntosControl.setObjectName("tablePuntosControl")
        self.tablePuntosControl.setColumnCount(2)
        self.tablePuntosControl.setRowCount(3)
        self.tablePuntosControl.setFixedSize(self.ancho_tabla, self.alto_tabla)

        self.tablePuntosControl.setHorizontalHeaderItem(0, QTableWidgetItem())
        self.tablePuntosControl.setHorizontalHeaderItem(1, QTableWidgetItem())
        self.tablePuntosControl.setVerticalHeaderItem(0, QTableWidgetItem())
        self.tablePuntosControl.setVerticalHeaderItem(1, QTableWidgetItem())
        self.tablePuntosControl.setVerticalHeaderItem(2, QTableWidgetItem())

        for fila in range(3):
            for columna in range(2):
                item = QTableWidgetItem("")
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                item.setFlags(Qt.ItemFlag.ItemIsEnabled)
                self.tablePuntosControl.setItem(fila, columna, item)

        self.tablePuntosControl.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tablePuntosControl.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.tablePuntosControl.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.tablePuntosControl.setFrameShape(QFrame.Shape.NoFrame)
        self.tablePuntosControl.setFrameShadow(QFrame.Shadow.Plain)
        self.tablePuntosControl.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.tablePuntosControl.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.tablePuntosControl.setShowGrid(True)
        self.tablePuntosControl.setSortingEnabled(False)
        self.tablePuntosControl.setWordWrap(False)
        self.tablePuntosControl.setCornerButtonEnabled(False)

        self.tablePuntosControl.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        self.tablePuntosControl.horizontalHeader().setSectionsMovable(False)
        self.tablePuntosControl.horizontalHeader().setSectionsClickable(False)
        self.tablePuntosControl.horizontalHeader().setStretchLastSection(False)
        self.tablePuntosControl.horizontalHeader().setFixedHeight(self.alto_header_horizontal)

        self.tablePuntosControl.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        self.tablePuntosControl.verticalHeader().setSectionsMovable(False)
        self.tablePuntosControl.verticalHeader().setSectionsClickable(False)
        self.tablePuntosControl.verticalHeader().setStretchLastSection(False)
        self.tablePuntosControl.verticalHeader().setFixedWidth(self.ancho_header_vertical)

        self.tablePuntosControl.setColumnWidth(0, self.ancho_columna_tabla)
        self.tablePuntosControl.setColumnWidth(1, self.ancho_columna_tabla)
        for fila in range(3):
            self.tablePuntosControl.setRowHeight(fila, self.alto_fila_tabla)

        self.layout_puntos_control.addWidget(
            self.tablePuntosControl,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )

        self.layout_opciones = QHBoxLayout()
        self.layout_opciones.setObjectName("layout_opciones")
        self.layout_opciones.setContentsMargins(0, 0, 0, 0)
        self.layout_opciones.setSpacing(10)

        self.btn_mostrar_tablaDI = QPushButton(self.groupBox_15.contenido)
        self.btn_mostrar_tablaDI.setObjectName("btn_mostrar_tablaDI")
        self.btn_mostrar_tablaDI.setFixedSize(self.ancho_boton_tabla, self.alto_boton_tabla)

        self.checkBox_conphi = QCheckBox(self.groupBox_15.contenido)
        self.checkBox_conphi.setObjectName("checkBox_conphi")
        self.checkBox_sinphi = QCheckBox(self.groupBox_15.contenido)
        self.checkBox_sinphi.setObjectName("checkBox_sinphi")

        self.layout_opciones.addWidget(self.btn_mostrar_tablaDI)
        self.layout_opciones.addStretch()
        self.layout_opciones.addWidget(self.checkBox_conphi)
        self.layout_opciones.addWidget(self.checkBox_sinphi)
        self.layout_puntos_control.addLayout(self.layout_opciones)

        self.layout_panel_izquierdo.addWidget(self.groupBox_15)

        # ==========================================================
        # TARJETA: SECCIÓN
        # ==========================================================
        self.groupBox_16 = self._crear_card(
            self.panel_izquierdo,
            "Sección",
            "groupBox_16",
            fixed_height=245,
        )

        self.layout_seccion = QVBoxLayout(self.groupBox_16.contenido)
        self.layout_seccion.setObjectName("layout_seccion")
        self.layout_seccion.setContentsMargins(10, 10, 10, 10)
        self.layout_seccion.setSpacing(0)

        self.cuadricula_seccionDI = QWidget(self.groupBox_16.contenido)
        self.cuadricula_seccionDI.setObjectName("cuadricula_seccionDI")
        self.cuadricula_seccionDI.setFixedSize(self.tamano_seccion, self.tamano_seccion)
        self.layout_seccion.addWidget(
            self.cuadricula_seccionDI,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )

        self.layout_panel_izquierdo.addWidget(self.groupBox_16)
        self.layout_panel_izquierdo.addStretch()
        self.layout_principal.addWidget(self.panel_izquierdo)

        # ==========================================================
        # PANEL DERECHO: GRÁFICO
        # ==========================================================
        self.panel_derecho = QWidget(mostrar_DI)
        self.panel_derecho.setObjectName("panel_derecho")

        self.layout_panel_derecho = QVBoxLayout(self.panel_derecho)
        self.layout_panel_derecho.setObjectName("layout_panel_derecho")
        self.layout_panel_derecho.setContentsMargins(0, 0, 0, 0)
        self.layout_panel_derecho.setSpacing(0)

        self.frame_grafica_DI = QFrame(self.panel_derecho)
        self.frame_grafica_DI.setObjectName("frame_grafica_DI")
        self.frame_grafica_DI.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame_grafica_DI.setMinimumSize(QSize(610, 430))
        self.frame_grafica_DI.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        self.layout_frame_grafica_DI = QVBoxLayout(self.frame_grafica_DI)
        self.layout_frame_grafica_DI.setObjectName("layout_frame_grafica_DI")
        self.layout_frame_grafica_DI.setContentsMargins(8, 8, 8, 8)
        self.layout_frame_grafica_DI.setSpacing(0)

        self.cuadricula_DI = QWidget(self.frame_grafica_DI)
        self.cuadricula_DI.setObjectName("cuadricula_DI")
        self.cuadricula_DI.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )
        self.layout_frame_grafica_DI.addWidget(self.cuadricula_DI, 1)
        self.layout_panel_derecho.addWidget(self.frame_grafica_DI, 1)
        self.layout_principal.addWidget(self.panel_derecho, 1)

        self.retranslateUi(mostrar_DI)
        QMetaObject.connectSlotsByName(mostrar_DI)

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

    def retranslateUi(self, mostrar_DI):
        mostrar_DI.setWindowTitle(
            QCoreApplication.translate("mostrar_DI", "Diagrama de Interacción", None)
        )
        self.groupBox_15.titulo.setText(
            QCoreApplication.translate("mostrar_DI", "Puntos de Control", None)
        )
        self.tablePuntosControl.horizontalHeaderItem(0).setText(
            QCoreApplication.translate("mostrar_DI", "φPn (T)", None)
        )
        self.tablePuntosControl.horizontalHeaderItem(1).setText(
            QCoreApplication.translate("mostrar_DI", "φMn (T-m)", None)
        )
        self.tablePuntosControl.verticalHeaderItem(0).setText(
            QCoreApplication.translate("mostrar_DI", "Máxima Tensión", None)
        )
        self.tablePuntosControl.verticalHeaderItem(1).setText(
            QCoreApplication.translate("mostrar_DI", "Punto Balanceado", None)
        )
        self.tablePuntosControl.verticalHeaderItem(2).setText(
            QCoreApplication.translate("mostrar_DI", "Máxima Compresión", None)
        )
        self.btn_mostrar_tablaDI.setText(
            QCoreApplication.translate("mostrar_DI", "Mostrar Tabla", None)
        )
        self.checkBox_conphi.setText(
            QCoreApplication.translate("mostrar_DI", "Con φ", None)
        )
        self.checkBox_sinphi.setText(
            QCoreApplication.translate("mostrar_DI", "Sin φ", None)
        )
        self.groupBox_16.titulo.setText(
            QCoreApplication.translate("mostrar_DI", "Sección", None)
        )
