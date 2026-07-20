from PySide6.QtCore import QCoreApplication, QMetaObject, QSize, Qt
from pathlib import Path
from PySide6.QtGui import QFont, QIcon
from PySide6.QtWidgets import (
    QCheckBox,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSizePolicy,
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


class Ui_definir_asce(object):
    def setupUi(self, definir_asce):
        if not definir_asce.objectName():
            definir_asce.setObjectName("definir_asce")

        ruta_icono = Path(__file__).resolve().parent / "New folder" / "asce_sei_41.png"
        definir_asce.setWindowIcon(QIcon(str(ruta_icono)))

        definir_asce.resize(1000, 500)
        definir_asce.setMinimumSize(QSize(1000, 500))
        definir_asce.setMaximumSize(QSize(1000, 500))

        size_policy = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        definir_asce.setSizePolicy(size_policy)

        self.ancho_panel_izquierdo = 350
        self.ancho_editor = 115
        self.alto_editor = 24
        self.ancho_unidad = 45
        self.alto_boton = 26
        self.alto_grupo_info = 145
        self.alto_grupo_rotacion = 150
        self.alto_grupo_curvatura = 95

        self.layout_principal = QHBoxLayout(definir_asce)
        self.layout_principal.setObjectName("layout_principal")
        self.layout_principal.setContentsMargins(14, 14, 14, 14)
        self.layout_principal.setSpacing(14)

        self.panel_izquierdo = QWidget(definir_asce)
        self.panel_izquierdo.setObjectName("panel_izquierdo")
        self.panel_izquierdo.setFixedWidth(self.ancho_panel_izquierdo)

        self.layout_panel_izquierdo = QVBoxLayout(self.panel_izquierdo)
        self.layout_panel_izquierdo.setObjectName("layout_panel_izquierdo")
        self.layout_panel_izquierdo.setContentsMargins(0, 0, 0, 0)
        self.layout_panel_izquierdo.setSpacing(10)

        # ==========================================================
        # TARJETA: INFORMACIÓN GENERAL
        # ==========================================================
        self.grupo_informacion_general = self._crear_card(
            self.panel_izquierdo,
            "Información General",
            "grupo_informacion_general",
            fixed_height=self.alto_grupo_info,
        )

        self.layout_info_general = QGridLayout(self.grupo_informacion_general.contenido)
        self.layout_info_general.setObjectName("layout_info_general")
        self.layout_info_general.setContentsMargins(12, 10, 12, 10)
        self.layout_info_general.setHorizontalSpacing(10)
        self.layout_info_general.setVerticalSpacing(8)

        self.lbl_nombre_material = QLabel(self.grupo_informacion_general.contenido)
        self.lbl_nombre_material.setObjectName("lbl_nombre_material")
        self.lbl_esfuerzo_compresion_fc = QLabel(self.grupo_informacion_general.contenido)
        self.lbl_esfuerzo_compresion_fc.setObjectName("lbl_esfuerzo_compresion_fc")
        self.lbl_modulo_elasticidad_ec = QLabel(self.grupo_informacion_general.contenido)
        self.lbl_modulo_elasticidad_ec.setObjectName("lbl_modulo_elasticidad_ec")

        self.def_max_asce = self._crear_editor(
            self.grupo_informacion_general.contenido,
            "def_max_asce",
            solo_lectura=True,
            habilitado=False,
        )
        self.def_ultima_asce = self._crear_editor(
            self.grupo_informacion_general.contenido,
            "def_ultima_asce",
            solo_lectura=True,
            habilitado=False,
        )
        self.def_fluencia_asce = self._crear_editor(
            self.grupo_informacion_general.contenido,
            "def_fluencia_asce",
            solo_lectura=True,
            habilitado=False,
        )

        self._agregar_fila(self.layout_info_general, 0, self.lbl_nombre_material, self.def_max_asce)
        self._agregar_fila(self.layout_info_general, 1, self.lbl_esfuerzo_compresion_fc, self.def_ultima_asce)
        self._agregar_fila(self.layout_info_general, 2, self.lbl_modulo_elasticidad_ec, self.def_fluencia_asce)
        self.layout_info_general.setColumnStretch(0, 1)
        self.layout_panel_izquierdo.addWidget(self.grupo_informacion_general)

        # ==========================================================
        # TARJETA: MOMENTO - ROTACIÓN
        # ==========================================================
        self.grupo_datos_curva_esfuerzo_deformacion = self._crear_card(
            self.panel_izquierdo,
            "Momento - Rotación",
            "grupo_datos_curva_esfuerzo_deformacion",
            fixed_height=self.alto_grupo_rotacion,
        )

        self.layout_rotacion = QGridLayout(self.grupo_datos_curva_esfuerzo_deformacion.contenido)
        self.layout_rotacion.setObjectName("layout_rotacion")
        self.layout_rotacion.setContentsMargins(12, 10, 12, 10)
        self.layout_rotacion.setHorizontalSpacing(10)
        self.layout_rotacion.setVerticalSpacing(8)

        self.label_20 = QLabel(self.grupo_datos_curva_esfuerzo_deformacion.contenido)
        self.label_20.setObjectName("label_20")
        self.axial_columna_asce = self._crear_editor(
            self.grupo_datos_curva_esfuerzo_deformacion.contenido,
            "axial_columna_asce",
            ancho=100,
            solo_lectura=True,
            habilitado=False,
        )
        self.label_25 = QLabel(self.grupo_datos_curva_esfuerzo_deformacion.contenido)
        self.label_25.setObjectName("label_25")
        self.label_25.setFixedWidth(self.ancho_unidad)

        self.lbl_def_ultima_no_confinada_esp = QLabel(self.grupo_datos_curva_esfuerzo_deformacion.contenido)
        self.lbl_def_ultima_no_confinada_esp.setObjectName("lbl_def_ultima_no_confinada_esp")
        self.corte_viga_asce = self._crear_editor(
            self.grupo_datos_curva_esfuerzo_deformacion.contenido,
            "corte_viga_asce",
            ancho=100,
        )
        self.label_16 = QLabel(self.grupo_datos_curva_esfuerzo_deformacion.contenido)
        self.label_16.setObjectName("label_16")
        self.label_16.setFixedWidth(self.ancho_unidad)

        self.btn_calcular_rotacion = QPushButton(self.grupo_datos_curva_esfuerzo_deformacion.contenido)
        self.btn_calcular_rotacion.setObjectName("btn_calcular_rotacion")
        self.btn_calcular_rotacion.setFixedSize(210, self.alto_boton)

        self._agregar_fila(self.layout_rotacion, 0, self.label_20, self.axial_columna_asce, self.label_25)
        self._agregar_fila(self.layout_rotacion, 1, self.lbl_def_ultima_no_confinada_esp, self.corte_viga_asce, self.label_16)
        self.layout_rotacion.addWidget(
            self.btn_calcular_rotacion,
            2,
            0,
            1,
            3,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )
        self.layout_rotacion.setColumnStretch(0, 1)
        self.layout_panel_izquierdo.addWidget(self.grupo_datos_curva_esfuerzo_deformacion)

        self.checkBox_curvatura = QCheckBox(self.panel_izquierdo)
        self.checkBox_curvatura.setObjectName("checkBox_curvatura")
        self.checkBox_curvatura.setFixedHeight(24)
        self.layout_panel_izquierdo.addWidget(self.checkBox_curvatura)

        # ==========================================================
        # TARJETA: REQUISITO DE ENTRADA
        # ==========================================================
        self.groupBox_3 = self._crear_card(
            self.panel_izquierdo,
            "Requisito de entrada",
            "groupBox_3",
            fixed_height=self.alto_grupo_curvatura,
        )

        self.layout_curvatura = QGridLayout(self.groupBox_3.contenido)
        self.layout_curvatura.setObjectName("layout_curvatura")
        self.layout_curvatura.setContentsMargins(12, 8, 12, 10)
        self.layout_curvatura.setHorizontalSpacing(10)
        self.layout_curvatura.setVerticalSpacing(8)

        self.lbl_def_compresion_sin_confinar_eco = QLabel(self.groupBox_3.contenido)
        self.lbl_def_compresion_sin_confinar_eco.setObjectName("lbl_def_compresion_sin_confinar_eco")
        self.long_viga_asce = self._crear_editor(self.groupBox_3.contenido, "long_viga_asce", ancho=100)
        self.label_14 = QLabel(self.groupBox_3.contenido)
        self.label_14.setObjectName("label_14")
        self.label_14.setFixedWidth(self.ancho_unidad)
        self.btn_calcular_curvatura = QPushButton(self.groupBox_3.contenido)
        self.btn_calcular_curvatura.setObjectName("btn_calcular_curvatura")
        self.btn_calcular_curvatura.setFixedSize(210, self.alto_boton)

        self._agregar_fila(self.layout_curvatura, 0, self.lbl_def_compresion_sin_confinar_eco, self.long_viga_asce, self.label_14)
        self.layout_curvatura.addWidget(
            self.btn_calcular_curvatura,
            1,
            0,
            1,
            3,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )
        self.layout_curvatura.setColumnStretch(0, 1)
        self.layout_panel_izquierdo.addWidget(self.groupBox_3)

        self.btn_mostrar_parametros_asce = QPushButton(self.panel_izquierdo)
        self.btn_mostrar_parametros_asce.setObjectName("btn_mostrar_parametros_asce")
        self.btn_mostrar_parametros_asce.setFixedSize(210, self.alto_boton)
        self.layout_panel_izquierdo.addWidget(
            self.btn_mostrar_parametros_asce,
            alignment=Qt.AlignmentFlag.AlignHCenter,
        )

        self.layout_panel_izquierdo.addStretch()
        self.layout_principal.addWidget(self.panel_izquierdo)

        # ==========================================================
        # PANEL DERECHO: GRÁFICA
        # ==========================================================
        self.panel_derecho = QWidget(definir_asce)
        self.panel_derecho.setObjectName("panel_derecho")
        self.layout_panel_derecho = QVBoxLayout(self.panel_derecho)
        self.layout_panel_derecho.setObjectName("layout_panel_derecho")
        self.layout_panel_derecho.setContentsMargins(0, 0, 0, 0)
        self.layout_panel_derecho.setSpacing(0)
        self.frame_grafica_ASCE = QFrame(self.panel_derecho)
        self.frame_grafica_ASCE.setObjectName("frame_grafica_ASCE")
        self.frame_grafica_ASCE.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame_grafica_ASCE.setMinimumSize(QSize(610, 430))
        self.frame_grafica_ASCE.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        self.layout_frame_grafica_ASCE = QVBoxLayout(self.frame_grafica_ASCE)
        self.layout_frame_grafica_ASCE.setObjectName("layout_frame_grafica_ASCE")
        self.layout_frame_grafica_ASCE.setContentsMargins(8, 8, 8, 8)
        self.layout_frame_grafica_ASCE.setSpacing(0)

        self.cuadricula_ASCE = QWidget(self.frame_grafica_ASCE)
        self.cuadricula_ASCE.setObjectName("cuadricula_ASCE")
        self.cuadricula_ASCE.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )
        self.layout_frame_grafica_ASCE.addWidget(self.cuadricula_ASCE, 1)
        self.layout_panel_derecho.addWidget(self.frame_grafica_ASCE, 1)
        self.layout_principal.addWidget(self.panel_derecho, 1)

        # ==========================================================
        # WIDGETS OCULTOS PARA COMPATIBILIDAD CON TU CLASS
        # ==========================================================
        self.groupBox_4 = QGroupBox(definir_asce)
        self.groupBox_4.setObjectName("groupBox_4")
        self.groupBox_4.hide()

        self.label_17 = QLabel(self.groupBox_4)
        self.label_17.setObjectName("label_17")
        self.label_18 = QLabel(self.groupBox_4)
        self.label_18.setObjectName("label_18")
        self.rigidez_asce = QLineEdit(self.groupBox_4)
        self.rigidez_asce.setObjectName("rigidez_asce")
        self.rigidez_asce.setReadOnly(True)
        self.lbl_def_ultima_confinada_ecu = QLabel(self.groupBox_4)
        self.lbl_def_ultima_confinada_ecu.setObjectName("lbl_def_ultima_confinada_ecu")
        self.m_fluencia_asce = QLineEdit(self.groupBox_4)
        self.m_fluencia_asce.setObjectName("m_fluencia_asce")
        self.m_fluencia_asce.setReadOnly(True)
        self.label_22 = QLabel(self.groupBox_4)
        self.label_22.setObjectName("label_22")
        self.curv_fluencia_asce = QLineEdit(self.groupBox_4)
        self.curv_fluencia_asce.setObjectName("curv_fluencia_asce")
        self.curv_fluencia_asce.setReadOnly(True)
        self.label_23 = QLabel(self.groupBox_4)
        self.label_23.setObjectName("label_23")
        self.label_24 = QLabel(self.groupBox_4)
        self.label_24.setObjectName("label_24")
        self.label_26 = QLabel(self.groupBox_4)
        self.label_26.setObjectName("label_26")
        self.label_27 = QLabel(self.groupBox_4)
        self.label_27.setObjectName("label_27")
        self.m_maximo_asce = QLineEdit(self.groupBox_4)
        self.m_maximo_asce.setObjectName("m_maximo_asce")
        self.m_maximo_asce.setReadOnly(True)
        self.label_28 = QLabel(self.groupBox_4)
        self.label_28.setObjectName("label_28")
        self.curv_m_max_asce = QLineEdit(self.groupBox_4)
        self.curv_m_max_asce.setObjectName("curv_m_max_asce")
        self.curv_m_max_asce.setReadOnly(True)
        self.m_ultimo_asce = QLineEdit(self.groupBox_4)
        self.m_ultimo_asce.setObjectName("m_ultimo_asce")
        self.m_ultimo_asce.setReadOnly(True)
        self.curv_ultima_asce = QLineEdit(self.groupBox_4)
        self.curv_ultima_asce.setObjectName("curv_ultima_asce")
        self.curv_ultima_asce.setReadOnly(True)
        self.label_29 = QLabel(self.groupBox_4)
        self.label_29.setObjectName("label_29")
        self.label_30 = QLabel(self.groupBox_4)
        self.label_30.setObjectName("label_30")
        self.label_31 = QLabel(self.groupBox_4)
        self.label_31.setObjectName("label_31")
        self.label_32 = QLabel(self.groupBox_4)
        self.label_32.setObjectName("label_32")
        self.ductilidad_asce = QLineEdit(self.groupBox_4)
        self.ductilidad_asce.setObjectName("ductilidad_asce")
        self.ductilidad_asce.setReadOnly(True)
        self.label_33 = QLabel(self.groupBox_4)
        self.label_33.setObjectName("label_33")
        self.label_34 = QLabel(self.groupBox_4)
        self.label_34.setObjectName("label_34")
        self.lbl_unidad_esfuerzo_fc = QLabel(self.groupBox_4)
        self.lbl_unidad_esfuerzo_fc.setObjectName("lbl_unidad_esfuerzo_fc")

        self.retranslateUi(definir_asce)
        QMetaObject.connectSlotsByName(definir_asce)

    # -------------------------------------------------------------------------
    # AUXILIARES
    # -------------------------------------------------------------------------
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

    def _crear_editor(self, parent, nombre, ancho=None, solo_lectura=False, habilitado=True):
        editor = QLineEdit(parent)
        editor.setObjectName(nombre)
        editor.setFixedSize(ancho or self.ancho_editor, self.alto_editor)
        editor.setReadOnly(solo_lectura)
        editor.setEnabled(habilitado)
        return editor

    def _agregar_fila(self, layout, fila, etiqueta, editor, unidad=None):
        etiqueta.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        editor.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(etiqueta, fila, 0)
        layout.addWidget(editor, fila, 1)
        if unidad is not None:
            layout.addWidget(unidad, fila, 2)

    def retranslateUi(self, definir_asce):
        definir_asce.setWindowTitle(
            QCoreApplication.translate("definir_asce", "Definir Parámetros ASCE", None)
        )

        self.grupo_informacion_general.titulo.setText(
            QCoreApplication.translate("definir_asce", "Información General", None)
        )
        self.lbl_nombre_material.setText(
            QCoreApplication.translate("definir_asce", "Def. a compresión", None)
        )
        self.lbl_esfuerzo_compresion_fc.setText(
            QCoreApplication.translate("definir_asce", "Def. última del hormigón", None)
        )
        self.lbl_modulo_elasticidad_ec.setText(
            QCoreApplication.translate("definir_asce", "Def. de fluencia del acero", None)
        )
        self.def_max_asce.setText(
            QCoreApplication.translate("definir_asce", "0.002", None)
        )
        self.def_ultima_asce.setText(
            QCoreApplication.translate("definir_asce", "0.0038", None)
        )
        self.def_fluencia_asce.setText(
            QCoreApplication.translate("definir_asce", "0.0021", None)
        )

        self.grupo_datos_curva_esfuerzo_deformacion.titulo.setText(
            QCoreApplication.translate("definir_asce", "Momento - Rotación", None)
        )
        self.label_20.setText(
            QCoreApplication.translate("definir_asce", "Carga Axial, P", None)
        )
        self.axial_columna_asce.setText(
            QCoreApplication.translate("definir_asce", "3000", None)
        )
        self.label_25.setText(QCoreApplication.translate("definir_asce", "kg", None))
        self.lbl_def_ultima_no_confinada_esp.setText(
            QCoreApplication.translate("definir_asce", "Cortante, V", None)
        )
        self.corte_viga_asce.setText(QCoreApplication.translate("definir_asce", "", None))
        self.label_16.setText(QCoreApplication.translate("definir_asce", "kg", None))
        self.btn_calcular_rotacion.setText(
            QCoreApplication.translate("definir_asce", "Mostrar Momento - Rotación", None)
        )

        self.checkBox_curvatura.setText(
            QCoreApplication.translate("definir_asce", "Momento - Curvatura", None)
        )

        self.groupBox_3.titulo.setText(
            QCoreApplication.translate("definir_asce", "Requisito de entrada", None)
        )
        self.lbl_def_compresion_sin_confinar_eco.setText(
            QCoreApplication.translate("definir_asce", "Longitud Total, L", None)
        )
        self.long_viga_asce.setText(QCoreApplication.translate("definir_asce", "6", None))
        self.label_14.setText(QCoreApplication.translate("definir_asce", "m", None))
        self.btn_calcular_curvatura.setText(
            QCoreApplication.translate("definir_asce", "Mostrar Momento - Curvatura", None)
        )
        self.btn_mostrar_parametros_asce.setText(
            QCoreApplication.translate("definir_asce", "Parámetros Característicos", None)
        )

        # Textos ocultos para compatibilidad
        self.groupBox_4.setTitle(
            QCoreApplication.translate("definir_asce", "Parámetros Característicos", None)
        )
        self.label_17.setText(QCoreApplication.translate("definir_asce", "Rigidez Inicial", None))
        self.label_18.setText(QCoreApplication.translate("definir_asce", "T-m", None))
        self.lbl_def_ultima_confinada_ecu.setText(
            QCoreApplication.translate("definir_asce", "Momento de Fluencia", None)
        )
        self.label_22.setText(QCoreApplication.translate("definir_asce", "1/m", None))
        self.label_23.setText(QCoreApplication.translate("definir_asce", "Curvatura de Fluencia", None))
        self.label_24.setText(QCoreApplication.translate("definir_asce", "1/m", None))
        self.label_26.setText(QCoreApplication.translate("definir_asce", "Curvatura (Mmax)", None))
        self.label_27.setText(QCoreApplication.translate("definir_asce", "T-m", None))
        self.label_28.setText(QCoreApplication.translate("definir_asce", "Momento Máximo", None))
        self.label_29.setText(QCoreApplication.translate("definir_asce", "Momento Último", None))
        self.label_30.setText(QCoreApplication.translate("definir_asce", "Curvatura Última", None))
        self.label_31.setText(QCoreApplication.translate("definir_asce", "T-m", None))
        self.label_32.setText(QCoreApplication.translate("definir_asce", "1/m", None))
        self.label_33.setText(QCoreApplication.translate("definir_asce", "-", None))
        self.label_34.setText(QCoreApplication.translate("definir_asce", "Ductilidad", None))
        self.lbl_unidad_esfuerzo_fc.setText(
            QCoreApplication.translate("definir_asce", "T-m²", None)
        )
