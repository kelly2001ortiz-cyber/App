import os

from PySide6.QtCore import QCoreApplication, QMetaObject, QSize, Qt, QUrl
from PySide6.QtGui import QDesktopServices, QFont, QIcon
from PySide6.QtWidgets import (
    QFrame,
    QLabel,
    QMessageBox,
    QSizePolicy,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)


class Ui_ayuda(object):
    CAMPO_ALTO = 24

    # Carpeta donde debes colocar los PDF de ayuda.
    # Debe quedar junto a este archivo:
    # proyecto/
    #   ui_ayuda.py
    #   documentacion/
    #       manual_menu_archivo.pdf
    #       nota_tecnica_mander.pdf
    CARPETA_DOCUMENTACION = "documentacion"

    def setupUi(self, ayuda):
        if not ayuda.objectName():
            ayuda.setObjectName("ayuda")

        ayuda.setWindowIcon(QIcon("New folder/ayuda.png"))

        ayuda.resize(430, 300)
        ayuda.setMinimumSize(QSize(430, 300))
        ayuda.setMaximumSize(QSize(430, 300))

        self.ayuda = ayuda

        self.layout_principal = QVBoxLayout(ayuda)
        self.layout_principal.setObjectName("layout_principal")
        self.layout_principal.setContentsMargins(14, 14, 14, 14)
        self.layout_principal.setSpacing(10)

        self.grupo_informacion_general = self._crear_card(
            ayuda,
            "Documentación",
            "grupo_informacion_general",
        )
        self.layout_principal.addWidget(self.grupo_informacion_general)

        self._crear_arbol()
        self._conectar_eventos()

        self.retranslateUi(ayuda)

        QMetaObject.connectSlotsByName(ayuda)

    # ------------------------------------------------------------------
    # UI
    # ------------------------------------------------------------------
    def _crear_card(self, parent, titulo, object_name):
        frame = QFrame(parent)
        frame.setObjectName(object_name)
        frame.setFrameShape(QFrame.StyledPanel)
        frame.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)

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
        label_titulo.hide()
        layout.addWidget(label_titulo)

        contenido = QWidget(frame)
        contenido.setObjectName(f"contenido_{object_name}")
        contenido.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        layout.addWidget(contenido, 1)

        frame.contenido = contenido
        frame.titulo = label_titulo
        return frame

    def _crear_arbol(self):
        layout = QVBoxLayout(self.grupo_informacion_general.contenido)
        layout.setObjectName("layout_arbol")
        layout.setContentsMargins(22, 16, 22, 16)
        layout.setSpacing(10)

        self.treeWidget = QTreeWidget(self.grupo_informacion_general.contenido)
        self.treeWidget.setObjectName("treeWidget")
        self.treeWidget.setMinimumHeight(210)
        self.treeWidget.setHeaderLabel("Contenido")
        self.treeWidget.setSortingEnabled(False)
        self.treeWidget.setAnimated(True)
        self.treeWidget.setIndentation(20)

        self.icono_grupo = self._cargar_icono("New folder/ayuda.png")
        self.icono_pdf = self._cargar_icono("New folder/items.png")

        self._agregar_contenido()

        layout.addWidget(self.treeWidget, 1)

    def _agregar_contenido(self):
        self.treeWidget.clear()

        manual = self._agregar_grupo("Manual")
        self._agregar_pdf(manual, "Manual de Usuario", "BORRADOR01_Parte_1_Manual_de_Usuario.pdf")

        nota_tecnica = self._agregar_grupo("Nota técnica")
        self._agregar_pdf(nota_tecnica, "Nota Tecnica", "BORRADOR01_Parte_2_Nota_Tecnica.pdf")

        ejemplos = self._agregar_grupo("Ejemplos")
        self._agregar_pdf(ejemplos, "Ejemplo A", "ejemplo_a.pdf")
        self._agregar_pdf(ejemplos, "Ejemplo B", "ejemplo_b.pdf")
        self._agregar_pdf(ejemplos, "Ejemplo C", "ejemplo_c.pdf")
        self._agregar_pdf(ejemplos, "Ejemplo D", "ejemplo_d.pdf")

        manual.setExpanded(False)
        nota_tecnica.setExpanded(False)
        ejemplos.setExpanded(False)

    def _agregar_grupo(self, texto, padre=None):
        item = QTreeWidgetItem(padre if padre is not None else self.treeWidget)
        item.setText(0, texto)
        item.setIcon(0, self.icono_grupo)
        item.setData(0, Qt.UserRole, None)
        return item

    def _agregar_pdf(self, padre, texto, archivo_pdf):
        item = QTreeWidgetItem(padre)
        item.setText(0, texto)
        item.setIcon(0, self.icono_pdf)
        item.setData(0, Qt.UserRole, archivo_pdf)
        return item

    def _cargar_icono(self, ruta):
        icono = QIcon()
        if os.path.exists(ruta):
            icono.addFile(ruta, QSize(), QIcon.Normal, QIcon.On)
        return icono

    # ------------------------------------------------------------------
    # EVENTOS
    # ------------------------------------------------------------------
    def _conectar_eventos(self):
        self.treeWidget.itemClicked.connect(self._manejar_click_item)

    def _manejar_click_item(self, item, columna):
        ruta_relativa = item.data(0, Qt.UserRole)

        if not ruta_relativa:
            item.setExpanded(not item.isExpanded())
            return

        self._abrir_pdf(ruta_relativa)

    def _abrir_pdf(self, ruta_relativa):
        ruta_base = os.path.dirname(os.path.abspath(__file__))
        ruta_pdf = os.path.join(
            ruta_base,
            self.CARPETA_DOCUMENTACION,
            ruta_relativa,
        )
        ruta_pdf = os.path.normpath(ruta_pdf)

        if not os.path.exists(ruta_pdf):
            QMessageBox.warning(
                self.ayuda,
                "Archivo no encontrado",
                "No se encontró el archivo PDF:\n\n"
                f"{ruta_pdf}\n\n"
                "Coloca el PDF en la carpeta de documentación o corrige "
                "el nombre del archivo en ui_ayuda.py.",
            )
            return

        QDesktopServices.openUrl(QUrl.fromLocalFile(ruta_pdf))

    # ------------------------------------------------------------------
    # TEXTOS
    # ------------------------------------------------------------------
    def retranslateUi(self, ayuda):
        ayuda.setWindowTitle(
            QCoreApplication.translate("ayuda", "Documentación", None)
        )

        self.grupo_informacion_general.titulo.setText(
            QCoreApplication.translate("ayuda", "Documentación", None)
        )

        self.treeWidget.headerItem().setText(
            0,
            QCoreApplication.translate("ayuda", "Contenido", None),
        )
