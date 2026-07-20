from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QLabel, QMessageBox, QFrame, QComboBox

try:
    from babel.numbers import format_decimal
except Exception:
    format_decimal = None

import re
import weakref


COLOR_BORDE_ERROR = "#D93025"
COLOR_TOOLTIP_FONDO = "#3A3A3A"
COLOR_TOOLTIP_BORDE = "#555555"
COLOR_TOOLTIP_TEXTO = "#FFFFFF"
MENSAJE_CAMPO_VACIO = "El campo no puede estar vacío."
MENSAJE_FORMATO_INCORRECTO = "Formato incorrecto"

BORDE_ERROR = f"""
border: 1.8px solid {COLOR_BORDE_ERROR};
border-radius: 4px;
"""

_BORDES_ERROR = weakref.WeakKeyDictionary()


def parsear_numero(text):
    if text is None:
        return None

    t = str(text).strip()

    if not t:
        return None

    t = re.sub(r"[ '\u00A0]", "", t)

    if "," in t and "." in t:
        if t.rfind(",") > t.rfind("."):
            t = t.replace(".", "")
            t = t.replace(",", ".")
        else:
            t = t.replace(",", "")

    elif "," in t:
        parts = t.rsplit(",", 1)
        t = parts[0].replace(",", "") + "." + parts[1] if len(parts) > 1 else t.replace(",", ".")

    elif t.count(".") > 1:
        parts = t.rsplit(".", 1)
        t = parts[0].replace(".", "") + "." + parts[1]

    try:
        return float(t)
    except Exception:
        return None

def mostrar_numero(numero):
    try:
        numero = float(numero)
    except Exception:
        return ""

    if format_decimal is not None:
        return format_decimal(numero, format="0.#####", locale="en_US")

    texto = f"{numero:.5f}".rstrip("0").rstrip(".")
    return "0" if texto == "-0" else texto

def corregir_y_normalizar(line_edit, nombre_campo=None):
    if line_edit is None or not hasattr(line_edit, "text"):
        return

    texto_original = line_edit.text()
    valor = parsear_numero(texto_original)

    if valor is None:
        return

    nombre = nombre_campo or line_edit.objectName()

    if nombre in (
        "columna_ramales_x",
        "columna_ramales_y",
        "columna_varillas_x",
        "columna_varillas_y",
        "viga_varillas_inferiores",
        "viga_varillas_superiores",
    ) and valor < 2:
        line_edit.setText("2")
        return

    texto_formateado = mostrar_numero(valor)

    if texto_original != texto_formateado:
        line_edit.setText(texto_formateado)

class ErrorFloatingLabel(QLabel):
    def __init__(self, parent=None, text="Formato incorrecto"):
        super().__init__(parent)
        self.setWindowFlags(Qt.ToolTip)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.setStyleSheet(
            f"""
            QLabel {{
                background-color: {COLOR_TOOLTIP_FONDO};
                color: {COLOR_TOOLTIP_TEXTO};
                border: 1px solid {COLOR_TOOLTIP_BORDE};
                border-radius: 3px;
                padding: 3px 8px;
                font-size: 12px;
            }}
            """
        )
        self.setText(text)
        self.hide()
        self.campo_actual = None

class _ErrorBorderOverlay(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("validation_error_border_overlay")
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setFrameShape(QFrame.NoFrame)
        self.setStyleSheet(
            f"""
            QFrame#validation_error_border_overlay {{
                background: transparent;
                border: 1.8px solid {COLOR_BORDE_ERROR};
                border-radius: 4px;
            }}
            """
        )
        self.hide()

def _widget_visual(widget):
    if isinstance(widget, QComboBox):
        return widget

    parent = widget.parent() if widget is not None else None

    if isinstance(parent, QComboBox):
        return parent

    return widget

def _actualizar_geometria_borde(visual, overlay):
    overlay.setGeometry(visual.geometry())
    overlay.show()
    overlay.raise_()

def _mostrar_borde_error(widget):
    visual = _widget_visual(widget)

    if visual is None or visual.parent() is None:
        return

    parent = visual.parent()
    overlay = _BORDES_ERROR.get(visual)

    if overlay is None:
        overlay = _ErrorBorderOverlay(parent)
        _BORDES_ERROR[visual] = overlay

    if overlay.parent() is not parent:
        overlay.setParent(parent)

    _actualizar_geometria_borde(visual, overlay)

def _ocultar_borde_error(widget):
    visual = _widget_visual(widget)

    if visual is None:
        return

    overlay = _BORDES_ERROR.get(visual)

    if overlay is not None:
        overlay.hide()

def aplicar_estado_campo(widget, invalido):
    if invalido:
        _mostrar_borde_error(widget)
    else:
        _ocultar_borde_error(widget)

def limpiar_estado_campo(widget):
    aplicar_estado_campo(widget, False)

def _campo_deshabilitado_valido(widget):
    try:
        return not widget.isEnabled()
    except Exception:
        return False

def _es_valor_valido(nombre, valor, widget):
    if _campo_deshabilitado_valido(widget):
        return True

    if nombre == "columna_carga_axial":
        return valor is not None and valor >= 0

    return valor is not None and valor > 0

def _mensaje_validacion_basica(widget, valor):
    texto = widget.text() if widget is not None and hasattr(widget, "text") else ""

    if not str(texto).strip():
        return MENSAJE_CAMPO_VACIO

    if not _es_valor_valido(widget.objectName(), valor, widget):
        return MENSAJE_FORMATO_INCORRECTO

    return ""

def validar_en_tiempo_real(line_edit, campos_invalidos, error_label, color=None):
    valor = parsear_numero(line_edit.text())
    mensaje = _mensaje_validacion_basica(line_edit, valor)
    invalido = bool(mensaje)

    aplicar_estado_campo(line_edit, invalido)

    if isinstance(campos_invalidos, dict):
        campos_invalidos[line_edit] = invalido

    if invalido:
        line_edit.setProperty("_validation_error_message", mensaje)
    else:
        line_edit.setProperty("_validation_error_message", "")

        if error_label is not None:
            if error_label.isVisible() and getattr(error_label, "campo_actual", None) == line_edit:
                error_label.hide()
                error_label.campo_actual = None

    return not invalido

def mostrar_mensaje_error_flotante(line_edit, error_label, offset_x=10, texto=None):
    if line_edit is None or error_label is None:
        return

    visual = _widget_visual(line_edit)

    if visual is None or visual.parent() is None:
        return

    if texto is None:
        texto = line_edit.property("_validation_error_message") or MENSAJE_FORMATO_INCORRECTO

    error_label.setText(str(texto))

    _mostrar_borde_error(line_edit)

    geo = visual.geometry()
    parent_global = visual.parent().mapToGlobal(geo.topRight())

    error_label.adjustSize()

    y_campo = parent_global.y() + geo.height() // 2
    y_label = error_label.height() // 2

    error_label.move(parent_global.x() + offset_x, y_campo - y_label)
    error_label.show()
    error_label.raise_()
    error_label.campo_actual = line_edit

def mostrar_mensaje_informativo_temporal(parent, titulo, texto, ms=1200):
    msg = QMessageBox(parent)
    msg.setIcon(QMessageBox.Information)
    msg.setWindowTitle(titulo)
    msg.setText(texto)
    msg.setStandardButtons(QMessageBox.NoButton)
    msg.show()

    QTimer.singleShot(ms, msg.close)

    return msg
