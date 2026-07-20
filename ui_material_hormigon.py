from PySide6.QtCore import QCoreApplication, QMetaObject, QSize, Qt
from pathlib import Path
from PySide6.QtGui import QFont, QIcon
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QFrame,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QSizePolicy,
    QWidget,
)


class Ui_material_hormigon(object):
    def setupUi(self, material_hormigon):
        if not material_hormigon.objectName():
            material_hormigon.setObjectName("material_hormigon")

        ruta_icono = Path(__file__).resolve().parent / "New folder" / "material_hormigon.png"
        material_hormigon.setWindowIcon(QIcon(str(ruta_icono)))

        material_hormigon.resize(430, 410)
        material_hormigon.setMinimumSize(QSize(430, 410))
        material_hormigon.setMaximumSize(QSize(430, 410))

        self.ancho_label_info = 200
        self.ancho_label_curva = 220
        self.ancho_campo = 105
        self.alto_campo = 24
        self.ancho_unidad = 50
        self.ancho_boton_inferior = 90
        self.alto_boton_inferior = 26
        self.ancho_boton_diagrama = 275
        self.alto_boton_diagrama = 28

        self.layout_principal = QVBoxLayout(material_hormigon)
        self.layout_principal.setObjectName("layout_principal")
        self.layout_principal.setContentsMargins(14, 14, 14, 14)
        self.layout_principal.setSpacing(10)

        self._crear_informacion_general(material_hormigon)
        self._crear_datos_curva(material_hormigon)
        self._crear_botones(material_hormigon)

        self.retranslateUi(material_hormigon)

        material_hormigon.setTabOrder(self.input_nombre_material, self.input_esfuerzo_compresion_fc)
        material_hormigon.setTabOrder(self.input_esfuerzo_compresion_fc, self.input_modulo_elasticidad_ec)
        material_hormigon.setTabOrder(self.input_modulo_elasticidad_ec, self.input_def_compresion_sin_confinar_eco)
        material_hormigon.setTabOrder(self.input_def_compresion_sin_confinar_eco, self.input_def_ultima_no_confinada_esp)
        material_hormigon.setTabOrder(self.input_def_ultima_no_confinada_esp, self.input_def_ultima_confinada_ecu_lim)
        material_hormigon.setTabOrder(self.input_def_ultima_confinada_ecu_lim, self.btn_mostrar_diagrama_esfuerzo_deformacion)
        material_hormigon.setTabOrder(self.btn_mostrar_diagrama_esfuerzo_deformacion, self.btn_guardar_material)
        material_hormigon.setTabOrder(self.btn_guardar_material, self.btn_cancelar_material)

        QMetaObject.connectSlotsByName(material_hormigon)

    # ------------------------------------------------------------------
    # UI
    # ------------------------------------------------------------------
    def _crear_informacion_general(self, parent):
        self.grupo_informacion_general = self._crear_card(parent, "Información General", "grupo_informacion_general")
        self.grupo_informacion_general.setFixedHeight(130)
        self.layout_principal.addWidget(self.grupo_informacion_general)

        self.layout_informacion_general = QGridLayout(self.grupo_informacion_general.contenido)
        self.layout_informacion_general.setObjectName("layout_informacion_general")
        self.layout_informacion_general.setContentsMargins(15, 10, 15, 12)
        self.layout_informacion_general.setHorizontalSpacing(8)
        self.layout_informacion_general.setVerticalSpacing(6)

        self.lbl_nombre_material = self._label("lbl_nombre_material", self.grupo_informacion_general.contenido, self.ancho_label_info)
        self.lbl_esfuerzo_compresion_fc = self._label("lbl_esfuerzo_compresion_fc", self.grupo_informacion_general.contenido, self.ancho_label_info)
        self.lbl_modulo_elasticidad_ec = self._label("lbl_modulo_elasticidad_ec", self.grupo_informacion_general.contenido, self.ancho_label_info)

        self.input_nombre_material = self._line_edit("input_nombre_material", self.grupo_informacion_general.contenido)
        self.input_esfuerzo_compresion_fc = self._line_edit("input_esfuerzo_compresion_fc", self.grupo_informacion_general.contenido)
        self.input_modulo_elasticidad_ec = self._line_edit("input_modulo_elasticidad_ec", self.grupo_informacion_general.contenido)

        self.lbl_unidad_esfuerzo_fc = self._unit_label("lbl_unidad_esfuerzo_fc", self.grupo_informacion_general.contenido)
        self.lbl_unidad_modulo_ec = self._unit_label("lbl_unidad_modulo_ec", self.grupo_informacion_general.contenido)

        self._add_form_row(self.layout_informacion_general, 0, self.lbl_nombre_material, self.input_nombre_material)
        self._add_form_row(self.layout_informacion_general, 1, self.lbl_esfuerzo_compresion_fc, self.input_esfuerzo_compresion_fc, self.lbl_unidad_esfuerzo_fc)
        self._add_form_row(self.layout_informacion_general, 2, self.lbl_modulo_elasticidad_ec, self.input_modulo_elasticidad_ec, self.lbl_unidad_modulo_ec)

    def _crear_datos_curva(self, parent):
        self.grupo_datos_curva_esfuerzo_deformacion = self._crear_card(parent, "Datos para Curva Esfuerzo Deformación", "grupo_datos_curva_esfuerzo_deformacion")
        self.grupo_datos_curva_esfuerzo_deformacion.setFixedHeight(205)
        self.layout_principal.addWidget(self.grupo_datos_curva_esfuerzo_deformacion)

        self.layout_datos_curva = QGridLayout(self.grupo_datos_curva_esfuerzo_deformacion.contenido)
        self.layout_datos_curva.setObjectName("layout_datos_curva")
        self.layout_datos_curva.setContentsMargins(15, 10, 15, 12)
        self.layout_datos_curva.setHorizontalSpacing(8)
        self.layout_datos_curva.setVerticalSpacing(6)

        self.lbl_def_compresion_sin_confinar_eco = self._label("lbl_def_compresion_sin_confinar_eco", self.grupo_datos_curva_esfuerzo_deformacion.contenido, self.ancho_label_curva)
        self.lbl_def_ultima_no_confinada_esp = self._label("lbl_def_ultima_no_confinada_esp", self.grupo_datos_curva_esfuerzo_deformacion.contenido, self.ancho_label_curva)
        self.lbl_def_ultima_confinada_ecu = self._label("lbl_def_ultima_confinada_ecu", self.grupo_datos_curva_esfuerzo_deformacion.contenido, self.ancho_label_curva)
        self.lbl_def_ultima_confinada_ecu_lim = self._label("lbl_def_ultima_confinada_ecu_lim", self.grupo_datos_curva_esfuerzo_deformacion.contenido, self.ancho_label_curva)

        self.input_def_compresion_sin_confinar_eco = self._line_edit("input_def_compresion_sin_confinar_eco", self.grupo_datos_curva_esfuerzo_deformacion.contenido)
        self.input_def_ultima_no_confinada_esp = self._line_edit("input_def_ultima_no_confinada_esp", self.grupo_datos_curva_esfuerzo_deformacion.contenido)
        self.input_def_ultima_confinada_ecu = self._line_edit("input_def_ultima_confinada_ecu", self.grupo_datos_curva_esfuerzo_deformacion.contenido)
        self.input_def_ultima_confinada_ecu.setReadOnly(True)
        self.input_def_ultima_confinada_ecu.setEnabled(False)
        self.input_def_ultima_confinada_ecu_lim = self._line_edit("input_def_ultima_confinada_ecu_lim", self.grupo_datos_curva_esfuerzo_deformacion.contenido)

        self.btn_mostrar_diagrama_esfuerzo_deformacion = QPushButton(self.grupo_datos_curva_esfuerzo_deformacion.contenido)
        self.btn_mostrar_diagrama_esfuerzo_deformacion.setObjectName("btn_mostrar_diagrama_esfuerzo_deformacion")
        self.btn_mostrar_diagrama_esfuerzo_deformacion.setFixedSize(self.ancho_boton_diagrama, self.alto_boton_diagrama)

        self.layout_boton_diagrama = QHBoxLayout()
        self.layout_boton_diagrama.setObjectName("layout_boton_diagrama")
        self.layout_boton_diagrama.setContentsMargins(0, 6, 0, 0)
        self.layout_boton_diagrama.addStretch()
        self.layout_boton_diagrama.addWidget(self.btn_mostrar_diagrama_esfuerzo_deformacion)
        self.layout_boton_diagrama.addStretch()

        self._add_form_row(self.layout_datos_curva, 0, self.lbl_def_compresion_sin_confinar_eco, self.input_def_compresion_sin_confinar_eco)
        self._add_form_row(self.layout_datos_curva, 1, self.lbl_def_ultima_no_confinada_esp, self.input_def_ultima_no_confinada_esp)
        self._add_form_row(self.layout_datos_curva, 2, self.lbl_def_ultima_confinada_ecu, self.input_def_ultima_confinada_ecu)
        self._add_form_row(self.layout_datos_curva, 3, self.lbl_def_ultima_confinada_ecu_lim, self.input_def_ultima_confinada_ecu_lim)
        self.layout_datos_curva.addLayout(self.layout_boton_diagrama, 4, 0, 1, 3)

    def _crear_botones(self, parent):
        self.btn_guardar_material = QPushButton(parent)
        self.btn_guardar_material.setObjectName("btn_guardar_material")
        self.btn_guardar_material.setFixedSize(self.ancho_boton_inferior, self.alto_boton_inferior)

        self.btn_cancelar_material = QPushButton(parent)
        self.btn_cancelar_material.setObjectName("btn_cancelar_material")
        self.btn_cancelar_material.setFixedSize(self.ancho_boton_inferior, self.alto_boton_inferior)

        self.layout_botones_inferiores = QHBoxLayout()
        self.layout_botones_inferiores.setObjectName("layout_botones_inferiores")
        self.layout_botones_inferiores.setContentsMargins(0, 0, 0, 0)
        self.layout_botones_inferiores.setSpacing(10)
        self.layout_botones_inferiores.addStretch(1)
        self.layout_botones_inferiores.addWidget(self.btn_guardar_material)
        self.layout_botones_inferiores.addWidget(self.btn_cancelar_material)

        self.layout_principal.addLayout(self.layout_botones_inferiores)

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

    def _line_edit(self, object_name, parent):
        campo = QLineEdit(parent)
        campo.setObjectName(object_name)
        campo.setFixedSize(self.ancho_campo, self.alto_campo)
        return campo

    def _add_form_row(self, grid, row, label, field, unit=None):
        grid.addWidget(label, row, 0)
        grid.addWidget(field, row, 1)
        if unit is not None:
            grid.addWidget(unit, row, 2)

    # ------------------------------------------------------------------
    # TEXTOS
    # ------------------------------------------------------------------
    def retranslateUi(self, material_hormigon):
        material_hormigon.setWindowTitle(QCoreApplication.translate("material_hormigon", "Propiedades del Material", None))

        self.grupo_informacion_general.titulo.setText(QCoreApplication.translate("material_hormigon", "Información General", None))
        self.lbl_nombre_material.setText(QCoreApplication.translate("material_hormigon", "Nombre del material", None))
        self.lbl_esfuerzo_compresion_fc.setText(QCoreApplication.translate("material_hormigon", "Esfuerzo de compresión, f'c", None))
        self.lbl_modulo_elasticidad_ec.setText(QCoreApplication.translate("material_hormigon", "Módulo de Elasticidad, Ec", None))

        self.input_nombre_material.setText(QCoreApplication.translate("material_hormigon", "f'c 210", None))
        self.input_esfuerzo_compresion_fc.setText(QCoreApplication.translate("material_hormigon", "210", None))
        self.input_modulo_elasticidad_ec.setText(QCoreApplication.translate("material_hormigon", "218819.788", None))
        self.lbl_unidad_esfuerzo_fc.setText(QCoreApplication.translate("material_hormigon", "kg/cm²", None))
        self.lbl_unidad_modulo_ec.setText(QCoreApplication.translate("material_hormigon", "kg/cm²", None))

        self.grupo_datos_curva_esfuerzo_deformacion.titulo.setText(QCoreApplication.translate("material_hormigon", "Datos para Curva Esfuerzo Deformación", None))
        self.lbl_def_compresion_sin_confinar_eco.setText(QCoreApplication.translate("material_hormigon", "Def. a compresión sin confinar, εco", None))
        self.lbl_def_ultima_no_confinada_esp.setText(QCoreApplication.translate("material_hormigon", "Def. última no confinada, εsp", None))
        self.lbl_def_ultima_confinada_ecu.setText(QCoreApplication.translate("material_hormigon", "Def. última confinada, εcu", None))
        self.lbl_def_ultima_confinada_ecu_lim.setText(QCoreApplication.translate("material_hormigon", "Def. última confinada, εcu (límite)", None))

        self.input_def_compresion_sin_confinar_eco.setText(QCoreApplication.translate("material_hormigon", "0.002", None))
        self.input_def_ultima_no_confinada_esp.setText(QCoreApplication.translate("material_hormigon", "0.0038", None))
        self.input_def_ultima_confinada_ecu.setText(QCoreApplication.translate("material_hormigon", "0.03815", None))
        self.input_def_ultima_confinada_ecu_lim.setText(QCoreApplication.translate("material_hormigon", "0.05", None))

        self.btn_mostrar_diagrama_esfuerzo_deformacion.setText(QCoreApplication.translate("material_hormigon", "Mostrar Diagrama Esfuerzo Deformación", None))
        self.btn_guardar_material.setText(QCoreApplication.translate("material_hormigon", "Guardar", None))
        self.btn_cancelar_material.setText(QCoreApplication.translate("material_hormigon", "Cancelar", None))


if __name__ == "__main__":
    import sys
    app = QApplication(sys.argv)
    ventana = QDialog()
    ui = Ui_material_hormigon()
    ui.setupUi(ventana)
    ventana.show()
    sys.exit(app.exec())
