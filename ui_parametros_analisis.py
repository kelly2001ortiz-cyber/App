from PySide6.QtCore import QCoreApplication, QMetaObject, QSize, Qt
from pathlib import Path
from PySide6.QtGui import QFont, QDoubleValidator, QIntValidator, QIcon
from PySide6.QtWidgets import (
    QButtonGroup,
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


class Ui_parametros_analisis(object):
    LABEL_ANCHO = 245
    CAMPO_ANCHO = 115
    UNIDAD_ANCHO = 32
    ALTO_CAMPO = 24
    BOTON_ANCHO = 95
    BOTON_ALTO = 28

    def setupUi(self, parametros_analisis):
        if not parametros_analisis.objectName():
            parametros_analisis.setObjectName("parametros_analisis")

        ruta_icono = Path(__file__).resolve().parent / "New folder" / "definir_parametros_analisis.png"
        parametros_analisis.setWindowIcon(QIcon(str(ruta_icono)))

        parametros_analisis.resize(430, 330)
        parametros_analisis.setMinimumSize(QSize(430, 330))
        parametros_analisis.setMaximumSize(QSize(430, 330))
        parametros_analisis.setModal(True)

        self.layout_principal = QVBoxLayout(parametros_analisis)
        self.layout_principal.setObjectName("layout_principal")
        self.layout_principal.setContentsMargins(14, 14, 14, 14)
        self.layout_principal.setSpacing(10)

        self.grupo_puntos = self._crear_card(
            parametros_analisis,
            "Discretización de diagramas",
            "grupo_puntos",
        )
        self.layout_principal.addWidget(self.grupo_puntos)
        self._crear_campos_puntos()

        self.grupo_curvatura = self._crear_card(
            parametros_analisis,
            "Curvatura máxima",
            "grupo_curvatura",
        )
        self.layout_principal.addWidget(self.grupo_curvatura)
        self._crear_checks_curvatura(parametros_analisis)

        self._crear_botones(parametros_analisis)

        self.retranslateUi(parametros_analisis)
        QMetaObject.connectSlotsByName(parametros_analisis)

    # ------------------------------------------------------------------
    # UI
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

    def _crear_campos_puntos(self):
        self.layout_puntos = QGridLayout(self.grupo_puntos.contenido)
        self.layout_puntos.setObjectName("layout_puntos")
        self.layout_puntos.setContentsMargins(22, 14, 22, 16)
        self.layout_puntos.setHorizontalSpacing(12)
        self.layout_puntos.setVerticalSpacing(10)
        self.layout_puntos.setColumnStretch(0, 1)
        self.layout_puntos.setColumnStretch(1, 0)
        self.layout_puntos.setColumnStretch(2, 0)

        self.lbl_puntos_ed = QLabel(self.grupo_puntos.contenido)
        self.lbl_puntos_ed.setObjectName("lbl_puntos_ed")

        self.lbl_puntos_di = QLabel(self.grupo_puntos.contenido)
        self.lbl_puntos_di.setObjectName("lbl_puntos_di")

        self.lbl_puntos_mc = QLabel(self.grupo_puntos.contenido)
        self.lbl_puntos_mc.setObjectName("lbl_puntos_mc")

        self.input_puntos_ed = self._line_edit_entero("input_puntos_ed", self.grupo_puntos.contenido)
        self.input_puntos_di = self._line_edit_entero("input_puntos_di", self.grupo_puntos.contenido)
        self.input_puntos_mc = self._line_edit_entero("input_puntos_mc", self.grupo_puntos.contenido)

        self._add_form_row(self.layout_puntos, 0, self.lbl_puntos_ed, self.input_puntos_ed)
        self._add_form_row(self.layout_puntos, 1, self.lbl_puntos_di, self.input_puntos_di)
        self._add_form_row(self.layout_puntos, 2, self.lbl_puntos_mc, self.input_puntos_mc)

    def _crear_checks_curvatura(self, parent):
        self.layout_curvatura = QGridLayout(self.grupo_curvatura.contenido)
        self.layout_curvatura.setObjectName("layout_curvatura")
        self.layout_curvatura.setContentsMargins(22, 14, 22, 16)
        self.layout_curvatura.setHorizontalSpacing(12)
        self.layout_curvatura.setVerticalSpacing(10)
        self.layout_curvatura.setColumnStretch(0, 1)
        self.layout_curvatura.setColumnStretch(1, 0)
        self.layout_curvatura.setColumnStretch(2, 0)

        self.check_curvatura_auto = QCheckBox(self.grupo_curvatura.contenido)
        self.check_curvatura_auto.setObjectName("check_curvatura_auto")
        self.check_curvatura_auto.setChecked(True)

        self.check_curvatura_manual = QCheckBox(self.grupo_curvatura.contenido)
        self.check_curvatura_manual.setObjectName("check_curvatura_manual")

        self.input_curvatura_manual = self._line_edit_decimal(
            "input_curvatura_manual",
            self.grupo_curvatura.contenido,
        )

        self.lbl_unidad_curvatura = QLabel(self.grupo_curvatura.contenido)
        self.lbl_unidad_curvatura.setObjectName("lbl_unidad_curvatura")
        self.lbl_unidad_curvatura.setMinimumWidth(self.UNIDAD_ANCHO)
        self.lbl_unidad_curvatura.setMaximumWidth(self.UNIDAD_ANCHO)
        self.lbl_unidad_curvatura.setMinimumHeight(self.ALTO_CAMPO)
        self.lbl_unidad_curvatura.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        self.grupo_check_curvatura = QButtonGroup(parent)
        self.grupo_check_curvatura.setObjectName("grupo_check_curvatura")
        self.grupo_check_curvatura.setExclusive(True)
        self.grupo_check_curvatura.addButton(self.check_curvatura_auto)
        self.grupo_check_curvatura.addButton(self.check_curvatura_manual)

        # Alias para no romper código anterior que esperaba radios.
        self.radio_curvatura_auto = self.check_curvatura_auto
        self.radio_curvatura_manual = self.check_curvatura_manual
        self.grupo_radio_curvatura = self.grupo_check_curvatura

        self.layout_curvatura.addWidget(
            self.check_curvatura_auto,
            0,
            0,
            1,
            3,
            Qt.AlignLeft | Qt.AlignVCenter,
        )

        self.layout_curvatura.addWidget(
            self.check_curvatura_manual,
            1,
            0,
            Qt.AlignLeft | Qt.AlignVCenter,
        )
        self.layout_curvatura.addWidget(
            self.input_curvatura_manual,
            1,
            1,
            Qt.AlignLeft | Qt.AlignVCenter,
        )
        self.layout_curvatura.addWidget(
            self.lbl_unidad_curvatura,
            1,
            2,
            Qt.AlignLeft | Qt.AlignVCenter,
        )

    def _crear_botones(self, parent):
        self.btn_guardar = QPushButton(parent)
        self.btn_guardar.setObjectName("btn_guardar")
        self.btn_guardar.setFixedSize(self.BOTON_ANCHO, self.BOTON_ALTO)

        self.btn_cancelar = QPushButton(parent)
        self.btn_cancelar.setObjectName("btn_cancelar")
        self.btn_cancelar.setFixedSize(self.BOTON_ANCHO, self.BOTON_ALTO)

        self.fila_botones = QHBoxLayout()
        self.fila_botones.setObjectName("fila_botones")
        self.fila_botones.setContentsMargins(0, 0, 0, 0)
        self.fila_botones.setSpacing(10)
        self.fila_botones.addStretch(1)
        self.fila_botones.addWidget(self.btn_guardar)
        self.fila_botones.addWidget(self.btn_cancelar)

        self.layout_principal.addLayout(self.fila_botones)

    def _add_form_row(self, grid, row, label, field):
        label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        label.setMinimumHeight(self.ALTO_CAMPO)

        field.setMinimumWidth(self.CAMPO_ANCHO)
        field.setMaximumWidth(self.CAMPO_ANCHO)
        field.setMinimumHeight(self.ALTO_CAMPO)
        field.setMaximumHeight(self.ALTO_CAMPO)

        grid.addWidget(label, row, 0, Qt.AlignLeft | Qt.AlignVCenter)
        grid.addWidget(field, row, 1, Qt.AlignLeft | Qt.AlignVCenter)

    def _line_edit_base(self, object_name, parent):
        campo = QLineEdit(parent)
        campo.setObjectName(object_name)
        campo.setMinimumWidth(self.CAMPO_ANCHO)
        campo.setMaximumWidth(self.CAMPO_ANCHO)
        campo.setMinimumHeight(self.ALTO_CAMPO)
        campo.setMaximumHeight(self.ALTO_CAMPO)
        campo.setAlignment(Qt.AlignCenter)
        return campo

    def _line_edit_entero(self, object_name, parent):
        campo = self._line_edit_base(object_name, parent)
        campo.setValidator(QIntValidator(1, 100000, campo))
        return campo

    def _line_edit_decimal(self, object_name, parent):
        campo = self._line_edit_base(object_name, parent)
        campo.setPlaceholderText("Ej: 0.05")
        validador = QDoubleValidator(0.0, 1.0e9, 12, campo)
        validador.setNotation(QDoubleValidator.StandardNotation)
        campo.setValidator(validador)
        return campo

    # ------------------------------------------------------------------
    # TEXTOS
    # ------------------------------------------------------------------
    def retranslateUi(self, parametros_analisis):
        parametros_analisis.setWindowTitle(
            QCoreApplication.translate(
                "parametros_analisis",
                "Definir Parámetros de Análisis",
                None,
            )
        )

        self.grupo_puntos.titulo.setText(
            QCoreApplication.translate(
                "parametros_analisis",
                "Discretización de diagramas",
                None,
            )
        )
        self.grupo_curvatura.titulo.setText(
            QCoreApplication.translate(
                "parametros_analisis",
                "Curvatura máxima",
                None,
            )
        )

        self.lbl_puntos_ed.setText(
            QCoreApplication.translate(
                "parametros_analisis",
                "Puntos esfuerzo-deformación:",
                None,
            )
        )
        self.lbl_puntos_di.setText(
            QCoreApplication.translate(
                "parametros_analisis",
                "Puntos diagrama de interacción:",
                None,
            )
        )
        self.lbl_puntos_mc.setText(
            QCoreApplication.translate(
                "parametros_analisis",
                "Puntos momento-curvatura:",
                None,
            )
        )
        self.check_curvatura_auto.setText(
            QCoreApplication.translate(
                "parametros_analisis",
                "Curvatura máxima automática",
                None,
            )
        )
        self.check_curvatura_manual.setText(
            QCoreApplication.translate(
                "parametros_analisis",
                "Curvatura máxima manual",
                None,
            )
        )
        self.lbl_unidad_curvatura.setText(
            QCoreApplication.translate(
                "parametros_analisis",
                "1/m",
                None,
            )
        )
        self.btn_guardar.setText(
            QCoreApplication.translate(
                "parametros_analisis",
                "Guardar",
                None,
            )
        )
        self.btn_cancelar.setText(
            QCoreApplication.translate(
                "parametros_analisis",
                "Cancelar",
                None,
            )
        )
