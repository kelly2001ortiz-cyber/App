from pathlib import Path

from PySide6.QtCore import QCoreApplication, QMetaObject, QSize, Qt
from PySide6.QtGui import QFont, QIcon
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QFrame,
    QGridLayout,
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


class ValueLabel(QLabel):
    def __init__(self, parent=None, suffix=""):
        super().__init__(parent)
        self._raw_text = ""
        self._suffix = suffix.strip()
        self.setProperty("summaryValue", True)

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


class Ui_esfuerzo_deformacion_acero(object):
    def setupUi(self, esfuerzo_deformacion_acero):
        if not esfuerzo_deformacion_acero.objectName():
            esfuerzo_deformacion_acero.setObjectName("esfuerzo_deformacion_acero")

        ruta_icono = (
            Path(__file__).resolve().parent
            / "New folder"
            / "esfuerzo_deformacion_acero.png"
        )
        esfuerzo_deformacion_acero.setWindowIcon(QIcon(str(ruta_icono)))

        esfuerzo_deformacion_acero.resize(1000, 500)
        esfuerzo_deformacion_acero.setMinimumSize(QSize(1000, 500))
        esfuerzo_deformacion_acero.setMaximumSize(QSize(1000, 500))

        self.ancho_panel_izquierdo = 350
        self.ancho_label = 170
        self.ancho_campo = 145
        self.alto_campo = 24
        self.ancho_unidad = 55
        self.ancho_boton_tabla = 120
        self.alto_boton_tabla = 26

        self.layout_principal = QHBoxLayout(esfuerzo_deformacion_acero)
        self.layout_principal.setObjectName("layout_principal")
        self.layout_principal.setContentsMargins(14, 14, 14, 14)
        self.layout_principal.setSpacing(14)

        self._crear_panel_izquierdo(esfuerzo_deformacion_acero)
        self._crear_panel_derecho(esfuerzo_deformacion_acero)

        self.retranslateUi(esfuerzo_deformacion_acero)
        QMetaObject.connectSlotsByName(esfuerzo_deformacion_acero)

    # ------------------------------------------------------------------
    # UI
    # ------------------------------------------------------------------
    def _crear_panel_izquierdo(self, parent):
        self.panel_izquierdo = QWidget(parent)
        self.panel_izquierdo.setObjectName("panel_izquierdo")
        self.panel_izquierdo.setFixedWidth(self.ancho_panel_izquierdo)

        self.layout_panel_izquierdo = QVBoxLayout(self.panel_izquierdo)
        self.layout_panel_izquierdo.setObjectName("layout_panel_izquierdo")
        self.layout_panel_izquierdo.setContentsMargins(0, 0, 0, 0)
        self.layout_panel_izquierdo.setSpacing(10)

        self._crear_informacion_general()
        self._crear_modelo_constitutivo()
        self._crear_puntos_caracteristicos()
        self._crear_boton_tabla()

        self.layout_principal.addWidget(self.panel_izquierdo)

    def _crear_informacion_general(self):
        self.grupo_informacion_general = self._crear_card(
            self.panel_izquierdo, "Información General", "grupo_informacion_general"
        )
        self.grupo_informacion_general.setFixedHeight(135)
        self.layout_panel_izquierdo.addWidget(self.grupo_informacion_general)

        self.layout_informacion_general = QGridLayout(
            self.grupo_informacion_general.contenido
        )
        self.layout_informacion_general.setObjectName("layout_informacion_general")
        self.layout_informacion_general.setContentsMargins(18, 10, 12, 12)
        self.layout_informacion_general.setHorizontalSpacing(8)
        self.layout_informacion_general.setVerticalSpacing(7)

        self.lbl_nombre_material = self._label(
            "lbl_nombre_material",
            self.grupo_informacion_general.contenido,
            self.ancho_label,
        )
        self.lbl_esfuerzo_fluencia_fy = self._label(
            "lbl_esfuerzo_fluencia_fy",
            self.grupo_informacion_general.contenido,
            self.ancho_label,
        )
        self.lbl_modulo_elasticidad_es = self._label(
            "lbl_modulo_elasticidad_es",
            self.grupo_informacion_general.contenido,
            self.ancho_label,
        )

        self.input_nombre_material = self._value_label(
            "input_nombre_material", self.grupo_informacion_general.contenido
        )
        self.input_esfuerzo_fluencia_fy = self._value_label(
            "input_esfuerzo_fluencia_fy",
            self.grupo_informacion_general.contenido,
            suffix="kg/cm²",
        )
        self.input_modulo_elasticidad_es = self._value_label(
            "input_modulo_elasticidad_es",
            self.grupo_informacion_general.contenido,
            suffix="kg/cm²",
        )

        self.lbl_unidad_esfuerzo_fy = self._unit_label(
            "lbl_unidad_esfuerzo_fy", self.grupo_informacion_general.contenido
        )
        self.lbl_unidad_modulo_es = self._unit_label(
            "lbl_unidad_modulo_es", self.grupo_informacion_general.contenido
        )
        self.lbl_unidad_esfuerzo_fy.hide()
        self.lbl_unidad_modulo_es.hide()

        self._add_form_row(
            self.layout_informacion_general,
            0,
            self.lbl_nombre_material,
            self.input_nombre_material,
        )
        self._add_form_row(
            self.layout_informacion_general,
            1,
            self.lbl_esfuerzo_fluencia_fy,
            self.input_esfuerzo_fluencia_fy,
            self.lbl_unidad_esfuerzo_fy,
        )
        self._add_form_row(
            self.layout_informacion_general,
            2,
            self.lbl_modulo_elasticidad_es,
            self.input_modulo_elasticidad_es,
            self.lbl_unidad_modulo_es,
        )

    def _crear_modelo_constitutivo(self):
        self.grupo_modelo_constitutivo = self._crear_card(
            self.panel_izquierdo, "Modelo Constitutivo", "grupo_modelo_constitutivo"
        )
        self.grupo_modelo_constitutivo.setFixedHeight(70)
        self.layout_panel_izquierdo.addWidget(self.grupo_modelo_constitutivo)

        self.layout_modelo_constitutivo = QHBoxLayout(
            self.grupo_modelo_constitutivo.contenido
        )
        self.layout_modelo_constitutivo.setObjectName("layout_modelo_constitutivo")
        self.layout_modelo_constitutivo.setContentsMargins(35, 10, 14, 10)

        self.check_modelo_thompson_park = QCheckBox(
            self.grupo_modelo_constitutivo.contenido
        )
        self.check_modelo_thompson_park.setObjectName("check_modelo_thompson_park")
        self.check_modelo_thompson_park.setEnabled(False)
        self.check_modelo_thompson_park.setChecked(True)

        self.layout_modelo_constitutivo.addWidget(self.check_modelo_thompson_park)
        self.layout_modelo_constitutivo.addStretch()

    def _crear_puntos_caracteristicos(self):
        self.grupo_puntos_caracteristicos = self._crear_card(
            self.panel_izquierdo,
            "Puntos Característicos",
            "grupo_puntos_caracteristicos",
        )
        self.grupo_puntos_caracteristicos.setFixedHeight(190)
        self.layout_panel_izquierdo.addWidget(self.grupo_puntos_caracteristicos)

        self.layout_puntos_caracteristicos = QVBoxLayout(
            self.grupo_puntos_caracteristicos.contenido
        )
        self.layout_puntos_caracteristicos.setObjectName(
            "layout_puntos_caracteristicos"
        )
        self.layout_puntos_caracteristicos.setContentsMargins(10, 10, 10, 10)
        self.layout_puntos_caracteristicos.setSpacing(0)

        self.tabla_puntos_caracteristicos = QTableWidget(
            self.grupo_puntos_caracteristicos.contenido
        )
        self.tabla_puntos_caracteristicos.setObjectName("tabla_puntos_caracteristicos")
        self.tabla_puntos_caracteristicos.setColumnCount(2)
        self.tabla_puntos_caracteristicos.setRowCount(3)
        self.tabla_puntos_caracteristicos.setFixedSize(320, 120)

        self.tabla_puntos_caracteristicos.setHorizontalHeaderItem(0, QTableWidgetItem())
        self.tabla_puntos_caracteristicos.setHorizontalHeaderItem(1, QTableWidgetItem())
        self.tabla_puntos_caracteristicos.setVerticalHeaderItem(0, QTableWidgetItem())
        self.tabla_puntos_caracteristicos.setVerticalHeaderItem(1, QTableWidgetItem())
        self.tabla_puntos_caracteristicos.setVerticalHeaderItem(2, QTableWidgetItem())

        for fila in range(3):
            for columna in range(2):
                item = QTableWidgetItem("")
                item.setTextAlignment(Qt.AlignCenter)
                item.setFlags(Qt.ItemIsEnabled)
                self.tabla_puntos_caracteristicos.setItem(fila, columna, item)

        self.tabla_puntos_caracteristicos.setEditTriggers(
            QAbstractItemView.NoEditTriggers
        )
        self.tabla_puntos_caracteristicos.setSelectionMode(
            QAbstractItemView.NoSelection
        )
        self.tabla_puntos_caracteristicos.setFocusPolicy(Qt.NoFocus)
        self.tabla_puntos_caracteristicos.setFrameShape(QFrame.NoFrame)
        self.tabla_puntos_caracteristicos.setFrameShadow(QFrame.Plain)
        self.tabla_puntos_caracteristicos.setVerticalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )
        self.tabla_puntos_caracteristicos.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )
        self.tabla_puntos_caracteristicos.setShowGrid(True)
        self.tabla_puntos_caracteristicos.setSortingEnabled(False)
        self.tabla_puntos_caracteristicos.setWordWrap(False)
        self.tabla_puntos_caracteristicos.setCornerButtonEnabled(False)

        self.tabla_puntos_caracteristicos.horizontalHeader().setSectionResizeMode(
            QHeaderView.Fixed
        )
        self.tabla_puntos_caracteristicos.horizontalHeader().setSectionsMovable(False)
        self.tabla_puntos_caracteristicos.horizontalHeader().setSectionsClickable(False)
        self.tabla_puntos_caracteristicos.horizontalHeader().setStretchLastSection(
            False
        )
        self.tabla_puntos_caracteristicos.horizontalHeader().setFixedHeight(30)

        self.tabla_puntos_caracteristicos.verticalHeader().setSectionResizeMode(
            QHeaderView.Fixed
        )
        self.tabla_puntos_caracteristicos.verticalHeader().setSectionsMovable(False)
        self.tabla_puntos_caracteristicos.verticalHeader().setSectionsClickable(False)
        self.tabla_puntos_caracteristicos.verticalHeader().setStretchLastSection(False)
        self.tabla_puntos_caracteristicos.verticalHeader().setFixedWidth(140)

        self.tabla_puntos_caracteristicos.setColumnWidth(0, 90)
        self.tabla_puntos_caracteristicos.setColumnWidth(1, 90)
        self.tabla_puntos_caracteristicos.setRowHeight(0, 30)
        self.tabla_puntos_caracteristicos.setRowHeight(1, 30)
        self.tabla_puntos_caracteristicos.setRowHeight(2, 30)

        self.layout_puntos_caracteristicos.addWidget(
            self.tabla_puntos_caracteristicos, alignment=Qt.AlignCenter
        )

    def _crear_boton_tabla(self):
        self.btn_mostrar_tabla = QPushButton(self.panel_izquierdo)
        self.btn_mostrar_tabla.setObjectName("btn_mostrar_tabla")
        self.btn_mostrar_tabla.setFixedSize(
            self.ancho_boton_tabla, self.alto_boton_tabla
        )

        self.layout_boton_tabla = QHBoxLayout()
        self.layout_boton_tabla.setObjectName("layout_boton_tabla")
        self.layout_boton_tabla.setContentsMargins(2, 0, 0, 0)
        self.layout_boton_tabla.addWidget(self.btn_mostrar_tabla)
        self.layout_boton_tabla.addStretch()

        self.layout_panel_izquierdo.addLayout(self.layout_boton_tabla)
        self.layout_panel_izquierdo.addStretch()

    def _crear_panel_derecho(self, parent):
        self.panel_derecho = QWidget(parent)
        self.panel_derecho.setObjectName("panel_derecho")

        self.layout_panel_derecho = QVBoxLayout(self.panel_derecho)
        self.layout_panel_derecho.setObjectName("layout_panel_derecho")
        self.layout_panel_derecho.setContentsMargins(0, 0, 0, 0)
        self.layout_panel_derecho.setSpacing(0)

        self.frame_grafica_esfuerzo_deformacion = QFrame(self.panel_derecho)
        self.frame_grafica_esfuerzo_deformacion.setObjectName(
            "frame_grafica_esfuerzo_deformacion"
        )
        self.frame_grafica_esfuerzo_deformacion.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame_grafica_esfuerzo_deformacion.setMinimumSize(QSize(610, 430))
        self.frame_grafica_esfuerzo_deformacion.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        self.layout_frame_grafica = QVBoxLayout(self.frame_grafica_esfuerzo_deformacion)
        self.layout_frame_grafica.setObjectName("layout_frame_grafica")
        self.layout_frame_grafica.setContentsMargins(8, 8, 8, 8)
        self.layout_frame_grafica.setSpacing(0)

        self.contenedor_grafico_esfuerzo_deformacion = QWidget(
            self.frame_grafica_esfuerzo_deformacion
        )
        self.contenedor_grafico_esfuerzo_deformacion.setObjectName(
            "contenedor_grafico_esfuerzo_deformacion"
        )
        self.contenedor_grafico_esfuerzo_deformacion.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        self.layout_contenedor_grafico = QVBoxLayout(
            self.contenedor_grafico_esfuerzo_deformacion
        )
        self.layout_contenedor_grafico.setObjectName("layout_contenedor_grafico")
        self.layout_contenedor_grafico.setContentsMargins(0, 0, 0, 0)
        self.layout_contenedor_grafico.setSpacing(0)

        self.layout_frame_grafica.addWidget(
            self.contenedor_grafico_esfuerzo_deformacion, 1
        )
        self.layout_panel_derecho.addWidget(self.frame_grafica_esfuerzo_deformacion, 1)
        self.layout_principal.addWidget(self.panel_derecho, 1)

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

    def _label(self, object_name, parent, ancho):
        label = QLabel(parent)
        label.setObjectName(object_name)
        label.setFixedWidth(ancho)
        label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        return label

    def _unit_label(self, object_name, parent):
        label = QLabel(parent)
        label.setObjectName(object_name)
        label.setFixedWidth(self.ancho_unidad)
        label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        return label

    def _value_label(self, object_name, parent, suffix=""):
        label = ValueLabel(parent, suffix=suffix)
        label.setObjectName(object_name)
        label.setFixedSize(self.ancho_campo, self.alto_campo)
        label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        return label

    def _add_form_row(self, grid, row, label, field, unit=None):
        grid.addWidget(label, row, 0)
        grid.addWidget(field, row, 1)
        if unit is not None:
            grid.addWidget(unit, row, 2)

    # ------------------------------------------------------------------
    # TEXTOS
    # ------------------------------------------------------------------
    def retranslateUi(self, esfuerzo_deformacion_acero):
        esfuerzo_deformacion_acero.setWindowTitle(
            QCoreApplication.translate(
                "esfuerzo_deformacion_acero", "Diagrama Esfuerzo-Deformación", None
            )
        )

        self.grupo_informacion_general.titulo.setText(
            QCoreApplication.translate(
                "esfuerzo_deformacion_acero", "Información General", None
            )
        )
        self.lbl_nombre_material.setText(
            QCoreApplication.translate(
                "esfuerzo_deformacion_acero", "Nombre del material", None
            )
        )
        self.lbl_esfuerzo_fluencia_fy.setText(
            QCoreApplication.translate(
                "esfuerzo_deformacion_acero", "Esfuerzo de fluencia, fy", None
            )
        )
        self.lbl_modulo_elasticidad_es.setText(
            QCoreApplication.translate(
                "esfuerzo_deformacion_acero", "Módulo de Elasticidad, Es", None
            )
        )
        self.input_nombre_material.setText("")
        self.input_esfuerzo_fluencia_fy.setText("")
        self.input_modulo_elasticidad_es.setText("")
        self.lbl_unidad_esfuerzo_fy.setText(
            QCoreApplication.translate("esfuerzo_deformacion_acero", "kg/cm²", None)
        )
        self.lbl_unidad_modulo_es.setText(
            QCoreApplication.translate("esfuerzo_deformacion_acero", "kg/cm²", None)
        )

        self.grupo_modelo_constitutivo.titulo.setText(
            QCoreApplication.translate(
                "esfuerzo_deformacion_acero", "Modelo Constitutivo", None
            )
        )
        self.check_modelo_thompson_park.setText(
            QCoreApplication.translate(
                "esfuerzo_deformacion_acero", "Thompson - Park", None
            )
        )

        self.grupo_puntos_caracteristicos.titulo.setText(
            QCoreApplication.translate(
                "esfuerzo_deformacion_acero", "Puntos Característicos", None
            )
        )
        self.tabla_puntos_caracteristicos.horizontalHeaderItem(0).setText(
            QCoreApplication.translate("esfuerzo_deformacion_acero", "ε (mm/mm)", None)
        )
        self.tabla_puntos_caracteristicos.horizontalHeaderItem(1).setText(
            QCoreApplication.translate("esfuerzo_deformacion_acero", "σ (kg/cm²)", None)
        )
        self.tabla_puntos_caracteristicos.verticalHeaderItem(0).setText(
            QCoreApplication.translate(
                "esfuerzo_deformacion_acero", "Punto de Fluencia", None
            )
        )
        self.tabla_puntos_caracteristicos.verticalHeaderItem(1).setText(
            QCoreApplication.translate(
                "esfuerzo_deformacion_acero", "Punto Fin Fluencia", None
            )
        )
        self.tabla_puntos_caracteristicos.verticalHeaderItem(2).setText(
            QCoreApplication.translate(
                "esfuerzo_deformacion_acero", "Punto Último", None
            )
        )
        self.btn_mostrar_tabla.setText(
            QCoreApplication.translate(
                "esfuerzo_deformacion_acero", "Mostrar Tabla", None
            )
        )
