from PySide6.QtCore import QCoreApplication, QMetaObject, QSize, Qt
from PySide6.QtGui import QAction, QFont, QIcon
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMenuBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSpacerItem,
    QStackedWidget,
    QStatusBar,
    QToolBar,
    QVBoxLayout,
    QWidget,
)


class Ui_ventana_principal(object):
    PANEL_ANCHO = 370
    CAMPO_ANCHO = 135
    COMBO_ANCHO = 135
    UNIDAD_ANCHO = 48

    def setupUi(self, ventana_principal):
        if not ventana_principal.objectName():
            ventana_principal.setObjectName("ventana_principal")

        ventana_principal.resize(900, 640)
        ventana_principal.setMinimumSize(QSize(850, 600))

        self._crear_acciones(ventana_principal)
        self._crear_central_widget(ventana_principal)
        self._crear_menus_y_toolbar(ventana_principal)
        self.retranslateUi(ventana_principal)

        self.stackedWidget_proyecto.setCurrentIndex(1)
        self.stackedWidget.setCurrentIndex(0)
        self.stackedWidget_seccion.setCurrentIndex(1)

        QMetaObject.connectSlotsByName(ventana_principal)

    # -------------------------------------------------------------------------
    # ACCIONES
    # -------------------------------------------------------------------------
    def _crear_acciones(self, ventana_principal):
        self.actionAbrir = QAction(ventana_principal)
        self.actionAbrir.setObjectName("actionAbrir")
        icon = QIcon()
        icon.addFile("New folder/abrir.png", QSize(), QIcon.Normal, QIcon.Off)
        self.actionAbrir.setIcon(icon)

        self.actionNuevo = QAction(ventana_principal)
        self.actionNuevo.setObjectName("actionNuevo")
        icon = QIcon()
        icon.addFile("New folder/nuevo.png", QSize(), QIcon.Normal, QIcon.Off)
        self.actionNuevo.setIcon(icon)

        self.actionGuardar = QAction(ventana_principal)
        self.actionGuardar.setObjectName("actionGuardar")
        icon = QIcon()
        icon.addFile("New folder/guardar.png", QSize(), QIcon.Normal, QIcon.Off)
        self.actionGuardar.setIcon(icon)

        self.actionGuardar_como = QAction(ventana_principal)
        self.actionGuardar_como.setObjectName("actionGuardar_como")
        icon = QIcon()
        icon.addFile("New folder/guardarcomo.png", QSize(), QIcon.Normal, QIcon.Off)
        self.actionGuardar_como.setIcon(icon)

        self.actionSalir = QAction(ventana_principal)
        self.actionSalir.setObjectName("actionSalir")
        icon = QIcon()
        icon.addFile("New folder/salir.png", QSize(), QIcon.Normal, QIcon.Off)
        self.actionSalir.setIcon(icon)

        self.actionSeccion = QAction(ventana_principal)
        self.actionSeccion.setObjectName("actionSeccion")

        self.actionCapas_de_Fibras = QAction(ventana_principal)
        self.actionCapas_de_Fibras.setObjectName("actionCapas_de_Fibras")

        self.actionDiagrama_de_iteracion = QAction(ventana_principal)
        self.actionDiagrama_de_iteracion.setObjectName("actionDiagrama_de_iteracion")

        self.actionDiagrama_M_C = QAction(ventana_principal)
        self.actionDiagrama_M_C.setObjectName("actionDiagrama_M_C")

        self.actionCapas_de_Fibras_2 = QAction(ventana_principal)
        self.actionCapas_de_Fibras_2.setObjectName("actionCapas_de_Fibras_2")
        self.actionCapas_de_Fibras_2.setCheckable(True)

        self.actionExportar_PDF = QAction(ventana_principal)
        self.actionExportar_PDF.setObjectName("actionExportar_PDF")

        self.actionDocumentaci_n = QAction(ventana_principal)
        self.actionDocumentaci_n.setObjectName("actionDocumentaci_n")

        self.actionHormig_n_2 = QAction(ventana_principal)
        self.actionHormig_n_2.setObjectName("actionHormig_n_2")

        self.actionAcero_2 = QAction(ventana_principal)
        self.actionAcero_2.setObjectName("actionAcero_2")

        self.actionProyecto = QAction(ventana_principal)
        self.actionProyecto.setObjectName("actionProyecto")

        self.actionDiagrama_ASCE = QAction(ventana_principal)
        self.actionDiagrama_ASCE.setObjectName("actionDiagrama_ASCE")

    # -------------------------------------------------------------------------
    # ESTRUCTURA PRINCIPAL
    # -------------------------------------------------------------------------
    def _crear_central_widget(self, ventana_principal):
        self.centralwidget = QWidget(ventana_principal)
        self.centralwidget.setObjectName("centralwidget")

        self.verticalLayout_5 = QVBoxLayout(self.centralwidget)
        self.verticalLayout_5.setObjectName("verticalLayout_5")
        self.verticalLayout_5.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_5.setSpacing(0)

        self.frame_2 = QFrame(self.centralwidget)
        self.frame_2.setObjectName("frame_2")
        self.frame_2.setFrameShape(QFrame.NoFrame)
        self.frame_2.setFrameShadow(QFrame.Plain)

        self.horizontalLayout_2 = QHBoxLayout(self.frame_2)
        self.horizontalLayout_2.setObjectName("horizontalLayout_2")
        self.horizontalLayout_2.setContentsMargins(8, 8, 8, 8)
        self.horizontalLayout_2.setSpacing(10)

        self._crear_panel_lateral()
        self._crear_area_grafica()

        self.verticalLayout_5.addWidget(self.frame_2)
        ventana_principal.setCentralWidget(self.centralwidget)

    def _crear_panel_lateral(self):
        self.frame = QFrame(self.frame_2)
        self.frame.setObjectName("frame")
        self.frame.setMinimumSize(QSize(self.PANEL_ANCHO, 0))
        self.frame.setMaximumSize(QSize(self.PANEL_ANCHO, 16777215))
        self.frame.setFrameShape(QFrame.NoFrame)
        self.frame.setFrameShadow(QFrame.Plain)

        self.verticalLayout = QVBoxLayout(self.frame)
        self.verticalLayout.setObjectName("verticalLayout")
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout.setSpacing(0)

        self.stackedWidget_proyecto = QStackedWidget(self.frame)
        self.stackedWidget_proyecto.setObjectName("stackedWidget_proyecto")
        self.stackedWidget_proyecto.setMinimumSize(QSize(self.PANEL_ANCHO, 0))
        self.stackedWidget_proyecto.setMaximumSize(QSize(self.PANEL_ANCHO, 16777215))

        self._crear_pagina_proyecto()
        self._crear_pagina_seccion()

        self.verticalLayout.addWidget(self.stackedWidget_proyecto)
        self.horizontalLayout_2.addWidget(self.frame)

    def _crear_area_grafica(self):
        self.cuadricula_seccion = QWidget(self.frame_2)
        self.cuadricula_seccion.setObjectName("cuadricula_seccion")
        self.cuadricula_seccion.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Expanding,
        )
        self.horizontalLayout_2.addWidget(self.cuadricula_seccion, 1)

    # -------------------------------------------------------------------------
    # PÁGINA PROYECTO
    # -------------------------------------------------------------------------
    def _crear_pagina_proyecto(self):
        self.pg_definir_proyecto = QWidget()
        self.pg_definir_proyecto.setObjectName("pg_definir_proyecto")

        self.verticalLayout_7 = QVBoxLayout(self.pg_definir_proyecto)
        self.verticalLayout_7.setObjectName("verticalLayout_7")
        self.verticalLayout_7.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_7.setSpacing(0)

        self.scrollArea_proyecto = QScrollArea(self.pg_definir_proyecto)
        self.scrollArea_proyecto.setObjectName("scrollArea_proyecto")
        self.scrollArea_proyecto.setWidgetResizable(True)
        self.scrollArea_proyecto.setFrameShape(QFrame.NoFrame)
        self.scrollArea_proyecto.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scrollArea_proyecto.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        self.scrollAreaWidgetContents_proyecto = QWidget()
        self.scrollAreaWidgetContents_proyecto.setObjectName(
            "scrollAreaWidgetContents_proyecto"
        )

        layout = QVBoxLayout(self.scrollAreaWidgetContents_proyecto)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(10)

        self.label_9 = self._titulo("DEFINIR PROYECTO")
        layout.addWidget(self.label_9)

        self.groupBox = QGroupBox(self.scrollAreaWidgetContents_proyecto)
        self.groupBox.setObjectName("groupBox")
        self._layout_descripcion_proyecto()
        layout.addWidget(self.groupBox)

        self.groupBox_2 = QGroupBox(self.scrollAreaWidgetContents_proyecto)
        self.groupBox_2.setObjectName("groupBox_2")
        self._layout_materiales_proyecto()
        layout.addWidget(self.groupBox_2)

        self.groupBox_3 = QGroupBox(self.scrollAreaWidgetContents_proyecto)
        self.groupBox_3.setObjectName("groupBox_3")
        self._layout_opcion_analisis()
        layout.addWidget(self.groupBox_3)

        self.stackedWidget = QStackedWidget(self.scrollAreaWidgetContents_proyecto)
        self.stackedWidget.setObjectName("stackedWidget")
        self._crear_propiedades_columna_proyecto()
        self._crear_propiedades_viga_proyecto()
        layout.addWidget(self.stackedWidget)

        layout.addItem(
            QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Expanding)
        )

        self.scrollArea_proyecto.setWidget(self.scrollAreaWidgetContents_proyecto)
        self.verticalLayout_7.addWidget(self.scrollArea_proyecto)
        self.stackedWidget_proyecto.addWidget(self.pg_definir_proyecto)

    def _layout_descripcion_proyecto(self):
        grid = self._form_layout(self.groupBox)

        self.label = QLabel(self.groupBox)
        self.label.setObjectName("label")
        self.proyecto_nombre = self._line_edit("proyecto_nombre", self.groupBox)
        grid.addWidget(self.label, 0, 0)
        grid.addWidget(self.proyecto_nombre, 0, 1, 1, 2)

        self.label_2 = QLabel(self.groupBox)
        self.label_2.setObjectName("label_2")
        self.proyecto_ingeniero = self._line_edit(
            "proyecto_ingeniero",
            self.groupBox,
        )
        grid.addWidget(self.label_2, 1, 0)
        grid.addWidget(self.proyecto_ingeniero, 1, 1, 1, 2)

        self.label_3 = QLabel(self.groupBox)
        self.label_3.setObjectName("label_3")
        self.proyecto_seccion = self._line_edit("proyecto_seccion", self.groupBox)
        grid.addWidget(self.label_3, 2, 0)
        grid.addWidget(self.proyecto_seccion, 2, 1, 1, 2)

    def _layout_materiales_proyecto(self):
        grid = self._form_layout(self.groupBox_2)

        self.label_4 = QLabel(self.groupBox_2)
        self.label_4.setObjectName("label_4")
        self.proyecto_fc = self._line_edit("proyecto_fc", self.groupBox_2)
        self.proyecto_fc.setReadOnly(True)
        self.proyecto_fc.setEnabled(False)
        self.label_6 = QLabel(self.groupBox_2)
        self.label_6.setObjectName("label_6")
        self.label_6.setMinimumWidth(self.UNIDAD_ANCHO)
        grid.addWidget(self.label_4, 0, 0)
        grid.addWidget(self.proyecto_fc, 0, 1)
        grid.addWidget(self.label_6, 0, 2)

        self.label_5 = QLabel(self.groupBox_2)
        self.label_5.setObjectName("label_5")
        self.proyecto_fy = self._line_edit("proyecto_fy", self.groupBox_2)
        self.proyecto_fy.setReadOnly(True)
        self.proyecto_fy.setEnabled(False)
        self.label_7 = QLabel(self.groupBox_2)
        self.label_7.setObjectName("label_7")
        self.label_7.setMinimumWidth(self.UNIDAD_ANCHO)
        grid.addWidget(self.label_5, 1, 0)
        grid.addWidget(self.proyecto_fy, 1, 1)
        grid.addWidget(self.label_7, 1, 2)

    def _layout_opcion_analisis(self):
        grid = self._form_layout(self.groupBox_3)

        self.label_8 = QLabel(self.groupBox_3)
        self.label_8.setObjectName("label_8")
        self.seccion_analisis = QComboBox(self.groupBox_3)
        self.seccion_analisis.setObjectName("seccion_analisis")
        self.seccion_analisis.setMinimumWidth(self.COMBO_ANCHO)
        self.seccion_analisis.addItem("")
        self.seccion_analisis.addItem("")
        grid.addWidget(self.label_8, 0, 0)
        grid.addWidget(self.seccion_analisis, 0, 1)
        grid.addWidget(QLabel("", self.groupBox_3), 0, 2)

        self.label_17 = QLabel(self.groupBox_3)
        self.label_17.setObjectName("label_17")
        self.direccion_analisis = QComboBox(self.groupBox_3)
        self.direccion_analisis.setObjectName("direccion_analisis")
        self.direccion_analisis.setMinimumWidth(self.COMBO_ANCHO)
        self.direccion_analisis.addItem("")
        self.direccion_analisis.addItem("")
        grid.addWidget(self.label_17, 1, 0)
        grid.addWidget(self.direccion_analisis, 1, 1)
        grid.addWidget(QLabel("", self.groupBox_3), 1, 2)

    def _crear_propiedades_columna_proyecto(self):
        self.pg_p_columna = QWidget()
        self.pg_p_columna.setObjectName("pg_p_columna")
        layout = QVBoxLayout(self.pg_p_columna)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.groupBox_5 = QGroupBox(self.pg_p_columna)
        self.groupBox_5.setObjectName("groupBox_5")
        grid = self._form_layout(self.groupBox_5)

        self.label_19 = QLabel(self.groupBox_5)
        self.label_19.setObjectName("label_19")
        self.columna_area_gruesa = self._line_edit(
            "columna_area_gruesa",
            self.groupBox_5,
            read_only=True,
            disabled=True,
        )
        self.label_21 = QLabel(self.groupBox_5)
        self.label_21.setObjectName("label_21")
        self._add_form_row(grid, 0, self.label_19, self.columna_area_gruesa, self.label_21)

        self.label_20 = QLabel(self.groupBox_5)
        self.label_20.setObjectName("label_20")
        self.columna_total_as = self._line_edit(
            "columna_total_as",
            self.groupBox_5,
            read_only=True,
            disabled=True,
        )
        self.label_23 = QLabel(self.groupBox_5)
        self.label_23.setObjectName("label_23")
        self._add_form_row(grid, 1, self.label_20, self.columna_total_as, self.label_23)

        self.label_31 = QLabel(self.groupBox_5)
        self.label_31.setObjectName("label_31")
        self.columna_rho = self._line_edit(
            "columna_rho",
            self.groupBox_5,
            read_only=True,
            disabled=True,
        )
        self.label_30 = QLabel(self.groupBox_5)
        self.label_30.setObjectName("label_30")
        self._add_form_row(grid, 2, self.label_31, self.columna_rho, self.label_30)

        layout.addWidget(self.groupBox_5)
        self.stackedWidget.addWidget(self.pg_p_columna)

    def _crear_propiedades_viga_proyecto(self):
        self.pg_p_viga = QWidget()
        self.pg_p_viga.setObjectName("pg_p_viga")
        layout = QVBoxLayout(self.pg_p_viga)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.groupBox_4 = QGroupBox(self.pg_p_viga)
        self.groupBox_4.setObjectName("groupBox_4")
        grid = self._form_layout(self.groupBox_4)

        self.label_11 = QLabel(self.groupBox_4)
        self.label_11.setObjectName("label_11")
        self.viga_area_gruesa = self._line_edit(
            "viga_area_gruesa",
            self.groupBox_4,
            read_only=True,
        )
        self.label_13 = QLabel(self.groupBox_4)
        self.label_13.setObjectName("label_13")
        self._add_form_row(grid, 0, self.label_11, self.viga_area_gruesa, self.label_13)

        self.label_12 = QLabel(self.groupBox_4)
        self.label_12.setObjectName("label_12")
        self.viga_as_sup = self._line_edit("viga_as_sup", self.groupBox_4, read_only=True)
        self.label_14 = QLabel(self.groupBox_4)
        self.label_14.setObjectName("label_14")
        self._add_form_row(grid, 1, self.label_12, self.viga_as_sup, self.label_14)

        self.label_16 = QLabel(self.groupBox_4)
        self.label_16.setObjectName("label_16")
        self.viga_as_inf = self._line_edit("viga_as_inf", self.groupBox_4, read_only=True)
        self.label_15 = QLabel(self.groupBox_4)
        self.label_15.setObjectName("label_15")
        self._add_form_row(grid, 2, self.label_16, self.viga_as_inf, self.label_15)

        self.label_34 = QLabel(self.groupBox_4)
        self.label_34.setObjectName("label_34")
        self.viga_rho_sup = self._line_edit("viga_rho_sup", self.groupBox_4, read_only=True)
        self.label_33 = QLabel(self.groupBox_4)
        self.label_33.setObjectName("label_33")
        self._add_form_row(grid, 3, self.label_34, self.viga_rho_sup, self.label_33)

        self.label_45 = QLabel(self.groupBox_4)
        self.label_45.setObjectName("label_45")
        self.viga_rho_inf = self._line_edit("viga_rho_inf", self.groupBox_4, read_only=True)
        self.label_46 = QLabel(self.groupBox_4)
        self.label_46.setObjectName("label_46")
        self._add_form_row(grid, 4, self.label_45, self.viga_rho_inf, self.label_46)

        layout.addWidget(self.groupBox_4)
        self.stackedWidget.addWidget(self.pg_p_viga)

    # -------------------------------------------------------------------------
    # PÁGINA SECCIÓN
    # -------------------------------------------------------------------------
    def _crear_pagina_seccion(self):
        self.pg_definir_seccion = QWidget()
        self.pg_definir_seccion.setObjectName("pg_definir_seccion")

        self.verticalLayout_2 = QVBoxLayout(self.pg_definir_seccion)
        self.verticalLayout_2.setObjectName("verticalLayout_2")
        self.verticalLayout_2.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_2.setSpacing(0)

        self.frame_3 = QFrame(self.pg_definir_seccion)
        self.frame_3.setObjectName("frame_3")
        self.frame_3.setFrameShape(QFrame.NoFrame)
        self.frame_3.setMinimumHeight(58)

        encabezado = QVBoxLayout(self.frame_3)
        encabezado.setContentsMargins(8, 8, 8, 4)
        encabezado.setSpacing(6)

        self.label_10 = self._titulo("DEFINIR SECCIÓN")
        self.texto_seccion = QLabel(self.frame_3)
        self.texto_seccion.setObjectName("texto_seccion")
        font = QFont()
        font.setBold(True)
        self.texto_seccion.setFont(font)
        self.texto_seccion.setAlignment(Qt.AlignCenter)

        encabezado.addWidget(self.label_10)
        encabezado.addWidget(self.texto_seccion)

        self.verticalLayout_2.addWidget(self.frame_3)

        self.frame_4 = QFrame(self.pg_definir_seccion)
        self.frame_4.setObjectName("frame_4")
        self.frame_4.setFrameShape(QFrame.NoFrame)
        self.frame_4.setFrameShadow(QFrame.Plain)

        self.verticalLayout_3 = QVBoxLayout(self.frame_4)
        self.verticalLayout_3.setObjectName("verticalLayout_3")
        self.verticalLayout_3.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_3.setSpacing(0)

        self.stackedWidget_seccion = QStackedWidget(self.frame_4)
        self.stackedWidget_seccion.setObjectName("stackedWidget_seccion")

        self._crear_seccion_columna()
        self._crear_seccion_viga()

        self.verticalLayout_3.addWidget(self.stackedWidget_seccion)
        self.verticalLayout_2.addWidget(self.frame_4)
        self.stackedWidget_proyecto.addWidget(self.pg_definir_seccion)

    def _crear_seccion_columna(self):
        self.pg_columna = QWidget()
        self.pg_columna.setObjectName("pg_columna")

        self.verticalLayout_4 = QVBoxLayout(self.pg_columna)
        self.verticalLayout_4.setObjectName("verticalLayout_4")
        self.verticalLayout_4.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_4.setSpacing(6)

        self.frame_6 = QFrame(self.pg_columna)
        self.frame_6.setObjectName("frame_6")
        self.frame_6.setFrameShape(QFrame.NoFrame)

        self.horizontalLayout_3 = QHBoxLayout(self.frame_6)
        self.horizontalLayout_3.setObjectName("horizontalLayout_3")
        self.horizontalLayout_3.setContentsMargins(0, 0, 0, 0)
        self.horizontalLayout_3.setSpacing(0)

        self.scrollArea = QScrollArea(self.frame_6)
        self.scrollArea.setObjectName("scrollArea")
        self.scrollArea.setWidgetResizable(True)
        self.scrollArea.setFrameShape(QFrame.NoFrame)
        self.scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        self.scrollAreaWidgetContents = QWidget()
        self.scrollAreaWidgetContents.setObjectName("scrollAreaWidgetContents")
        contenido = QVBoxLayout(self.scrollAreaWidgetContents)
        contenido.setContentsMargins(8, 4, 8, 4)
        contenido.setSpacing(10)

        self._crear_columna_informacion(contenido)
        self._crear_columna_geometria(contenido)
        self._crear_columna_recubrimiento(contenido)
        self._crear_columna_refuerzo_longitudinal(contenido)
        self._crear_columna_refuerzo_transversal(contenido)
        self._crear_columna_carga_axial(contenido)

        contenido.addItem(
            QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Expanding)
        )
        self.scrollArea.setWidget(self.scrollAreaWidgetContents)
        self.horizontalLayout_3.addWidget(self.scrollArea)

        self.frame_5 = QFrame(self.pg_columna)
        self.frame_5.setObjectName("frame_5")
        self.frame_5.setFrameShape(QFrame.NoFrame)
        self.horizontalLayout_4 = QHBoxLayout(self.frame_5)
        self.horizontalLayout_4.setObjectName("horizontalLayout_4")
        self.horizontalLayout_4.setContentsMargins(8, 0, 8, 8)
        self.btn_calcular_columna = QPushButton(self.frame_5)
        self.btn_calcular_columna.setObjectName("btn_calcular_columna")
        self.btn_calcular_columna.setMinimumHeight(26)
        self.horizontalLayout_4.addWidget(self.btn_calcular_columna)

        self.verticalLayout_4.addWidget(self.frame_6, 1)
        self.verticalLayout_4.addWidget(self.frame_5)
        self.stackedWidget_seccion.addWidget(self.pg_columna)

    def _crear_seccion_viga(self):
        self.pg_viga = QWidget()
        self.pg_viga.setObjectName("pg_viga")

        self.verticalLayout_6 = QVBoxLayout(self.pg_viga)
        self.verticalLayout_6.setObjectName("verticalLayout_6")
        self.verticalLayout_6.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_6.setSpacing(6)

        self.frame_7 = QFrame(self.pg_viga)
        self.frame_7.setObjectName("frame_7")
        self.frame_7.setFrameShape(QFrame.NoFrame)

        self.horizontalLayout = QHBoxLayout(self.frame_7)
        self.horizontalLayout.setObjectName("horizontalLayout")
        self.horizontalLayout.setContentsMargins(0, 0, 0, 0)
        self.horizontalLayout.setSpacing(0)

        self.scrollArea_2 = QScrollArea(self.frame_7)
        self.scrollArea_2.setObjectName("scrollArea_2")
        self.scrollArea_2.setWidgetResizable(True)
        self.scrollArea_2.setFrameShape(QFrame.NoFrame)
        self.scrollArea_2.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scrollArea_2.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        self.scrollAreaWidgetContents_3 = QWidget()
        self.scrollAreaWidgetContents_3.setObjectName("scrollAreaWidgetContents_3")
        contenido = QVBoxLayout(self.scrollAreaWidgetContents_3)
        contenido.setContentsMargins(8, 4, 8, 4)
        contenido.setSpacing(10)

        self._crear_viga_informacion(contenido)
        self._crear_viga_geometria(contenido)
        self._crear_viga_recubrimiento(contenido)
        self._crear_viga_refuerzo_inferior(contenido)
        self._crear_viga_refuerzo_superior(contenido)
        self._crear_viga_refuerzo_transversal(contenido)

        contenido.addItem(
            QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Expanding)
        )
        self.scrollArea_2.setWidget(self.scrollAreaWidgetContents_3)
        self.horizontalLayout.addWidget(self.scrollArea_2)

        self.frame_8 = QFrame(self.pg_viga)
        self.frame_8.setObjectName("frame_8")
        self.frame_8.setFrameShape(QFrame.NoFrame)
        self.horizontalLayout_5 = QHBoxLayout(self.frame_8)
        self.horizontalLayout_5.setObjectName("horizontalLayout_5")
        self.horizontalLayout_5.setContentsMargins(8, 0, 8, 8)
        self.btn_calcular_viga = QPushButton(self.frame_8)
        self.btn_calcular_viga.setObjectName("btn_calcular_viga")
        self.btn_calcular_viga.setMinimumHeight(26)
        self.horizontalLayout_5.addWidget(self.btn_calcular_viga)

        self.verticalLayout_6.addWidget(self.frame_7, 1)
        self.verticalLayout_6.addWidget(self.frame_8)
        self.stackedWidget_seccion.addWidget(self.pg_viga)

    # -------------------------------------------------------------------------
    # GRUPOS COLUMNA
    # -------------------------------------------------------------------------
    def _crear_columna_informacion(self, parent_layout):
        self.groupBox_8 = QGroupBox(self.scrollAreaWidgetContents)
        self.groupBox_8.setObjectName("groupBox_8")
        grid = self._form_layout(self.groupBox_8)

        self.label_18 = QLabel(self.groupBox_8)
        self.label_18.setObjectName("label_18")
        self.disenar_columna_nombre = self._line_edit(
            "disenar_columna_nombre",
            self.groupBox_8,
            read_only=True,
            disabled=True,
        )
        self._add_form_row(grid, 0, self.label_18, self.disenar_columna_nombre)
        parent_layout.addWidget(self.groupBox_8)

    def _crear_columna_geometria(self, parent_layout):
        self.groupBox_10 = QGroupBox(self.scrollAreaWidgetContents)
        self.groupBox_10.setObjectName("groupBox_10")
        grid = self._form_layout(self.groupBox_10)

        self.label_24 = QLabel(self.groupBox_10)
        self.label_24.setObjectName("label_24")
        self.columna_base = self._line_edit("columna_base", self.groupBox_10)
        self.label_26 = QLabel(self.groupBox_10)
        self.label_26.setObjectName("label_26")
        self._add_form_row(grid, 0, self.label_24, self.columna_base, self.label_26)

        self.label_25 = QLabel(self.groupBox_10)
        self.label_25.setObjectName("label_25")
        self.columna_altura = self._line_edit("columna_altura", self.groupBox_10)
        self.label_27 = QLabel(self.groupBox_10)
        self.label_27.setObjectName("label_27")
        self._add_form_row(grid, 1, self.label_25, self.columna_altura, self.label_27)
        parent_layout.addWidget(self.groupBox_10)

    def _crear_columna_recubrimiento(self, parent_layout):
        self.groupBox_11 = QGroupBox(self.scrollAreaWidgetContents)
        self.groupBox_11.setObjectName("groupBox_11")
        grid = self._form_layout(self.groupBox_11)

        self.label_28 = QLabel(self.groupBox_11)
        self.label_28.setObjectName("label_28")
        self.columna_recubrimiento = self._line_edit(
            "columna_recubrimiento",
            self.groupBox_11,
        )
        self.label_29 = QLabel(self.groupBox_11)
        self.label_29.setObjectName("label_29")
        self._add_form_row(grid, 0, self.label_28, self.columna_recubrimiento, self.label_29)
        parent_layout.addWidget(self.groupBox_11)

    def _crear_columna_refuerzo_longitudinal(self, parent_layout):
        self.groupBox_13 = QGroupBox(self.scrollAreaWidgetContents)
        self.groupBox_13.setObjectName("groupBox_13")
        grid = self._form_layout(self.groupBox_13)

        self.label_35 = QLabel(self.groupBox_13)
        self.label_35.setObjectName("label_35")
        self.columna_varillas_x = self._line_edit(
            "columna_varillas_x",
            self.groupBox_13,
        )
        self._add_form_row(grid, 0, self.label_35, self.columna_varillas_x)

        self.label_38 = QLabel(self.groupBox_13)
        self.label_38.setObjectName("label_38")
        self.columna_varillas_y = self._line_edit(
            "columna_varillas_y",
            self.groupBox_13,
        )
        self._add_form_row(grid, 1, self.label_38, self.columna_varillas_y)

        self.label_39 = QLabel(self.groupBox_13)
        self.label_39.setObjectName("label_39")
        self.columna_diametro_borde = self._combo_diametros(
            "columna_diametro_borde",
            self.groupBox_13,
        )
        self.label_40 = QLabel(self.groupBox_13)
        self.label_40.setObjectName("label_40")
        self._add_form_row(grid, 2, self.label_39, self.columna_diametro_borde, self.label_40)

        self.label_48 = QLabel(self.groupBox_13)
        self.label_48.setObjectName("label_48")
        self.columna_diametro_esquina = self._combo_diametros(
            "columna_diametro_esquina",
            self.groupBox_13,
        )
        self.label_47 = QLabel(self.groupBox_13)
        self.label_47.setObjectName("label_47")
        self._add_form_row(grid, 3, self.label_48, self.columna_diametro_esquina, self.label_47)
        parent_layout.addWidget(self.groupBox_13)

    def _crear_columna_refuerzo_transversal(self, parent_layout):
        self.groupBox_14 = QGroupBox(self.scrollAreaWidgetContents)
        self.groupBox_14.setObjectName("groupBox_14")
        grid = self._form_layout(self.groupBox_14)

        self.label_36 = QLabel(self.groupBox_14)
        self.label_36.setObjectName("label_36")
        self.columna_ramales_x = self._line_edit("columna_ramales_x", self.groupBox_14)
        self._add_form_row(grid, 0, self.label_36, self.columna_ramales_x)

        self.label_37 = QLabel(self.groupBox_14)
        self.label_37.setObjectName("label_37")
        self.columna_ramales_y = self._line_edit("columna_ramales_y", self.groupBox_14)
        self._add_form_row(grid, 1, self.label_37, self.columna_ramales_y)

        self.label_41 = QLabel(self.groupBox_14)
        self.label_41.setObjectName("label_41")
        self.columna_diametro_estribo = self._combo_diametros(
            "columna_diametro_estribo",
            self.groupBox_14,
        )
        self.label_42 = QLabel(self.groupBox_14)
        self.label_42.setObjectName("label_42")
        self._add_form_row(grid, 2, self.label_41, self.columna_diametro_estribo, self.label_42)

        self.label_43 = QLabel(self.groupBox_14)
        self.label_43.setObjectName("label_43")
        self.columna_espaciamiento_estribo = self._line_edit(
            "columna_espaciamiento_estribo",
            self.groupBox_14,
        )
        self.label_44 = QLabel(self.groupBox_14)
        self.label_44.setObjectName("label_44")
        self._add_form_row(grid, 3, self.label_43, self.columna_espaciamiento_estribo, self.label_44)
        parent_layout.addWidget(self.groupBox_14)

    def _crear_columna_carga_axial(self, parent_layout):
        self.groupBox_6 = QGroupBox(self.scrollAreaWidgetContents)
        self.groupBox_6.setObjectName("groupBox_6")
        grid = self._form_layout(self.groupBox_6)

        self.label_49 = QLabel(self.groupBox_6)
        self.label_49.setObjectName("label_49")
        self.columna_carga_axial = self._line_edit(
            "columna_carga_axial",
            self.groupBox_6,
        )
        self.label_50 = QLabel(self.groupBox_6)
        self.label_50.setObjectName("label_50")
        self._add_form_row(grid, 0, self.label_49, self.columna_carga_axial, self.label_50)
        parent_layout.addWidget(self.groupBox_6)

    # -------------------------------------------------------------------------
    # GRUPOS VIGA
    # -------------------------------------------------------------------------
    def _crear_viga_informacion(self, parent_layout):
        self.groupBox_18 = QGroupBox(self.scrollAreaWidgetContents_3)
        self.groupBox_18.setObjectName("groupBox_18")
        grid = self._form_layout(self.groupBox_18)

        self.label_22 = QLabel(self.groupBox_18)
        self.label_22.setObjectName("label_22")
        self.disenar_viga_nombre = self._line_edit(
            "disenar_viga_nombre",
            self.groupBox_18,
            read_only=True,
            disabled=True,
        )
        self._add_form_row(grid, 0, self.label_22, self.disenar_viga_nombre)
        parent_layout.addWidget(self.groupBox_18)

    def _crear_viga_geometria(self, parent_layout):
        self.groupBox_19 = QGroupBox(self.scrollAreaWidgetContents_3)
        self.groupBox_19.setObjectName("groupBox_19")
        grid = self._form_layout(self.groupBox_19)

        self.label_58 = QLabel(self.groupBox_19)
        self.label_58.setObjectName("label_58")
        self.viga_base = self._line_edit("viga_base", self.groupBox_19)
        self.label_60 = QLabel(self.groupBox_19)
        self.label_60.setObjectName("label_60")
        self._add_form_row(grid, 0, self.label_58, self.viga_base, self.label_60)

        self.label_59 = QLabel(self.groupBox_19)
        self.label_59.setObjectName("label_59")
        self.viga_altura = self._line_edit("viga_altura", self.groupBox_19)
        self.label_61 = QLabel(self.groupBox_19)
        self.label_61.setObjectName("label_61")
        self._add_form_row(grid, 1, self.label_59, self.viga_altura, self.label_61)
        parent_layout.addWidget(self.groupBox_19)

    def _crear_viga_recubrimiento(self, parent_layout):
        self.groupBox_21 = QGroupBox(self.scrollAreaWidgetContents_3)
        self.groupBox_21.setObjectName("groupBox_21")
        grid = self._form_layout(self.groupBox_21)

        self.label_66 = QLabel(self.groupBox_21)
        self.label_66.setObjectName("label_66")
        self.viga_recubrimiento = self._line_edit("viga_recubrimiento", self.groupBox_21)
        self.label_67 = QLabel(self.groupBox_21)
        self.label_67.setObjectName("label_67")
        self._add_form_row(grid, 0, self.label_66, self.viga_recubrimiento, self.label_67)
        parent_layout.addWidget(self.groupBox_21)

    def _crear_viga_refuerzo_inferior(self, parent_layout):
        self.groupBox_20 = QGroupBox(self.scrollAreaWidgetContents_3)
        self.groupBox_20.setObjectName("groupBox_20")
        grid = self._form_layout(self.groupBox_20)

        self.label_62 = QLabel(self.groupBox_20)
        self.label_62.setObjectName("label_62")
        self.viga_varillas_inferiores = self._line_edit(
            "viga_varillas_inferiores",
            self.groupBox_20,
        )
        self._add_form_row(grid, 0, self.label_62, self.viga_varillas_inferiores)

        self.label_64 = QLabel(self.groupBox_20)
        self.label_64.setObjectName("label_64")
        self.viga_diametro_inferior = self._combo_diametros(
            "viga_diametro_inferior",
            self.groupBox_20,
        )
        self.label_63 = QLabel(self.groupBox_20)
        self.label_63.setObjectName("label_63")
        self._add_form_row(grid, 1, self.label_64, self.viga_diametro_inferior, self.label_63)
        parent_layout.addWidget(self.groupBox_20)

    def _crear_viga_refuerzo_superior(self, parent_layout):
        self.groupBox_22 = QGroupBox(self.scrollAreaWidgetContents_3)
        self.groupBox_22.setObjectName("groupBox_22")
        grid = self._form_layout(self.groupBox_22)

        self.label_70 = QLabel(self.groupBox_22)
        self.label_70.setObjectName("label_70")
        self.viga_varillas_superiores = self._line_edit(
            "viga_varillas_superiores",
            self.groupBox_22,
        )
        self._add_form_row(grid, 0, self.label_70, self.viga_varillas_superiores)

        self.label_72 = QLabel(self.groupBox_22)
        self.label_72.setObjectName("label_72")
        self.viga_diametro_superior = self._combo_diametros(
            "viga_diametro_superior",
            self.groupBox_22,
        )
        self.label_71 = QLabel(self.groupBox_22)
        self.label_71.setObjectName("label_71")
        self._add_form_row(grid, 1, self.label_72, self.viga_diametro_superior, self.label_71)
        parent_layout.addWidget(self.groupBox_22)

    def _crear_viga_refuerzo_transversal(self, parent_layout):
        self.groupBox_23 = QGroupBox(self.scrollAreaWidgetContents_3)
        self.groupBox_23.setObjectName("groupBox_23")
        grid = self._form_layout(self.groupBox_23)

        self.label_68 = QLabel(self.groupBox_23)
        self.label_68.setObjectName("label_68")
        self.viga_diametro_estribo = self._combo_diametros(
            "viga_diametro_estribo",
            self.groupBox_23,
        )
        self.label_69 = QLabel(self.groupBox_23)
        self.label_69.setObjectName("label_69")
        self._add_form_row(grid, 0, self.label_68, self.viga_diametro_estribo, self.label_69)

        self.label_73 = QLabel(self.groupBox_23)
        self.label_73.setObjectName("label_73")
        self.viga_espaciamiento_estribo = self._line_edit(
            "viga_espaciamiento_estribo",
            self.groupBox_23,
        )
        self.label_74 = QLabel(self.groupBox_23)
        self.label_74.setObjectName("label_74")
        self._add_form_row(grid, 1, self.label_73, self.viga_espaciamiento_estribo, self.label_74)
        parent_layout.addWidget(self.groupBox_23)

    # -------------------------------------------------------------------------
    # MENÚS Y TOOLBAR
    # -------------------------------------------------------------------------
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

        self.statusbar = QStatusBar(ventana_principal)
        self.statusbar.setObjectName("statusbar")
        ventana_principal.setStatusBar(self.statusbar)

        self.toolBar = QToolBar(ventana_principal)
        self.toolBar.setObjectName("toolBar")
        ventana_principal.addToolBar(Qt.TopToolBarArea, self.toolBar)

        self.menubar.addAction(self.menuArchivo.menuAction())
        self.menubar.addAction(self.menuDefinir.menuAction())
        self.menubar.addAction(self.menuMostrar.menuAction())
        self.menubar.addAction(self.menuReporte.menuAction())
        self.menubar.addAction(self.menuAyuda.menuAction())

        self.menuArchivo.addAction(self.actionAbrir)
        self.menuArchivo.addAction(self.actionNuevo)
        self.menuArchivo.addAction(self.actionGuardar)
        self.menuArchivo.addAction(self.actionGuardar_como)
        self.menuArchivo.addSeparator()
        self.menuArchivo.addAction(self.actionSalir)

        self.menuDefinir.addAction(self.menuMaterial.menuAction())
        self.menuDefinir.addAction(self.actionProyecto)
        self.menuDefinir.addAction(self.actionSeccion)
        self.menuDefinir.addSeparator()
        self.menuDefinir.addAction(self.actionCapas_de_Fibras)

        self.menuMaterial.addAction(self.actionHormig_n_2)
        self.menuMaterial.addAction(self.actionAcero_2)

        self.menuMostrar.addAction(self.actionDiagrama_de_iteracion)
        self.menuMostrar.addAction(self.actionDiagrama_M_C)
        self.menuMostrar.addAction(self.actionDiagrama_ASCE)
        self.menuMostrar.addAction(self.actionCapas_de_Fibras_2)

        self.menuReporte.addAction(self.actionExportar_PDF)

        self.menuAyuda.addAction(self.actionDocumentaci_n)

        self.toolBar.addSeparator()
        self.toolBar.addAction(self.actionAbrir)
        self.toolBar.addAction(self.actionNuevo)
        self.toolBar.addAction(self.actionGuardar)
        self.toolBar.addAction(self.actionGuardar_como)

    # -------------------------------------------------------------------------
    # HELPERS DE UI
    # -------------------------------------------------------------------------
    def _titulo(self, texto):
        label = QLabel(texto)
        font = QFont()
        font.setBold(True)
        label.setFont(font)
        label.setMaximumHeight(20)
        return label

    def _form_layout(self, parent):
        grid = QGridLayout(parent)
        grid.setContentsMargins(14, 18, 14, 12)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 0)
        grid.setColumnStretch(2, 0)
        return grid

    def _add_form_row(self, grid, row, label, field, unit=None):
        label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        field.setMinimumWidth(self.CAMPO_ANCHO)
        field.setMaximumWidth(self.CAMPO_ANCHO)
        grid.addWidget(label, row, 0)
        grid.addWidget(field, row, 1)

        if unit is None:
            unit = QLabel("")

        unit.setMinimumWidth(self.UNIDAD_ANCHO)
        grid.addWidget(unit, row, 2)

    def _line_edit(self, object_name, parent, read_only=False, disabled=False):
        widget = QLineEdit(parent)
        widget.setObjectName(object_name)
        widget.setMinimumWidth(self.CAMPO_ANCHO)
        widget.setMaximumWidth(self.CAMPO_ANCHO)
        widget.setReadOnly(read_only)
        widget.setEnabled(not disabled)
        return widget

    def _combo_diametros(self, object_name, parent):
        combo = QComboBox(parent)
        combo.setObjectName(object_name)
        combo.setEditable(True)
        combo.setMinimumWidth(self.COMBO_ANCHO)
        combo.setMaximumWidth(self.COMBO_ANCHO)

        for valor in ("8", "10", "12", "14", "16", "18", "20", "22", "25", "28", "32"):
            combo.addItem(valor)

        return combo

    # -------------------------------------------------------------------------
    # TEXTOS
    # -------------------------------------------------------------------------
    def retranslateUi(self, ventana_principal):
        ventana_principal.setWindowTitle(
            QCoreApplication.translate("ventana_principal", "Diagrama M-C", None)
        )

        self.actionAbrir.setText(QCoreApplication.translate("ventana_principal", "Abrir", None))
        self.actionNuevo.setText(QCoreApplication.translate("ventana_principal", "Nuevo", None))
        self.actionGuardar.setText(QCoreApplication.translate("ventana_principal", "Guardar", None))
        self.actionGuardar_como.setText(QCoreApplication.translate("ventana_principal", "Guardar como...", None))
        self.actionSalir.setText(QCoreApplication.translate("ventana_principal", "Salir", None))
        self.actionSeccion.setText(QCoreApplication.translate("ventana_principal", "Sección", None))
        self.actionCapas_de_Fibras.setText(QCoreApplication.translate("ventana_principal", "Capas de Fibras", None))
        self.actionDiagrama_de_iteracion.setText(QCoreApplication.translate("ventana_principal", "Diagrama de iteración", None))
        self.actionDiagrama_M_C.setText(QCoreApplication.translate("ventana_principal", "Diagrama M-C", None))
        self.actionCapas_de_Fibras_2.setText(QCoreApplication.translate("ventana_principal", "Capas de Fibras", None))
        self.actionExportar_PDF.setText(QCoreApplication.translate("ventana_principal", "Exportar PDF", None))
        self.actionDocumentaci_n.setText(QCoreApplication.translate("ventana_principal", "Documentación", None))
        self.actionHormig_n_2.setText(QCoreApplication.translate("ventana_principal", "Hormigón", None))
        self.actionAcero_2.setText(QCoreApplication.translate("ventana_principal", "Acero", None))
        self.actionProyecto.setText(QCoreApplication.translate("ventana_principal", "Proyecto", None))
        self.actionDiagrama_ASCE.setText(QCoreApplication.translate("ventana_principal", "Diagrama ASCE", None))

        self.menuArchivo.setTitle(QCoreApplication.translate("ventana_principal", "Archivo", None))
        self.menuDefinir.setTitle(QCoreApplication.translate("ventana_principal", "Definir", None))
        self.menuMaterial.setTitle(QCoreApplication.translate("ventana_principal", "Material", None))
        self.menuMostrar.setTitle(QCoreApplication.translate("ventana_principal", "Mostrar", None))
        self.menuReporte.setTitle(QCoreApplication.translate("ventana_principal", "Reporte", None))
        self.menuAyuda.setTitle(QCoreApplication.translate("ventana_principal", "Ayuda", None))
        self.toolBar.setWindowTitle(QCoreApplication.translate("ventana_principal", "toolBar", None))

        self.label_9.setText(QCoreApplication.translate("ventana_principal", "DEFINIR PROYECTO", None))
        self.label_10.setText(QCoreApplication.translate("ventana_principal", "DEFINIR SECCIÓN", None))
        self.texto_seccion.setText(QCoreApplication.translate("ventana_principal", "COLUMNA", None))

        self.groupBox.setTitle(QCoreApplication.translate("ventana_principal", "Descripción", None))
        self.label.setText(QCoreApplication.translate("ventana_principal", "Proyecto:", None))
        self.label_2.setText(QCoreApplication.translate("ventana_principal", "Ingeniero:", None))
        self.label_3.setText(QCoreApplication.translate("ventana_principal", "Sección:", None))
        self.proyecto_nombre.setText(QCoreApplication.translate("ventana_principal", "Nombre Proyecto", None))
        self.proyecto_ingeniero.setText(QCoreApplication.translate("ventana_principal", "Luis Flor", None))
        self.proyecto_seccion.setText(QCoreApplication.translate("ventana_principal", "C40X40", None))

        self.groupBox_2.setTitle(QCoreApplication.translate("ventana_principal", "Materiales", None))
        self.label_4.setText(QCoreApplication.translate("ventana_principal", "Hormigón, f'c:", None))
        self.label_5.setText(QCoreApplication.translate("ventana_principal", "Acero, fy:", None))
        self.label_6.setText(QCoreApplication.translate("ventana_principal", "kg/cm²", None))
        self.label_7.setText(QCoreApplication.translate("ventana_principal", "kg/cm²", None))

        self.groupBox_3.setTitle(QCoreApplication.translate("ventana_principal", "Opción de Análisis", None))
        self.seccion_analisis.setItemText(0, QCoreApplication.translate("ventana_principal", "Columna", None))
        self.seccion_analisis.setItemText(1, QCoreApplication.translate("ventana_principal", "Viga", None))
        self.label_8.setText(QCoreApplication.translate("ventana_principal", "Sección:", None))
        self.direccion_analisis.setItemText(0, QCoreApplication.translate("ventana_principal", "Dirección Y", None))
        self.direccion_analisis.setItemText(1, QCoreApplication.translate("ventana_principal", "Dirección X", None))
        self.label_17.setText(QCoreApplication.translate("ventana_principal", "Eje de Análisis:", None))

        self.groupBox_5.setTitle(QCoreApplication.translate("ventana_principal", "Propiedades", None))
        self.label_19.setText(QCoreApplication.translate("ventana_principal", "Área Gruesa:", None))
        self.label_20.setText(QCoreApplication.translate("ventana_principal", "Total As:", None))
        self.label_31.setText(QCoreApplication.translate("ventana_principal", "Cuantía:", None))
        self.label_21.setText(QCoreApplication.translate("ventana_principal", "cm²", None))
        self.label_23.setText(QCoreApplication.translate("ventana_principal", "cm²", None))
        self.label_30.setText(QCoreApplication.translate("ventana_principal", "%", None))

        self.groupBox_4.setTitle(QCoreApplication.translate("ventana_principal", "Propiedades", None))
        self.label_11.setText(QCoreApplication.translate("ventana_principal", "Área Gruesa:", None))
        self.label_12.setText(QCoreApplication.translate("ventana_principal", "As Superior:", None))
        self.label_16.setText(QCoreApplication.translate("ventana_principal", "As Inferior:", None))
        self.label_34.setText(QCoreApplication.translate("ventana_principal", "Rho Superior:", None))
        self.label_45.setText(QCoreApplication.translate("ventana_principal", "Rho Inferior:", None))
        self.label_13.setText(QCoreApplication.translate("ventana_principal", "cm²", None))
        self.label_14.setText(QCoreApplication.translate("ventana_principal", "cm²", None))
        self.label_15.setText(QCoreApplication.translate("ventana_principal", "cm²", None))
        self.label_33.setText(QCoreApplication.translate("ventana_principal", "%", None))
        self.label_46.setText(QCoreApplication.translate("ventana_principal", "%", None))

        self._traducir_columna()
        self._traducir_viga()

    def _traducir_columna(self):
        self.groupBox_8.setTitle(QCoreApplication.translate("ventana_principal", "Información General", None))
        self.label_18.setText(QCoreApplication.translate("ventana_principal", "Nombre", None))
        self.disenar_columna_nombre.setText("")

        self.groupBox_10.setTitle(QCoreApplication.translate("ventana_principal", "Geometría", None))
        self.label_24.setText(QCoreApplication.translate("ventana_principal", "Base (b)", None))
        self.label_25.setText(QCoreApplication.translate("ventana_principal", "Altura (h)", None))
        self.label_26.setText(QCoreApplication.translate("ventana_principal", "cm", None))
        self.label_27.setText(QCoreApplication.translate("ventana_principal", "cm", None))
        self.columna_base.setText("")

        self.groupBox_11.setTitle(QCoreApplication.translate("ventana_principal", "Recubrimiento", None))
        self.label_28.setText(QCoreApplication.translate("ventana_principal", "Rec. Libre", None))
        self.label_29.setText(QCoreApplication.translate("ventana_principal", "cm", None))

        self.groupBox_13.setTitle(QCoreApplication.translate("ventana_principal", "Refuerzo Longitudinal", None))
        self.label_35.setText(QCoreApplication.translate("ventana_principal", "Capas (Eje X)", None))
        self.label_38.setText(QCoreApplication.translate("ventana_principal", "Capas (Eje Y)", None))
        self.label_39.setText(QCoreApplication.translate("ventana_principal", "Diámetro de borde", None))
        self.label_48.setText(QCoreApplication.translate("ventana_principal", "Diámetro esquinas", None))
        self.label_40.setText(QCoreApplication.translate("ventana_principal", "mm", None))
        self.label_47.setText(QCoreApplication.translate("ventana_principal", "mm", None))

        self.groupBox_14.setTitle(QCoreApplication.translate("ventana_principal", "Refuerzo Transversal", None))
        self.label_36.setText(QCoreApplication.translate("ventana_principal", "No. ramales (Eje X)", None))
        self.label_37.setText(QCoreApplication.translate("ventana_principal", "No. ramales (Eje Y)", None))
        self.label_41.setText(QCoreApplication.translate("ventana_principal", "Diámetro de estribo", None))
        self.label_43.setText(QCoreApplication.translate("ventana_principal", "Espaciamiento", None))
        self.label_42.setText(QCoreApplication.translate("ventana_principal", "mm", None))
        self.label_44.setText(QCoreApplication.translate("ventana_principal", "cm", None))

        self.groupBox_6.setTitle(QCoreApplication.translate("ventana_principal", "Carga Axial", None))
        self.label_49.setText(QCoreApplication.translate("ventana_principal", "Carga Axial", None))
        self.label_50.setText(QCoreApplication.translate("ventana_principal", "kg", None))
        self.columna_carga_axial.setText(QCoreApplication.translate("ventana_principal", "3000", None))
        self.btn_calcular_columna.setText(QCoreApplication.translate("ventana_principal", "Calcular", None))

    def _traducir_viga(self):
        self.groupBox_18.setTitle(QCoreApplication.translate("ventana_principal", "Información General", None))
        self.label_22.setText(QCoreApplication.translate("ventana_principal", "Nombre", None))
        self.disenar_viga_nombre.setText("")

        self.groupBox_19.setTitle(QCoreApplication.translate("ventana_principal", "Geometría", None))
        self.label_58.setText(QCoreApplication.translate("ventana_principal", "Base (b)", None))
        self.label_59.setText(QCoreApplication.translate("ventana_principal", "Altura (h)", None))
        self.label_60.setText(QCoreApplication.translate("ventana_principal", "cm", None))
        self.label_61.setText(QCoreApplication.translate("ventana_principal", "cm", None))

        self.groupBox_21.setTitle(QCoreApplication.translate("ventana_principal", "Recubrimiento", None))
        self.label_66.setText(QCoreApplication.translate("ventana_principal", "Rec. Libre", None))
        self.label_67.setText(QCoreApplication.translate("ventana_principal", "cm", None))

        self.groupBox_20.setTitle(QCoreApplication.translate("ventana_principal", "Refuerzo Longitudinal Inferior", None))
        self.label_62.setText(QCoreApplication.translate("ventana_principal", "No. varillas", None))
        self.label_64.setText(QCoreApplication.translate("ventana_principal", "Diámetro", None))
        self.label_63.setText(QCoreApplication.translate("ventana_principal", "mm", None))

        self.groupBox_22.setTitle(QCoreApplication.translate("ventana_principal", "Refuerzo Longitudinal Superior", None))
        self.label_70.setText(QCoreApplication.translate("ventana_principal", "No. varillas", None))
        self.label_72.setText(QCoreApplication.translate("ventana_principal", "Diámetro", None))
        self.label_71.setText(QCoreApplication.translate("ventana_principal", "mm", None))

        self.groupBox_23.setTitle(QCoreApplication.translate("ventana_principal", "Refuerzo Transversal", None))
        self.label_68.setText(QCoreApplication.translate("ventana_principal", "Diámetro", None))
        self.label_73.setText(QCoreApplication.translate("ventana_principal", "Espaciamiento", None))
        self.label_69.setText(QCoreApplication.translate("ventana_principal", "mm", None))
        self.label_74.setText(QCoreApplication.translate("ventana_principal", "cm", None))
        self.btn_calcular_viga.setText(QCoreApplication.translate("ventana_principal", "Calcular", None))
