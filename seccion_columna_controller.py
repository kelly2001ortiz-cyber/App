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


def corregir_y_normalizar(line_edit):
    texto_original = line_edit.text()
    valor = parsear_numero(texto_original)

    if valor is None:
        return

    nombre = line_edit.objectName()

    if (
        nombre in (
            "columna_ramales_x",
            "columna_ramales_y",
            "columna_varillas_x",
            "columna_varillas_y",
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
class SeccionColumnaController(QObject):
    def __init__(self, ui, columna_data, datos_guardados_callback=None):
        super().__init__()

        self.ui = ui
        self.datos_guardados_callback = datos_guardados_callback

        self.campos_a_validar = [
            self.ui.columna_base,
            self.ui.columna_altura,
            self.ui.columna_varillas_x,
            self.ui.columna_varillas_y,
            self.ui.columna_diametro_borde,
            self.ui.columna_diametro_esquina,
            self.ui.columna_diametro_estribo,
            self.ui.columna_recubrimiento,
            self.ui.columna_ramales_x,
            self.ui.columna_ramales_y,
            self.ui.columna_espaciamiento_estribo,
            self.ui.columna_carga_axial,
        ]

        self.campos_tecnicos = {
            self.ui.columna_base,
            self.ui.columna_altura,
            self.ui.columna_varillas_x,
            self.ui.columna_varillas_y,
            self.ui.columna_diametro_borde,
            self.ui.columna_diametro_esquina,
            self.ui.columna_diametro_estribo,
            self.ui.columna_recubrimiento,
            self.ui.columna_ramales_x,
            self.ui.columna_ramales_y,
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

        self.error_label = ErrorFloatingLabel(self.ui.pg_columna)

        self.llenar_campos(columna_data)
        self._conectar_senales()

        self._validar_sin_mostrar_mensaje()
        self.actualizar_resumen()

        if hasattr(self.ui, "seccion_analisis"):
            self.ui.seccion_analisis.currentIndexChanged.connect(
                self._actualizar_resumen_si_columna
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

    def _campo_tiene_texto(self, campo):
        return bool(self._texto_de_campo(campo).strip())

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

    def _limpiar_errores_tecnicos_armado(self):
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
            self.ui.btn_calcular_columna.clicked.disconnect()
        except Exception:
            pass

        self.ui.btn_calcular_columna.clicked.connect(self.calcular)

        for campo in self.campos_a_validar:
            editor = self._editor_para_campo(campo)
            self.editor_a_campo[editor] = campo

            if isinstance(campo, QComboBox):
                try:
                    campo.currentTextChanged.disconnect()
                except Exception:
                    pass

                campo.currentTextChanged.connect(
                    lambda _, le=campo: self.on_modificacion(le)
                )

            else:
                try:
                    editor.textChanged.disconnect()
                except Exception:
                    pass

                editor.textChanged.connect(
                    lambda _, le=campo: self.on_modificacion(le)
                )

            try:
                editor.editingFinished.disconnect()
            except Exception:
                pass

            if hasattr(editor, "editingFinished"):
                if campo is self.ui.columna_carga_axial:
                    editor.editingFinished.connect(
                        self._on_editing_finished_axial
                    )
                else:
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
        corregir_y_normalizar(self._editor_para_campo(campo))
        self.on_modificacion(campo)

        self._actualizar_datos_si_son_validos()

    def _on_editing_finished_axial(self):
        corregir_y_normalizar(self.ui.columna_carga_axial)
        self._ajustar_carga_axial_a_limites()

        self._actualizar_datos_si_son_validos()

    # -------------------------------------------------------------------------
    # LLENAR / OBTENER DATOS
    # -------------------------------------------------------------------------
    def llenar_campos(self, datos):
        self._set_text_en_campo(
            self.ui.columna_base,
            datos.get("columna_base"))
        self._set_text_en_campo(
            self.ui.columna_altura,
            datos.get("columna_altura"))
        self._set_text_en_campo(
            self.ui.columna_varillas_x,
            datos.get("columna_varillas_x"))
        self._set_text_en_campo(
            self.ui.columna_varillas_y,
            datos.get("columna_varillas_y"))
        self._set_text_en_campo(
            self.ui.columna_diametro_borde,
            datos.get("columna_diametro_borde"))
        self._set_text_en_campo(
            self.ui.columna_recubrimiento,
            datos.get("columna_recubrimiento"))
        self._set_text_en_campo(
            self.ui.columna_ramales_x,
            datos.get("columna_ramales_x"))
        self._set_text_en_campo(
            self.ui.columna_ramales_y,
            datos.get("columna_ramales_y"))
        self._set_text_en_campo(
            self.ui.columna_diametro_estribo,
            datos.get("columna_diametro_estribo"))
        self._set_text_en_campo(
            self.ui.columna_espaciamiento_estribo,
            datos.get("columna_espaciamiento_estribo"))
        self._set_text_en_campo(
            self.ui.columna_diametro_esquina,
            datos.get("columna_diametro_esquina"))
        self._set_text_en_campo(
            self.ui.columna_carga_axial,
            datos.get("columna_carga_axial"))

    def obtener_datos(self):
        return {
            "tipo": 'Columna',
            "columna_base": self._texto_de_campo(self.ui.columna_base),
            "columna_altura": self._texto_de_campo(self.ui.columna_altura),
            "columna_varillas_x": self._texto_de_campo(self.ui.columna_varillas_x),
            "columna_varillas_y": self._texto_de_campo(self.ui.columna_varillas_y),
            "columna_diametro_borde": self._texto_de_campo(self.ui.columna_diametro_borde),
            "columna_diametro_esquina": self._texto_de_campo(self.ui.columna_diametro_esquina),
            "columna_diametro_estribo": self._texto_de_campo(self.ui.columna_diametro_estribo),
            "columna_recubrimiento": self._texto_de_campo(self.ui.columna_recubrimiento),
            "columna_ramales_x": self._texto_de_campo(self.ui.columna_ramales_x),
            "columna_ramales_y": self._texto_de_campo(self.ui.columna_ramales_y),
            "columna_espaciamiento_estribo": self._texto_de_campo(self.ui.columna_espaciamiento_estribo),
            "columna_carga_axial": self._texto_de_campo(self.ui.columna_carga_axial),
            }

    # -------------------------------------------------------------------------
    # ACTUALIZACIÓN CONTROLADA DE DATOS
    # -------------------------------------------------------------------------
    def _validar_sin_mostrar_mensaje(self):
        self._validar_basico_todos()
        self._validar_tecnica_armado_en_tiempo_real()

        if self._campo_tiene_texto(self.ui.columna_carga_axial):
            self._validar_carga_axial(
                mostrar_tooltip=False,
                validar_basico=False,
            )

        return not self._hay_campos_invalidos()

    def _actualizar_datos_si_son_validos(self):
        self.actualizar_resumen()

        if not self._validar_sin_mostrar_mensaje():
            return False

        owner = getattr(self.ui, "_owner", None)

        if owner is not None and hasattr(owner, "redibujar_columna_desde_ui"):
            owner.redibujar_columna_desde_ui()

        return True

    # -------------------------------------------------------------------------
    # VALIDACIÓN BÁSICA
    # -------------------------------------------------------------------------
    def _validar_basico_campo(self, campo):
        texto = self._texto_de_campo(campo)
        valor = parsear_numero(texto)

        if campo is self.ui.columna_carga_axial:
            valido = valor is not None

        elif campo in (
            self.ui.columna_varillas_x,
            self.ui.columna_varillas_y,
            self.ui.columna_ramales_x,
            self.ui.columna_ramales_y,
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
            self._validar_tecnica_armado_en_tiempo_real()
            self._revalidar_carga_axial_si_tiene_valor()

        elif campo is self.ui.columna_carga_axial:
            self._validar_carga_axial(
                mostrar_tooltip=False,
                validar_basico=False,
            )

        self.actualizar_resumen()

    def _revalidar_carga_axial_si_tiene_valor(self):
        if self._campo_tiene_texto(self.ui.columna_carga_axial):
            self._validar_carga_axial(
                mostrar_tooltip=False,
                validar_basico=False,
            )

    def _validar_tecnica_armado_en_tiempo_real(self):
        self._limpiar_errores_tecnicos_armado()

        for campo in self.campos_tecnicos:
            self._validar_basico_campo(campo)

        ok_ramales = self._validar_ramales_no_mayores_a_varillas()
        ok_geometria = self._validar_recubrimiento_y_separacion()

        self._actualizar_estado_visual_todos()

        return ok_ramales and ok_geometria

    # -------------------------------------------------------------------------
    # DATOS NUMÉRICOS DE COLUMNA
    # -------------------------------------------------------------------------
    def _datos_numericos_columna(self):
        return {
            "b": self._parse_float(self._texto_de_campo(self.ui.columna_base)),
            "h": self._parse_float(self._texto_de_campo(self.ui.columna_altura)),
            "rec": self._parse_float(
                self._texto_de_campo(self.ui.columna_recubrimiento)
            ),
            "de": self._parse_float(
                self._texto_de_campo(self.ui.columna_diametro_estribo)
            )
            / 10.0,
            "d_borde": self._parse_float(
                self._texto_de_campo(self.ui.columna_diametro_borde)
            )
            / 10.0,
            "d_esq": self._parse_float(
                self._texto_de_campo(self.ui.columna_diametro_esquina)
            )
            / 10.0,
            "nx": self._parse_entero_exacto(self.ui.columna_varillas_x),
            "ny": self._parse_entero_exacto(self.ui.columna_varillas_y),
            "ramales_x": self._parse_entero_exacto(self.ui.columna_ramales_x),
            "ramales_y": self._parse_entero_exacto(self.ui.columna_ramales_y),
        }


    # -------------------------------------------------------------------------
    # RESUMEN DE LA SECCIÓN
    # -------------------------------------------------------------------------
    def _actualizar_resumen_si_columna(self, indice):
        if indice == 0:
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
            self.ui.proyecto_fc.setText(self._texto_numero(fc, decimales=4))

        if fy is not None and hasattr(self.ui, "proyecto_fy"):
            self.ui.proyecto_fy.setText(self._texto_numero(fy, decimales=4))

    def actualizar_resumen(self):
        """Actualiza el panel derecho con los datos reales de la columna."""
        self._actualizar_materiales_resumen()

        d = self._datos_numericos_columna()

        b = d["b"]
        h = d["h"]
        nx = d["nx"]
        ny = d["ny"]
        ramales_x = d["ramales_x"]
        ramales_y = d["ramales_y"]
        d_borde = d["d_borde"]
        d_esq = d["d_esq"]
        d_estribo = d["de"]
        separacion = self._parse_float(
            self._texto_de_campo(self.ui.columna_espaciamiento_estribo)
        )

        geometria_ok = b > 0 and h > 0
        armado_ok = (
            nx is not None
            and ny is not None
            and nx >= 2
            and ny >= 2
            and d_borde > 0
            and d_esq > 0
        )

        ag = b * h if geometria_ok else None

        barras_totales = None
        ast = None
        rho = None

        if armado_ok:
            barras_totales = 4 + 2 * max(0, nx - 2) + 2 * max(0, ny - 2)
            area_esquina = math.pi * d_esq ** 2 / 4.0
            area_borde = math.pi * d_borde ** 2 / 4.0
            ast = 4 * area_esquina + (barras_totales - 4) * area_borde

            if ag and ag > 0:
                rho = 100.0 * ast / ag

        # Encabezados correctos para columna.
        self._set_resumen_texto("lbl_resumen_barras", "Barras totales")
        self._set_resumen_texto("lbl_resumen_dx", "Ø de borde")
        self._set_resumen_texto("lbl_resumen_de", "Ø esquinas")
        self._set_resumen_texto("lbl_resumen_capas_x", "Capas X")
        self._set_resumen_texto("lbl_resumen_capas_y", "Capas Y")

        self._set_resumen_texto("lbl_resumen_ramales_x", "Ramales X")
        self._set_resumen_texto("lbl_resumen_ramales_y", "Ramales Y")
        self._set_resumen_texto("lbl_resumen_estribo", "Ø estribo")
        self._set_resumen_texto("lbl_resumen_sep", "Separación")

        for nombre in (
            "lbl_resumen_ramales_x",
            "valor_resumen_ramales_x",
            "lbl_resumen_ramales_y",
            "valor_resumen_ramales_y",
            "lbl_resumen_estribo",
            "valor_resumen_estribo",
            "lbl_resumen_sep",
            "valor_resumen_sep",
        ):
            self._set_resumen_visible(nombre, True)

        # Dimensiones.
        self._set_resumen_texto("valor_resumen_b", self._texto_numero(b, "cm") if b > 0 else "-- cm")
        self._set_resumen_texto("valor_resumen_h", self._texto_numero(h, "cm") if h > 0 else "-- cm")
        self._set_resumen_texto("valor_resumen_ag", self._texto_numero(ag, "cm²") if ag else "-- cm²")

        # Refuerzo longitudinal.
        self._set_resumen_texto("valor_resumen_barras", barras_totales if barras_totales is not None else "--")
        self._set_resumen_texto("valor_resumen_dx", self._texto_numero(d_borde * 10.0, "mm") if d_borde > 0 else "-- mm")
        self._set_resumen_texto("valor_resumen_de", self._texto_numero(d_esq * 10.0, "mm") if d_esq > 0 else "-- mm")
        self._set_resumen_texto("valor_resumen_capas_x", nx if nx is not None else "--")
        self._set_resumen_texto("valor_resumen_capas_y", ny if ny is not None else "--")

        # Refuerzo transversal.
        self._set_resumen_texto("valor_resumen_ramales_x", ramales_x if ramales_x is not None else "--")
        self._set_resumen_texto("valor_resumen_ramales_y", ramales_y if ramales_y is not None else "--")
        self._set_resumen_texto("valor_resumen_estribo", self._texto_numero(d_estribo * 10.0, "mm") if d_estribo > 0 else "-- mm")
        self._set_resumen_texto("valor_resumen_sep", self._texto_numero(separacion, "cm") if separacion > 0 else "-- cm")

        # Propiedades calculadas.
        self._set_resumen_texto("columna_area_gruesa", self._texto_numero(ag, decimales=2) if ag else "-- cm²")
        self._set_resumen_texto("columna_total_as", self._texto_numero(ast, decimales=2) if ast is not None else "-- cm²")
        self._set_resumen_texto("columna_rho", self._texto_numero(rho, decimales=2) if rho is not None else "-- %")

    # -------------------------------------------------------------------------
    # VALIDACIÓN TÉCNICA: RAMALES
    # -------------------------------------------------------------------------
    def _validar_ramales_no_mayores_a_varillas(self):
        d = self._datos_numericos_columna()

        nx = d["nx"]
        ny = d["ny"]
        ramales_x = d["ramales_x"]
        ramales_y = d["ramales_y"]

        ok = True

        if nx is not None and ramales_x is not None and ramales_x > nx:
            self._marcar_error_tecnico(
                self.ui.columna_ramales_x,
                "Ramales X no puede ser mayor que varillas X.",
            )
            ok = False

        if ny is not None and ramales_y is not None and ramales_y > ny:
            self._marcar_error_tecnico(
                self.ui.columna_ramales_y,
                "Ramales Y no puede ser mayor que varillas Y.",
            )
            ok = False

        return ok

    # -------------------------------------------------------------------------
    # VALIDACIÓN TÉCNICA: RECUBRIMIENTO Y SEPARACIÓN
    # -------------------------------------------------------------------------
    def _validar_recubrimiento_y_separacion(self):
        d = self._datos_numericos_columna()

        b = d["b"]
        h = d["h"]
        rec = d["rec"]
        de = d["de"]
        d_borde = d["d_borde"]
        d_esq = d["d_esq"]
        nx = d["nx"]
        ny = d["ny"]

        if (
            b <= 0
            or h <= 0
            or rec <= 0
            or de <= 0
            or d_borde <= 0
            or d_esq <= 0
            or nx is None
            or ny is None
            or nx < 2
            or ny < 2
        ):
            return True

        ok = True
        d_mayor = max(d_borde, d_esq)

        ancho_centros = b - 2.0 * (rec + de + d_mayor / 2.0)
        alto_centros = h - 2.0 * (rec + de + d_mayor / 2.0)

        if ancho_centros <= 0:
            mensaje = "Recubrimiento excesivo en la base."

            self._marcar_error_tecnico(self.ui.columna_base, mensaje)
            self._marcar_error_tecnico(self.ui.columna_recubrimiento, mensaje)
            self._marcar_error_tecnico(self.ui.columna_diametro_estribo, mensaje)
            self._marcar_error_tecnico(self.ui.columna_diametro_borde, mensaje)
            self._marcar_error_tecnico(self.ui.columna_diametro_esquina, mensaje)

            ok = False

        if alto_centros <= 0:
            mensaje = "Recubrimiento excesivo en la altura."

            self._marcar_error_tecnico(self.ui.columna_altura, mensaje)
            self._marcar_error_tecnico(self.ui.columna_recubrimiento, mensaje)
            self._marcar_error_tecnico(self.ui.columna_diametro_estribo, mensaje)
            self._marcar_error_tecnico(self.ui.columna_diametro_borde, mensaje)
            self._marcar_error_tecnico(self.ui.columna_diametro_esquina, mensaje)

            ok = False

        if not ok:
            return False

        separacion_eje_x = ancho_centros / (nx - 1)
        separacion_eje_y = alto_centros / (ny - 1)

        separacion_libre_x = separacion_eje_x - d_mayor
        separacion_libre_y = separacion_eje_y - d_mayor

        if separacion_libre_x < SEPARACION_MINIMA_LIBRE_CM:
            mensaje = f"Separación X insuficiente: {separacion_libre_x:.2f} cm."

            self._marcar_error_tecnico(self.ui.columna_base, mensaje)
            self._marcar_error_tecnico(self.ui.columna_varillas_x, mensaje)
            self._marcar_error_tecnico(self.ui.columna_recubrimiento, mensaje)
            self._marcar_error_tecnico(self.ui.columna_diametro_borde, mensaje)
            self._marcar_error_tecnico(self.ui.columna_diametro_esquina, mensaje)

            ok = False

        if separacion_libre_y < SEPARACION_MINIMA_LIBRE_CM:
            mensaje = f"Separación Y insuficiente: {separacion_libre_y:.2f} cm."

            self._marcar_error_tecnico(self.ui.columna_altura, mensaje)
            self._marcar_error_tecnico(self.ui.columna_varillas_y, mensaje)
            self._marcar_error_tecnico(self.ui.columna_recubrimiento, mensaje)
            self._marcar_error_tecnico(self.ui.columna_diametro_borde, mensaje)
            self._marcar_error_tecnico(self.ui.columna_diametro_esquina, mensaje)

            ok = False

        return ok

    # -------------------------------------------------------------------------
    # VALIDACIÓN DE CARGA AXIAL
    # -------------------------------------------------------------------------
    def _limites_axiales_columna(self):
        owner = getattr(self.ui, "_owner", None)

        if owner is None:
            return None, None

        datos_h = getattr(owner, "material_hormigon_data", {}) or {}
        datos_s = getattr(owner, "material_acero_data", {}) or {}

        fc = self._parse_float(datos_h.get("esfuerzo_fc"), 0.0)
        fy = self._parse_float(datos_s.get("esfuerzo_fy"), 0.0)

        d = self._datos_numericos_columna()

        b = d["b"]
        h = d["h"]
        nx = d["nx"]
        ny = d["ny"]
        d_gen = d["d_borde"]
        d_esq = d["d_esq"]

        if (
            fc <= 0
            or fy <= 0
            or b <= 0
            or h <= 0
            or nx is None
            or ny is None
            or nx < 2
            or ny < 2
            or d_gen <= 0
            or d_esq <= 0
        ):
            return None, None

        Ag = b * h

        A_esq = math.pi * d_esq ** 2 / 4.0
        A_gen = math.pi * d_gen ** 2 / 4.0

        n_total = 4 + 2 * max(0, nx - 2) + 2 * max(0, ny - 2)
        Ast = 4 * A_esq + (n_total - 4) * A_gen

        P0 = 0.85 * fc * (Ag - Ast) + fy * Ast

        Pmin = -0.80 * P0
        Pmax = fy * Ast

        return Pmin, Pmax

    def _validar_carga_axial(self, mostrar_tooltip=False, validar_basico=True):
        le = self.ui.columna_carga_axial

        if validar_basico:
            self._validar_basico_campo(le)

        self.errores_tecnicos[le] = False
        self.mensajes_tecnicos.pop(le, None)

        if self.errores_basicos.get(le, False):
            self._actualizar_estado_visual_campo(le)
            return False

        valor = parsear_numero(le.text())
        Pmin, Pmax = self._limites_axiales_columna()

        valido = (
            valor is not None
            and Pmin is not None
            and Pmax is not None
            and Pmin <= float(valor) <= Pmax
        )

        if not valido:
            if Pmin is None or Pmax is None:
                mensaje = "No se pudo calcular el rango de carga axial."
            else:
                mensaje = "Carga axial fuera de rango."

            self._marcar_error_tecnico(le, mensaje)

            if mostrar_tooltip:
                self.error_label.setText(self._mensaje_campo(le))
                mostrar_mensaje_error_flotante(
                    self._editor_para_campo(le),
                    self.error_label,
                )

        self._actualizar_estado_visual_campo(le)

        return valido

    def _ajustar_carga_axial_a_limites(self):
        le = self.ui.columna_carga_axial
        valor = parsear_numero(le.text())

        Pmin, Pmax = self._limites_axiales_columna()

        if valor is None or Pmin is None or Pmax is None:
            self._validar_carga_axial(mostrar_tooltip=False)
            return

        valor_ajustado = float(valor)

        if valor_ajustado > Pmax:
            valor_ajustado = Pmax

        elif valor_ajustado < Pmin:
            valor_ajustado = Pmin

        texto_nuevo = mostrar_numero(valor_ajustado)

        if le.text() != texto_nuevo:
            le.setText(texto_nuevo)

        self._validar_carga_axial(mostrar_tooltip=False)

    # -------------------------------------------------------------------------
    # VALIDACIÓN AL PRESIONAR CALCULAR
    # -------------------------------------------------------------------------
    def validar_campos(self):
        self._validar_basico_todos()
        self._validar_tecnica_armado_en_tiempo_real()
        self._validar_carga_axial(
            mostrar_tooltip=False,
            validar_basico=False,
        )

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
                self.ui.pg_columna,
                "Error en el cálculo",
                "No se pudo calcular la columna.\n\n"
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
                self.ui.pg_columna,
                "Error en el cálculo",
                "No se pudo calcular la columna.\n\n"
                "Revisa los datos ingresados e inténtalo nuevamente.",
            )
            return False

        QMessageBox.information(
            self.ui.pg_columna,
            "Cálculo terminado",
            "La columna se calculó correctamente.",
        )

        return True