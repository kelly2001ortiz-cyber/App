# seccion_viga_controller.py

from PySide6.QtCore import QObject, QEvent, Qt
from PySide6.QtWidgets import QComboBox, QLabel, QMessageBox

import math
import re


BORDE_ERROR = """
border: 1.8px solid #D93025;
border-radius: 4px;
padding: 2px 6px;
"""

SEPARACION_MINIMA_LIBRE_CM = 2.50


# =============================================================================
# UTILIDADES DE VALIDACIÓN
# =============================================================================
def parsear_numero(texto):
    if texto is None:
        return None

    t = str(texto).strip()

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
        partes = t.rsplit(",", 1)

        if len(partes) > 1:
            t = partes[0].replace(",", "") + "." + partes[1]
        else:
            t = t.replace(",", ".")

    elif t.count(".") > 1:
        partes = t.rsplit(".", 1)
        t = partes[0].replace(".", "") + "." + partes[1]

    try:
        return float(t)
    except Exception:
        return None


def mostrar_numero(numero):
    try:
        numero = float(numero)
    except Exception:
        return ""

    texto = f"{numero:.4f}"
    texto = texto.rstrip("0").rstrip(".")

    if texto == "-0":
        texto = "0"

    return texto


def corregir_y_normalizar(line_edit, nombre_campo=None):
    texto_original = line_edit.text()
    valor = parsear_numero(texto_original)

    if valor is None:
        return

    nombre = nombre_campo or line_edit.objectName()

    if (
        nombre in (
            "viga_varillas_inferiores",
            "viga_varillas_superiores",
        )
        and valor < 2
    ):
        line_edit.setText("2")
        return

    texto_formateado = mostrar_numero(valor)

    if texto_original != texto_formateado:
        line_edit.setText(texto_formateado)


class ErrorFloatingLabel(QLabel):
    def __init__(self, parent=None, color="#FF3333", text="Formato incorrecto"):
        super().__init__(parent)

        self.setWindowFlags(Qt.ToolTip)

        self.setStyleSheet(f"""
            background: {color};
            color: white;
            border-radius: 2px;
            padding: 1.5px 6px;
            font-size: 12px;
            border: none;
        """)

        self.setText(text)
        self.hide()
        self.campo_actual = None


def mostrar_mensaje_error_flotante(campo, error_label, offset_x=10):
    geo = campo.geometry()
    parent_global = campo.parent().mapToGlobal(geo.topRight())

    error_label.adjustSize()

    y_campo = parent_global.y() + geo.height() // 2
    y_label = error_label.height() // 2

    error_label.move(
        parent_global.x() + offset_x,
        y_campo - y_label,
    )

    error_label.show()
    error_label.raise_()
    error_label.campo_actual = campo


