import csv

from PySide6.QtCore import Qt, QLocale
from PySide6.QtGui import QFont, QGuiApplication
from PySide6.QtWidgets import (
    QAbstractItemView,
    QDialog,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QHeaderView,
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


class VentanaMostrarTabla(QDialog):
    def __init__(
        self,
        series: dict,
        checks: dict,
        etiquetas: dict,
        titulo="Tabla de resultados",
        subheaders=("X", "Y"),
        parent=None,
        altura_fija=None,
        decimales=(6, 2),
        separador_decimal=None,
        ancho_minimo=300,
        ancho_columna=110,
    ):
        super().__init__(parent)

        self.series = series
        self.checks = checks
        self.etiquetas = etiquetas
        self.subheaders = subheaders
        self.altura_fija = altura_fija
        self.decimales = decimales
        self.ancho_minimo = ancho_minimo
        self.ancho_columna = ancho_columna
        self.separador_decimal = separador_decimal or str(
            QLocale.system().decimalPoint()
        )

        self.setWindowTitle(titulo)
        self.resize(ancho_minimo, 480)

        self.layout_principal = QVBoxLayout(self)
        self.layout_principal.setContentsMargins(14, 14, 14, 14)
        self.layout_principal.setSpacing(10)

        self.modelos = [
            (clave, etiquetas.get(clave, clave))
            for clave, chk in checks.items()
            if chk.isChecked() and clave in series
        ]

        self.sin_datos = not self.modelos

        if self.sin_datos:
            return

        self.crear_tabla()
        self.llenar_tabla()
        self.crear_botones()
        self.ajustar_tamano()

    # -------------------------------------------------------------------------
    # TABLA
    # -------------------------------------------------------------------------
    def exec(self):
        if getattr(self, "sin_datos", False):
            QMessageBox.information(
                self.parent() or self,
                "Sin datos para mostrar",
                "No hay datos seleccionados.\n\n"
                "Selecciona al menos un método para visualizar la tabla de resultados.",
            )
            return QDialog.Rejected

        return super().exec()

    def crear_tabla(self):
        max_filas = max(len(self.series[clave][0]) for clave, _ in self.modelos)
        ncols = len(self.modelos) * 2

        self.card_tabla = self._crear_card(
            self,
            "",
            "card_tabla",
            expanding=True,
            mostrar_titulo=False,
        )
        self.layout_principal.addWidget(self.card_tabla, 1)

        self.layout_tabla = QVBoxLayout(self.card_tabla.contenido)
        self.layout_tabla.setObjectName("layout_tabla")
        self.layout_tabla.setContentsMargins(10, 10, 10, 10)
        self.layout_tabla.setSpacing(0)

        self.tabla = QTableWidget(max_filas + 2, ncols, self.card_tabla.contenido)
        self.tabla.setObjectName("tabla_resultados")
        self.tabla.setAlternatingRowColors(True)
        self.tabla.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectItems)
        self.tabla.setSelectionMode(QAbstractItemView.ContiguousSelection)
        self.tabla.setWordWrap(False)

        self.tabla.verticalHeader().setVisible(False)
        self.tabla.horizontalHeader().setVisible(False)

        header = self.tabla.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch)

        for c in range(ncols):
            self.tabla.setColumnWidth(c, self.ancho_columna)

        self.tabla.setRowHeight(0, 28)
        self.tabla.setRowHeight(1, 24)

        self.layout_tabla.addWidget(self.tabla)

    def llenar_tabla(self):
        fuente_negrita = self.font()
        fuente_negrita.setBold(True)

        for i, (clave, etiqueta) in enumerate(self.modelos):
            c0 = i * 2

            self.tabla.setItem(0, c0, self.crear_item(etiqueta, fuente_negrita))
            self.tabla.setSpan(0, c0, 1, 2)

            self.tabla.setItem(1, c0, self.crear_item(self.subheaders[0], fuente_negrita))
            self.tabla.setItem(1, c0 + 1, self.crear_item(self.subheaders[1], fuente_negrita))

            x, y = self.series[clave]

            for r in range(len(x)):
                self.tabla.setItem(
                    r + 2,
                    c0,
                    self.crear_item(self.formatear_numero(x[r], self.decimales[0])),
                )
                self.tabla.setItem(
                    r + 2,
                    c0 + 1,
                    self.crear_item(self.formatear_numero(y[r], self.decimales[1])),
                )

    def crear_item(self, texto, fuente=None):
        item = QTableWidgetItem(str(texto))
        item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)

        if fuente:
            item.setFont(fuente)

        return item

    def formatear_numero(self, valor, decimales):
        try:
            texto = f"{float(valor):.{decimales}f}"
        except (TypeError, ValueError):
            return ""

        if self.separador_decimal != ".":
            texto = texto.replace(".", self.separador_decimal)

        return texto

    # -------------------------------------------------------------------------
    # BOTONES
    # -------------------------------------------------------------------------
    def crear_botones(self):
        botones = QHBoxLayout()
        botones.setObjectName("layout_botones")
        botones.setContentsMargins(0, 0, 0, 0)
        botones.setSpacing(10)

        self.btn_copiar = QPushButton("Copiar tabla")
        self.btn_copiar.setObjectName("btn_copiar")
        self.btn_excel = QPushButton("Exportar Excel")
        self.btn_excel.setObjectName("btn_excel")
        self.btn_csv = QPushButton("Exportar CSV")
        self.btn_csv.setObjectName("btn_csv")

        self.btn_copiar.clicked.connect(self.copiar_todo)
        self.btn_excel.clicked.connect(self.exportar_excel)
        self.btn_csv.clicked.connect(self.exportar_csv)

        botones.addStretch()
        botones.addWidget(self.btn_copiar)
        botones.addWidget(self.btn_excel)
        botones.addWidget(self.btn_csv)

        self.layout_principal.addLayout(botones)

    # -------------------------------------------------------------------------
    # COPIAR
    # -------------------------------------------------------------------------
    def copiar_todo(self):
        QGuiApplication.clipboard().setText(self.texto_tabla())

    def texto_tabla(self, separador="\t"):
        filas = []

        for r in range(self.tabla.rowCount()):
            fila = []

            for c in range(self.tabla.columnCount()):
                item = self.tabla.item(r, c)
                fila.append(item.text() if item else "")

            filas.append(separador.join(fila))

        return "\n".join(filas)

    # -------------------------------------------------------------------------
    # EXPORTAR CSV
    # -------------------------------------------------------------------------
    def exportar_csv(self):
        ruta, _ = QFileDialog.getSaveFileName(
            self,
            "Exportar datos a CSV",
            "curvas_materiales.csv",
            "Archivo CSV (*.csv)",
        )

        if not ruta:
            return

        if not ruta.lower().endswith(".csv"):
            ruta += ".csv"

        try:
            delimitador = ";" if self.separador_decimal == "," else ","

            with open(ruta, "w", newline="", encoding="utf-8-sig") as archivo:
                writer = csv.writer(archivo, delimiter=delimitador)

                for r in range(self.tabla.rowCount()):
                    writer.writerow([
                        self.tabla.item(r, c).text() if self.tabla.item(r, c) else ""
                        for c in range(self.tabla.columnCount())
                    ])

            QMessageBox.information(
                self,
                "Exportación completa",
                "Los datos se exportaron correctamente en formato CSV.",
            )

        except Exception as e:
            QMessageBox.critical(
                self,
                "Error al exportar CSV",
                f"No se pudo exportar el archivo.\n\n{e}",
            )

    # -------------------------------------------------------------------------
    # EXPORTAR EXCEL
    # -------------------------------------------------------------------------
    def exportar_excel(self):
        ruta, _ = QFileDialog.getSaveFileName(
            self,
            "Exportar datos a Excel",
            "curvas_materiales.xlsx",
            "Archivo Excel (*.xlsx)",
        )

        if not ruta:
            return

        if not ruta.lower().endswith(".xlsx"):
            ruta += ".xlsx"

        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, Alignment
            from openpyxl.utils import get_column_letter

            wb = Workbook()
            ws = wb.active
            ws.title = "Curvas"

            negrita = Font(bold=True)
            centrado = Alignment(horizontal="center", vertical="center")

            for i, (clave, etiqueta) in enumerate(self.modelos):
                c0 = i * 2 + 1

                ws.cell(1, c0, etiqueta)
                ws.merge_cells(
                    start_row=1,
                    start_column=c0,
                    end_row=1,
                    end_column=c0 + 1,
                )

                ws.cell(2, c0, self.subheaders[0])
                ws.cell(2, c0 + 1, self.subheaders[1])

                for celda in (ws.cell(1, c0), ws.cell(2, c0), ws.cell(2, c0 + 1)):
                    celda.font = negrita
                    celda.alignment = centrado

                x, y = self.series[clave]

                for r in range(len(x)):
                    celda_x = ws.cell(r + 3, c0, float(x[r]))
                    celda_y = ws.cell(r + 3, c0 + 1, float(y[r]))

                    celda_x.number_format = "0." + "0" * self.decimales[0]
                    celda_y.number_format = "0." + "0" * self.decimales[1]
                    celda_x.alignment = centrado
                    celda_y.alignment = centrado

            for col in range(1, self.tabla.columnCount() + 1):
                ws.column_dimensions[get_column_letter(col)].width = 16

            wb.save(ruta)

            QMessageBox.information(
                self,
                "Exportación completa",
                "Los datos se exportaron correctamente en formato Excel.",
            )

        except ImportError:
            QMessageBox.critical(
                self,
                "Falta openpyxl",
                "Para exportar a Excel debe instalar openpyxl:\n\npip install openpyxl",
            )

        except Exception as e:
            QMessageBox.critical(
                self,
                "Error al exportar Excel",
                f"No se pudo exportar el archivo.\n\n{e}",
            )

    # -------------------------------------------------------------------------
    # TARJETA TIPO UI_FIBRAS
    # -------------------------------------------------------------------------
    def _crear_card(self, parent, titulo, object_name, expanding=False, mostrar_titulo=True):
        frame = CardFrame(parent)
        frame.setObjectName(object_name)
        frame.setFrameShape(QFrame.StyledPanel)
        frame.setSizePolicy(
            QSizePolicy.Preferred,
            QSizePolicy.Expanding if expanding else QSizePolicy.Fixed,
        )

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
        if mostrar_titulo:
            layout.addWidget(label_titulo)
        else:
            label_titulo.hide()

        contenido = QWidget(frame)
        contenido.setObjectName(f"contenido_{object_name}")
        contenido.setSizePolicy(
            QSizePolicy.Preferred,
            QSizePolicy.Expanding if expanding else QSizePolicy.Fixed,
        )
        layout.addWidget(contenido, 1 if expanding else 0)

        frame.contenido = contenido
        frame.titulo = label_titulo
        return frame

    # -------------------------------------------------------------------------
    # TAMAÑO Y POSICIÓN
    # -------------------------------------------------------------------------
    def ajustar_tamano(self):
        screen = self.screen() or QGuiApplication.primaryScreen()
        geom = screen.availableGeometry()

        margen_izq, margen_sup, margen_der, margen_inf = (
            self.layout_principal.getContentsMargins()
        )

        ancho_tabla = (
            self.tabla.frameWidth() * 2
            + self.tabla.columnCount() * self.ancho_columna
            + self.tabla.verticalScrollBar().sizeHint().width()
        )

        alto_tabla = (
            self.tabla.frameWidth() * 2
            + sum(self.tabla.rowHeight(r) for r in range(self.tabla.rowCount()))
        )

        alto_botones = max(self.btn_copiar.sizeHint().height(), 32)
        ancho_botones = (
            self.btn_copiar.sizeHint().width()
            + self.btn_excel.sizeHint().width()
            + self.btn_csv.sizeHint().width()
            + 80
        )

        margen_card = 20
        alto_titulo_card = 0

        ancho_total = max(
            ancho_tabla + margen_card + margen_izq + margen_der,
            ancho_botones + margen_izq + margen_der,
        )

        alto_total = (
            alto_tabla
            + margen_card
            + alto_titulo_card
            + alto_botones
            + margen_sup
            + margen_inf
            + self.layout_principal.spacing()
        )

        ancho_max = int(geom.width() * 0.9)
        alto_max = int(geom.height() * 0.9)

        ancho_final = min(max(ancho_total, self.ancho_minimo), ancho_max)
        alto_final = self.altura_fija or min(alto_total, alto_max)

        self.tabla.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAsNeeded if ancho_total > ancho_final else Qt.ScrollBarAlwaysOff
        )
        self.tabla.setVerticalScrollBarPolicy(
            Qt.ScrollBarAsNeeded if alto_total > alto_final else Qt.ScrollBarAlwaysOff
        )

        self.setFixedSize(ancho_final, alto_final)
        self.setSizeGripEnabled(False)
        self.centrar_en_pantalla()
        self.alinear_arriba_con_parent()

    def centrar_en_pantalla(self):
        screen = self.screen() or QGuiApplication.primaryScreen()
        ventana = self.frameGeometry()
        ventana.moveCenter(screen.availableGeometry().center())
        self.move(ventana.topLeft())

    def alinear_arriba_con_parent(self):
        if self.parent():
            self.move(self.x(), self.parent().frameGeometry().top())
