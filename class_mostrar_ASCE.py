import numpy as np
from grafica_base import VentanaGraficaBase
from momento_curvatura_asce import calcular_series_asce
from PySide6.QtCore import QEvent, QSignalBlocker, Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QDialog,
    QHBoxLayout,
    QHeaderView,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)
from ui_mostrar_ASCE import Ui_mostrar_ASCE
from validation_utils2 import (
    ErrorFloatingLabel,
    aplicar_estado_campo,
    corregir_y_normalizar,
    mostrar_mensaje_error_flotante,
    parsear_numero,
)


class VentanaMostrarParametrosASCE(QDialog):
    FILAS = (
        ("Rigidez inicial, Ki (Ton-m²)", "rigidez_asce"),
        ("Momento de fluencia, My (Ton-m)", "m_fluencia_asce"),
        ("Curvatura de fluencia, φy (1/m)", "curv_fluencia_asce"),
        ("Momento máximo, Mmax (Ton-m)", "m_maximo_asce"),
        ("Curvatura máxima, φmax (1/m)", "curv_m_max_asce"),
        ("Momento último, Mu (Ton-m)", "m_ultimo_asce"),
        ("Curvatura última, φu (1/m)", "curv_ultima_asce"),
        ("Ductilidad, μφ (-)", "ductilidad_asce"),
    )
    ANCHO_PARAMETRO = 280
    ANCHO_VALOR = 145
    ALTO_FILA = 30
    ALTO_ENCABEZADO = 30

    def __init__(self, parametros, parent=None):
        super().__init__(parent)

        self._parametros = parametros if isinstance(parametros, dict) else {}
        self.setWindowTitle("Parámetros Característicos")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        self.tabla = QTableWidget(len(self.FILAS), 2, self)
        self.tabla.setHorizontalHeaderLabels(["Parámetro", "ASCE"])
        self._configurar_tabla()
        self._llenar_tabla()

        boton_cerrar = QPushButton("Cerrar", self)
        boton_cerrar.setFixedHeight(28)
        boton_cerrar.clicked.connect(self.accept)

        fila_boton = QHBoxLayout()
        fila_boton.addStretch()
        fila_boton.addWidget(boton_cerrar)

        layout.addWidget(
            self.tabla,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )
        layout.addLayout(fila_boton)

        self.setFixedSize(
            self.tabla.width() + 28,
            self.tabla.height() + boton_cerrar.height() + 38,
        )

    def _configurar_tabla(self):
        tabla = self.tabla
        tabla.verticalHeader().setVisible(False)
        tabla.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        tabla.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        tabla.setAlternatingRowColors(True)
        tabla.setWordWrap(False)
        tabla.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        tabla.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        encabezado = tabla.horizontalHeader()
        encabezado.setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        encabezado.setFixedHeight(self.ALTO_ENCABEZADO)

        tabla.setColumnWidth(0, self.ANCHO_PARAMETRO)
        tabla.setColumnWidth(1, self.ANCHO_VALOR)

        for fila in range(tabla.rowCount()):
            tabla.setRowHeight(fila, self.ALTO_FILA)

        tabla.setFixedSize(
            tabla.frameWidth() * 2 + self.ANCHO_PARAMETRO + self.ANCHO_VALOR,
            tabla.frameWidth() * 2
            + self.ALTO_ENCABEZADO
            + len(self.FILAS) * self.ALTO_FILA,
        )

    def _llenar_tabla(self):
        fuente_negrita = self.font()
        fuente_negrita.setBold(True)

        for fila, (titulo, clave) in enumerate(self.FILAS):
            self.tabla.setItem(
                fila,
                0,
                self._crear_item(titulo, fuente_negrita),
            )
            self.tabla.setItem(
                fila,
                1,
                self._crear_item(self._formatear_valor(clave)),
            )

    def _formatear_valor(self, clave):
        valor = self._parametros.get(clave)
        if valor in (None, ""):
            return "-"

        try:
            return f"{float(valor):.3f}"
        except (TypeError, ValueError):
            return str(valor)

    @staticmethod
    def _crear_item(texto, fuente=None):
        item = QTableWidgetItem(str(texto))
        item.setTextAlignment(
            Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter
        )

        if fuente is not None:
            item.setFont(fuente)

        return item