# =============================================================================
# CONTROLLER
# =============================================================================
class SeccionVigaController(QObject):
    def __init__(self, ui, datos_iniciales, datos_guardados_callback=None):
        super().__init__()

        self.ui = ui
        self.datos_guardados_callback = datos_guardados_callback

        self.campos_a_validar = [
            self.ui.viga_base,
            self.ui.viga_altura,
            self.ui.viga_recubrimiento,
            self.ui.viga_varillas_inferiores,
            self.ui.viga_diametro_inferior,
            self.ui.viga_varillas_superiores,
            self.ui.viga_diametro_superior,
            self.ui.viga_diametro_estribo,
            self.ui.viga_espaciamiento_estribo,
        ]

        self.campos_tecnicos = {
            self.ui.viga_base,
            self.ui.viga_altura,
            self.ui.viga_recubrimiento,
            self.ui.viga_varillas_inferiores,
            self.ui.viga_diametro_inferior,
            self.ui.viga_varillas_superiores,
            self.ui.viga_diametro_superior,
            self.ui.viga_diametro_estribo,
        }

        self.campos_invalidos = {
            campo: False for campo in self.campos_a_validar
        }

        self.errores_basicos = {
            campo: False for campo in self.campos_a_validar
        }

        self.errores_tecnicos = {
            campo: False for campo in self.campos_a_validar
        }

        self.mensajes_basicos = {}
        self.mensajes_tecnicos = {}
        self.editor_a_campo = {}

        self.error_label = ErrorFloatingLabel(self.ui.pg_viga)

        self.llenar_campos(datos_iniciales)
        self._conectar_senales()

        self._validar_sin_mostrar_mensaje()
        self.actualizar_resumen()

        if hasattr(self.ui, "seccion_analisis"):
            self.ui.seccion_analisis.currentIndexChanged.connect(
                self._actualizar_resumen_si_viga
            )

    # -------------------------------------------------------------------------
    # UTILIDADES DE CAMPOS
    # -------------------------------------------------------------------------
    def _editor_para_campo(self, campo):
        if isinstance(campo, QComboBox) and campo.isEditable():
            return campo.lineEdit()

        return campo

    def _campo_desde_objeto(self, obj):
        if obj in self.campos_a_validar:
            return obj

        return self.editor_a_campo.get(obj)

    def _texto_de_campo(self, campo):
        if isinstance(campo, QComboBox):
            return campo.currentText()

        return campo.text()

    def _set_text_en_campo(self, campo, texto):
        if isinstance(campo, QComboBox):
            campo.setEditText(str(texto))
        else:
            campo.setText(str(texto))

    def _parse_float(self, texto, default=0.0):
        valor = parsear_numero(texto)

        if valor is None:
            return default

        return float(valor)

    def _parse_entero_exacto(self, campo):
        valor = parsear_numero(self._texto_de_campo(campo))

        if valor is None:
            return None

        if abs(valor - round(valor)) > 1e-9:
            return None

        return int(round(valor))

    # -------------------------------------------------------------------------
    # ESTADO VISUAL
    # -------------------------------------------------------------------------
    def _mensaje_campo(self, campo):
        if self.errores_basicos.get(campo, False):
            return self.mensajes_basicos.get(campo, "Formato incorrecto")

        if self.errores_tecnicos.get(campo, False):
            return self.mensajes_tecnicos.get(campo, "Dato inválido")

        return "Formato incorrecto"

    def _actualizar_estado_visual_campo(self, campo):
        invalido = (
            self.errores_basicos.get(campo, False)
            or self.errores_tecnicos.get(campo, False)
        )

        self.campos_invalidos[campo] = invalido

        editor = self._editor_para_campo(campo)

        if invalido:
            campo.setStyleSheet(BORDE_ERROR)

            if editor is not campo:
                editor.setStyleSheet(BORDE_ERROR)

            return

        campo.setStyleSheet("")

        if editor is not campo:
            editor.setStyleSheet("")

        self.mensajes_basicos.pop(campo, None)
        self.mensajes_tecnicos.pop(campo, None)

        if (
            self.error_label.isVisible()
            and getattr(self.error_label, "campo_actual", None) == campo
        ):
            self.error_label.hide()

    def _actualizar_estado_visual_todos(self):
        for campo in self.campos_a_validar:
            self._actualizar_estado_visual_campo(campo)

    def _marcar_error_basico(self, campo, mensaje="Formato incorrecto"):
        self.errores_basicos[campo] = True
        self.mensajes_basicos[campo] = mensaje
        self._actualizar_estado_visual_campo(campo)

    def _limpiar_error_basico(self, campo):
        self.errores_basicos[campo] = False
        self.mensajes_basicos.pop(campo, None)
        self._actualizar_estado_visual_campo(campo)

    def _marcar_error_tecnico(self, campo, mensaje):
        self.errores_tecnicos[campo] = True
        self.mensajes_tecnicos[campo] = mensaje
        self._actualizar_estado_visual_campo(campo)

    def _limpiar_errores_tecnicos_viga(self):
        for campo in self.campos_tecnicos:
            self.errores_tecnicos[campo] = False
            self.mensajes_tecnicos.pop(campo, None)
            self._actualizar_estado_visual_campo(campo)

    def _hay_campos_invalidos(self):
        return any(self.campos_invalidos.values())

    # -------------------------------------------------------------------------
    # CONEXIONES
    # -------------------------------------------------------------------------
    def _conectar_senales(self):
        try:
            self.ui.btn_calcular_viga.clicked.disconnect()
        except Exception:
            pass

        self.ui.btn_calcular_viga.clicked.connect(self.calcular)

        for campo in self.campos_a_validar:
            editor = self._editor_para_campo(campo)
            self.editor_a_campo[editor] = campo

            try:
                editor.textChanged.disconnect()
            except Exception:
                pass

            editor.textChanged.connect(
                lambda _, le=campo: self.on_modificacion(le)
            )

            if isinstance(campo, QComboBox):
                try:
                    campo.currentTextChanged.disconnect()
                except Exception:
                    pass

                campo.currentTextChanged.connect(
                    lambda _, le=campo: self.on_modificacion(le)
                )

            try:
                editor.editingFinished.disconnect()
            except Exception:
                pass

            editor.editingFinished.connect(
                lambda le=campo: self._finalizar_edicion(le)
            )

            campo.installEventFilter(self)

            if editor is not campo:
                editor.installEventFilter(self)

    # -------------------------------------------------------------------------
    # EVENTOS
    # -------------------------------------------------------------------------
    def eventFilter(self, obj, event):
        campo = self._campo_desde_objeto(obj)

        if campo in self.campos_a_validar:
            if event.type() == QEvent.Enter:
                if self.campos_invalidos.get(campo, False):
                    self.error_label.setText(self._mensaje_campo(campo))
                    mostrar_mensaje_error_flotante(
                        self._editor_para_campo(campo),
                        self.error_label,
                    )

            elif event.type() == QEvent.Leave:
                self.error_label.hide()

        return False

    def _finalizar_edicion(self, campo):
        corregir_y_normalizar(
            self._editor_para_campo(campo),
            campo.objectName(),
        )

        self.on_modificacion(campo)
        self._actualizar_datos_si_son_validos()

    # -------------------------------------------------------------------------
    # LLENAR / OBTENER DATOS
    # -------------------------------------------------------------------------
    def llenar_campos(self, datos):
        self._set_text_en_campo(
            self.ui.viga_base,
            datos.get("viga_base"))
        self._set_text_en_campo(
            self.ui.viga_altura,
            datos.get("viga_altura"))
        self._set_text_en_campo(
            self.ui.viga_recubrimiento,
            datos.get("viga_recubrimiento"))
        self._set_text_en_campo(
            self.ui.viga_varillas_inferiores,
            datos.get("viga_varillas_inferiores"),)
        self._set_text_en_campo(
            self.ui.viga_diametro_inferior,
            datos.get("viga_diametro_inferior"))
        self._set_text_en_campo(
            self.ui.viga_varillas_superiores,
            datos.get("viga_varillas_superiores"))
        self._set_text_en_campo(
            self.ui.viga_diametro_superior,
            datos.get("viga_diametro_superior"))
        self._set_text_en_campo(
            self.ui.viga_diametro_estribo,
            datos.get("viga_diametro_estribo"))
        self._set_text_en_campo(
            self.ui.viga_espaciamiento_estribo,
            datos.get("viga_espaciamiento_estribo"))

    def obtener_datos(self):
        return {
            "tipo": "Viga",
            "viga_base": self._texto_de_campo(self.ui.viga_base),
            "viga_altura": self._texto_de_campo(self.ui.viga_altura),
            "viga_recubrimiento": self._texto_de_campo(self.ui.viga_recubrimiento),
            "viga_varillas_inferiores": self._texto_de_campo(self.ui.viga_varillas_inferiores),
            "viga_diametro_inferior": self._texto_de_campo(self.ui.viga_diametro_inferior),
            "viga_varillas_superiores": self._texto_de_campo(self.ui.viga_varillas_superiores),
            "viga_diametro_superior": self._texto_de_campo(self.ui.viga_diametro_superior),
            "viga_diametro_estribo": self._texto_de_campo(self.ui.viga_diametro_estribo),
            "viga_espaciamiento_estribo": self._texto_de_campo(self.ui.viga_espaciamiento_estribo),
            }

    # -------------------------------------------------------------------------
    # ACTUALIZACIÓN CONTROLADA DE DATOS
    # -------------------------------------------------------------------------
    def _validar_sin_mostrar_mensaje(self):
        self._validar_basico_todos()
        self._validar_tecnica_viga_en_tiempo_real()

        return not self._hay_campos_invalidos()

    def _actualizar_datos_si_son_validos(self):
        self.actualizar_resumen()

        if not self._validar_sin_mostrar_mensaje():
            return False

        owner = getattr(self.ui, "_owner", None)

        if owner is not None and hasattr(owner, "redibujar_viga_desde_ui"):
            owner.redibujar_viga_desde_ui()

        return True

    # -------------------------------------------------------------------------
    # VALIDACIÓN BÁSICA
    # -------------------------------------------------------------------------
    def _validar_basico_campo(self, campo):
        texto = self._texto_de_campo(campo)
        valor = parsear_numero(texto)

        if campo in (
            self.ui.viga_varillas_inferiores,
            self.ui.viga_varillas_superiores,
        ):
            valido = (
                valor is not None
                and abs(valor - round(valor)) <= 1e-9
                and int(round(valor)) >= 2
            )

        else:
            valido = valor is not None and valor > 0

        if valido:
            self._limpiar_error_basico(campo)
        else:
            self._marcar_error_basico(campo, "Formato incorrecto")

        return valido

    def _validar_basico_todos(self):
        ok = True

        for campo in self.campos_a_validar:
            if not self._validar_basico_campo(campo):
                ok = False

        return ok

    # -------------------------------------------------------------------------
    # VALIDACIÓN EN TIEMPO REAL
    # -------------------------------------------------------------------------
    def on_modificacion(self, campo):
        self._validar_basico_campo(campo)

        if campo in self.campos_tecnicos:
            self._validar_tecnica_viga_en_tiempo_real()

        self.actualizar_resumen()

    def _validar_tecnica_viga_en_tiempo_real(self):
        self._limpiar_errores_tecnicos_viga()

        for campo in self.campos_tecnicos:
            self._validar_basico_campo(campo)

        ok_geometria = self._validar_recubrimiento_y_espacio_vertical()
        ok_separacion = self._validar_separacion_horizontal_varillas()

        self._actualizar_estado_visual_todos()

        return ok_geometria and ok_separacion

    # -------------------------------------------------------------------------
    # DATOS NUMÉRICOS DE VIGA
    # -------------------------------------------------------------------------
    def _datos_numericos_viga(self):
        return {
            "b": self._parse_float(self._texto_de_campo(self.ui.viga_base)),
            "h": self._parse_float(self._texto_de_campo(self.ui.viga_altura)),
            "rec": self._parse_float(self._texto_de_campo(self.ui.viga_recubrimiento)),
            "n_inf": self._parse_entero_exacto(self.ui.viga_varillas_inferiores),
            "d_inf": self._parse_float(self._texto_de_campo(self.ui.viga_diametro_inferior)) / 10.0,
            "n_sup": self._parse_entero_exacto(self.ui.viga_varillas_superiores),
            "d_sup": self._parse_float(self._texto_de_campo(self.ui.viga_diametro_superior)) / 10.0,
            "de": self._parse_float(self._texto_de_campo(self.ui.viga_diametro_estribo)) / 10.0,
            "s": self._parse_float(self._texto_de_campo(self.ui.viga_espaciamiento_estribo)),
        }


    # -------------------------------------------------------------------------
    # RESUMEN DE LA SECCIÓN
    # -------------------------------------------------------------------------
    def _actualizar_resumen_si_viga(self, indice):
        if indice == 1:
            self.actualizar_resumen()

    def _set_resumen_texto(self, widget_name, texto):
        widget = getattr(self.ui, widget_name, None)

        if widget is not None and hasattr(widget, "setText"):
            widget.setText(str(texto))

    def _set_resumen_visible(self, widget_name, visible):
        widget = getattr(self.ui, widget_name, None)

        if widget is not None and hasattr(widget, "setVisible"):
            widget.setVisible(visible)

    def _texto_numero(self, valor, unidad="", decimales=2, dash="--"):
        try:
            valor = float(valor)
        except Exception:
            return dash if not unidad else f"{dash} {unidad}"

        if not math.isfinite(valor):
            return dash if not unidad else f"{dash} {unidad}"

        texto = f"{valor:.{decimales}f}".rstrip("0").rstrip(".")

        if texto == "-0":
            texto = "0"

        return f"{texto} {unidad}".strip()

    def _actualizar_materiales_resumen(self):
        owner = getattr(self.ui, "_owner", None)

        if owner is None:
            return

        datos_h = getattr(owner, "material_hormigon_data", {}) or {}
        datos_s = getattr(owner, "material_acero_data", {}) or {}

        fc = parsear_numero(datos_h.get("esfuerzo_fc"))
        fy = parsear_numero(datos_s.get("esfuerzo_fy"))

        if fc is not None and hasattr(self.ui, "proyecto_fc"):
            self.ui.proyecto_fc.setText(self._texto_numero(fc, decimales=2))

        if fy is not None and hasattr(self.ui, "proyecto_fy"):
            self.ui.proyecto_fy.setText(self._texto_numero(fy, decimales=2))

    def actualizar_resumen(self):
        """Actualiza el panel derecho con los datos reales de la viga."""
        self._actualizar_materiales_resumen()

        d = self._datos_numericos_viga()

        b = d["b"]
        h = d["h"]
        n_inf = d["n_inf"]
        d_inf = d["d_inf"]
        n_sup = d["n_sup"]
        d_sup = d["d_sup"]
        d_estribo = d["de"]
        separacion = d["s"]

        geometria_ok = b > 0 and h > 0
        ag = b * h if geometria_ok else None

        area_inf = math.pi * d_inf ** 2 / 4.0 if d_inf > 0 else None
        area_sup = math.pi * d_sup ** 2 / 4.0 if d_sup > 0 else None

        as_inf = None
        as_sup = None
        total_barras = None
        rho_inf = None
        rho_sup = None

        if n_inf is not None and n_inf >= 2 and area_inf is not None:
            as_inf = n_inf * area_inf

        if n_sup is not None and n_sup >= 2 and area_sup is not None:
            as_sup = n_sup * area_sup

        if n_inf is not None and n_sup is not None:
            total_barras = n_inf + n_sup

        if ag and ag > 0:
            if as_inf is not None:
                rho_inf = 100.0 * as_inf / ag
            if as_sup is not None:
                rho_sup = 100.0 * as_sup / ag

        # Encabezados correctos para viga.
        self._set_resumen_texto("lbl_resumen_barras", "Barras totales")
        self._set_resumen_texto("lbl_resumen_dx", "Ø inferior")
        self._set_resumen_texto("lbl_resumen_de", "Ø superior")
        self._set_resumen_texto("lbl_resumen_capas_x", "Barras inf.")
        self._set_resumen_texto("lbl_resumen_capas_y", "Barras sup.")

        self._set_resumen_texto("lbl_resumen_ramales_x", "Ø estribo")
        self._set_resumen_texto("lbl_resumen_ramales_y", "Separación")
        self._set_resumen_texto("lbl_resumen_estribo", "")
        self._set_resumen_texto("lbl_resumen_sep", "")

        # En viga solo se necesitan dos filas de refuerzo transversal.
        self._set_resumen_visible("lbl_resumen_ramales_x", True)
        self._set_resumen_visible("valor_resumen_ramales_x", True)
        self._set_resumen_visible("lbl_resumen_ramales_y", True)
        self._set_resumen_visible("valor_resumen_ramales_y", True)
        self._set_resumen_visible("lbl_resumen_estribo", False)
        self._set_resumen_visible("valor_resumen_estribo", False)
        self._set_resumen_visible("lbl_resumen_sep", False)
        self._set_resumen_visible("valor_resumen_sep", False)

        # Dimensiones.
        self._set_resumen_texto("valor_resumen_b", self._texto_numero(b, "cm") if b > 0 else "-- cm")
        self._set_resumen_texto("valor_resumen_h", self._texto_numero(h, "cm") if h > 0 else "-- cm")
        self._set_resumen_texto("valor_resumen_ag", self._texto_numero(ag, "cm²") if ag else "-- cm²")

        # Refuerzo longitudinal.
        self._set_resumen_texto("valor_resumen_barras", total_barras if total_barras is not None else "--")
        self._set_resumen_texto("valor_resumen_dx", self._texto_numero(d_inf * 10.0, "mm") if d_inf > 0 else "-- mm")
        self._set_resumen_texto("valor_resumen_de", self._texto_numero(d_sup * 10.0, "mm") if d_sup > 0 else "-- mm")
        self._set_resumen_texto("valor_resumen_capas_x", n_inf if n_inf is not None else "--")
        self._set_resumen_texto("valor_resumen_capas_y", n_sup if n_sup is not None else "--")

        # Refuerzo transversal.
        self._set_resumen_texto("valor_resumen_ramales_x", self._texto_numero(d_estribo * 10.0, "mm") if d_estribo > 0 else "-- mm")
        self._set_resumen_texto("valor_resumen_ramales_y", self._texto_numero(separacion, "cm") if separacion > 0 else "-- cm")
        self._set_resumen_texto("valor_resumen_estribo", "")
        self._set_resumen_texto("valor_resumen_sep", "")

        # Propiedades calculadas.
        self._set_resumen_texto("viga_area_gruesa", self._texto_numero(ag, decimales=2) if ag else "-- cm²")
        self._set_resumen_texto("viga_as_sup", self._texto_numero(as_sup, decimales=2) if as_sup is not None else "-- cm²")
        self._set_resumen_texto("viga_as_inf", self._texto_numero(as_inf, decimales=2) if as_inf is not None else "-- cm²")
        self._set_resumen_texto("viga_rho_sup", self._texto_numero(rho_sup, decimales=2) if rho_sup is not None else "-- %")
        self._set_resumen_texto("viga_rho_inf", self._texto_numero(rho_inf, decimales=2) if rho_inf is not None else "-- %")

    # -------------------------------------------------------------------------
    # VALIDACIÓN TÉCNICA: RECUBRIMIENTO Y ALTURA
    # -------------------------------------------------------------------------
    def _validar_recubrimiento_y_espacio_vertical(self):
        d = self._datos_numericos_viga()

        b = d["b"]
        h = d["h"]
        rec = d["rec"]
        d_inf = d["d_inf"]
        d_sup = d["d_sup"]
        de = d["de"]

        if (
            b <= 0
            or h <= 0
            or rec <= 0
            or d_inf <= 0
            or d_sup <= 0
            or de <= 0
        ):
            return True

        ok = True

        y_sup = rec + de + d_sup / 2.0
        y_inf = h - (rec + de + d_inf / 2.0)

        if y_sup >= y_inf:
            mensaje = "Recubrimiento excesivo en la altura."

            self._marcar_error_tecnico(self.ui.viga_altura, mensaje)
            self._marcar_error_tecnico(self.ui.viga_recubrimiento, mensaje)
            self._marcar_error_tecnico(self.ui.viga_diametro_estribo, mensaje)
            self._marcar_error_tecnico(self.ui.viga_diametro_inferior, mensaje)
            self._marcar_error_tecnico(self.ui.viga_diametro_superior, mensaje)

            return False

        separacion_vertical_libre = y_inf - y_sup - (d_inf + d_sup) / 2.0

        if separacion_vertical_libre < SEPARACION_MINIMA_LIBRE_CM:
            mensaje = (
                f"Espacio vertical insuficiente: "
                f"{separacion_vertical_libre:.2f} cm."
            )

            self._marcar_error_tecnico(self.ui.viga_altura, mensaje)
            self._marcar_error_tecnico(self.ui.viga_recubrimiento, mensaje)
            self._marcar_error_tecnico(self.ui.viga_diametro_estribo, mensaje)
            self._marcar_error_tecnico(self.ui.viga_diametro_inferior, mensaje)
            self._marcar_error_tecnico(self.ui.viga_diametro_superior, mensaje)

            ok = False

        return ok

    # -------------------------------------------------------------------------
    # VALIDACIÓN TÉCNICA: SEPARACIÓN HORIZONTAL
    # -------------------------------------------------------------------------
    def _validar_separacion_horizontal_varillas(self):
        d = self._datos_numericos_viga()

        b = d["b"]
        rec = d["rec"]
        de = d["de"]

        n_inf = d["n_inf"]
        d_inf = d["d_inf"]

        n_sup = d["n_sup"]
        d_sup = d["d_sup"]

        if (
            b <= 0
            or rec <= 0
            or de <= 0
            or n_inf is None
            or n_sup is None
            or n_inf < 2
            or n_sup < 2
            or d_inf <= 0
            or d_sup <= 0
        ):
            return True

        ok = True

        ancho_centros_inf = b - 2.0 * (rec + de + d_inf / 2.0)
        ancho_centros_sup = b - 2.0 * (rec + de + d_sup / 2.0)

        if ancho_centros_inf <= 0:
            mensaje = "Recubrimiento excesivo para el acero inferior."

            self._marcar_error_tecnico(self.ui.viga_base, mensaje)
            self._marcar_error_tecnico(self.ui.viga_recubrimiento, mensaje)
            self._marcar_error_tecnico(self.ui.viga_diametro_estribo, mensaje)
            self._marcar_error_tecnico(self.ui.viga_diametro_inferior, mensaje)

            ok = False

        if ancho_centros_sup <= 0:
            mensaje = "Recubrimiento excesivo para el acero superior."

            self._marcar_error_tecnico(self.ui.viga_base, mensaje)
            self._marcar_error_tecnico(self.ui.viga_recubrimiento, mensaje)
            self._marcar_error_tecnico(self.ui.viga_diametro_estribo, mensaje)
            self._marcar_error_tecnico(self.ui.viga_diametro_superior, mensaje)

            ok = False

        if not ok:
            return False

        separacion_eje_inf = ancho_centros_inf / (n_inf - 1)
        separacion_eje_sup = ancho_centros_sup / (n_sup - 1)

        separacion_libre_inf = separacion_eje_inf - d_inf
        separacion_libre_sup = separacion_eje_sup - d_sup

        if separacion_libre_inf < SEPARACION_MINIMA_LIBRE_CM:
            mensaje = (
                f"Separación inferior insuficiente: "
                f"{separacion_libre_inf:.2f} cm."
            )

            self._marcar_error_tecnico(self.ui.viga_base, mensaje)
            self._marcar_error_tecnico(self.ui.viga_varillas_inferiores, mensaje)
            self._marcar_error_tecnico(self.ui.viga_recubrimiento, mensaje)
            self._marcar_error_tecnico(self.ui.viga_diametro_inferior, mensaje)

            ok = False

        if separacion_libre_sup < SEPARACION_MINIMA_LIBRE_CM:
            mensaje = (
                f"Separación superior insuficiente: "
                f"{separacion_libre_sup:.2f} cm."
            )

            self._marcar_error_tecnico(self.ui.viga_base, mensaje)
            self._marcar_error_tecnico(self.ui.viga_varillas_superiores, mensaje)
            self._marcar_error_tecnico(self.ui.viga_recubrimiento, mensaje)
            self._marcar_error_tecnico(self.ui.viga_diametro_superior, mensaje)

            ok = False

        return ok

    # -------------------------------------------------------------------------
    # VALIDACIÓN AL PRESIONAR CALCULAR
    # -------------------------------------------------------------------------
    def validar_campos(self):
        self._validar_basico_todos()
        self._validar_tecnica_viga_en_tiempo_real()

        campo_invalido = self._primer_campo_invalido()

        if campo_invalido is None:
            return True

        self._enfocar_campo(campo_invalido)
        return False

    def _primer_campo_invalido(self):
        for campo in self.campos_a_validar:
            if self.campos_invalidos.get(campo, False):
                return campo

        return None

    def _enfocar_campo(self, campo):
        editor = self._editor_para_campo(campo)
        editor.setFocus()

        if hasattr(editor, "selectAll"):
            editor.selectAll()

    # -------------------------------------------------------------------------
    # CALCULAR
    # -------------------------------------------------------------------------
    def calcular(self):
        if not self.validar_campos():
            QMessageBox.warning(
                self.ui.pg_viga,
                "Error en el cálculo",
                "No se pudo calcular la viga.\n\n"
                "Revisa los campos marcados en rojo.",
            )
            return False

        try:
            datos = self.obtener_datos()
            self.actualizar_resumen()

            if self.datos_guardados_callback:
                self.datos_guardados_callback(datos)

        except Exception:
            QMessageBox.critical(
                self.ui.pg_viga,
                "Error en el cálculo",
                "No se pudo calcular la viga.\n\n"
                "Revisa los datos ingresados e inténtalo nuevamente.",
            )
            return False

        QMessageBox.information(
            self.ui.pg_viga,
            "Cálculo terminado",
            "La viga se calculó correctamente.",
        )

        return True