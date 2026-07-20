from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QFont, QIcon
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
    """Tarjeta con un área interna para colocar controles."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.titulo = None
        self.contenido = None


class Ui_mostrar_DI:
    ANCHO_PANEL_IZQUIERDO = 350
    ANCHO_TABLA = 320
    ANCHO_BOTON_TABLA = 120
    ALTO_BOTON_TABLA = 26

    ALTO_TABLA_CONTROL = 120
    ALTO_TABLA_MANUAL = 122
    ALTO_FILA_TABLA = 28
    ALTO_HEADER_HORIZONTAL = 36

    ANCHO_HEADER_VERTICAL = 100
    ANCHO_COLUMNA_CONTROL = 55

    ENCABEZADOS_RESUMEN = (
        "φPn\n(T)",
        "φMn\n(T-m)",
        "Pn\n(T)",
        "Mn\n(T-m)",
    )

    FILAS_RESUMEN = (
        "Tracción máx.",
        "Balanceado",
        "Compresión máx.",
    )

    def setupUi(self, mostrar_DI):
        if not mostrar_DI.objectName():
            mostrar_DI.setObjectName("mostrar_DI")

        self._configurar_ventana(mostrar_DI)
        self._crear_layout_principal(mostrar_DI)
        self._crear_panel_izquierdo(mostrar_DI)
        self._crear_panel_derecho(mostrar_DI)

    def _configurar_ventana(self, mostrar_DI):
        ruta_icono = (
            Path(__file__).resolve().parent / "New folder" / "diagrama_interaccion.png"
        )

        mostrar_DI.setWindowTitle("Diagrama de Interacción")
        mostrar_DI.setWindowIcon(QIcon(str(ruta_icono)))
        mostrar_DI.resize(1000, 500)
        mostrar_DI.setMinimumSize(QSize(1000, 500))
        mostrar_DI.setMaximumSize(QSize(1000, 500))

    def _crear_layout_principal(self, mostrar_DI):
        self.layout_principal = QHBoxLayout(mostrar_DI)
        self.layout_principal.setObjectName("layout_principal")
        self.layout_principal.setContentsMargins(14, 14, 14, 14)
        self.layout_principal.setSpacing(14)

    def _crear_panel_izquierdo(self, mostrar_DI):
        self.panel_izquierdo = QWidget(mostrar_DI)
        self.panel_izquierdo.setObjectName("panel_izquierdo")
        self.panel_izquierdo.setFixedWidth(self.ANCHO_PANEL_IZQUIERDO)

        self.layout_panel_izquierdo = QVBoxLayout(self.panel_izquierdo)
        self.layout_panel_izquierdo.setObjectName("layout_panel_izquierdo")
        self.layout_panel_izquierdo.setContentsMargins(0, 0, 0, 0)
        self.layout_panel_izquierdo.setSpacing(10)

        self._crear_tarjeta_resumen()
        self._crear_tarjeta_puntos_manuales()

        self.layout_panel_izquierdo.addStretch()
        self.layout_principal.addWidget(self.panel_izquierdo)

    def _crear_tarjeta_resumen(self):
        self.groupBox_15 = self._crear_card(
            self.panel_izquierdo,
            "Resumen de Puntos Clave",
            "groupBox_15",
            fixed_height=210,
        )

        self.layout_puntos_control = QVBoxLayout(self.groupBox_15.contenido)
        self.layout_puntos_control.setObjectName("layout_puntos_control")
        self.layout_puntos_control.setContentsMargins(10, 10, 10, 10)
        self.layout_puntos_control.setSpacing(8)

        self.tablePuntosControl = QTableWidget(self.groupBox_15.contenido)
        self.tablePuntosControl.setObjectName("tablePuntosControl")
        self.tablePuntosControl.setColumnCount(len(self.ENCABEZADOS_RESUMEN))
        self.tablePuntosControl.setRowCount(len(self.FILAS_RESUMEN))
        self.tablePuntosControl.setFixedSize(
            self.ANCHO_TABLA,
            self.ALTO_TABLA_CONTROL,
        )

        for columna, texto in enumerate(self.ENCABEZADOS_RESUMEN):
            self.tablePuntosControl.setHorizontalHeaderItem(
                columna,
                QTableWidgetItem(texto),
            )

        for fila, texto in enumerate(self.FILAS_RESUMEN):
            self.tablePuntosControl.setVerticalHeaderItem(
                fila,
                QTableWidgetItem(texto),
            )

            for columna in range(self.tablePuntosControl.columnCount()):
                item = QTableWidgetItem()
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                item.setFlags(Qt.ItemFlag.ItemIsEnabled)
                self.tablePuntosControl.setItem(fila, columna, item)

        self._configurar_tabla_resumen()

        self.layout_puntos_control.addWidget(
            self.tablePuntosControl,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )

        self.layout_opciones = QHBoxLayout()
        self.layout_opciones.setObjectName("layout_opciones")
        self.layout_opciones.setContentsMargins(0, 0, 0, 0)
        self.layout_opciones.setSpacing(10)

        self.btn_mostrar_tablaDI = QPushButton(
            "Mostrar Tabla",
            self.groupBox_15.contenido,
        )
        self.btn_mostrar_tablaDI.setObjectName("btn_mostrar_tablaDI")
        self.btn_mostrar_tablaDI.setFixedSize(
            self.ANCHO_BOTON_TABLA,
            self.ALTO_BOTON_TABLA,
        )

        self.checkBox_conphi = QCheckBox(
            "Con φ",
            self.groupBox_15.contenido,
        )
        self.checkBox_conphi.setObjectName("checkBox_conphi")
        self.checkBox_conphi.setChecked(True)

        self.checkBox_sinphi = QCheckBox(
            "Sin φ",
            self.groupBox_15.contenido,
        )
        self.checkBox_sinphi.setObjectName("checkBox_sinphi")

        self.layout_opciones.addWidget(self.btn_mostrar_tablaDI)
        self.layout_opciones.addStretch()
        self.layout_opciones.addWidget(self.checkBox_conphi)
        self.layout_opciones.addWidget(self.checkBox_sinphi)

        self.layout_puntos_control.addLayout(self.layout_opciones)
        self.layout_panel_izquierdo.addWidget(self.groupBox_15)

    def _configurar_tabla_resumen(self):
        tabla = self.tablePuntosControl
        tabla.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        tabla.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        tabla.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        tabla.setFrameShape(QFrame.Shape.NoFrame)
        tabla.setFrameShadow(QFrame.Shadow.Plain)
        tabla.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        tabla.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        tabla.setShowGrid(True)
        tabla.setSortingEnabled(False)
        tabla.setWordWrap(True)
        tabla.setCornerButtonEnabled(False)

        header_horizontal = tabla.horizontalHeader()
        header_horizontal.setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        header_horizontal.setSectionsMovable(False)
        header_horizontal.setSectionsClickable(False)
        header_horizontal.setStretchLastSection(False)
        header_horizontal.setFixedHeight(self.ALTO_HEADER_HORIZONTAL)

        header_vertical = tabla.verticalHeader()
        header_vertical.setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        header_vertical.setSectionsMovable(False)
        header_vertical.setSectionsClickable(False)
        header_vertical.setStretchLastSection(False)
        header_vertical.setFixedWidth(self.ANCHO_HEADER_VERTICAL)

        for columna in range(tabla.columnCount()):
            tabla.setColumnWidth(columna, self.ANCHO_COLUMNA_CONTROL)

        for fila in range(tabla.rowCount()):
            tabla.setRowHeight(fila, self.ALTO_FILA_TABLA)

    def _crear_tarjeta_puntos_manuales(self):
        self.groupBox_puntos_manuales = self._crear_card(
            self.panel_izquierdo,
            "Ingreso Manual de Puntos",
            "groupBox_puntos_manuales",
            fixed_height=245,
        )

        self.layout_puntos_manuales = QVBoxLayout(
            self.groupBox_puntos_manuales.contenido
        )
        self.layout_puntos_manuales.setObjectName("layout_puntos_manuales")
        self.layout_puntos_manuales.setContentsMargins(10, 10, 10, 10)
        self.layout_puntos_manuales.setSpacing(6)

        self.tablePuntosManuales = QTableWidget(self.groupBox_puntos_manuales.contenido)
        self.tablePuntosManuales.setObjectName("tablePuntosManuales")
        self.tablePuntosManuales.setColumnCount(2)
        self.tablePuntosManuales.setRowCount(4)
        self.tablePuntosManuales.setFixedSize(
            self.ANCHO_TABLA,
            self.ALTO_TABLA_MANUAL,
        )

        self.tablePuntosManuales.setHorizontalHeaderItem(
            0,
            QTableWidgetItem("P (T)"),
        )
        self.tablePuntosManuales.setHorizontalHeaderItem(
            1,
            QTableWidgetItem("M (T-m)"),
        )

        for fila in range(self.tablePuntosManuales.rowCount()):
            self.tablePuntosManuales.setVerticalHeaderItem(
                fila,
                QTableWidgetItem(str(fila + 1)),
            )

            for columna in range(self.tablePuntosManuales.columnCount()):
                item = QTableWidgetItem()
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.tablePuntosManuales.setItem(fila, columna, item)

        self._configurar_tabla_manual()

        self.layout_puntos_manuales.addWidget(
            self.tablePuntosManuales,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )

        self.layout_botones_edicion = QHBoxLayout()
        self.layout_botones_edicion.setObjectName("layout_botones_edicion")
        self.layout_botones_edicion.setContentsMargins(0, 0, 0, 0)
        self.layout_botones_edicion.setSpacing(6)

        self.btn_agregar_punto = QPushButton(
            "Agregar",
            self.groupBox_puntos_manuales.contenido,
        )
        self.btn_agregar_punto.setObjectName("btn_agregar_punto")
        self.btn_agregar_punto.setFixedHeight(self.ALTO_BOTON_TABLA)

        self.btn_eliminar_punto = QPushButton(
            "Eliminar",
            self.groupBox_puntos_manuales.contenido,
        )
        self.btn_eliminar_punto.setObjectName("btn_eliminar_punto")
        self.btn_eliminar_punto.setFixedHeight(self.ALTO_BOTON_TABLA)

        self.btn_anadir_puntos_grafico = QPushButton(
            "Actualizar puntos",
            self.groupBox_puntos_manuales.contenido,
        )
        self.btn_anadir_puntos_grafico.setObjectName("btn_anadir_puntos_grafico")
        self.btn_anadir_puntos_grafico.setFixedHeight(self.ALTO_BOTON_TABLA)

        self.layout_botones_edicion.addWidget(self.btn_agregar_punto)
        self.layout_botones_edicion.addWidget(self.btn_eliminar_punto)
        self.layout_botones_edicion.addWidget(self.btn_anadir_puntos_grafico)
        self.layout_puntos_manuales.addLayout(self.layout_botones_edicion)

        self.layout_accion_manual = QHBoxLayout()
        self.layout_accion_manual.setObjectName("layout_accion_manual")
        self.layout_accion_manual.setContentsMargins(0, 0, 0, 0)
        self.layout_accion_manual.setSpacing(8)

        self.checkBox_puntos_manuales = QCheckBox(
            "Mostrar/Ocultar puntos",
            self.groupBox_puntos_manuales.contenido,
        )
        self.checkBox_puntos_manuales.setObjectName("checkBox_puntos_manuales")
        self.checkBox_puntos_manuales.setChecked(True)

        self.layout_accion_manual.addWidget(self.checkBox_puntos_manuales)
        self.layout_accion_manual.addStretch()
        self.layout_puntos_manuales.addLayout(self.layout_accion_manual)

        self.layout_panel_izquierdo.addWidget(self.groupBox_puntos_manuales)

    def _configurar_tabla_manual(self):
        tabla = self.tablePuntosManuales
        tabla.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        tabla.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        tabla.setEditTriggers(
            QAbstractItemView.EditTrigger.DoubleClicked
            | QAbstractItemView.EditTrigger.SelectedClicked
            | QAbstractItemView.EditTrigger.EditKeyPressed
        )
        tabla.setFrameShape(QFrame.Shape.NoFrame)
        tabla.setFrameShadow(QFrame.Shadow.Plain)
        tabla.setSortingEnabled(False)
        tabla.setWordWrap(False)
        tabla.setCornerButtonEnabled(False)

        header_horizontal = tabla.horizontalHeader()
        header_horizontal.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        header_horizontal.setSectionsMovable(False)
        header_horizontal.setSectionsClickable(False)
        header_horizontal.setFixedHeight(26)

        header_vertical = tabla.verticalHeader()
        header_vertical.setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        header_vertical.setSectionsMovable(False)
        header_vertical.setSectionsClickable(False)
        header_vertical.setDefaultSectionSize(24)
        header_vertical.setFixedWidth(30)

    def _crear_panel_derecho(self, mostrar_DI):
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

        self.layout_cuadricula_DI = QVBoxLayout(self.cuadricula_DI)
        self.layout_cuadricula_DI.setObjectName("layout_cuadricula_DI")
        self.layout_cuadricula_DI.setContentsMargins(0, 0, 0, 0)
        self.layout_cuadricula_DI.setSpacing(0)

        self.layout_frame_grafica_DI.addWidget(self.cuadricula_DI, 1)
        self.layout_panel_derecho.addWidget(self.frame_grafica_DI, 1)
        self.layout_principal.addWidget(self.panel_derecho, 1)

    @staticmethod
    def _crear_card(parent, titulo, object_name, fixed_height=None):
        frame = CardFrame(parent)
        frame.setObjectName(object_name)
        frame.setFrameShape(QFrame.Shape.StyledPanel)
        frame.setSizePolicy(
            QSizePolicy.Policy.Preferred,
            QSizePolicy.Policy.Fixed,
        )

        if fixed_height is not None:
            frame.setFixedHeight(fixed_height)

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
        layout.addWidget(label_titulo)

        contenido = QWidget(frame)
        contenido.setObjectName(f"contenido_{object_name}")
        contenido.setSizePolicy(
            QSizePolicy.Policy.Preferred,
            QSizePolicy.Policy.Fixed,
        )
        layout.addWidget(contenido)

        frame.titulo = label_titulo
        frame.contenido = contenido
        return frame
