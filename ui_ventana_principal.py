from PySide6.QtCore import QCoreApplication, QMetaObject, QSize, Qt
from PySide6.QtGui import QAction, QFont, QIcon
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMenu,
    QMenuBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSpacerItem,
    QStackedWidget,
    QToolBar,
    QToolButton,
    QVBoxLayout,
    QWidget,
)


class CurrentPageStackedWidget(QStackedWidget):
    def _size_for_current_height(self, use_minimum=False):
        widget = self.currentWidget()
        if widget is None:
            return super().minimumSizeHint() if use_minimum else super().sizeHint()

        current_size = widget.minimumSizeHint() if use_minimum else widget.sizeHint()

        max_width = current_size.width()
        for i in range(self.count()):
            page = self.widget(i)
            if page is None:
                continue
            page_size = page.minimumSizeHint() if use_minimum else page.sizeHint()
            max_width = max(max_width, page_size.width())

        return QSize(max_width, current_size.height())

    def sizeHint(self):
        return self._size_for_current_height(False)

    def minimumSizeHint(self):
        return self._size_for_current_height(True)

    def setCurrentIndex(self, index):
        super().setCurrentIndex(index)
        self.updateGeometry()

    def setCurrentWidget(self, widget):
        super().setCurrentWidget(widget)
        self.updateGeometry()


class ValueLabel(QLabel):
    def __init__(self, parent=None, suffix=""):
        super().__init__(parent)
        self._raw_text = ""
        self._suffix = suffix.strip()

    def setReadOnly(self, _read_only=True):
        pass

    def setText(self, texto):
        self._raw_text = "" if texto is None else str(texto)
        visible = self._raw_text

        if self._suffix and visible and visible != "--":
            if self._suffix not in visible:
                visible = f"{visible} {self._suffix}"

        super().setText(visible)

    def rawText(self):
        return self._raw_text


