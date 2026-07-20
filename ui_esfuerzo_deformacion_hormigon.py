from pathlib import Path

from PySide6.QtCore import QCoreApplication, QMetaObject, QSize, Qt
from PySide6.QtGui import QFont, QIcon
from PySide6.QtWidgets import (
    QCheckBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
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


class Ui_esfuerzo_deformacion_hormigon(object):
    def setupUi(self, esfuerzo_deformacion_hormigon):
        if not esfuerzo_deformacion_hormigon.objectName():
            esfuerzo_deformacion_hormigon.setObjectName("esfuerzo_deformacion_hormigon")

        ruta_icono = (
            Path(__file__).resolve().parent
            / "New folder"
            / "esfuerzo_deformacion_hormigon.png"
        )
        esfuerzo_deformacion_hormigon.setWindowIcon(QIcon(str(ruta_icono)))

        esfuerzo_deformacion_hormigon.resize(1000, 500)
        esfuerzo_deformacion_hormigon.setMinimumSize(QSize(1000, 500))
        esfuerzo_deformacion_hormigon.setMaximumSize(QSize(1000, 500))

        self.ancho_panel_izquierdo = 350
        self.ancho_label = 170
        self.ancho_campo = 145
        self.alto_campo = 24
        self.ancho_unidad = 55
        self.ancho_boton_tabla = 120
        self.alto_boton_tabla = 26

        self.layout_principal = QHBoxLayout(esfuerzo_deformacion_hormigon)
        self.layout_principal.setObjectName("layout_principal")
        self.layout_principal.setContentsMargins(14, 14, 14, 14)
        self.layout_principal.setSpacing(14)

        self._crear_panel_izquierdo(esfuerzo_deformacion_hormigon)
        self._crear_panel_derecho(esfuerzo_deformacion_hormigon)

        self.retranslateUi(esfuerzo_deformacion_hormigon)
        QMetaObject.connectSlotsByName(esfuerzo_deformacion_hormigon)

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
        self._crear_modelos_constitutivos()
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
        self.lbl_esfuerzo_compresion_fc = self._label(
            "lbl_esfuerzo_compresion_fc",
            self.grupo_informacion_general.contenido,
            self.ancho_label,
        )
        self.lbl_modulo_elasticidad_ec = self._label(
            "lbl_modulo_elasticidad_ec",
            self.grupo_informacion_general.contenido,
            self.ancho_label,
        )

        self.input_nombre_material = self._value_label(
            "input_nombre_material", self.grupo_informacion_general.contenido
        )
        self.input_esfuerzo_compresion_fc = self._value_label(
            "input_esfuerzo_compresion_fc",
            self.grupo_informacion_general.contenido,
            suffix="kg/cm²",
        )
        self.input_modulo_elasticidad_ec = self._value_label(
            "input_modulo_elasticidad_ec",
            self.grupo_informacion_general.contenido,
            suffix="kg/cm²",
        )

        self.lbl_unidad_esfuerzo_fc = self._unit_label(
            "lbl_unidad_esfuerzo_fc", self.grupo_informacion_general.contenido
        )
        self.lbl_unidad_modulo_ec = self._unit_label(
            "lbl_unidad_modulo_ec", self.grupo_informacion_general.contenido
        )
        self.lbl_unidad_esfuerzo_fc.hide()
        self.lbl_unidad_modulo_ec.hide()

        self._add_form_row(
            self.layout_informacion_general,
            0,
            self.lbl_nombre_material,
            self.input_nombre_material,
        )
        self._add_form_row(
            self.layout_informacion_general,
            1,
            self.lbl_esfuerzo_compresion_fc,
            self.input_esfuerzo_compresion_fc,
            self.lbl_unidad_esfuerzo_fc,
        )
        self._add_form_row(
            self.layout_informacion_general,
            2,
            self.lbl_modulo_elasticidad_ec,
            self.input_modulo_elasticidad_ec,
            self.lbl_unidad_modulo_ec,
        )

    def _crear_modelos_constitutivos(self):
        self.grupo_modelos_constitutivos = self._crear_card(
            self.panel_izquierdo, "Modelos Constitutivos", "grupo_modelos_constitutivos"
        )
        self.grupo_modelos_constitutivos.setFixedHeight(130)
        self.layout_panel_izquierdo.addWidget(self.grupo_modelos_constitutivos)

        self.layout_modelos_constitutivos = QVBoxLayout(
            self.grupo_modelos_constitutivos.contenido
        )
        self.layout_modelos_constitutivos.setObjectName("layout_modelos_constitutivos")
        self.layout_modelos_constitutivos.setContentsMargins(35, 10, 14, 12)
        self.layout_modelos_constitutivos.setSpacing(8)

        self.check_modelo_hognestad = QCheckBox(
            self.grupo_modelos_constitutivos.contenido
        )
        self.check_modelo_hognestad.setObjectName("check_modelo_hognestad")
        self.check_modelo_hognestad.setChecked(True)

        self.check_modelo_mander_no_confinado = QCheckBox(
            self.grupo_modelos_constitutivos.contenido
        )
        self.check_modelo_mander_no_confinado.setObjectName(
            "check_modelo_mander_no_confinado"
        )
        self.check_modelo_mander_no_confinado.setChecked(True)

        self.check_modelo_mander_confinado = QCheckBox(
            self.grupo_modelos_constitutivos.contenido
        )
        self.check_modelo_mander_confinado.setObjectName(
            "check_modelo_mander_confinado"
        )
        self.check_modelo_mander_confinado.setChecked(True)

        self.layout_modelos_constitutivos.addWidget(self.check_modelo_hognestad)
        self.layout_modelos_constitutivos.addWidget(
            self.check_modelo_mander_no_confinado
        )
        self.layout_modelos_constitutivos.addWidget(self.check_modelo_mander_confinado)
        self.layout_modelos_constitutivos.addStretch()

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
    def retranslateUi(self, esfuerzo_deformacion_hormigon):
        esfuerzo_deformacion_hormigon.setWindowTitle(
            QCoreApplication.translate(
                "esfuerzo_deformacion_hormigon", "Diagrama Esfuerzo-Deformación", None
            )
        )

        self.grupo_informacion_general.titulo.setText(
            QCoreApplication.translate(
                "esfuerzo_deformacion_hormigon", "Información General", None
            )
        )
        self.lbl_nombre_material.setText(
            QCoreApplication.translate(
                "esfuerzo_deformacion_hormigon", "Nombre del material", None
            )
        )
        self.lbl_esfuerzo_compresion_fc.setText(
            QCoreApplication.translate(
                "esfuerzo_deformacion_hormigon", "Esfuerzo de compresión, f'c", None
            )
        )
        self.lbl_modulo_elasticidad_ec.setText(
            QCoreApplication.translate(
                "esfuerzo_deformacion_hormigon", "Módulo de Elasticidad, Ec", None
            )
        )
        self.input_nombre_material.setText("")
        self.input_esfuerzo_compresion_fc.setText("")
        self.input_modulo_elasticidad_ec.setText("")
        self.lbl_unidad_esfuerzo_fc.setText(
            QCoreApplication.translate("esfuerzo_deformacion_hormigon", "kg/cm²", None)
        )
        self.lbl_unidad_modulo_ec.setText(
            QCoreApplication.translate("esfuerzo_deformacion_hormigon", "kg/cm²", None)
        )

        self.grupo_modelos_constitutivos.titulo.setText(
            QCoreApplication.translate(
                "esfuerzo_deformacion_hormigon", "Modelos Constitutivos", None
            )
        )
        self.check_modelo_hognestad.setText(
            QCoreApplication.translate(
                "esfuerzo_deformacion_hormigon", "Hognestad", None
            )
        )
        self.check_modelo_mander_no_confinado.setText(
            QCoreApplication.translate(
                "esfuerzo_deformacion_hormigon", "Mander no confinado", None
            )
        )
        self.check_modelo_mander_confinado.setText(
            QCoreApplication.translate(
                "esfuerzo_deformacion_hormigon", "Mander confinado", None
            )
        )
        self.btn_mostrar_tabla.setText(
            QCoreApplication.translate(
                "esfuerzo_deformacion_hormigon", "Mostrar Tabla", None
            )
        )