class VentanaMostrarASCE(VentanaGraficaBase):
    _CLAVES_GRAFICA = {
        "tipo": "_asce_plot_kind",
        "x": "_asce_plot_x",
        "y": "_asce_plot_y",
        "firma": "_asce_mat_signature",
    }
    _K_CORTE_MANUAL = "_asce_corte_manual"
    _K_CORTE_HABILITADO = "_asce_corte_habilitado"
    _K_CHECK_CURVATURA = "_asce_check_curvatura"

    _CAMPOS = (
        "def_max_asce",
        "def_ultima_asce",
        "def_fluencia_asce",
        "axial_columna_asce",
        "long_viga_asce",
        "corte_viga_asce",
    )
    _PARAMETROS = (
        "rigidez_asce",
        "m_fluencia_asce",
        "curv_fluencia_asce",
        "m_maximo_asce",
        "curv_m_max_asce",
        "m_ultimo_asce",
        "curv_ultima_asce",
        "ductilidad_asce",
    )
    _NOMBRES_CAMPOS = {
        "def_max_asce": "deformación máxima",
        "def_ultima_asce": "deformación última",
        "def_fluencia_asce": "deformación de fluencia",
        "axial_columna_asce": "carga axial",
        "long_viga_asce": "longitud",
        "corte_viga_asce": "cortante",
    }
    _CONFIGURACION_SERIES = {
        "rotacion": {
            "etiqueta_x": "Rotación, θ (rad)",
            "leyenda": "Momento–Rotación",
            "color": "magenta",
        },
        "curvatura": {
            "etiqueta_x": "Curvatura, Φ (1/m)",
            "leyenda": "Momento–Curvatura",
            "color": "blue",
        },
    }

    def __init__(
        self,
        seccion_actual,
        parent=None,
        *,
        direccion="",
        datos_hormigon=None,
        datos_acero=None,
        datos_seccion=None,
        datos_asce=None,
    ):
        super().__init__(parent)

        self.ui = Ui_mostrar_ASCE()
        self.ui.setupUi(self)

        self._asce_data = datos_asce if isinstance(datos_asce, dict) else {}
        self._tipo_seccion = str(seccion_actual or "")
        self._direccion = direccion
        self._datos_hormigon = (
            datos_hormigon if isinstance(datos_hormigon, dict) else {}
        )
        self._datos_acero = datos_acero if isinstance(datos_acero, dict) else {}
        self._datos_seccion = datos_seccion if isinstance(datos_seccion, dict) else {}

        self._hidratando = True
        self._grafica_actual = None
        self._corte_habilitado = False
        self._corte_manual = False
        self._valores_campos = {}
        self._parametros_asce = {
            clave: self._asce_data[clave]
            for clave in self._PARAMETROS
            if clave in self._asce_data
        }

        self.error_label = ErrorFloatingLabel(self)
        self.campos_a_validar = [getattr(self.ui, nombre) for nombre in self._CAMPOS]
        self.campos_invalidos = {campo: False for campo in self.campos_a_validar}
        self.mensajes_validacion = {}
        self._clave_por_campo = {
            getattr(self.ui, nombre): nombre for nombre in self._CAMPOS
        }

        self._crear_canvas()
        self._conectar_campos()
        self._conectar_eventos()
        self._cargar_estado_inicial()

    # ------------------------------------------------------------------
    # Inicialización
    # ------------------------------------------------------------------
    def _cargar_estado_inicial(self):
        self._refrescar_datos_materiales()
        self._cargar_datos(self._asce_data)
        self._configurar_check_curvatura()

        if self._firma_guardada_invalida():
            self._borrar_grafica_guardada()

        grafica_restaurada = self._restaurar_grafica()
        if not grafica_restaurada:
            self._limpiar_grafica()

        self._configurar_corte_inicial(grafica_restaurada)
        self._valores_campos = self._leer_campos()
        self._hidratando = False

    def _conectar_campos(self):
        for campo in self.campos_a_validar:
            campo.textEdited.connect(
                lambda _texto, line_edit=campo: self._al_editar_campo(line_edit)
            )
            campo.editingFinished.connect(
                lambda line_edit=campo: self._al_finalizar_edicion(line_edit)
            )
            campo.installEventFilter(self)

    def _conectar_eventos(self):
        self._conectar_eventos_grafica()

        self.ui.btn_calcular_rotacion.clicked.connect(
            lambda: self._calcular_y_mostrar("rotacion")
        )
        self.ui.btn_calcular_curvatura.clicked.connect(
            lambda: self._calcular_y_mostrar("curvatura")
        )
        self.ui.btn_mostrar_parametros_asce.clicked.connect(
            self.mostrar_parametros_asce
        )

    def _configurar_check_curvatura(self):
        estado = bool(
            self._asce_data.get(
                self._K_CHECK_CURVATURA,
                self.ui.checkBox_curvatura.isChecked(),
            )
        )
        self.ui.checkBox_curvatura.setChecked(estado)
        self._habilitar_controles_curvatura(estado)
        self.ui.checkBox_curvatura.stateChanged.connect(self._cambiar_estado_curvatura)

    def _habilitar_controles_curvatura(self, habilitar):
        habilitado = bool(habilitar)

        for control in (
            self.ui.long_viga_asce,
            self.ui.btn_calcular_curvatura,
            self.ui.btn_mostrar_parametros_asce,
        ):
            control.setEnabled(habilitado)

    def _tipo_calculo(self):
        return "Columna" if self._tipo_seccion.strip().lower() == "columna" else "Viga"

    # ------------------------------------------------------------------
    # Gráfica
    # ------------------------------------------------------------------
    def _crear_canvas(self):
        self._crear_canvas_grafica(
            self.ui.layout_cuadricula_ASCE,
            "lbl_coordenadas_asce",
        )
    def _configurar_ejes(self, etiqueta_x=""):
        self._reiniciar_grafica()
        self._configurar_ejes_grafica(
            etiqueta_x,
            "Momento, M (Ton-m)",
            x_cientifico=True,
            x_limites_potencia=(-3, -3),
            max_divisiones=6,
        )

    def _dibujar_serie(self, x, y, tipo):
        if self._cerrando:
            return

        x, y = self.normalizar_xy(x, y)
        configuracion = self._CONFIGURACION_SERIES[tipo]
        self._configurar_ejes(configuracion["etiqueta_x"])

        if x.size:
            puntos = np.column_stack((x, y))
            self._grupos_reales.append(puntos)
            self.ax.plot(
                x,
                y,
                linewidth=1.0,
                color=configuracion["color"],
                label=configuracion["leyenda"],
                zorder=6,
            )
            self._crear_leyenda_grafica()

        self._fijar_limites_grafica(self._grupos_reales)
        self.limpiar_coordenadas()
        self.canvas.draw_idle()

    def _limpiar_grafica(self, etiqueta_x=""):
        self._configurar_ejes(etiqueta_x)
        self._fijar_limites_grafica(())
        self.limpiar_coordenadas()
        self.canvas.draw_idle()

    def _texto_coordenadas(self, x, y):
        if self._grafica_actual == "rotacion":
            return f"θ = {x:.5f} rad     M = {y:.2f} Ton-m"

        return f"Φ = {x:.5f} 1/m     M = {y:.2f} Ton-m"

    # ------------------------------------------------------------------
    # Edición y validación
    # ------------------------------------------------------------------
    def eventFilter(self, objeto, event):
        if objeto in self.campos_a_validar:
            if event.type() == QEvent.FocusIn:
                self.error_label.hide()
            elif event.type() == QEvent.Enter and self.campos_invalidos.get(
                objeto, False
            ):
                self._mostrar_error(
                    objeto,
                    self.mensajes_validacion.get(objeto, "Formato incorrecto"),
                )
            elif event.type() == QEvent.Leave:
                self.error_label.hide()

        return super().eventFilter(objeto, event)

    def _al_editar_campo(self, line_edit):
        if self._hidratando or not self._campo_habilitado(line_edit):
            return

        clave = self._clave_por_campo[line_edit]
        if clave == "corte_viga_asce":
            self._actualizar_corte_manual()

        self._validar_campo(line_edit)
        valor = line_edit.text().strip()
        if valor == self._valores_campos.get(clave, ""):
            return

        self._actualizar_asce_data()
        self._invalidar_grafica()

    def _al_finalizar_edicion(self, line_edit):
        if self._hidratando or not self._campo_habilitado(line_edit):
            return

        clave = self._clave_por_campo[line_edit]
        valor = line_edit.text().strip()
        if valor == self._valores_campos.get(clave, valor):
            self._validar_campo(line_edit)
            return

        with QSignalBlocker(line_edit):
            corregir_y_normalizar(line_edit)

        if clave == "corte_viga_asce":
            self._actualizar_corte_manual()

        self._validar_campo(line_edit)
        self._actualizar_asce_data()
        self._valores_campos[clave] = line_edit.text().strip()

    def _invalidar_grafica(self):
        etiqueta_x = ""
        if self._grafica_actual in self._CONFIGURACION_SERIES:
            etiqueta_x = self._CONFIGURACION_SERIES[self._grafica_actual]["etiqueta_x"]
            self._grafica_actual = None
            self._limpiar_grafica(etiqueta_x)
        self._borrar_grafica_guardada()

    def _campo_habilitado(self, line_edit):
        if not line_edit.isEnabled() or not line_edit.isVisible():
            return False

        clave = self._clave_por_campo.get(line_edit)
        if clave == "axial_columna_asce":
            return self._tipo_calculo() == "Columna"
        if clave == "corte_viga_asce":
            return self._corte_habilitado
        return True

    def _validar_campo(self, line_edit, mostrar_error=False):
        if not self._campo_habilitado(line_edit):
            self._limpiar_error(line_edit)
            return True

        texto = line_edit.text().strip()
        valor = parsear_numero(texto)
        valido = bool(texto) and valor is not None and valor > 0

        if valido:
            self._limpiar_error(line_edit)
            return True

        clave = self._clave_por_campo.get(line_edit, "")
        nombre = self._NOMBRES_CAMPOS.get(clave, "campo")
        if not texto:
            mensaje = "El campo no puede estar vacío."
        elif valor is None:
            mensaje = f"El valor de {nombre} debe ser numérico."
        else:
            mensaje = f"El valor de {nombre} no puede ser cero ni menor que cero."

        self.campos_invalidos[line_edit] = True
        self.mensajes_validacion[line_edit] = mensaje
        aplicar_estado_campo(line_edit, True)
        if mostrar_error:
            self._mostrar_error(line_edit, mensaje)
        return False

    def _limpiar_error(self, line_edit):
        aplicar_estado_campo(line_edit, False)
        self.campos_invalidos[line_edit] = False
        self.mensajes_validacion.pop(line_edit, None)

        if (
            self.error_label.isVisible()
            and getattr(self.error_label, "campo_actual", None) == line_edit
        ):
            self.error_label.hide()
            self.error_label.campo_actual = None

    def validar_campos(self):
        primer_error = None
        for campo in self.campos_a_validar:
            if not self._validar_campo(campo):
                primer_error = primer_error or campo

        if primer_error is None:
            return True

        self._mostrar_error(
            primer_error,
            self.mensajes_validacion.get(primer_error, "Formato incorrecto"),
        )
        primer_error.setFocus()
        return False

    def _mostrar_error(self, line_edit, mensaje):
        self.error_label.setText(mensaje)
        mostrar_mensaje_error_flotante(line_edit, self.error_label)

    # ------------------------------------------------------------------
    # Cálculo y parámetros
    # ------------------------------------------------------------------
    def _calcular_series(self):
        self._actualizar_asce_data()
        datos_asce = {clave: self._asce_data.get(clave, "") for clave in self._CAMPOS}
        if not self._corte_usuario_activo():
            datos_asce["corte_viga_asce"] = ""

        try:
            return calcular_series_asce(
                self._tipo_calculo(),
                self._texto_direccion(),
                self._datos_hormigon,
                self._datos_acero,
                self._datos_seccion,
                datos_asce,
            )
        except Exception as error:
            QMessageBox.warning(self, "ASCE", f"Error de cálculo: {error}")
            return None

    def _calcular_y_mostrar(self, tipo):
        if not self.validar_campos():
            return

        series = self._calcular_series()
        if not series or tipo not in series:
            return

        self._guardar_parametros(series.get("parametros", {}))
        self._actualizar_asce_data()

        x, y = series[tipo]
        self._grafica_actual = tipo
        self._dibujar_serie(x, y, tipo)
        self._guardar_grafica(tipo, x, y)

    def mostrar_parametros_asce(self):
        if not any(valor not in (None, "") for valor in self._parametros_asce.values()):
            QMessageBox.information(
                self,
                "Parámetros Característicos",
                "No hay parámetros calculados para mostrar.",
            )
            return

        VentanaMostrarParametrosASCE(self._parametros_asce, parent=self).exec()

    def _guardar_parametros(self, parametros):
        if not isinstance(parametros, dict):
            return

        for clave in self._PARAMETROS:
            if clave in parametros:
                self._parametros_asce[clave] = parametros[clave]
                self._asce_data[clave] = parametros[clave]

        valor_corte = self._valor_corte_calculado(parametros)
        if valor_corte is not None:
            self._set_corte_programatico(valor_corte)
            self._habilitar_corte(True)
            self._asce_data[self._K_CORTE_MANUAL] = self._corte_manual

    def _texto_direccion(self):
        try:
            return self._direccion.currentText().strip()
        except (AttributeError, TypeError):
            return str(self._direccion or "").strip()

    # ------------------------------------------------------------------
    # Datos y persistencia
    # ------------------------------------------------------------------
    def _leer_campos(self):
        return {clave: getattr(self.ui, clave).text().strip() for clave in self._CAMPOS}

    def _cargar_datos(self, datos):
        if not isinstance(datos, dict):
            return

        for clave in self._CAMPOS:
            getattr(self.ui, clave).setText(str(datos.get(clave, "")))

    def _actualizar_asce_data(self):
        self._asce_data.update(self._leer_campos())
        self._asce_data.update(self._parametros_asce)
        self._asce_data[self._K_CHECK_CURVATURA] = bool(
            self.ui.checkBox_curvatura.isChecked()
        )

    def _refrescar_datos_materiales(self):
        self._asce_data["def_max_asce"] = str(
            self._datos_hormigon.get(
                "def_max_sin_confinar",
                self._asce_data.get("def_max_asce", ""),
            )
        )
        self._asce_data["def_ultima_asce"] = str(
            self._datos_hormigon.get(
                "def_ultima_sin_confinar",
                self._asce_data.get("def_ultima_asce", ""),
            )
        )
        self._asce_data["def_fluencia_asce"] = str(
            self._datos_acero.get(
                "def_fluencia_acero",
                self._asce_data.get("def_fluencia_asce", ""),
            )
        )
        self._asce_data["axial_columna_asce"] = (
            str(
                self._datos_seccion.get(
                    "columna_carga_axial",
                    self._asce_data.get("axial_columna_asce", ""),
                )
            )
            if self._tipo_calculo() == "Columna"
            else "0"
        )

    def _firma_materiales(self):
        return tuple(
            str(self._asce_data.get(clave, ""))
            for clave in (
                "def_max_asce",
                "def_ultima_asce",
                "def_fluencia_asce",
                "axial_columna_asce",
            )
        )

    def _firma_guardada_invalida(self):
        firma = self._asce_data.get(self._CLAVES_GRAFICA["firma"])
        if firma is None:
            return False
        try:
            firma = tuple(str(valor) for valor in firma)
        except TypeError:
            return True
        return firma != self._firma_materiales()

    def _guardar_grafica(self, tipo, x, y):
        self._asce_data.update(
            {
                self._CLAVES_GRAFICA["tipo"]: tipo,
                self._CLAVES_GRAFICA["x"]: list(map(float, x)),
                self._CLAVES_GRAFICA["y"]: list(map(float, y)),
                self._CLAVES_GRAFICA["firma"]: self._firma_materiales(),
            }
        )

    def _borrar_grafica_guardada(self):
        for clave in ("tipo", "x", "y"):
            self._asce_data[self._CLAVES_GRAFICA[clave]] = None

    def _restaurar_grafica(self):
        tipo = self._asce_data.get(self._CLAVES_GRAFICA["tipo"])
        if tipo not in self._CONFIGURACION_SERIES:
            return False

        x, y = self.normalizar_xy(
            self._asce_data.get(self._CLAVES_GRAFICA["x"]),
            self._asce_data.get(self._CLAVES_GRAFICA["y"]),
        )
        if x.size <= 1:
            return False

        self._grafica_actual = tipo
        self._dibujar_serie(x, y, tipo)
        return True

    # ------------------------------------------------------------------
    # Cortante y check de curvatura
    # ------------------------------------------------------------------
    def _habilitar_corte(self, habilitar):
        self._corte_habilitado = bool(habilitar)
        self._asce_data[self._K_CORTE_HABILITADO] = self._corte_habilitado
        self.ui.corte_viga_asce.setEnabled(self._corte_habilitado)
        self.ui.corte_viga_asce.setReadOnly(not self._corte_habilitado)

    def _set_corte_programatico(self, valor):
        line_edit = self.ui.corte_viga_asce
        with QSignalBlocker(line_edit):
            try:
                texto = "" if valor is None else f"{float(valor):.3f}"
            except (TypeError, ValueError):
                texto = str(valor)
            line_edit.setText(texto)

        self._asce_data["corte_viga_asce"] = texto
        self._valores_campos["corte_viga_asce"] = texto

    def _configurar_corte_inicial(self, grafica_restaurada):
        texto = str(self._asce_data.get("corte_viga_asce", "")).strip()
        habilitado = bool(self._asce_data.get(self._K_CORTE_HABILITADO, False))
        manual = bool(self._asce_data.get(self._K_CORTE_MANUAL, False)) and bool(texto)

        if grafica_restaurada or habilitado or manual:
            self._corte_manual = manual
            self._asce_data[self._K_CORTE_MANUAL] = manual
            self._habilitar_corte(True)
            return

        self._corte_manual = False
        self._asce_data[self._K_CORTE_MANUAL] = False
        self._habilitar_corte(False)
        self._set_corte_programatico("")

    def _actualizar_corte_manual(self):
        self._corte_manual = self._corte_habilitado and bool(
            self.ui.corte_viga_asce.text().strip()
        )
        self._asce_data[self._K_CORTE_MANUAL] = self._corte_manual

    def _corte_usuario_activo(self):
        return (
            self._corte_habilitado
            and self._corte_manual
            and bool(self.ui.corte_viga_asce.text().strip())
        )

    def _valor_corte_calculado(self, parametros):
        if not isinstance(parametros, dict):
            return None

        if self._corte_usuario_activo():
            claves = ("corte_viga_asce_usado", "corte_columna_asce_usado")
        else:
            claves = (
                "corte_viga_asce_calculado",
                "corte_columna_asce_calculado",
                "corte_viga_asce_usado",
                "corte_columna_asce_usado",
            )

        return next(
            (parametros[clave] for clave in claves if clave in parametros), None
        )

    def _cambiar_estado_curvatura(self, _estado):
        habilitado = self.ui.checkBox_curvatura.isChecked()
        self._habilitar_controles_curvatura(habilitado)
        self._actualizar_asce_data()