class Ui_ventana_principal(object):
    PANEL_ANCHO = 350
    PANEL_RESUMEN_ANCHO = 275
    PANEL_RESUMEN_COLAPSADO_ANCHO = 35
    CAMPO_ANCHO = 125
    COMBO_ANCHO = 125
    UNIDAD_ANCHO = 20
    MARGEN_LATERAL_IZQ = 8
    MARGEN_LATERAL_DER = 8

    def setupUi(self, ventana_principal):
        if not ventana_principal.objectName():
            ventana_principal.setObjectName("ventana_principal")

        ventana_principal.resize(1280, 720)
        ventana_principal.setMinimumSize(QSize(1024, 576))

        self._crear_acciones(ventana_principal)
        self._crear_central_widget(ventana_principal)
        self._crear_menus_y_toolbar(ventana_principal)
        self.retranslateUi(ventana_principal)

        self.stackedWidget_seccion.setCurrentIndex(0)
        self.stackedWidget_botones.setCurrentIndex(0)
        self.stackedWidget.setCurrentIndex(0)

        self.seccion_analisis.currentIndexChanged.connect(self.stackedWidget_seccion.setCurrentIndex)
        self.seccion_analisis.currentIndexChanged.connect(self.stackedWidget_botones.setCurrentIndex)
        self.seccion_analisis.currentIndexChanged.connect(self.stackedWidget.setCurrentIndex)
        self.seccion_analisis.currentIndexChanged.connect(self._actualizar_geometria_paneles)
        self.seccion_analisis.currentIndexChanged.connect(self._actualizar_visibilidad_resumen)
        self._actualizar_visibilidad_resumen()

        QMetaObject.connectSlotsByName(ventana_principal)

    # ------------------------------------------------------------------
    # ACCIONES
    # ------------------------------------------------------------------
    def _icono(self, ruta):
        icon = QIcon()
        icon.addFile(ruta, QSize(), QIcon.Normal, QIcon.Off)
        return icon

    def _crear_acciones(self, ventana_principal):
        self.actionNuevo = QAction(ventana_principal)
        self.actionNuevo.setObjectName("actionNuevo")
        self.actionNuevo.setIcon(self._icono("New folder/nuevo.png"))

        self.actionAbrir = QAction(ventana_principal)
        self.actionAbrir.setObjectName("actionAbrir")
        self.actionAbrir.setIcon(self._icono("New folder/abrir.png"))

        self.actionGuardar = QAction(ventana_principal)
        self.actionGuardar.setObjectName("actionGuardar")
        self.actionGuardar.setIcon(self._icono("New folder/guardar.png"))

        self.actionProyecto = QAction(ventana_principal)
        self.actionProyecto.setObjectName("actionProyecto")

        self.actionSeccion = QAction(ventana_principal)
        self.actionSeccion.setObjectName("actionSeccion")

        self.actionCalcular = QAction(ventana_principal)
        self.actionCalcular.setObjectName("actionCalcular")
        self.actionCalcular.setIcon(self._icono("New folder/calcular.png"))

        self.actionPreferencias = QAction(ventana_principal)
        self.actionPreferencias.setObjectName("actionPreferencias")
        self.actionPreferencias.setIcon(self._icono("New folder/preferencias.png"))

        self.actionGuardar_como = QAction(ventana_principal)
        self.actionGuardar_como.setObjectName("actionGuardar_como")
        self.actionGuardar_como.setIcon(self._icono("New folder/guardarcomo.png"))

        self.actionSalir = QAction(ventana_principal)
        self.actionSalir.setObjectName("actionSalir")
        self.actionSalir.setIcon(self._icono("New folder/salir.png"))

        self.actionExportar_PDF = QAction(ventana_principal)
        self.actionExportar_PDF.setObjectName("actionExportar_PDF")
        self.actionExportar_PDF.setIcon(self._icono("New folder/pdf.png"))

        self.actionCapas_de_Fibras = QAction(ventana_principal)
        self.actionCapas_de_Fibras.setObjectName("actionCapas_de_Fibras")
        self.actionCapas_de_Fibras.setIcon(self._icono("New folder/definir_fibras.png"))

        self.actionParametros_Analisis = QAction(ventana_principal)
        self.actionParametros_Analisis.setObjectName("actionParametros_Analisis")
        self.actionParametros_Analisis.setIcon(self._icono("New folder/definir_parametros_analisis.png"))

        self.actionCapas_de_Fibras_2 = QAction(ventana_principal)
        self.actionCapas_de_Fibras_2.setObjectName("actionCapas_de_Fibras_2")
        self.actionCapas_de_Fibras_2.setCheckable(True)
        self.actionCapas_de_Fibras_2.setIcon(self._icono("New folder/definir_fibras.png"))

        self.actionDiagrama_de_iteracion = QAction(ventana_principal)
        self.actionDiagrama_de_iteracion.setObjectName("actionDiagrama_de_iteracion")
        self.actionDiagrama_de_iteracion.setIcon(self._icono("New folder/diagrama_interaccion.png"))
        
        self.actionDiagrama_M_C = QAction(ventana_principal)
        self.actionDiagrama_M_C.setObjectName("actionDiagrama_M_C")
        self.actionDiagrama_M_C.setIcon(self._icono("New folder/momento_curvatura.png"))

        self.actionDiagrama_ASCE = QAction(ventana_principal)
        self.actionDiagrama_ASCE.setObjectName("actionDiagrama_ASCE")
        self.actionDiagrama_ASCE.setIcon(self._icono("New folder/asce_sei_41.png"))

        self.actionHormig_n_2 = QAction(ventana_principal)
        self.actionHormig_n_2.setObjectName("actionHormig_n_2")
        self.actionHormig_n_2.setIcon(self._icono("New folder/material_hormigon.png"))

        self.actionAcero_2 = QAction(ventana_principal)
        self.actionAcero_2.setObjectName("actionAcero_2")
        self.actionAcero_2.setIcon(self._icono("New folder/material_acero.png"))

        self.actionDocumentaci_n = QAction(ventana_principal)
        self.actionDocumentaci_n.setObjectName("actionDocumentaci_n")
        self.actionDocumentaci_n.setIcon(self._icono("New folder/documentacion.png"))

    # ------------------------------------------------------------------
    # ESTRUCTURA PRINCIPAL
    # ------------------------------------------------------------------
    def _crear_central_widget(self, ventana_principal):
        self.centralwidget = QWidget(ventana_principal)
        self.centralwidget.setObjectName("centralwidget")

        self.verticalLayout_5 = QVBoxLayout(self.centralwidget)
        self.verticalLayout_5.setObjectName("verticalLayout_5")
        self.verticalLayout_5.setContentsMargins(5, 8, 5, 8)
        self.verticalLayout_5.setSpacing(10)

        self.frame_2 = QFrame(self.centralwidget)
        self.frame_2.setObjectName("frame_2")
        self.frame_2.setFrameShape(QFrame.NoFrame)

        self.horizontalLayout_2 = QHBoxLayout(self.frame_2)
        self.horizontalLayout_2.setObjectName("horizontalLayout_2")
        self.horizontalLayout_2.setContentsMargins(10, 8, 10, 8)
        self.horizontalLayout_2.setSpacing(10)

        self._crear_panel_lateral()
        self._crear_area_grafica()
        self._crear_panel_resumen()

        self.verticalLayout_5.addWidget(self.frame_2)
        ventana_principal.setCentralWidget(self.centralwidget)

    def _crear_panel_lateral(self):
        self.frame = QFrame(self.frame_2)
        self.frame.setObjectName("frame")
        self.frame.setMinimumSize(QSize(self.PANEL_ANCHO, 0))
        self.frame.setMaximumSize(QSize(self.PANEL_ANCHO, 16777215))
        self.frame.setFrameShape(QFrame.NoFrame)

        self.verticalLayout = QVBoxLayout(self.frame)
        self.verticalLayout.setObjectName("verticalLayout")
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout.setSpacing(8)

        self._crear_encabezado_lateral()
        self._crear_contenido_lateral()
        self._crear_botones_calculo()

        self.horizontalLayout_2.addWidget(self.frame)

    def _crear_encabezado_lateral(self):
        self.frame_encabezado_lateral = QFrame(self.frame)
        self.frame_encabezado_lateral.setObjectName("frame_encabezado_lateral")

        encabezado = QVBoxLayout(self.frame_encabezado_lateral)
        encabezado.setContentsMargins(self.MARGEN_LATERAL_IZQ, 4, self.MARGEN_LATERAL_DER, 0)
        encabezado.setSpacing(4)

        self.label_10 = self._titulo("DEFINICIÓN DE LA SECCIÓN")
        encabezado.addWidget(self.label_10)

        self.groupBox_3 = QFrame(self.frame_encabezado_lateral)
        self.groupBox_3.setObjectName("groupBox_3")
        grid = self._form_layout(self.groupBox_3, margins=(8, 6, 8, 6))

        self.label_8 = QLabel(self.groupBox_3)
        self.label_8.setObjectName("label_8")
        self.seccion_analisis = QComboBox(self.groupBox_3)
        self.seccion_analisis.setObjectName("seccion_analisis")
        self.seccion_analisis.setMinimumWidth(self.COMBO_ANCHO)
        self.seccion_analisis.setMaximumWidth(self.COMBO_ANCHO)
        self.seccion_analisis.addItems(["", ""])
        self._add_form_row(grid, 0, self.label_8, self.seccion_analisis)

        self.label_17 = QLabel(self.groupBox_3)
        self.label_17.setObjectName("label_17")
        self.direccion_analisis = QComboBox(self.groupBox_3)
        self.direccion_analisis.setObjectName("direccion_analisis")
        self.direccion_analisis.setMinimumWidth(self.COMBO_ANCHO)
        self.direccion_analisis.setMaximumWidth(self.COMBO_ANCHO)
        self.direccion_analisis.addItems(["", ""])
        self._add_form_row(grid, 1, self.label_17, self.direccion_analisis)

        encabezado.addWidget(self.groupBox_3)
        self.verticalLayout.addWidget(self.frame_encabezado_lateral)

    def _crear_contenido_lateral(self):
        self.scrollArea = QScrollArea(self.frame)
        self.scrollArea.setObjectName("scrollArea")
        self.scrollArea.setWidgetResizable(True)
        self.scrollArea.setFrameShape(QFrame.NoFrame)
        self.scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        self.scrollAreaWidgetContents = QWidget()
        self.scrollAreaWidgetContents.setObjectName("scrollAreaWidgetContents")
        self.scrollAreaWidgetContents.setSizePolicy(
            QSizePolicy.Ignored,
            QSizePolicy.Preferred,
        )
        contenido = QVBoxLayout(self.scrollAreaWidgetContents)
        contenido.setObjectName("layout_scroll_lateral")
        contenido.setContentsMargins(
            self.MARGEN_LATERAL_IZQ,
            0,
            self.MARGEN_LATERAL_DER,
            0,
        )
        contenido.setSpacing(10)

        self._crear_informacion_general(contenido)

        self.stackedWidget_seccion = CurrentPageStackedWidget(self.scrollAreaWidgetContents)
        self.stackedWidget_seccion.setObjectName("stackedWidget_seccion")
        self.stackedWidget_seccion.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self._crear_seccion_columna()
        self._crear_seccion_viga()
        contenido.addWidget(self.stackedWidget_seccion)

        contenido.addItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Expanding))
        self.scrollArea.setWidget(self.scrollAreaWidgetContents)
        self.verticalLayout.addWidget(self.scrollArea, 1)

    def _crear_informacion_general(self, parent_layout):
        self.groupBox = QFrame(self.scrollAreaWidgetContents)
        self.groupBox.setObjectName("groupBox")
        caja = self._card_layout(self.groupBox, "Información general")
        grid = self._form_layout(caja)

        self.label = QLabel(caja)
        self.label.setObjectName("label")
        self.proyecto_nombre = self._line_edit("proyecto_nombre", caja)
        self._add_form_row(grid, 0, self.label, self.proyecto_nombre)

        self.label_2 = QLabel(caja)
        self.label_2.setObjectName("label_2")
        self.proyecto_ingeniero = self._line_edit("proyecto_ingeniero", caja)
        self._add_form_row(grid, 1, self.label_2, self.proyecto_ingeniero)

        self.label_3 = QLabel(caja)
        self.label_3.setObjectName("label_3")
        self.proyecto_seccion = self._line_edit("proyecto_seccion", caja)
        self.proyecto_seccion.setReadOnly(False)
        self.proyecto_seccion.setInputMask("")
        self._add_form_row(grid, 2, self.label_3, self.proyecto_seccion)

        self.disenar_columna_nombre = self.proyecto_seccion
        self.disenar_viga_nombre = self.proyecto_seccion
        parent_layout.addWidget(self.groupBox)

    def _crear_botones_calculo(self):
        self.stackedWidget_botones = QStackedWidget(self.frame)
        self.stackedWidget_botones.setObjectName("stackedWidget_botones")
        self.stackedWidget_botones.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Fixed,
        )

        margen_derecho_boton = (
            self.MARGEN_LATERAL_DER
            + self.scrollArea.verticalScrollBar().sizeHint().width()
        )

        self.pg_boton_columna = QWidget()
        layout_col = QHBoxLayout(self.pg_boton_columna)
        layout_col.setContentsMargins(
            self.MARGEN_LATERAL_IZQ,
            0,
            margen_derecho_boton,
            0,
        )
        self.btn_calcular_columna = QPushButton(self.pg_boton_columna)
        self.btn_calcular_columna.setObjectName("btn_calcular_columna")
        self.btn_calcular_columna.setMinimumHeight(34)
        self.btn_calcular_columna.setMaximumHeight(34)
        layout_col.addWidget(self.btn_calcular_columna)
        self.stackedWidget_botones.addWidget(self.pg_boton_columna)

        self.pg_boton_viga = QWidget()
        layout_vig = QHBoxLayout(self.pg_boton_viga)
        layout_vig.setContentsMargins(
            self.MARGEN_LATERAL_IZQ,
            0,
            margen_derecho_boton,
            0,
        )
        self.btn_calcular_viga = QPushButton(self.pg_boton_viga)
        self.btn_calcular_viga.setObjectName("btn_calcular_viga")
        self.btn_calcular_viga.setMinimumHeight(34)
        self.btn_calcular_viga.setMaximumHeight(34)
        layout_vig.addWidget(self.btn_calcular_viga)
        self.stackedWidget_botones.addWidget(self.pg_boton_viga)

        self.verticalLayout.addWidget(self.stackedWidget_botones)

    def _crear_area_grafica(self):
        self.frame_central = QFrame(self.frame_2)
        self.frame_central.setObjectName("frame_central")
        self.frame_central.setFrameShape(QFrame.NoFrame)
        self.frame_central.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        layout = QVBoxLayout(self.frame_central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.frame_vista = QFrame(self.frame_central)
        self.frame_vista.setObjectName("frame_vista")
        self.frame_vista.setFrameShape(QFrame.StyledPanel)

        vista_layout = QVBoxLayout(self.frame_vista)
        vista_layout.setContentsMargins(8, 8, 8, 8)
        vista_layout.setSpacing(0)

        self.cuadricula_seccion = QWidget(self.frame_vista)
        self.cuadricula_seccion.setObjectName("cuadricula_seccion")
        self.cuadricula_seccion.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        vista_layout.addWidget(self.cuadricula_seccion, 1)

        layout.addWidget(self.frame_vista, 1)
        self.horizontalLayout_2.addWidget(self.frame_central, 1)

    # ------------------------------------------------------------------
    # PANEL DERECHO / RESUMEN
    # ------------------------------------------------------------------
    def _crear_panel_resumen(self):
        self.frame_resumen_wrapper = QFrame(self.frame_2)
        self.frame_resumen_wrapper.setObjectName("frame_resumen_wrapper")
        self.frame_resumen_wrapper.setMinimumWidth(self.PANEL_RESUMEN_ANCHO)
        self.frame_resumen_wrapper.setMaximumWidth(self.PANEL_RESUMEN_ANCHO)
        self.frame_resumen_wrapper.setFrameShape(QFrame.NoFrame)

        wrapper_layout = QHBoxLayout(self.frame_resumen_wrapper)
        wrapper_layout.setContentsMargins(0, 0, 0, 0)
        wrapper_layout.setSpacing(0)

        self.frame_resumen = QFrame(self.frame_resumen_wrapper)
        self.frame_resumen.setObjectName("frame_resumen")
        self.frame_resumen.setMinimumWidth(self.PANEL_RESUMEN_ANCHO)
        self.frame_resumen.setMaximumWidth(self.PANEL_RESUMEN_ANCHO)
        self.frame_resumen.setFrameShape(QFrame.NoFrame)

        layout = QVBoxLayout(self.frame_resumen)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self._crear_encabezado_resumen(layout)
        self._crear_scroll_resumen(layout)
        self._crear_panel_resumen_colapsado(wrapper_layout)

        wrapper_layout.addWidget(self.frame_resumen)
        self.horizontalLayout_2.addWidget(self.frame_resumen_wrapper)

        self.btn_ocultar_resumen.clicked.connect(lambda: self.set_panel_resumen_visible(False))
        self.btn_mostrar_resumen.clicked.connect(lambda: self.set_panel_resumen_visible(True))

    def _crear_encabezado_resumen(self, parent_layout):
        self.frame_resumen_header = QFrame(self.frame_resumen)
        self.frame_resumen_header.setObjectName("frame_resumen_header")

        header_layout = QHBoxLayout(self.frame_resumen_header)
        header_layout.setContentsMargins(8, 4, 0, 0)
        header_layout.setSpacing(6)

        self.label_resumen_titulo = self._titulo("Resumen de la sección")
        header_layout.addWidget(self.label_resumen_titulo, 1)

        self.btn_ocultar_resumen = QToolButton(self.frame_resumen_header)
        self.btn_ocultar_resumen.setObjectName("btn_ocultar_resumen")
        self.btn_ocultar_resumen.setAutoRaise(True)
        self.btn_ocultar_resumen.setCursor(Qt.PointingHandCursor)
        self.btn_ocultar_resumen.setMinimumSize(QSize(26, 24))
        self.btn_ocultar_resumen.setMaximumSize(QSize(26, 24))
        header_layout.addWidget(self.btn_ocultar_resumen)

        parent_layout.addWidget(self.frame_resumen_header)

    def _crear_scroll_resumen(self, parent_layout):
        self.scrollArea_resumen = QScrollArea(self.frame_resumen)
        self.scrollArea_resumen.setObjectName("scrollArea_resumen")
        self.scrollArea_resumen.setWidgetResizable(True)
        self.scrollArea_resumen.setFrameShape(QFrame.NoFrame)
        self.scrollArea_resumen.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scrollArea_resumen.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        self.frame_resumen_contenido = QWidget()
        self.frame_resumen_contenido.setObjectName("frame_resumen_contenido")
        self._summary_rows = {}
        self.layout_resumen_contenido = QVBoxLayout(self.frame_resumen_contenido)
        self.layout_resumen_contenido.setContentsMargins(8, 0, 8, 8)
        self.layout_resumen_contenido.setSpacing(10)

        self._crear_materiales_resumen()
        self._crear_dimensiones_resumen()
        self._crear_refuerzo_longitudinal_resumen()
        self._crear_refuerzo_transversal_resumen()
        self._crear_propiedades_resumen()

        self.layout_resumen_contenido.addStretch(1)
        self.scrollArea_resumen.setWidget(self.frame_resumen_contenido)
        parent_layout.addWidget(self.scrollArea_resumen, 1)

    def _crear_materiales_resumen(self):
        self.groupBox_2 = self._crear_card_resumen("Materiales")
        grid = self._form_layout(self.groupBox_2.contenido)

        self.label_4 = QLabel(self.groupBox_2)
        self.label_4.setObjectName("label_4")
        self.proyecto_fc = self._value_label("proyecto_fc", self.groupBox_2, suffix="kg/cm²")
        self.label_6 = QLabel(self.groupBox_2)
        self.label_6.setObjectName("label_6")
        self.label_6.hide()
        self._add_summary_row(grid, 0, self.label_4, self.proyecto_fc)

        self.label_5 = QLabel(self.groupBox_2)
        self.label_5.setObjectName("label_5")
        self.proyecto_fy = self._value_label("proyecto_fy", self.groupBox_2, suffix="kg/cm²")
        self.label_7 = QLabel(self.groupBox_2)
        self.label_7.setObjectName("label_7")
        self.label_7.hide()
        self._add_summary_row(grid, 1, self.label_5, self.proyecto_fy)

        self.layout_resumen_contenido.addWidget(self.groupBox_2)

    def _crear_dimensiones_resumen(self):
        self.card_dimensiones = self._crear_card_resumen("Dimensiones")
        grid = self._form_layout(self.card_dimensiones.contenido)

        self.lbl_resumen_b = QLabel(self.card_dimensiones)
        self.valor_resumen_b = self._value_label("valor_resumen_b", self.card_dimensiones)
        self._add_summary_row(grid, 0, self.lbl_resumen_b, self.valor_resumen_b)

        self.lbl_resumen_h = QLabel(self.card_dimensiones)
        self.valor_resumen_h = self._value_label("valor_resumen_h", self.card_dimensiones)
        self._add_summary_row(grid, 1, self.lbl_resumen_h, self.valor_resumen_h)

        self.lbl_resumen_ag = QLabel(self.card_dimensiones)
        self.valor_resumen_ag = self._value_label("valor_resumen_ag", self.card_dimensiones)
        self._add_summary_row(grid, 2, self.lbl_resumen_ag, self.valor_resumen_ag)

        self.layout_resumen_contenido.addWidget(self.card_dimensiones)

    def _crear_refuerzo_longitudinal_resumen(self):
        self.card_armado = self._crear_card_resumen("Refuerzo longitudinal")
        grid = self._form_layout(self.card_armado.contenido)

        self.lbl_resumen_barras = QLabel(self.card_armado)
        self.valor_resumen_barras = self._value_label("valor_resumen_barras", self.card_armado)
        self._add_summary_row(grid, 0, self.lbl_resumen_barras, self.valor_resumen_barras)

        self.lbl_resumen_dx = QLabel(self.card_armado)
        self.valor_resumen_dx = self._value_label("valor_resumen_dx", self.card_armado)
        self._add_summary_row(grid, 1, self.lbl_resumen_dx, self.valor_resumen_dx)

        self.lbl_resumen_de = QLabel(self.card_armado)
        self.valor_resumen_de = self._value_label("valor_resumen_de", self.card_armado)
        self._add_summary_row(grid, 2, self.lbl_resumen_de, self.valor_resumen_de)

        self.lbl_resumen_capas_x = QLabel(self.card_armado)
        self.valor_resumen_capas_x = self._value_label("valor_resumen_capas_x", self.card_armado)
        self._add_summary_row(grid, 3, self.lbl_resumen_capas_x, self.valor_resumen_capas_x)

        self.lbl_resumen_capas_y = QLabel(self.card_armado)
        self.valor_resumen_capas_y = self._value_label("valor_resumen_capas_y", self.card_armado)
        self._add_summary_row(grid, 4, self.lbl_resumen_capas_y, self.valor_resumen_capas_y)

        self.layout_resumen_contenido.addWidget(self.card_armado)

    def _crear_refuerzo_transversal_resumen(self):
        self.card_transversal = self._crear_card_resumen("Refuerzo transversal")
        grid = self._form_layout(self.card_transversal.contenido)

        self.lbl_resumen_ramales_x = QLabel(self.card_transversal)
        self.valor_resumen_ramales_x = self._value_label("valor_resumen_ramales_x", self.card_transversal)
        self._add_summary_row(grid, 0, self.lbl_resumen_ramales_x, self.valor_resumen_ramales_x)

        self.lbl_resumen_ramales_y = QLabel(self.card_transversal)
        self.valor_resumen_ramales_y = self._value_label("valor_resumen_ramales_y", self.card_transversal)
        self._add_summary_row(grid, 1, self.lbl_resumen_ramales_y, self.valor_resumen_ramales_y)

        self.lbl_resumen_estribo = QLabel(self.card_transversal)
        self.valor_resumen_estribo = self._value_label("valor_resumen_estribo", self.card_transversal)
        self._add_summary_row(grid, 2, self.lbl_resumen_estribo, self.valor_resumen_estribo)

        self.lbl_resumen_sep = QLabel(self.card_transversal)
        self.valor_resumen_sep = self._value_label("valor_resumen_sep", self.card_transversal)
        self._add_summary_row(grid, 3, self.lbl_resumen_sep, self.valor_resumen_sep)

        self.layout_resumen_contenido.addWidget(self.card_transversal)

    def _crear_propiedades_resumen(self):
        self.stackedWidget = CurrentPageStackedWidget(self.frame_resumen_contenido)
        self.stackedWidget.setObjectName("stackedWidget")
        self.stackedWidget.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self._crear_propiedades_columna()
        self._crear_propiedades_viga()
        self.layout_resumen_contenido.addWidget(self.stackedWidget)

    def _crear_panel_resumen_colapsado(self, wrapper_layout):
        self.frame_resumen_colapsado = QFrame(self.frame_resumen_wrapper)
        self.frame_resumen_colapsado.setObjectName("frame_resumen_colapsado")
        self.frame_resumen_colapsado.setMinimumWidth(self.PANEL_RESUMEN_COLAPSADO_ANCHO)
        self.frame_resumen_colapsado.setMaximumWidth(self.PANEL_RESUMEN_COLAPSADO_ANCHO)

        colapsado_layout = QVBoxLayout(self.frame_resumen_colapsado)
        colapsado_layout.setContentsMargins(0, 4, 0, 0)
        colapsado_layout.setSpacing(0)

        self.btn_mostrar_resumen = QToolButton(self.frame_resumen_colapsado)
        self.btn_mostrar_resumen.setObjectName("btn_mostrar_resumen")
        self.btn_mostrar_resumen.setAutoRaise(True)
        self.btn_mostrar_resumen.setCursor(Qt.PointingHandCursor)
        self.btn_mostrar_resumen.setMinimumSize(QSize(28, 28))
        self.btn_mostrar_resumen.setMaximumSize(QSize(28, 28))
        colapsado_layout.addWidget(self.btn_mostrar_resumen, 0, Qt.AlignTop | Qt.AlignHCenter)
        colapsado_layout.addStretch(1)
        self.frame_resumen_colapsado.hide()

        wrapper_layout.addWidget(self.frame_resumen_colapsado)

    def set_panel_resumen_visible(self, visible=True):
        self.frame_resumen.setVisible(visible)
        self.frame_resumen_colapsado.setVisible(not visible)

        ancho = self.PANEL_RESUMEN_ANCHO if visible else self.PANEL_RESUMEN_COLAPSADO_ANCHO
        self.frame_resumen_wrapper.setMinimumWidth(ancho)
        self.frame_resumen_wrapper.setMaximumWidth(ancho)

    # ------------------------------------------------------------------
    # FORMULARIOS DE COLUMNA Y VIGA
    # ------------------------------------------------------------------
    def _crear_seccion_columna(self):
        self.pg_columna = QWidget()
        self.pg_columna.setObjectName("pg_columna")
        self.pg_columna.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        layout = QVBoxLayout(self.pg_columna)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self._crear_columna_geometria(layout)
        self._crear_columna_recubrimiento(layout)
        self._crear_columna_refuerzo_longitudinal(layout)
        self._crear_columna_refuerzo_transversal(layout)
        self._crear_columna_carga_axial(layout)

        self.stackedWidget_seccion.addWidget(self.pg_columna)

    def _crear_seccion_viga(self):
        self.pg_viga = QWidget()
        self.pg_viga.setObjectName("pg_viga")
        self.pg_viga.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        layout = QVBoxLayout(self.pg_viga)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self._crear_viga_geometria(layout)
        self._crear_viga_recubrimiento(layout)
        self._crear_viga_refuerzo_inferior(layout)
        self._crear_viga_refuerzo_superior(layout)
        self._crear_viga_refuerzo_transversal(layout)

        self.stackedWidget_seccion.addWidget(self.pg_viga)

    def _crear_columna_geometria(self, parent_layout):
        self.groupBox_10 = QFrame(self.pg_columna)
        self.groupBox_10.setObjectName("groupBox_10")
        caja = self._card_layout(self.groupBox_10, "Geometría")
        grid = self._form_layout(caja)

        self.label_24 = QLabel(caja)
        self.label_24.setObjectName("label_24")
        self.columna_base = self._line_edit("columna_base", caja)
        self.label_26 = QLabel(caja)
        self.label_26.setObjectName("label_26")
        self._add_form_row(grid, 0, self.label_24, self.columna_base, self.label_26)

        self.label_25 = QLabel(caja)
        self.label_25.setObjectName("label_25")
        self.columna_altura = self._line_edit("columna_altura", caja)
        self.label_27 = QLabel(caja)
        self.label_27.setObjectName("label_27")
        self._add_form_row(grid, 1, self.label_25, self.columna_altura, self.label_27)
        parent_layout.addWidget(self.groupBox_10)

    def _crear_columna_recubrimiento(self, parent_layout):
        self.groupBox_11 = QFrame(self.pg_columna)
        self.groupBox_11.setObjectName("groupBox_11")
        caja = self._card_layout(self.groupBox_11, "Recubrimiento")
        grid = self._form_layout(caja)

        self.label_28 = QLabel(caja)
        self.label_28.setObjectName("label_28")
        self.columna_recubrimiento = self._line_edit("columna_recubrimiento", caja)
        self.label_29 = QLabel(caja)
        self.label_29.setObjectName("label_29")
        self._add_form_row(grid, 0, self.label_28, self.columna_recubrimiento, self.label_29)
        parent_layout.addWidget(self.groupBox_11)

    def _crear_columna_refuerzo_longitudinal(self, parent_layout):
        self.groupBox_13 = QFrame(self.pg_columna)
        self.groupBox_13.setObjectName("groupBox_13")
        caja = self._card_layout(self.groupBox_13, "Refuerzo longitudinal")
        grid = self._form_layout(caja)

        self.label_35 = QLabel(caja)
        self.label_35.setObjectName("label_35")
        self.columna_varillas_x = self._line_edit("columna_varillas_x", caja)
        self._add_form_row(grid, 0, self.label_35, self.columna_varillas_x)

        self.label_38 = QLabel(caja)
        self.label_38.setObjectName("label_38")
        self.columna_varillas_y = self._line_edit("columna_varillas_y", caja)
        self._add_form_row(grid, 1, self.label_38, self.columna_varillas_y)

        self.label_39 = QLabel(caja)
        self.label_39.setObjectName("label_39")
        self.columna_diametro_borde = self._combo_diametros("columna_diametro_borde", caja)
        self.label_40 = QLabel(caja)
        self.label_40.setObjectName("label_40")
        self._add_form_row(grid, 2, self.label_39, self.columna_diametro_borde, self.label_40)

        self.label_48 = QLabel(caja)
        self.label_48.setObjectName("label_48")
        self.columna_diametro_esquina = self._combo_diametros("columna_diametro_esquina", caja)
        self.label_47 = QLabel(caja)
        self.label_47.setObjectName("label_47")
        self._add_form_row(grid, 3, self.label_48, self.columna_diametro_esquina, self.label_47)
        parent_layout.addWidget(self.groupBox_13)

    def _crear_columna_refuerzo_transversal(self, parent_layout):
        self.groupBox_14 = QFrame(self.pg_columna)
        self.groupBox_14.setObjectName("groupBox_14")
        caja = self._card_layout(self.groupBox_14, "Refuerzo transversal")
        grid = self._form_layout(caja)

        self.label_36 = QLabel(caja)
        self.label_36.setObjectName("label_36")
        self.columna_ramales_x = self._line_edit("columna_ramales_x", caja)
        self._add_form_row(grid, 0, self.label_36, self.columna_ramales_x)

        self.label_37 = QLabel(caja)
        self.label_37.setObjectName("label_37")
        self.columna_ramales_y = self._line_edit("columna_ramales_y", caja)
        self._add_form_row(grid, 1, self.label_37, self.columna_ramales_y)

        self.label_41 = QLabel(caja)
        self.label_41.setObjectName("label_41")
        self.columna_diametro_estribo = self._combo_diametros("columna_diametro_estribo", caja)
        self.label_42 = QLabel(caja)
        self.label_42.setObjectName("label_42")
        self._add_form_row(grid, 2, self.label_41, self.columna_diametro_estribo, self.label_42)

        self.label_43 = QLabel(caja)
        self.label_43.setObjectName("label_43")
        self.columna_espaciamiento_estribo = self._line_edit("columna_espaciamiento_estribo", caja)
        self.label_44 = QLabel(caja)
        self.label_44.setObjectName("label_44")
        self._add_form_row(grid, 3, self.label_43, self.columna_espaciamiento_estribo, self.label_44)
        parent_layout.addWidget(self.groupBox_14)

    def _crear_columna_carga_axial(self, parent_layout):
        self.groupBox_6 = QFrame(self.pg_columna)
        self.groupBox_6.setObjectName("groupBox_6")
        caja = self._card_layout(self.groupBox_6, "Carga axial")
        grid = self._form_layout(caja)

        self.label_49 = QLabel(caja)
        self.label_49.setObjectName("label_49")
        self.columna_carga_axial = self._line_edit("columna_carga_axial", caja)
        self.label_50 = QLabel(caja)
        self.label_50.setObjectName("label_50")
        self._add_form_row(grid, 0, self.label_49, self.columna_carga_axial, self.label_50)
        parent_layout.addWidget(self.groupBox_6)

    def _crear_viga_geometria(self, parent_layout):
        self.groupBox_19 = QFrame(self.pg_viga)
        self.groupBox_19.setObjectName("groupBox_19")
        caja = self._card_layout(self.groupBox_19, "Geometría")
        grid = self._form_layout(caja)

        self.label_58 = QLabel(caja)
        self.label_58.setObjectName("label_58")
        self.viga_base = self._line_edit("viga_base", caja)
        self.label_60 = QLabel(caja)
        self.label_60.setObjectName("label_60")
        self._add_form_row(grid, 0, self.label_58, self.viga_base, self.label_60)

        self.label_59 = QLabel(caja)
        self.label_59.setObjectName("label_59")
        self.viga_altura = self._line_edit("viga_altura", caja)
        self.label_61 = QLabel(caja)
        self.label_61.setObjectName("label_61")
        self._add_form_row(grid, 1, self.label_59, self.viga_altura, self.label_61)
        parent_layout.addWidget(self.groupBox_19)

    def _crear_viga_recubrimiento(self, parent_layout):
        self.groupBox_21 = QFrame(self.pg_viga)
        self.groupBox_21.setObjectName("groupBox_21")
        caja = self._card_layout(self.groupBox_21, "Recubrimiento")
        grid = self._form_layout(caja)

        self.label_66 = QLabel(caja)
        self.label_66.setObjectName("label_66")
        self.viga_recubrimiento = self._line_edit("viga_recubrimiento", caja)
        self.label_67 = QLabel(caja)
        self.label_67.setObjectName("label_67")
        self._add_form_row(grid, 0, self.label_66, self.viga_recubrimiento, self.label_67)
        parent_layout.addWidget(self.groupBox_21)

    def _crear_viga_refuerzo_inferior(self, parent_layout):
        self.groupBox_20 = QFrame(self.pg_viga)
        self.groupBox_20.setObjectName("groupBox_20")
        caja = self._card_layout(self.groupBox_20, "Refuerzo longitudinal inferior")
        grid = self._form_layout(caja)

        self.label_62 = QLabel(caja)
        self.label_62.setObjectName("label_62")
        self.viga_varillas_inferiores = self._line_edit("viga_varillas_inferiores", caja)
        self._add_form_row(grid, 0, self.label_62, self.viga_varillas_inferiores)

        self.label_64 = QLabel(caja)
        self.label_64.setObjectName("label_64")
        self.viga_diametro_inferior = self._combo_diametros("viga_diametro_inferior", caja)
        self.label_63 = QLabel(caja)
        self.label_63.setObjectName("label_63")
        self._add_form_row(grid, 1, self.label_64, self.viga_diametro_inferior, self.label_63)
        parent_layout.addWidget(self.groupBox_20)

    def _crear_viga_refuerzo_superior(self, parent_layout):
        self.groupBox_22 = QFrame(self.pg_viga)
        self.groupBox_22.setObjectName("groupBox_22")
        caja = self._card_layout(self.groupBox_22, "Refuerzo longitudinal superior")
        grid = self._form_layout(caja)

        self.label_70 = QLabel(caja)
        self.label_70.setObjectName("label_70")
        self.viga_varillas_superiores = self._line_edit("viga_varillas_superiores", caja)
        self._add_form_row(grid, 0, self.label_70, self.viga_varillas_superiores)

        self.label_72 = QLabel(caja)
        self.label_72.setObjectName("label_72")
        self.viga_diametro_superior = self._combo_diametros("viga_diametro_superior", caja)
        self.label_71 = QLabel(caja)
        self.label_71.setObjectName("label_71")
        self._add_form_row(grid, 1, self.label_72, self.viga_diametro_superior, self.label_71)
        parent_layout.addWidget(self.groupBox_22)

    def _crear_viga_refuerzo_transversal(self, parent_layout):
        self.groupBox_23 = QFrame(self.pg_viga)
        self.groupBox_23.setObjectName("groupBox_23")
        caja = self._card_layout(self.groupBox_23, "Refuerzo transversal")
        grid = self._form_layout(caja)

        self.label_68 = QLabel(caja)
        self.label_68.setObjectName("label_68")
        self.viga_diametro_estribo = self._combo_diametros("viga_diametro_estribo", caja)
        self.label_69 = QLabel(caja)
        self.label_69.setObjectName("label_69")
        self._add_form_row(grid, 0, self.label_68, self.viga_diametro_estribo, self.label_69)

        self.label_73 = QLabel(caja)
        self.label_73.setObjectName("label_73")
        self.viga_espaciamiento_estribo = self._line_edit("viga_espaciamiento_estribo", caja)
        self.label_74 = QLabel(caja)
        self.label_74.setObjectName("label_74")
        self._add_form_row(grid, 1, self.label_73, self.viga_espaciamiento_estribo, self.label_74)
        parent_layout.addWidget(self.groupBox_23)

    def _crear_propiedades_columna(self):
        self.pg_p_columna = QWidget()
        self.pg_p_columna.setObjectName("pg_p_columna")
        layout = QVBoxLayout(self.pg_p_columna)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.groupBox_5 = self._crear_card_resumen("Propiedades")
        grid = self._form_layout(self.groupBox_5.contenido)

        self.label_19 = QLabel(self.groupBox_5)
        self.label_19.setObjectName("label_19")
        self.columna_area_gruesa = self._value_label("columna_area_gruesa", self.groupBox_5, suffix="cm²")
        self.label_21 = QLabel(self.groupBox_5)
        self.label_21.setObjectName("label_21")
        self.label_21.hide()
        self._add_summary_row(grid, 0, self.label_19, self.columna_area_gruesa)

        self.label_20 = QLabel(self.groupBox_5)
        self.label_20.setObjectName("label_20")
        self.columna_total_as = self._value_label("columna_total_as", self.groupBox_5, suffix="cm²")
        self.label_23 = QLabel(self.groupBox_5)
        self.label_23.setObjectName("label_23")
        self.label_23.hide()
        self._add_summary_row(grid, 1, self.label_20, self.columna_total_as)

        self.label_31 = QLabel(self.groupBox_5)
        self.label_31.setObjectName("label_31")
        self.columna_rho = self._value_label("columna_rho", self.groupBox_5, suffix="%")
        self.label_30 = QLabel(self.groupBox_5)
        self.label_30.setObjectName("label_30")
        self.label_30.hide()
        self._add_summary_row(grid, 2, self.label_31, self.columna_rho)

        layout.addWidget(self.groupBox_5)
        self.stackedWidget.addWidget(self.pg_p_columna)

    def _crear_propiedades_viga(self):
        self.pg_p_viga = QWidget()
        self.pg_p_viga.setObjectName("pg_p_viga")
        layout = QVBoxLayout(self.pg_p_viga)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.groupBox_4 = self._crear_card_resumen("Propiedades")
        grid = self._form_layout(self.groupBox_4.contenido)

        self.label_11 = QLabel(self.groupBox_4)
        self.label_11.setObjectName("label_11")
        self.viga_area_gruesa = self._value_label("viga_area_gruesa", self.groupBox_4, suffix="cm²")
        self.label_13 = QLabel(self.groupBox_4)
        self.label_13.setObjectName("label_13")
        self.label_13.hide()
        self._add_summary_row(grid, 0, self.label_11, self.viga_area_gruesa)

        self.label_12 = QLabel(self.groupBox_4)
        self.label_12.setObjectName("label_12")
        self.viga_as_sup = self._value_label("viga_as_sup", self.groupBox_4, suffix="cm²")
        self.label_14 = QLabel(self.groupBox_4)
        self.label_14.setObjectName("label_14")
        self.label_14.hide()
        self._add_summary_row(grid, 1, self.label_12, self.viga_as_sup)

        self.label_16 = QLabel(self.groupBox_4)
        self.label_16.setObjectName("label_16")
        self.viga_as_inf = self._value_label("viga_as_inf", self.groupBox_4, suffix="cm²")
        self.label_15 = QLabel(self.groupBox_4)
        self.label_15.setObjectName("label_15")
        self.label_15.hide()
        self._add_summary_row(grid, 2, self.label_16, self.viga_as_inf)

        self.label_34 = QLabel(self.groupBox_4)
        self.label_34.setObjectName("label_34")
        self.viga_rho_sup = self._value_label("viga_rho_sup", self.groupBox_4, suffix="%")
        self.label_33 = QLabel(self.groupBox_4)
        self.label_33.setObjectName("label_33")
        self.label_33.hide()
        self._add_summary_row(grid, 3, self.label_34, self.viga_rho_sup)

        self.label_45 = QLabel(self.groupBox_4)
        self.label_45.setObjectName("label_45")
        self.viga_rho_inf = self._value_label("viga_rho_inf", self.groupBox_4, suffix="%")
        self.label_46 = QLabel(self.groupBox_4)
        self.label_46.setObjectName("label_46")
        self.label_46.hide()
        self._add_summary_row(grid, 4, self.label_45, self.viga_rho_inf)

        layout.addWidget(self.groupBox_4)
        self.stackedWidget.addWidget(self.pg_p_viga)

    # ------------------------------------------------------------------
    # MENÚS Y TOOLBAR
    # ------------------------------------------------------------------
    def _crear_menus_y_toolbar(self, ventana_principal):
        self.menubar = QMenuBar(ventana_principal)
        self.menubar.setObjectName("menubar")

        self.menuArchivo = QMenu(self.menubar)
        self.menuArchivo.setObjectName("menuArchivo")
        self.menuDefinir = QMenu(self.menubar)
        self.menuDefinir.setObjectName("menuDefinir")
        self.menuMaterial = QMenu(self.menuDefinir)
        self.menuMaterial.setObjectName("menuMaterial")
        self.menuMostrar = QMenu(self.menubar)
        self.menuMostrar.setObjectName("menuMostrar")
        self.menuReporte = QMenu(self.menubar)
        self.menuReporte.setObjectName("menuReporte")
        self.menuAyuda = QMenu(self.menubar)
        self.menuAyuda.setObjectName("menuAyuda")

        ventana_principal.setMenuBar(self.menubar)

        self.toolBar = QToolBar(ventana_principal)
        self.toolBar.setObjectName("toolBar")
        self.toolBar.setMovable(False)
        self.toolBar.setIconSize(QSize(20, 20))
        self.toolBar.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        ventana_principal.addToolBar(Qt.TopToolBarArea, self.toolBar)

        self.menubar.addAction(self.menuArchivo.menuAction())
        self.menubar.addAction(self.menuDefinir.menuAction())
        self.menubar.addAction(self.menuMostrar.menuAction())
        self.menubar.addAction(self.menuReporte.menuAction())
        self.menubar.addAction(self.menuAyuda.menuAction())

        self.menuArchivo.addAction(self.actionNuevo)
        self.menuArchivo.addAction(self.actionAbrir)
        self.menuArchivo.addAction(self.actionGuardar)
        self.menuArchivo.addAction(self.actionGuardar_como)
        self.menuArchivo.addSeparator()
        self.menuArchivo.addAction(self.actionSalir)

        self.menuDefinir.addAction(self.menuMaterial.menuAction())
        self.menuDefinir.addSeparator()
        self.menuDefinir.addAction(self.actionCapas_de_Fibras)
        self.menuDefinir.addAction(self.actionParametros_Analisis)
        self.menuMaterial.addAction(self.actionHormig_n_2)
        self.menuMaterial.addAction(self.actionAcero_2)
        self.menuMaterial.setIcon(self._icono("New folder/ingreso_materiales.png"))

        self.menuMostrar.addAction(self.actionDiagrama_de_iteracion)
        self.menuMostrar.addAction(self.actionDiagrama_M_C)
        self.menuMostrar.addAction(self.actionDiagrama_ASCE)
        self.menuMostrar.addSeparator()
        self.menuMostrar.addAction(self.actionCapas_de_Fibras_2)

        self.menuReporte.addAction(self.actionExportar_PDF)
        self.menuAyuda.addAction(self.actionDocumentaci_n)
        
        self.toolBar.addAction(self.actionNuevo)
        self.toolBar.addAction(self.actionAbrir)
        self.toolBar.addAction(self.actionGuardar)

    # ------------------------------------------------------------------
    # HELPERS
    # ------------------------------------------------------------------
    def _actualizar_geometria_paneles(self):
        self.stackedWidget_seccion.updateGeometry()
        self.stackedWidget.updateGeometry()
        self.scrollAreaWidgetContents.updateGeometry()
        self.frame_resumen_contenido.updateGeometry()

    def set_summary_row_visible(self, nombre_widget, visible=True):
        widgets = getattr(self, "_summary_rows", {}).get(nombre_widget, ())

        for widget in widgets:
            widget.setVisible(visible)

    def _actualizar_visibilidad_resumen(self):
        """Oculta filas del resumen que no aplican al tipo seleccionado."""
        es_viga = self.seccion_analisis.currentIndex() == 1

        # En vigas no existen ramales X/Y. Solo se muestran diámetro de estribo
        # y separación en el bloque de refuerzo transversal.
        self.set_summary_row_visible("lbl_resumen_ramales_x", not es_viga)
        self.set_summary_row_visible("lbl_resumen_ramales_y", not es_viga)

        self._actualizar_geometria_paneles()

    def _titulo(self, texto):
        label = QLabel(texto)
        font = QFont()
        font.setBold(True)
        label.setFont(font)
        label.setMinimumHeight(22)
        return label

    def _card_layout(self, frame, titulo):
        frame.setFrameShape(QFrame.StyledPanel)
        frame.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        label = QLabel(titulo, frame)
        label.setObjectName(f"titulo_{frame.objectName()}")
        font = QFont()
        font.setBold(True)
        label.setFont(font)
        label.setMinimumHeight(26)
        label.setMaximumHeight(26)
        label.setContentsMargins(10, 0, 10, 0)
        layout.addWidget(label)

        contenido = QWidget(frame)
        contenido.setObjectName(f"contenido_{frame.objectName()}")
        contenido.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        layout.addWidget(contenido)

        frame.contenido = contenido
        frame.titulo = label
        return contenido

    def _crear_card_resumen(self, titulo):
        frame = QFrame(self.frame_resumen_contenido)
        frame.setObjectName("card_" + titulo.lower().replace(" ", "_"))
        frame.setFrameShape(QFrame.StyledPanel)
        frame.contenido = self._card_layout(frame, titulo)
        return frame

    def _form_layout(self, parent, margins=(22, 14, 22, 10)):
        grid = QGridLayout(parent)
        grid.setContentsMargins(*margins)
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(10)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 0)
        grid.setColumnStretch(2, 0)
        return grid

    def _add_form_row(self, grid, row, label, field, unit=None):
        label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        label.setMinimumHeight(24)

        field.setMinimumWidth(self.CAMPO_ANCHO)
        field.setMaximumWidth(self.CAMPO_ANCHO)
        field.setMinimumHeight(24)
        field.setMaximumHeight(24)

        grid.addWidget(label, row, 0)
        grid.addWidget(field, row, 1)

        if unit is None:
            unit = QLabel("")
        unit.setMinimumWidth(self.UNIDAD_ANCHO)
        unit.setMinimumHeight(24)
        grid.addWidget(unit, row, 2)

    def _add_summary_row(self, grid, row, label, value, unit=None):
        label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        value.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        label.setMinimumHeight(24)
        value.setMinimumHeight(24)

        grid.addWidget(label, row, 0)
        grid.addWidget(value, row, 1, 1, 2)

        if unit is not None:
            unit.hide()

        key_label = label.objectName()
        key_value = value.objectName()
        widgets = (label, value) if unit is None else (label, value, unit)

        if key_label:
            self._summary_rows[key_label] = widgets
        if key_value:
            self._summary_rows[key_value] = widgets

    def _line_edit(self, object_name, parent, read_only=False):
        widget = QLineEdit(parent)
        widget.setObjectName(object_name)
        widget.setMinimumWidth(self.CAMPO_ANCHO)
        widget.setMaximumWidth(self.CAMPO_ANCHO)
        widget.setMinimumHeight(24)
        widget.setMaximumHeight(24)
        widget.setReadOnly(read_only)
        return widget

    def _value_label(self, object_name, parent, suffix=""):
        label = ValueLabel(parent, suffix=suffix)
        label.setObjectName(object_name)
        label.setMinimumHeight(24)
        label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        return label

    def _combo_diametros(self, object_name, parent):
        combo = QComboBox(parent)
        combo.setObjectName(object_name)
        combo.setEditable(True)
        combo.setMinimumWidth(self.COMBO_ANCHO)
        combo.setMaximumWidth(self.COMBO_ANCHO)
        combo.setMinimumHeight(24)
        combo.setMaximumHeight(24)

        for valor in ("8", "10", "12", "14", "16", "18", "20", "22", "25", "28", "32"):
            combo.addItem(valor)

        return combo

    # ------------------------------------------------------------------
    # TEXTOS
    # ------------------------------------------------------------------
    def retranslateUi(self, ventana_principal):
        ventana_principal.setWindowTitle(QCoreApplication.translate("ventana_principal", "Diagrama M-C", None))

        self.actionNuevo.setText(QCoreApplication.translate("ventana_principal", "Nuevo", None))
        self.actionAbrir.setText(QCoreApplication.translate("ventana_principal", "Abrir", None))
        self.actionGuardar.setText(QCoreApplication.translate("ventana_principal", "Guardar", None))
        self.actionProyecto.setText(QCoreApplication.translate("ventana_principal", "Proyecto", None))
        self.actionSeccion.setText(QCoreApplication.translate("ventana_principal", "Sección", None))
        self.actionCalcular.setText(QCoreApplication.translate("ventana_principal", "Calcular", None))
        self.actionPreferencias.setText(QCoreApplication.translate("ventana_principal", "Preferencias", None))
        self.actionGuardar_como.setText(QCoreApplication.translate("ventana_principal", "Guardar como...", None))
        self.actionSalir.setText(QCoreApplication.translate("ventana_principal", "Salir", None))
        self.actionExportar_PDF.setText(QCoreApplication.translate("ventana_principal", "Exportar PDF", None))
        self.actionCapas_de_Fibras.setText(QCoreApplication.translate("ventana_principal", "Capas de Fibras", None))
        self.actionParametros_Analisis.setText(QCoreApplication.translate("ventana_principal", "Parámetros de análisis", None))
        self.actionCapas_de_Fibras_2.setText(QCoreApplication.translate("ventana_principal", "Capas de Fibras", None))
        self.actionDiagrama_de_iteracion.setText(QCoreApplication.translate("ventana_principal", "Diagrama de iteración", None))
        self.actionDiagrama_M_C.setText(QCoreApplication.translate("ventana_principal", "Diagrama M-C", None))
        self.actionDiagrama_ASCE.setText(QCoreApplication.translate("ventana_principal", "Diagrama ASCE", None))
        self.actionHormig_n_2.setText(QCoreApplication.translate("ventana_principal", "Hormigón", None))
        self.actionAcero_2.setText(QCoreApplication.translate("ventana_principal", "Acero", None))
        self.actionDocumentaci_n.setText(QCoreApplication.translate("ventana_principal", "Documentación", None))

        self.menuArchivo.setTitle(QCoreApplication.translate("ventana_principal", "Archivo", None))
        self.menuDefinir.setTitle(QCoreApplication.translate("ventana_principal", "Definir", None))
        self.menuMaterial.setTitle(QCoreApplication.translate("ventana_principal", "Material", None))
        self.menuMostrar.setTitle(QCoreApplication.translate("ventana_principal", "Mostrar", None))
        self.menuReporte.setTitle(QCoreApplication.translate("ventana_principal", "Reporte", None))
        self.menuAyuda.setTitle(QCoreApplication.translate("ventana_principal", "Ayuda", None))
        self.toolBar.setWindowTitle(QCoreApplication.translate("ventana_principal", "Herramientas", None))

        self.label_10.setText(QCoreApplication.translate("ventana_principal", "DEFINICIÓN DE LA SECCIÓN", None))
        self.label_8.setText(QCoreApplication.translate("ventana_principal", "Tipo", None))
        self.label_17.setText(QCoreApplication.translate("ventana_principal", "Eje de análisis", None))
        self.seccion_analisis.setItemText(0, QCoreApplication.translate("ventana_principal", "Columna", None))
        self.seccion_analisis.setItemText(1, QCoreApplication.translate("ventana_principal", "Viga", None))
        self.direccion_analisis.setItemText(0, QCoreApplication.translate("ventana_principal", "Dirección Y", None))
        self.direccion_analisis.setItemText(1, QCoreApplication.translate("ventana_principal", "Dirección X", None))

        self.label.setText(QCoreApplication.translate("ventana_principal", "Proyecto", None))
        self.label_2.setText(QCoreApplication.translate("ventana_principal", "Ingeniero", None))
        self.label_3.setText(QCoreApplication.translate("ventana_principal", "Sección", None))
        self.proyecto_nombre.setText(QCoreApplication.translate("ventana_principal", "Nombre proyecto", None))
        self.proyecto_ingeniero.setText(QCoreApplication.translate("ventana_principal", "Nombre ingeniero", None))
        self.proyecto_seccion.setText(QCoreApplication.translate("ventana_principal", "C40X40", None))

        self.label_4.setText(QCoreApplication.translate("ventana_principal", "Hormigón, f'c", None))
        self.label_5.setText(QCoreApplication.translate("ventana_principal", "Acero, fy", None))
        self.label_6.setText(QCoreApplication.translate("ventana_principal", "kg/cm²", None))
        self.label_7.setText(QCoreApplication.translate("ventana_principal", "kg/cm²", None))
        self.proyecto_fc.setText(QCoreApplication.translate("ventana_principal", "210", None))
        self.proyecto_fy.setText(QCoreApplication.translate("ventana_principal", "4200", None))

        self.btn_ocultar_resumen.setText(QCoreApplication.translate("ventana_principal", "›", None))
        self.btn_ocultar_resumen.setToolTip(QCoreApplication.translate("ventana_principal", "Ocultar resumen", None))
        self.btn_mostrar_resumen.setText(QCoreApplication.translate("ventana_principal", "‹", None))
        self.btn_mostrar_resumen.setToolTip(QCoreApplication.translate("ventana_principal", "Mostrar resumen", None))

        self._traducir_columna()
        self._traducir_viga()
        self._traducir_resumen()

        self.btn_calcular_columna.setText(QCoreApplication.translate("ventana_principal", "Calcular", None))
        self.btn_calcular_viga.setText(QCoreApplication.translate("ventana_principal", "Calcular", None))

    def _traducir_columna(self):
        self.label_24.setText(QCoreApplication.translate("ventana_principal", "Base (b)", None))
        self.label_25.setText(QCoreApplication.translate("ventana_principal", "Altura (h)", None))
        self.label_26.setText(QCoreApplication.translate("ventana_principal", "cm", None))
        self.label_27.setText(QCoreApplication.translate("ventana_principal", "cm", None))

        self.label_28.setText(QCoreApplication.translate("ventana_principal", "Rec. libre", None))
        self.label_29.setText(QCoreApplication.translate("ventana_principal", "cm", None))

        self.label_35.setText(QCoreApplication.translate("ventana_principal", "Capas (Eje X)", None))
        self.label_38.setText(QCoreApplication.translate("ventana_principal", "Capas (Eje Y)", None))
        self.label_39.setText(QCoreApplication.translate("ventana_principal", "Diámetro de borde", None))
        self.label_48.setText(QCoreApplication.translate("ventana_principal", "Diámetro esquinas", None))
        self.label_40.setText(QCoreApplication.translate("ventana_principal", "mm", None))
        self.label_47.setText(QCoreApplication.translate("ventana_principal", "mm", None))

        self.label_36.setText(QCoreApplication.translate("ventana_principal", "No. ramales (Eje X)", None))
        self.label_37.setText(QCoreApplication.translate("ventana_principal", "No. ramales (Eje Y)", None))
        self.label_41.setText(QCoreApplication.translate("ventana_principal", "Diámetro de estribo", None))
        self.label_43.setText(QCoreApplication.translate("ventana_principal", "Espaciamiento", None))
        self.label_42.setText(QCoreApplication.translate("ventana_principal", "mm", None))
        self.label_44.setText(QCoreApplication.translate("ventana_principal", "cm", None))

        self.label_49.setText(QCoreApplication.translate("ventana_principal", "Carga axial", None))
        self.label_50.setText(QCoreApplication.translate("ventana_principal", "kg", None))
        self.columna_carga_axial.setText(QCoreApplication.translate("ventana_principal", "3000", None))

        self.label_19.setText(QCoreApplication.translate("ventana_principal", "Área gruesa", None))
        self.label_20.setText(QCoreApplication.translate("ventana_principal", "Total As", None))
        self.label_31.setText(QCoreApplication.translate("ventana_principal", "Cuantía", None))
        self.label_21.setText(QCoreApplication.translate("ventana_principal", "cm²", None))
        self.label_23.setText(QCoreApplication.translate("ventana_principal", "cm²", None))
        self.label_30.setText(QCoreApplication.translate("ventana_principal", "%", None))

    def _traducir_viga(self):
        self.label_58.setText(QCoreApplication.translate("ventana_principal", "Base (b)", None))
        self.label_59.setText(QCoreApplication.translate("ventana_principal", "Altura (h)", None))
        self.label_60.setText(QCoreApplication.translate("ventana_principal", "cm", None))
        self.label_61.setText(QCoreApplication.translate("ventana_principal", "cm", None))

        self.label_66.setText(QCoreApplication.translate("ventana_principal", "Rec. libre", None))
        self.label_67.setText(QCoreApplication.translate("ventana_principal", "cm", None))

        self.label_62.setText(QCoreApplication.translate("ventana_principal", "No. varillas", None))
        self.label_64.setText(QCoreApplication.translate("ventana_principal", "Diámetro", None))
        self.label_63.setText(QCoreApplication.translate("ventana_principal", "mm", None))

        self.label_70.setText(QCoreApplication.translate("ventana_principal", "No. varillas", None))
        self.label_72.setText(QCoreApplication.translate("ventana_principal", "Diámetro", None))
        self.label_71.setText(QCoreApplication.translate("ventana_principal", "mm", None))

        self.label_68.setText(QCoreApplication.translate("ventana_principal", "Diámetro", None))
        self.label_73.setText(QCoreApplication.translate("ventana_principal", "Espaciamiento", None))
        self.label_69.setText(QCoreApplication.translate("ventana_principal", "mm", None))
        self.label_74.setText(QCoreApplication.translate("ventana_principal", "cm", None))

        self.label_11.setText(QCoreApplication.translate("ventana_principal", "Área gruesa", None))
        self.label_12.setText(QCoreApplication.translate("ventana_principal", "As superior", None))
        self.label_16.setText(QCoreApplication.translate("ventana_principal", "As inferior", None))
        self.label_34.setText(QCoreApplication.translate("ventana_principal", "Rho superior", None))
        self.label_45.setText(QCoreApplication.translate("ventana_principal", "Rho inferior", None))
        self.label_13.setText(QCoreApplication.translate("ventana_principal", "cm²", None))
        self.label_14.setText(QCoreApplication.translate("ventana_principal", "cm²", None))
        self.label_15.setText(QCoreApplication.translate("ventana_principal", "cm²", None))
        self.label_33.setText(QCoreApplication.translate("ventana_principal", "%", None))
        self.label_46.setText(QCoreApplication.translate("ventana_principal", "%", None))

    def _traducir_resumen(self):
        self.lbl_resumen_b.setText(QCoreApplication.translate("ventana_principal", "b", None))
        self.lbl_resumen_h.setText(QCoreApplication.translate("ventana_principal", "h", None))
        self.lbl_resumen_ag.setText(QCoreApplication.translate("ventana_principal", "Área gruesa", None))
        self.valor_resumen_b.setText(QCoreApplication.translate("ventana_principal", "-- cm", None))
        self.valor_resumen_h.setText(QCoreApplication.translate("ventana_principal", "-- cm", None))
        self.valor_resumen_ag.setText(QCoreApplication.translate("ventana_principal", "-- cm²", None))

        self.lbl_resumen_barras.setText(QCoreApplication.translate("ventana_principal", "Barras totales", None))
        self.lbl_resumen_dx.setText(QCoreApplication.translate("ventana_principal", "Ø de borde", None))
        self.lbl_resumen_de.setText(QCoreApplication.translate("ventana_principal", "Ø esquinas", None))
        self.lbl_resumen_capas_x.setText(QCoreApplication.translate("ventana_principal", "Capas X", None))
        self.lbl_resumen_capas_y.setText(QCoreApplication.translate("ventana_principal", "Capas Y", None))
        self.valor_resumen_barras.setText(QCoreApplication.translate("ventana_principal", "--", None))
        self.valor_resumen_dx.setText(QCoreApplication.translate("ventana_principal", "-- mm", None))
        self.valor_resumen_de.setText(QCoreApplication.translate("ventana_principal", "-- mm", None))
        self.valor_resumen_capas_x.setText(QCoreApplication.translate("ventana_principal", "--", None))
        self.valor_resumen_capas_y.setText(QCoreApplication.translate("ventana_principal", "--", None))

        self.lbl_resumen_ramales_x.setText(QCoreApplication.translate("ventana_principal", "Ramales X", None))
        self.lbl_resumen_ramales_y.setText(QCoreApplication.translate("ventana_principal", "Ramales Y", None))
        self.lbl_resumen_estribo.setText(QCoreApplication.translate("ventana_principal", "Ø estribo", None))
        self.lbl_resumen_sep.setText(QCoreApplication.translate("ventana_principal", "Separación", None))
        self.valor_resumen_ramales_x.setText(QCoreApplication.translate("ventana_principal", "--", None))
        self.valor_resumen_ramales_y.setText(QCoreApplication.translate("ventana_principal", "--", None))
        self.valor_resumen_estribo.setText(QCoreApplication.translate("ventana_principal", "-- mm", None))
        self.valor_resumen_sep.setText(QCoreApplication.translate("ventana_principal", "-- cm", None))
