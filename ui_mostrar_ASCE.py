from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QFont, QIcon
from PySide6.QtWidgets import (
    QCheckBox,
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


class CardFrame(QFrame):
    """Tarjeta con encabezado y área interna para controles."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.titulo = None
        self.contenido = None


class Ui_mostrar_ASCE:
    def setupUi(self, mostrar_ASCE):
        if not mostrar_ASCE.objectName():
            mostrar_ASCE.setObjectName("mostrar_ASCE")

        ruta_icono = Path(__file__).resolve().parent / "New folder" / "asce_sei_41.png"

        mostrar_ASCE.setWindowTitle("Diagrama Momento - Curvatura ASCE")
        mostrar_ASCE.setWindowIcon(QIcon(str(ruta_icono)))
        mostrar_ASCE.resize(1000, 500)
        mostrar_ASCE.setMinimumSize(QSize(1000, 500))
        mostrar_ASCE.setMaximumSize(QSize(1000, 500))

        self.ancho_panel_izquierdo = 350
        self.ancho_editor = 100
        self.alto_editor = 24
        self.alto_boton = 26

        self.layout_principal = QHBoxLayout(mostrar_ASCE)
        self.layout_principal.setObjectName("layout_principal")
        self.layout_principal.setContentsMargins(14, 14, 14, 14)
        self.layout_principal.setSpacing(14)

        self._crear_panel_izquierdo(mostrar_ASCE)
        self._crear_panel_derecho(mostrar_ASCE)

    def _crear_panel_izquierdo(self, parent):
        self.panel_izquierdo = QWidget(parent)
        self.panel_izquierdo.setObjectName("panel_izquierdo")
        self.panel_izquierdo.setFixedWidth(self.ancho_panel_izquierdo)

        self.layout_panel_izquierdo = QVBoxLayout(self.panel_izquierdo)
        self.layout_panel_izquierdo.setObjectName("layout_panel_izquierdo")
        self.layout_panel_izquierdo.setContentsMargins(0, 0, 0, 0)
        self.layout_panel_izquierdo.setSpacing(10)

        self._crear_tarjeta_informacion()
        self._crear_tarjeta_rotacion()
        self._crear_tarjeta_curvatura()

        self.layout_panel_izquierdo.addStretch()
        self.layout_principal.addWidget(self.panel_izquierdo)

    def _crear_tarjeta_informacion(self):
        self.grupo_informacion_general = self._crear_card(
            self.panel_izquierdo,
            "Información General",
            "grupo_informacion_general",
        )
        self.grupo_informacion_general.setFixedHeight(135)
        self.layout_panel_izquierdo.addWidget(self.grupo_informacion_general)

        layout = QGridLayout(self.grupo_informacion_general.contenido)
        layout.setObjectName("layout_info_general")
        layout.setContentsMargins(18, 10, 12, 12)
        layout.setHorizontalSpacing(8)
        layout.setVerticalSpacing(7)

        self.lbl_nombre_material = QLabel(
            "Def. a compresión",
            self.grupo_informacion_general.contenido,
        )
        self.lbl_esfuerzo_compresion_fc = QLabel(
            "Def. última del hormigón",
            self.grupo_informacion_general.contenido,
        )
        self.lbl_modulo_elasticidad_ec = QLabel(
            "Def. de fluencia del acero",
            self.grupo_informacion_general.contenido,
        )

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

        self._agregar_fila(
            layout,
            0,
            self.lbl_nombre_material,
            self.def_max_asce,
        )
        self._agregar_fila(
            layout,
            1,
            self.lbl_esfuerzo_compresion_fc,
            self.def_ultima_asce,
        )
        self._agregar_fila(
            layout,
            2,
            self.lbl_modulo_elasticidad_ec,
            self.def_fluencia_asce,
        )
        layout.setColumnStretch(0, 1)

    def _crear_tarjeta_rotacion(self):
        self.grupo_datos_curva_esfuerzo_deformacion = self._crear_card(
            self.panel_izquierdo,
            "Momento - Rotación",
            "grupo_datos_curva_esfuerzo_deformacion",
        )
        self.grupo_datos_curva_esfuerzo_deformacion.setFixedHeight(135)
        self.layout_panel_izquierdo.addWidget(
            self.grupo_datos_curva_esfuerzo_deformacion
        )

        layout = QGridLayout(self.grupo_datos_curva_esfuerzo_deformacion.contenido)
        layout.setObjectName("layout_rotacion")
        layout.setContentsMargins(18, 10, 12, 12)
        layout.setHorizontalSpacing(8)
        layout.setVerticalSpacing(7)

        self.label_20 = QLabel(
            "Carga Axial, P",
            self.grupo_datos_curva_esfuerzo_deformacion.contenido,
        )
        self.axial_columna_asce = self._crear_editor(
            self.grupo_datos_curva_esfuerzo_deformacion.contenido,
            "axial_columna_asce",
            solo_lectura=True,
            habilitado=False,
        )
        self.label_25 = QLabel(
            "kg",
            self.grupo_datos_curva_esfuerzo_deformacion.contenido,
        )

        self.lbl_def_ultima_no_confinada_esp = QLabel(
            "Cortante, V",
            self.grupo_datos_curva_esfuerzo_deformacion.contenido,
        )
        self.corte_viga_asce = self._crear_editor(
            self.grupo_datos_curva_esfuerzo_deformacion.contenido,
            "corte_viga_asce",
        )
        self.label_16 = QLabel(
            "kg",
            self.grupo_datos_curva_esfuerzo_deformacion.contenido,
        )

        self.btn_calcular_rotacion = QPushButton(
            "Mostrar Momento - Rotación",
            self.grupo_datos_curva_esfuerzo_deformacion.contenido,
        )
        self.btn_calcular_rotacion.setObjectName("btn_calcular_rotacion")
        self.btn_calcular_rotacion.setFixedSize(210, self.alto_boton)

        self._agregar_fila(
            layout,
            0,
            self.label_20,
            self.axial_columna_asce,
            self.label_25,
        )
        self._agregar_fila(
            layout,
            1,
            self.lbl_def_ultima_no_confinada_esp,
            self.corte_viga_asce,
            self.label_16,
        )
        layout.addWidget(
            self.btn_calcular_rotacion,
            2,
            0,
            1,
            3,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )
        layout.setColumnStretch(0, 1)

    def _crear_tarjeta_curvatura(self):
        self.groupBox_3 = self._crear_card(
            self.panel_izquierdo,
            "Momento - Curvatura",
            "groupBox_3",
        )
        self.groupBox_3.setFixedHeight(162)
        self.layout_panel_izquierdo.addWidget(self.groupBox_3)

        layout = QGridLayout(self.groupBox_3.contenido)
        layout.setObjectName("layout_curvatura")
        layout.setContentsMargins(18, 8, 12, 10)
        layout.setHorizontalSpacing(8)
        layout.setVerticalSpacing(7)

        self.checkBox_curvatura = QCheckBox(
            "Habilitar diagrama momento - curvatura",
            self.groupBox_3.contenido,
        )
        self.checkBox_curvatura.setObjectName("checkBox_curvatura")

        self.lbl_def_compresion_sin_confinar_eco = QLabel(
            "Longitud Total, L",
            self.groupBox_3.contenido,
        )
        self.long_viga_asce = self._crear_editor(
            self.groupBox_3.contenido,
            "long_viga_asce",
        )
        self.label_14 = QLabel("m", self.groupBox_3.contenido)

        self.btn_calcular_curvatura = QPushButton(
            "Mostrar Momento - Curvatura",
            self.groupBox_3.contenido,
        )
        self.btn_calcular_curvatura.setObjectName("btn_calcular_curvatura")
        self.btn_calcular_curvatura.setFixedSize(210, self.alto_boton)

        self.btn_mostrar_parametros_asce = QPushButton(
            "Parámetros Característicos",
            self.groupBox_3.contenido,
        )
        self.btn_mostrar_parametros_asce.setObjectName("btn_mostrar_parametros_asce")
        self.btn_mostrar_parametros_asce.setFixedSize(210, self.alto_boton)

        layout.addWidget(self.checkBox_curvatura, 0, 0, 1, 3)
        self._agregar_fila(
            layout,
            1,
            self.lbl_def_compresion_sin_confinar_eco,
            self.long_viga_asce,
            self.label_14,
        )
        layout.addWidget(
            self.btn_calcular_curvatura,
            2,
            0,
            1,
            3,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )
        layout.addWidget(
            self.btn_mostrar_parametros_asce,
            3,
            0,
            1,
            3,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )
        layout.setColumnStretch(0, 1)

    def _crear_panel_derecho(self, parent):
        self.panel_derecho = QWidget(parent)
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

        self.layout_cuadricula_ASCE = QVBoxLayout(self.cuadricula_ASCE)
        self.layout_cuadricula_ASCE.setObjectName("layout_cuadricula_ASCE")
        self.layout_cuadricula_ASCE.setContentsMargins(0, 0, 0, 0)
        self.layout_cuadricula_ASCE.setSpacing(0)

        self.layout_frame_grafica_ASCE.addWidget(
            self.cuadricula_ASCE,
            1,
        )
        self.layout_panel_derecho.addWidget(
            self.frame_grafica_ASCE,
            1,
        )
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

    def _crear_editor(
        self,
        parent,
        nombre,
        solo_lectura=False,
        habilitado=True,
    ):
        editor = QLineEdit(parent)
        editor.setObjectName(nombre)
        editor.setFixedSize(self.ancho_editor, self.alto_editor)
        editor.setReadOnly(solo_lectura)
        editor.setEnabled(habilitado)
        editor.setAlignment(Qt.AlignmentFlag.AlignCenter)
        return editor

    @staticmethod
    def _agregar_fila(layout, fila, etiqueta, editor, unidad=None):
        layout.addWidget(etiqueta, fila, 0)
        layout.addWidget(editor, fila, 1)

        if unidad is not None:
            layout.addWidget(unidad, fila, 2)
