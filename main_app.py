import json
import re
import sys
from pathlib import Path

import numpy as np
from class_curvas_materiales import CurvasMateriales
from class_definir_fibras import VentanaDefinirFibras
from class_exportar_reporte import VentanaExportarReporte
from class_material_acero import VentanaMaterialAcero
from class_material_hormigon import VentanaMaterialHormigon
from class_mostrar_ASCE import VentanaMostrarASCE
from class_mostrar_DI import VentanaMostrarDI
from class_mostrar_MC import VentanaMostrarMC
from class_mostrar_seccion import class_mostrar_seccion
from class_parametros_analisis import VentanaParametrosAnalisis
from diagrama_interaccion import calcular_series_di
from momento_curvatura import calcular_series_mc
from PySide6.QtCore import Slot
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QFileDialog,
    QLineEdit,
    QMainWindow,
    QMessageBox,
)
from seccion_columna_controller import SeccionColumnaController
from seccion_viga_controller import SeccionVigaController
from ui_ayuda import Ui_ayuda
from ui_ventana_principal import Ui_ventana_principal


# -----------------------------------------------------------------------------
# Ventanas auxiliares
# -----------------------------------------------------------------------------
class VentanaAyuda(QDialog):
    def __init__(self):
        super().__init__()
        self.ui = Ui_ayuda()
        self.ui.setupUi(self)
        self.setFixedSize(self.size())


# -----------------------------------------------------------------------------
# Ventana principal
# -----------------------------------------------------------------------------
class VentanaPrincipal(QMainWindow):
    def _ruta_icono(self, nombre_archivo):
        return Path(__file__).resolve().parent / "New folder" / nombre_archivo

    def _icono(self, nombre_archivo):
        ruta = self._ruta_icono(nombre_archivo)

        if ruta.exists():
            return QIcon(str(ruta))

        for nombre_fallback in (
            "pdf.png",
            "exportar_reporte.png",
            "calcular.png",
            "guardar.png",
        ):
            ruta_fallback = self._ruta_icono(nombre_fallback)

            if ruta_fallback.exists():
                return QIcon(str(ruta_fallback))

        return QIcon()

    def _configurar_iconos_acciones_archivo(self):
        """Aplica iconos a las acciones del menú Archivo."""
        acciones = {
            "actionAbrir": "abrir.png",
            "actionGuardar": "guardar.png",
            "actionGuardar_como": "guardarcomo.png",
        }

        for nombre_accion, nombre_icono in acciones.items():
            accion = getattr(self.ui, nombre_accion, None)

            if accion is None:
                continue

            accion.setIcon(self._icono(nombre_icono))
            accion.setIconVisibleInMenu(True)

    def _mensaje_archivo(self, titulo, mensaje, icono_archivo, icono_mensaje):
        msg = QMessageBox(self)
        msg.setWindowTitle(titulo)
        msg.setText(mensaje)
        msg.setIcon(icono_mensaje)
        msg.setWindowIcon(self._icono(icono_archivo))
        msg.setStandardButtons(QMessageBox.Ok)
        return msg.exec()

    def _mostrar_advertencia(self, titulo, mensaje, icono_archivo="calcular.png"):
        msg = QMessageBox(self)
        msg.setWindowTitle(titulo)
        msg.setText(mensaje)
        msg.setIcon(QMessageBox.Warning)
        msg.setWindowIcon(self._icono(icono_archivo))
        msg.setStandardButtons(QMessageBox.Ok)
        return msg.exec()

    def _ensure_data_store(self):
        if not hasattr(self, "_data") or not isinstance(self._data, dict):
            self._data = {}

    def _get_data(self, key, default=None):
        self._ensure_data_store()
        return self._data.get(key, default)

    def _set_data(self, key, value):
        self._ensure_data_store()
        self._data[key] = value

    @property
    def estado_proyecto_data(self):
        """Devuelve el estado central actual en memoria."""
        self._ensure_data_store()
        return self._data

    @estado_proyecto_data.setter
    def estado_proyecto_data(self, value):
        # Mantiene compatibilidad si alguna parte antigua asigna este atributo.
        self._data = value if isinstance(value, dict) else {}

    @property
    def seleccion_data(self):
        return self._get_data("seleccion_data", {})

    @seleccion_data.setter
    def seleccion_data(self, value):
        self._set_data("seleccion_data", value if isinstance(value, dict) else {})

    @property
    def proyecto_data(self):
        return self._get_data("proyecto_data", {})

    @proyecto_data.setter
    def proyecto_data(self, value):
        self._set_data("proyecto_data", value if isinstance(value, dict) else {})

    @property
    def material_hormigon_data(self):
        return self._get_data("material_hormigon_data", {})

    @material_hormigon_data.setter
    def material_hormigon_data(self, value):
        self._set_data(
            "material_hormigon_data", value if isinstance(value, dict) else {}
        )

    @property
    def material_acero_data(self):
        return self._get_data("material_acero_data", {})

    @material_acero_data.setter
    def material_acero_data(self, value):
        self._set_data("material_acero_data", value if isinstance(value, dict) else {})

    @property
    def seccion_columna_data(self):
        return self._get_data("seccion_columna_data", {})

    @seccion_columna_data.setter
    def seccion_columna_data(self, value):
        self._set_data("seccion_columna_data", value if isinstance(value, dict) else {})

    @property
    def seccion_viga_data(self):
        return self._get_data("seccion_viga_data", {})

    @seccion_viga_data.setter
    def seccion_viga_data(self, value):
        self._set_data("seccion_viga_data", value if isinstance(value, dict) else {})

    @property
    def capas_fibras_data(self):
        return self._get_data("capas_fibras_data", {})

    @capas_fibras_data.setter
    def capas_fibras_data(self, value):
        self._set_data("capas_fibras_data", value if isinstance(value, dict) else {})

    @property
    def parametros_analisis_data(self):
        return self._get_data("parametros_analisis_data", {})

    @parametros_analisis_data.setter
    def parametros_analisis_data(self, value):
        self._set_data(
            "parametros_analisis_data",
            value if isinstance(value, dict) else {},
        )

    @property
    def asce_data(self):
        return self._get_data("asce_data", {})

    @asce_data.setter
    def asce_data(self, value):
        self._set_data("asce_data", value if isinstance(value, dict) else {})

    @property
    def resultados_analisis_data(self):
        return self._get_data("resultados_analisis_data", None)

    @resultados_analisis_data.setter
    def resultados_analisis_data(self, value):
        self._set_data("resultados_analisis_data", value)

    def _get_resultado(self, key, default=None):
        resultados = self.resultados_analisis_data

        if not isinstance(resultados, dict):
            return default

        return resultados.get(key, default)

    def _set_resultado(self, key, value):
        res = self.resultados_analisis_data
        if not isinstance(res, dict):
            res = {}
            self.resultados_analisis_data = res
        res[key] = value

    @property
    def mc_series(self):
        return self._get_resultado("mc_series", {}) or {}

    @mc_series.setter
    def mc_series(self, value):
        self._set_resultado("mc_series", value if isinstance(value, dict) else {})

    @property
    def mc_parametros(self):
        return self._get_resultado("mc_parametros", {}) or {}

    @mc_parametros.setter
    def mc_parametros(self, value):
        self._set_resultado("mc_parametros", value if isinstance(value, dict) else {})

    @property
    def di_series(self):
        return self._get_resultado("di_series", {}) or {}

    @di_series.setter
    def di_series(self, value):
        self._set_resultado("di_series", value if isinstance(value, dict) else {})

    def _json_safe(self, valor):
        if isinstance(valor, np.ndarray):
            return valor.tolist()

        if isinstance(valor, np.generic):
            return valor.item()

        if isinstance(valor, dict):
            return {k: self._json_safe(v) for k, v in valor.items()}

        if isinstance(valor, (list, tuple)):
            return [self._json_safe(v) for v in valor]

        return valor

    def invalidar_resultados(self):
        """
        Limpia los resultados cuando cambia algún dato de entrada

        """
        self.resultados_analisis_data = None

    def actualizar_estado_proyecto(
        self,
        marcar_dirty=True,
        invalidar_resultados=False,
    ):

        if invalidar_resultados:
            self.invalidar_resultados()

        tipo_seccion = self.ui.seccion_analisis.currentText()
        direccion = self.ui.direccion_analisis.currentText()

        self.seleccion_data = {
            "tipo_seccion": tipo_seccion,
            "direccion_analisis": direccion,
        }

        if marcar_dirty:
            self._mark_dirty()

        return self.estado_proyecto_data

    def guardar_resultados_analisis(self, resultados, tipo_seccion, eje):
        """
        Guarda los resultados calculados en una estructura central.

        """
        self.resultados_analisis_data = {
            "tipo_seccion": tipo_seccion,
            "eje": eje,
            "mc_series": resultados.get("mc_series", {}),
            "mc_parametros": resultados.get("mc_parametros", {}),
            "di_series": resultados.get("di_series", {}),
        }

        self.actualizar_estado_proyecto(marcar_dirty=True, invalidar_resultados=False)

    def abrir_exportar_reporte(self):
        if not self.mc_series:
            self._mensaje_archivo(
                "Sin resultados",
                "Primero debes realizar el análisis antes de exportar el reporte.",
                "pdf.png",
                QMessageBox.Warning,
            )
            return

        ventana = VentanaExportarReporte(main_window=self, parent=self)
        ventana.exec()

    def __init__(self):
        super().__init__()

        self.ui = Ui_ventana_principal()
        self.ui.setupUi(self)
        self.ui._owner = self

        self._inicializar_estado_archivo()
        self._set_default_data()
        self._configurar_iconos_acciones_archivo()

        self.setWindowIcon(self._icono("icono_programa.png"))

        self.ventana_ayuda = VentanaAyuda()
        self.seccion_columna_controller = None
        self.seccion_viga_controller = None
        self._visor_seccion = None

        self._inicializar_interfaz()
        self._conectar_senales()

        self.showMaximized()
        self.mostrar_columna()

    def _inicializar_estado_archivo(self):
        self._project_path = None
        self._is_dirty = False
        self._app_title = "MocaPy"
        self._update_window_title()

    def _inicializar_interfaz(self):
        self.actualizar_estado_proyecto(
            marcar_dirty=False,
            invalidar_resultados=False,
        )
        self.actualizar_lineedit_materiales()
        self.conectar_lineedits_proyecto()
        self.actualizar_direccion()

    def _conectar_accion(self, nombre_accion, slot):
        accion = getattr(self.ui, nombre_accion, None)

        if accion is not None:
            accion.triggered.connect(slot)

    def _conectar_senales(self):
        self.ui.seccion_analisis.currentIndexChanged.connect(self.actualizar_direccion)
        self.ui.seccion_analisis.currentTextChanged.connect(
            self.cambiar_pagina_analisis
        )
        self.ui.seccion_analisis.currentTextChanged.connect(
            self.invalidar_resultados_y_apagar_fibras
        )
        self.ui.direccion_analisis.currentTextChanged.connect(
            self.invalidar_resultados_y_apagar_fibras
        )
        self.ui.actionCapas_de_Fibras_2.toggled.connect(self.mostrar_fibras)

        self._conectar_accion("actionHormig_n_2", self.abrir_material_hormigon)
        self._conectar_accion("actionAcero_2", self.abrir_material_acero)
        self._conectar_accion("actionDocumentaci_n", self.abrir_documentacion)
        self._conectar_accion("actionDiagrama_ASCE", self.abrir_definir_asce)
        self._conectar_accion("actionCapas_de_Fibras", self.abrir_definir_fibras)
        self._conectar_accion("actionDiagrama_de_iteracion", self.abrir_mostrar_di)
        self._conectar_accion("actionDiagrama_M_C", self.abrir_mostrar_mc)
        self._conectar_accion("actionProyecto", self.mostrar_proyecto)
        self._conectar_accion("actionSeccion", self.mostrar_seccion)
        self._conectar_accion("actionNuevo", self.menu_nuevo)
        self._conectar_accion("actionAbrir", self.menu_abrir)
        self._conectar_accion("actionGuardar", self.menu_guardar)
        self._conectar_accion("actionGuardar_como", self.menu_guardar_como)
        self._conectar_accion("actionSalir", self.menu_salir)
        self._conectar_accion("actionExportar_PDF", self.abrir_exportar_reporte)
        self._conectar_accion(
            "actionParametros_Analisis", self.abrir_parametros_analisis
        )

    # ---------------- Utilidades de estado/archivo ----------------
    def _set_default_data(self):
        """
        Inicializa los diccionarios de datos por defecto

        """
        self._data = {
            "seleccion_data": {
                "tipo_seccion": "Columna",
                "direccion_analisis": "Dirección X",
            },
            "material_hormigon_data": {
                "nombre_hormigon": "f'c 210",
                "esfuerzo_fc": "210",
                "modulo_Ec": "218819.788",
                "def_max_sin_confinar": "0.002",
                "def_ultima_sin_confinar": "0.0038",
                "def_ultima_confinada": "0.03815",
                "def_ultima_confinada_lim": "0.05",
            },
            "material_acero_data": {
                "nombre_acero": "fy 4200",
                "esfuerzo_fy": "4200",
                "modulo_Es": "2000000",
                "esfuerzo_ultimo_acero": "7457",
                "def_fluencia_acero": "0.0021",
                "def_inicio_endurecimiento": "0.0139",
                "def_ultima_acero": "0.09",
            },
            "seccion_columna_data": {
                "tipo": "Columna",
                "columna_base": "40",
                "columna_altura": "50",
                "columna_varillas_x": "5",
                "columna_varillas_y": "5",
                "columna_diametro_borde": "12",
                "columna_diametro_esquina": "16",
                "columna_diametro_estribo": "10",
                "columna_recubrimiento": "4",
                "columna_ramales_x": "4",
                "columna_ramales_y": "4",
                "columna_espaciamiento_estribo": "10",
                "columna_carga_axial": "3000",
            },
            "seccion_viga_data": {
                "tipo": "Viga",
                "viga_base": "30",
                "viga_altura": "50",
                "viga_recubrimiento": "3",
                "viga_varillas_inferiores": "4",
                "viga_diametro_inferior": "18",
                "viga_varillas_superiores": "2",
                "viga_diametro_superior": "14",
                "viga_diametro_estribo": "10",
                "viga_espaciamiento_estribo": "10",
            },
            "proyecto_data": {
                "proyecto_nombre": "Nombre Proyecto",
                "proyecto_ingeniero": "Luis Flor",
                "proyecto_seccion": "C40X40",
            },
            "capas_fibras_data": {
                "fibras_x": "10",
                "fibras_y": "10",
                "confinado": True,
            },
            "asce_data": {
                "long_viga_asce": "6",
                "corte_viga_asce": "",
                "_asce_corte_manual": False,
                "_asce_corte_habilitado": False,
                "def_max_asce": "",
                "def_ultima_asce": "",
                "def_fluencia_asce": "",
                "axial_columna_asce": "",
            },
            "resultados_analisis_data": {
                "modelo_hormigon": "Hognestad",
                "modelo_acero": "Park",
            },
            "parametros_analisis_data": {
                "num_puntos_ed": "100",
                "num_puntos_di": "100",
                "num_puntos_mc": "100",
                "curvatura_max_modo": "auto",
                "curvatura_max_manual": "",
            },
        }

    def _wire_asce_dirty_signals(self, dlg):
        def conectar(signal):
            try:
                signal.connect(self._mark_dirty)
            except (TypeError, RuntimeError):
                pass

        for nombre in (
            "def_max_asce",
            "def_ultima_asce",
            "def_fluencia_asce",
            "axial_columna_asce",
            "long_viga_asce",
            "corte_viga_asce",
        ):
            line_edit = getattr(dlg.ui, nombre, None)

            if line_edit is not None:
                conectar(line_edit.textEdited)

        check_curvatura = getattr(dlg.ui, "checkBox_curvatura", None)

        if check_curvatura is not None:
            conectar(check_curvatura.stateChanged)

        for nombre in ("btn_calcular_rotacion", "btn_calcular_curvatura"):
            boton = getattr(dlg.ui, nombre, None)

            if boton is not None:
                conectar(boton.clicked)

    def _wire_dirty_lineedits(self, parent):
        """Conecta los QLineEdit del contenedor con el control de cambios."""
        for line_edit in parent.findChildren(QLineEdit):
            line_edit.textEdited.connect(self._mark_dirty)

    def _mark_dirty(self, *args, **kwargs):
        if not self._is_dirty:
            self._is_dirty = True
            self._update_window_title()

    def _clear_dirty(self):
        self._is_dirty = False
        self._update_window_title()

    def _update_window_title(self):
        self.setWindowTitle(self._app_title)

    def _invalidar_asce_persistencia(self):
        datos_asce = self.asce_data

        if not isinstance(datos_asce, dict):
            return

        for clave in (
            "_asce_plot_kind",
            "_asce_plot_x",
            "_asce_plot_y",
            "_asce_plot_xlabel",
            "_asce_plot_ylabel",
            "_asce_mat_signature",
        ):
            if clave in datos_asce:
                datos_asce[clave] = None

    @staticmethod
    def _limpiar_texto_nombre(texto):
        texto = str(texto or "")
        texto = texto.replace("\r", " ").replace("\n", " ").replace("\t", " ")
        return texto.strip()

    @staticmethod
    def _nombre_archivo_seguro(texto, default="Proyecto_MC"):
        nombre = str(texto or "").strip()
        nombre = re.sub(r"[\x00-\x1f\x7f]", " ", nombre)
        nombre = re.sub(r'[<>:"/\\|?*]+', "_", nombre)
        nombre = re.sub(r"\s+", " ", nombre).strip(" ._")

        if not nombre:
            nombre = default

        reservados = {
            "CON",
            "PRN",
            "AUX",
            "NUL",
            "COM1",
            "COM2",
            "COM3",
            "COM4",
            "COM5",
            "COM6",
            "COM7",
            "COM8",
            "COM9",
            "LPT1",
            "LPT2",
            "LPT3",
            "LPT4",
            "LPT5",
            "LPT6",
            "LPT7",
            "LPT8",
            "LPT9",
        }

        if nombre.upper() in reservados:
            nombre = f"{nombre}_"

        return nombre

    def _sincronizar_proyecto_desde_ui(self):
        """Único punto de escritura para los datos del proyecto."""
        self.proyecto_data = {
            "proyecto_nombre": self._limpiar_texto_nombre(
                self.ui.proyecto_nombre.text()
            ),
            "proyecto_ingeniero": self._limpiar_texto_nombre(
                self.ui.proyecto_ingeniero.text()
            ),
            "proyecto_seccion": self._limpiar_texto_nombre(
                self.ui.proyecto_seccion.text()
            ),
        }

    def _actualizar_alias_nombre_seccion(self):
        texto = str(self.proyecto_data.get("proyecto_seccion", ""))
        principal = getattr(self.ui, "proyecto_seccion", None)

        for nombre in ("disenar_columna_nombre", "disenar_viga_nombre"):
            widget = getattr(self.ui, nombre, None)

            if widget is None or widget is principal:
                continue

            if hasattr(widget, "text") and hasattr(widget, "setText"):
                if widget.text() != texto:
                    widget.setText(texto)

    def _leer_columna_desde_ui(self):
        return {
            "tipo": "Columna",
            "columna_base": self._texto_ui(self.ui.columna_base),
            "columna_altura": self._texto_ui(self.ui.columna_altura),
            "columna_varillas_x": self._texto_ui(self.ui.columna_varillas_x),
            "columna_varillas_y": self._texto_ui(self.ui.columna_varillas_y),
            "columna_diametro_borde": self._texto_ui(self.ui.columna_diametro_borde),
            "columna_diametro_esquina": self._texto_ui(
                self.ui.columna_diametro_esquina
            ),
            "columna_diametro_estribo": self._texto_ui(
                self.ui.columna_diametro_estribo
            ),
            "columna_recubrimiento": self._texto_ui(self.ui.columna_recubrimiento),
            "columna_ramales_x": self._texto_ui(self.ui.columna_ramales_x),
            "columna_ramales_y": self._texto_ui(self.ui.columna_ramales_y),
            "columna_espaciamiento_estribo": self._texto_ui(
                self.ui.columna_espaciamiento_estribo
            ),
            "columna_carga_axial": self._texto_ui(self.ui.columna_carga_axial),
        }

    def _leer_viga_desde_ui(self):
        return {
            "tipo": "Viga",
            "viga_base": self._texto_ui(self.ui.viga_base),
            "viga_altura": self._texto_ui(self.ui.viga_altura),
            "viga_recubrimiento": self._texto_ui(self.ui.viga_recubrimiento),
            "viga_varillas_inferiores": self._texto_ui(
                self.ui.viga_varillas_inferiores
            ),
            "viga_diametro_inferior": self._texto_ui(self.ui.viga_diametro_inferior),
            "viga_varillas_superiores": self._texto_ui(
                self.ui.viga_varillas_superiores
            ),
            "viga_diametro_superior": self._texto_ui(self.ui.viga_diametro_superior),
            "viga_diametro_estribo": self._texto_ui(self.ui.viga_diametro_estribo),
            "viga_espaciamiento_estribo": self._texto_ui(
                self.ui.viga_espaciamiento_estribo
            ),
        }

    def _guardar_datos_seccion(
        self,
        tipo,
        datos=None,
        desde_ui=False,
        redibujar=True,
        invalidar=True,
    ):
        """
        Único punto de escritura para los datos de sección.

        """
        tipo = str(tipo or "").strip().lower()

        if tipo == "columna":
            datos_finales = (
                self._leer_columna_desde_ui()
                if desde_ui or datos is None
                else dict(datos)
            )
            datos_finales["tipo"] = "Columna"
            self.seccion_columna_data = datos_finales

            if (
                redibujar
                and self.ui.seccion_analisis.currentText().strip().lower() == "columna"
            ):
                self.mostrar_grafico_seccion()
                self.propiedades_columna()

        elif tipo == "viga":
            datos_finales = (
                self._leer_viga_desde_ui() if desde_ui or datos is None else dict(datos)
            )
            datos_finales["tipo"] = "Viga"
            self.seccion_viga_data = datos_finales

            if (
                redibujar
                and self.ui.seccion_analisis.currentText().strip().lower() == "viga"
            ):
                self.mostrar_grafico_seccion()
                self.propiedades_viga()

        else:
            return {}

        if invalidar:
            self.invalidar_resultados_y_apagar_fibras()
            self._invalidar_asce_persistencia()

        return datos_finales

    def _sincronizar_estado_desde_ui(self):
        """
        Copia al estado central todo lo visible en la UI antes de guardar.

        """
        self._sincronizar_proyecto_desde_ui()
        self._guardar_datos_seccion(
            "columna",
            desde_ui=True,
            redibujar=False,
            invalidar=False,
        )
        self._guardar_datos_seccion(
            "viga",
            desde_ui=True,
            redibujar=False,
            invalidar=False,
        )
        self.actualizar_estado_proyecto(
            marcar_dirty=False,
            invalidar_resultados=False,
        )

    def _project_to_dict(self):
        """
        Empaqueta en JSON el estado completo del proyecto.

        """
        self._sincronizar_estado_desde_ui()

        payload = {
            key: self.estado_proyecto_data.get(key)
            for key in (
                "seleccion_data",
                "proyecto_data",
                "material_hormigon_data",
                "material_acero_data",
                "seccion_columna_data",
                "seccion_viga_data",
                "capas_fibras_data",
                "parametros_analisis_data",
                "asce_data",
                "resultados_analisis_data",
            )
        }

        return self._json_safe(payload)

    def _apply_project_dict(self, payload: dict):
        """
        Carga los datos del proyecto desde un archivo .mcproj.

        """
        # Primero cargamos defaults para no perder claves nuevas.
        self._set_default_data()

        def getd(obj, key, default):
            return obj.get(key, default) if isinstance(obj, dict) else default

        # Datos principales
        for key in (
            "proyecto_data",
            "material_hormigon_data",
            "material_acero_data",
            "seccion_columna_data",
            "seccion_viga_data",
            "capas_fibras_data",
            "parametros_analisis_data",
            "asce_data",
        ):
            self._data[key] = getd(payload, key, self._data[key])

        self.material_hormigon_data.setdefault("def_ultima_confinada_lim", "0.05")

        self.parametros_analisis_data = self._normalizar_parametros_analisis_data(
            self.parametros_analisis_data
        )

        self.capas_fibras_data.setdefault("confinado", False)

        # Cargar selección de sección y dirección
        seleccion_data = payload.get("seleccion_data", {})

        tipo = (
            payload.get("tipo_seleccionado")
            or seleccion_data.get("tipo_seccion")
            or self.seleccion_data.get("tipo_seccion")
        )

        direccion = (
            payload.get("direccion_analisis")
            or seleccion_data.get("direccion_analisis")
            or self.seleccion_data.get("direccion_analisis")
        )

        self.seleccion_data = {
            "tipo_seccion": tipo,
            "direccion_analisis": direccion,
        }

        # Restaurar únicamente las claves vigentes de los resultados.
        resultados_guardados = payload.get("resultados_analisis_data", None)

        if isinstance(resultados_guardados, dict):
            resultados_cargados = {
                clave: resultados_guardados[clave]
                for clave in (
                    "tipo_seccion",
                    "eje",
                    "modelo_hormigon",
                    "modelo_acero",
                    "mc_series",
                    "mc_parametros",
                    "di_series",
                )
                if clave in resultados_guardados
            }
        else:
            resultados_cargados = None

        # Refrescar campos visibles del proyecto
        self.ui.proyecto_nombre.setText(
            str(self.proyecto_data.get("proyecto_nombre", ""))
        )
        self.ui.proyecto_ingeniero.setText(
            str(self.proyecto_data.get("proyecto_ingeniero", ""))
        )
        self.ui.proyecto_seccion.setText(
            str(self.proyecto_data.get("proyecto_seccion", ""))
        )
        self.actualizar_lineedit_materiales()

        # Restaurar tipo de sección
        idx = self.ui.seccion_analisis.findText(tipo)
        if idx >= 0:
            self.ui.seccion_analisis.setCurrentIndex(idx)

        self.actualizar_direccion()

        # Restaurar dirección de análisis
        if direccion and self.ui.direccion_analisis.isEnabled():
            didx = self.ui.direccion_analisis.findText(direccion)
            if didx >= 0:
                self.ui.direccion_analisis.setCurrentIndex(didx)

        # Redibujar sección y propiedades
        tipo_normalizado = str(tipo).strip().lower()

        if tipo_normalizado == "columna":
            self.mostrar_columna()
        elif tipo_normalizado == "viga":
            self.mostrar_viga()

        # Restaurar resultados calculados
        self.resultados_analisis_data = resultados_cargados

        self.actualizar_estado_proyecto(
            marcar_dirty=False,
            invalidar_resultados=False,
        )

    def _maybe_save_changes(self) -> bool:
        if not self._is_dirty:
            return True

        msg = QMessageBox(self)
        msg.setWindowTitle("Cambios no guardados")
        msg.setText("Tienes cambios sin guardar.\n¿Deseas guardar antes de continuar?")

        guardar_btn = msg.addButton("Guardar", QMessageBox.ButtonRole.AcceptRole)
        descartar_btn = msg.addButton(
            "Descartar", QMessageBox.ButtonRole.DestructiveRole
        )
        cancelar_btn = msg.addButton("Cancelar", QMessageBox.ButtonRole.RejectRole)

        # El icono debe estar en la ventana del mensaje, no dentro del botón.
        guardar_btn.setIcon(QIcon())
        descartar_btn.setIcon(QIcon())
        cancelar_btn.setIcon(QIcon())

        msg.setIcon(QMessageBox.Warning)
        msg.setWindowIcon(self._icono("guardar.png"))
        msg.setDefaultButton(guardar_btn)
        msg.exec()

        boton_seleccionado = msg.clickedButton()

        if boton_seleccionado == guardar_btn:
            return self._handle_save_flow()

        return boton_seleccionado == descartar_btn

    def _handle_save_flow(self) -> bool:
        if self._project_path:
            return self._save_to_path(self._project_path)

        return self._save_as_dialog()

    def _save_as_dialog(self) -> bool:
        self._sincronizar_estado_desde_ui()

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Guardar como",
            self._suggested_filename(),
            "Proyecto M-C (*.mcproj);;JSON (*.json);;Todos los archivos (*)",
        )

        if not path:
            return False

        if not path.lower().endswith((".mcproj", ".json")):
            path += ".mcproj"

        return self._save_to_path(path)

    def _save_to_path(self, path: str) -> bool:
        try:
            ruta = Path(path)
            payload = self._project_to_dict()

            with ruta.open("w", encoding="utf-8") as archivo:
                json.dump(payload, archivo, ensure_ascii=False, indent=2)

            self._project_path = str(ruta)
            self._clear_dirty()
            return True
        except Exception as e:
            self._mensaje_archivo(
                "Error al guardar",
                f"No se pudo guardar el archivo.\n\n{e}",
                "guardar.png",
                QMessageBox.Critical,
            )
            return False

    def _suggested_filename(self) -> str:
        self._sincronizar_proyecto_desde_ui()
        base = self._nombre_archivo_seguro(
            self.proyecto_data.get("proyecto_seccion"),
            default="Proyecto_MC",
        )
        return f"{base}.mcproj"

    # ---------------- Navegación/secciones ----------------
    def actualizar_direccion(self):
        tipo = self.ui.seccion_analisis.currentText()
        if tipo == "Viga":
            self.ui.direccion_analisis.setCurrentText("Dirección X")
            self.ui.direccion_analisis.setEnabled(False)
            self.ui.actionDiagrama_de_iteracion.setEnabled(False)

        elif tipo == "Columna":
            self.ui.direccion_analisis.setEnabled(True)
            self.ui.actionDiagrama_de_iteracion.setEnabled(True)

    def cambiar_pagina_analisis(self, texto):
        texto = str(texto or "").strip().lower()

        if texto == "columna":
            self._actualizar_fibras_por_tipo_seccion(
                "columna",
                marcar_dirty=False,
                invalidar_resultados=False,
            )
            self.ui.stackedWidget.setCurrentWidget(self.ui.pg_p_columna)
            self.mostrar_columna()

            if hasattr(self.ui, "texto_seccion"):
                self.ui.texto_seccion.setText("COLUMNA")

        elif texto == "viga":
            self._actualizar_fibras_por_tipo_seccion(
                "viga",
                marcar_dirty=False,
                invalidar_resultados=False,
            )
            self.ui.stackedWidget.setCurrentWidget(self.ui.pg_p_viga)
            self.mostrar_viga()

            if hasattr(self.ui, "texto_seccion"):
                self.ui.texto_seccion.setText("VIGA")

    def obtener_tipo_y_datos_seccion(self):
        """
        Obtiene el tipo de sección actual y el diccionario de datos correspondiente.

        """
        tipo = (self.ui.seccion_analisis.currentText() or "").strip().lower()

        if tipo == "columna":
            datos_seccion = self.seccion_columna_data
        else:
            datos_seccion = self.seccion_viga_data

        return tipo, datos_seccion

    def limpiar_contenedor_seccion(self):
        """
        Limpia el contenedor donde se dibuja la sección.

        """
        contenedor = getattr(self.ui, "cuadricula_seccion", None)

        if contenedor is None:
            return

        if hasattr(contenedor, "count") and hasattr(contenedor, "takeAt"):
            layout = contenedor
        else:
            layout = contenedor.layout()

        if layout is None:
            return

        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()

            if widget is None:
                continue

            try:
                if hasattr(widget, "liberar_figura"):
                    widget.liberar_figura()
            except Exception:
                pass

            widget.setParent(None)
            widget.deleteLater()

        self._visor_seccion = None

    def crear_config_seccion(self, mostrar_rejilla=False):
        """
        Crea la configuración visual para class_mostrar_seccion.
        """
        tipo = (self.ui.seccion_analisis.currentText() or "").strip().lower()

        # Las vigas no usan núcleo confinado. Aunque el diccionario tenga True,
        # la vista de viga siempre debe dibujarse como no confinada.
        confinado = tipo == "columna" and bool(
            self.capas_fibras_data.get("confinado", False)
        )

        if mostrar_rejilla:
            return {
                "seccion": True,
                "armado": True,
                "rejilla": True,
                "ejes": True,
                "estribo": True,
                "confinado": confinado,
            }

        return {
            "seccion": True,
            "armado": True,
            "rejilla": False,
            "ejes": True,
            "estribo": True,
            "confinado": confinado,
        }

    def _actualizar_fibras_por_tipo_seccion(
        self,
        tipo=None,
        marcar_dirty=True,
        invalidar_resultados=True,
    ):
        """
        Ajusta automáticamente el modo de fibras al cambiar de sección.

        """
        tipo = str(tipo or self.ui.seccion_analisis.currentText() or "").strip().lower()

        if tipo == "viga":
            confinado = False
        elif tipo == "columna":
            confinado = True
        else:
            return

        datos = self.capas_fibras_data.copy()
        cambio = bool(datos.get("confinado", False)) != confinado

        datos["confinado"] = confinado
        self.capas_fibras_data = datos

        self.apagar_fibras(redibujar=False)

        if cambio:
            self.actualizar_estado_proyecto(
                marcar_dirty=marcar_dirty,
                invalidar_resultados=invalidar_resultados,
            )

    def mostrar_grafico_seccion(self, mostrar_rejilla=False):
        self.limpiar_contenedor_seccion()

        _, datos_seccion = self.obtener_tipo_y_datos_seccion()
        config = self.crear_config_seccion(mostrar_rejilla=mostrar_rejilla)

        visor = class_mostrar_seccion(
            self.ui,
            self.seccion_columna_data,
            self.seccion_viga_data,
            self.capas_fibras_data,
            datos_seccion,
            config=config,
        )

        visor.mostrar()
        self._visor_seccion = visor

    def apagar_fibras(self, redibujar=False):
        accion = getattr(self.ui, "actionCapas_de_Fibras_2", None)

        if accion is None:
            return

        if accion.isChecked():
            accion.blockSignals(True)
            accion.setChecked(False)
            accion.blockSignals(False)

        if redibujar:
            self.mostrar_grafico_seccion(mostrar_rejilla=False)

    def mostrar_fibras(self, checked=False):
        """
        Activa o desactiva la visualización de fibras desde la acción del menú.
        """
        self.mostrar_grafico_seccion(mostrar_rejilla=checked)

    def conectar_lineedits_proyecto(self):
        self.ui.proyecto_nombre.textChanged.connect(self._on_proyecto_modificado)
        self.ui.proyecto_ingeniero.textChanged.connect(self._on_proyecto_modificado)
        self.ui.proyecto_seccion.textChanged.connect(self._on_proyecto_modificado)

    def _on_proyecto_modificado(self, *_):
        self._sincronizar_proyecto_desde_ui()
        self._actualizar_alias_nombre_seccion()
        self.actualizar_estado_proyecto(
            marcar_dirty=True,
            invalidar_resultados=False,
        )

    def actualizar_resumen_activo(self):
        """Actualiza el resumen desde el controlador activo."""
        tipo = (self.ui.seccion_analisis.currentText() or "").strip().lower()

        if tipo == "viga":
            controlador = getattr(self, "seccion_viga_controller", None)
        else:
            controlador = getattr(self, "seccion_columna_controller", None)

        if controlador is not None and hasattr(controlador, "actualizar_resumen"):
            controlador.actualizar_resumen()

    def actualizar_lineedit_materiales(self):
        """Compatibilidad: ahora materiales se refrescan desde el controlador."""
        self.actualizar_resumen_activo()

    # ---------------- Abrir diálogos ----------------
    def _datos_seccion_actual(self):
        tipo = (self.ui.seccion_analisis.currentText() or "").strip().lower()

        if tipo == "viga":
            return self.seccion_viga_data

        return self.seccion_columna_data

    def abrir_material_acero(self):
        # Precalcula las curvas actuales para que el gráfico del material esté disponible.
        self.calcular_materiales()

        ventana = VentanaMaterialAcero(
            datos_acero=self.material_acero_data,
            datos_hormigon=self.material_hormigon_data,
            datos_seccion=self._datos_seccion_actual(),
            curvas_materiales=getattr(self, "curvas_materiales", None),
        )

        ventana.datos_guardados_callback = self.guardar_acero_y_calcular
        ventana.exec()

    def abrir_material_hormigon(self):
        # Precalcula las curvas actuales y actualiza ecu antes de abrir la ventana.
        self.calcular_materiales()

        ventana = VentanaMaterialHormigon(
            datos_hormigon=self.material_hormigon_data,
            datos_acero=self.material_acero_data,
            datos_seccion=self._datos_seccion_actual(),
            curvas_materiales=getattr(self, "curvas_materiales", None),
        )

        ventana.datos_guardados_callback = self.guardar_hormigon_y_calcular
        ventana.exec()

    def abrir_documentacion(self):
        self.ventana_ayuda.exec()

    def abrir_parametros_analisis(self):
        ventana = VentanaParametrosAnalisis(
            datos_parametros=self.parametros_analisis_data,
            parent=self,
        )

        # Al presionar Guardar dentro del diálogo, se actualiza la base central
        # del main inmediatamente.
        ventana.datos_guardados_callback = self.actualizar_parametros_analisis_data
        ventana.exec()

    def actualizar_parametros_analisis_data(self, datos):
        self.parametros_analisis_data = datos.copy()

        self.invalidar_resultados_y_apagar_fibras()
        self._invalidar_asce_persistencia()

        return self.parametros_analisis_data

    def _normalizar_parametros_analisis_data(self, datos):
        datos = datos.copy() if isinstance(datos, dict) else {}

        modo = str(datos.get("curvatura_max_modo", "auto")).strip().lower()
        if modo == "fija":
            modo = "manual"
        if modo not in ("auto", "manual"):
            modo = "auto"

        curvatura_manual = datos.get("curvatura_max_manual", "") or ""

        if modo == "auto":
            curvatura_manual = ""

        return {
            "num_puntos_ed": str(datos.get("num_puntos_ed", "50") or "50"),
            "num_puntos_di": str(datos.get("num_puntos_di", "50") or "50"),
            "num_puntos_mc": str(datos.get("num_puntos_mc", "50") or "50"),
            "curvatura_max_modo": modo,
            "curvatura_max_manual": str(curvatura_manual),
        }

    def abrir_definir_asce(self):
        self.asce_data["def_max_asce"] = str(
            self.material_hormigon_data.get("def_max_sin_confinar", "")
        )
        self.asce_data["def_ultima_asce"] = str(
            self.material_hormigon_data.get("def_ultima_sin_confinar", "")
        )
        self.asce_data["def_fluencia_asce"] = str(
            self.material_acero_data.get("def_fluencia_acero", "")
        )

        seccion_actual = self.ui.seccion_analisis.currentText()
        es_viga = seccion_actual.strip().lower() == "viga"

        if es_viga:
            datos_seccion = self.seccion_viga_data
            self.asce_data["axial_columna_asce"] = "0"
        else:
            datos_seccion = self.seccion_columna_data
            self.asce_data["axial_columna_asce"] = str(
                datos_seccion.get("columna_carga_axial", "")
            )

        self.ventana_mostrar_asce = VentanaMostrarASCE(
            seccion_actual=seccion_actual,
            direccion=self.ui.direccion_analisis,
            datos_hormigon=self.material_hormigon_data,
            datos_acero=self.material_acero_data,
            datos_seccion=datos_seccion,
            datos_asce=self.asce_data,
            parent=self,
        )

        self._wire_asce_dirty_signals(self.ventana_mostrar_asce)
        self.ventana_mostrar_asce.exec()

    def invalidar_resultados_y_apagar_fibras(self):
        self.apagar_fibras(redibujar=False)

        self.actualizar_estado_proyecto(
            marcar_dirty=True,
            invalidar_resultados=True,
        )

    def abrir_definir_fibras(self):
        ventana = VentanaDefinirFibras(datos_fibras=self.capas_fibras_data, parent=self)

        if ventana.exec() == QDialog.Accepted:
            self.actualizar_fibras_data(ventana.datos_fibras)

    def actualizar_fibras_data(self, datos):
        self.capas_fibras_data = datos.copy()

        self.actualizar_estado_proyecto(
            marcar_dirty=True,
            invalidar_resultados=True,
        )

        # Activar visualmente la acción de fibras, pero sin disparar otra señal.
        accion = getattr(self.ui, "actionCapas_de_Fibras_2", None)

        if accion is not None:
            accion.blockSignals(True)
            accion.setChecked(True)
            accion.blockSignals(False)

        if hasattr(self.ui, "stackedWidget_proyecto"):
            self.ui.stackedWidget_proyecto.setCurrentIndex(1)

        # Dibujar directamente la sección con fibras
        self.mostrar_grafico_seccion(mostrar_rejilla=True)

    def abrir_mostrar_di(self):
        if not getattr(self, "di_series", None):
            self._mostrar_advertencia(
                titulo="Diagrama de Interacción",
                mensaje="Primero presiona Calcular para generar el DI.",
                icono_archivo="diagrama_interaccion.png",
            )
            return

        self.ventana_mostrar_di = VentanaMostrarDI(
            di_series=self.di_series,
            parent=self,
        )
        self.ventana_mostrar_di.exec()

    def abrir_mostrar_mc(self):
        if not getattr(self, "mc_series", None):
            self._mostrar_advertencia(
                titulo="Diagrama M–C",
                mensaje="Primero presiona Calcular para generar las curvas.",
                icono_archivo="momento_curvatura.png",
            )
            return

        texto = self.ui.seccion_analisis.currentText()

        dlg = VentanaMostrarMC(
            mc_series=self.mc_series,
            mc_parametros=self.mc_parametros,
            tipo_seccion=texto.lower(),
            parent=self,
        )
        dlg.exec()

    # ---------------- Vistas secciones / propiedades ----------------
    @Slot()
    def mostrar_proyecto(self):
        if hasattr(self.ui, "stackedWidget_proyecto"):
            self.ui.stackedWidget_proyecto.setCurrentIndex(0)

        self.actualizar_lineedit_materiales()
        texto = (self.ui.seccion_analisis.currentText() or "").strip().lower()

        if texto == "columna":
            self.propiedades_columna()
        elif texto == "viga":
            self.propiedades_viga()

    @Slot()
    def mostrar_seccion(self):
        if hasattr(self.ui, "stackedWidget_proyecto"):
            self.ui.stackedWidget_proyecto.setCurrentIndex(1)

        texto = (self.ui.seccion_analisis.currentText() or "").strip().lower()

        if texto == "columna":
            self.mostrar_columna()
        elif texto == "viga":
            self.mostrar_viga()

    def _texto_ui(self, widget):
        if hasattr(widget, "currentText"):
            return widget.currentText()
        return widget.text()

    def parametros_analisis_normalizados(self):
        datos = self.parametros_analisis_data
        modo_curvatura = datos["curvatura_max_modo"]

        return {
            "num_puntos_ed": int(datos["num_puntos_ed"]),
            "num_puntos_di": int(datos["num_puntos_di"]),
            "num_puntos_mc": int(datos["num_puntos_mc"]),
            "curvatura_max_modo": modo_curvatura,
            "curvatura_max_manual": (
                float(str(datos["curvatura_max_manual"]).replace(",", "."))
                if modo_curvatura == "manual"
                else None
            ),
        }

    def calcular_mc_actual(self, datos_seccion, tipo_seccion, eje):
        """
        Calcula el diagrama momento-curvatura de la sección.
        """
        parametros = self.parametros_analisis_normalizados()

        mc_series, mc_parametros = calcular_series_mc(
            datos_hormigon=self.material_hormigon_data,
            datos_acero=self.material_acero_data,
            datos_seccion=datos_seccion,
            datos_fibras=self.capas_fibras_data,
            tipo_seccion=tipo_seccion,
            eje=eje,
            parametros_analisis=parametros,
        )

        return mc_series, mc_parametros

    def calcular_di_actual(self, datos_seccion, eje):
        """
        Calcula el diagrama de interacción de la columna.
        """
        parametros = self.parametros_analisis_normalizados()

        return calcular_series_di(
            datos_hormigon=self.material_hormigon_data,
            datos_acero=self.material_acero_data,
            datos_seccion=datos_seccion,
            eje=eje,
            num_puntos_di=parametros["num_puntos_di"],
        )

    def calcular_resultados_actuales(self, datos_seccion, tipo_seccion, eje):
        """
        Coordina los cálculos de M-C y D.I.
        """
        mc_series, mc_parametros = self.calcular_mc_actual(
            datos_seccion=datos_seccion,
            tipo_seccion=tipo_seccion,
            eje=eje,
        )

        resultados = {
            "mc_series": mc_series,
            "mc_parametros": mc_parametros,
            "di_series": {},
        }

        if str(tipo_seccion).strip().lower() == "columna":
            resultados["di_series"] = self.calcular_di_actual(
                datos_seccion=datos_seccion,
                eje=eje,
            )

        return resultados

    # Calcular curvas de los materiales
    def calcular_materiales(self):
        tipo_seccion = (self.ui.seccion_analisis.currentText() or "").strip().lower()
        parametros = self.parametros_analisis_normalizados()

        curvas = CurvasMateriales(
            datos_hormigon=self.material_hormigon_data,
            datos_acero=self.material_acero_data,
            datos_seccion=self._datos_seccion_actual(),
            parametros_analisis=parametros,
        )

        curva_hognestad = curvas.hognestad()
        curva_mander_no_confinado = curvas.mander_no_confinado()
        curva_park = curvas.park()

        self.curvas_materiales = {
            "Hognestad": curva_hognestad,
            "Mander no confinado": curva_mander_no_confinado,
            "Park": curva_park,
        }

        # Solo columnas usan Mander confinado
        if tipo_seccion == "columna":
            curva_mander_confinado = curvas.mander_confinado()

            self._actualizar_ecu_desde_curva(curva_mander_confinado)

            self.curvas_materiales["Mander confinado"] = curva_mander_confinado

        return self.curvas_materiales

    def _actualizar_ecu_desde_curva(self, curva_mander_confinado):
        deformaciones, _ = curva_mander_confinado

        deformaciones = np.asarray(deformaciones, dtype=float)
        deformaciones = deformaciones[np.isfinite(deformaciones)]

        if deformaciones.size == 0:
            return ""

        valor = float(np.max(np.abs(deformaciones)))
        texto = f"{valor:.5f}"

        self.material_hormigon_data["def_ultima_confinada"] = texto

        return texto

    def guardar_hormigon_y_calcular(self, datos_hormigon):
        self.material_hormigon_data = datos_hormigon.copy()

        curvas = self.calcular_materiales()

        # Actualiza también el diccionario que pertenece a la ventana abierta.
        datos_hormigon["def_ultima_confinada"] = self.material_hormigon_data.get(
            "def_ultima_confinada",
            datos_hormigon.get("def_ultima_confinada", ""),
        )

        self.actualizar_lineedit_materiales()
        self.invalidar_resultados_y_apagar_fibras()
        self._invalidar_asce_persistencia()

        return curvas

    def guardar_acero_y_calcular(self, datos_acero):
        self.material_acero_data = datos_acero.copy()

        curvas = self.calcular_materiales()

        self.actualizar_lineedit_materiales()
        self.invalidar_resultados_y_apagar_fibras()
        self._invalidar_asce_persistencia()

        return curvas

    # -------------------------------------------------------------------------
    # ESCRITURA ÚNICA DE SECCIÓN Y CÁLCULO
    # -------------------------------------------------------------------------
    def redibujar_columna_desde_ui(self):
        self._guardar_datos_seccion(
            "columna",
            desde_ui=True,
            redibujar=True,
            invalidar=True,
        )

    def redibujar_viga_desde_ui(self):
        self._guardar_datos_seccion(
            "viga",
            desde_ui=True,
            redibujar=True,
            invalidar=True,
        )

    def calcular_columna_data(self, datos):
        datos_columna = self._guardar_datos_seccion(
            "columna",
            datos=datos,
            redibujar=True,
            invalidar=False,
        )

        self.calcular_materiales()
        self._invalidar_asce_persistencia()

        direccion_txt = self.ui.direccion_analisis.currentText().strip().lower()
        eje = "x" if direccion_txt.endswith("x") else "y"

        resultados = self.calcular_resultados_actuales(
            datos_seccion=datos_columna,
            tipo_seccion="columna",
            eje=eje,
        )

        self.guardar_resultados_analisis(
            resultados=resultados,
            tipo_seccion="columna",
            eje=eje,
        )

    def calcular_viga_data(self, datos):
        datos_viga = self._guardar_datos_seccion(
            "viga",
            datos=datos,
            redibujar=True,
            invalidar=False,
        )

        self.calcular_materiales()
        self._invalidar_asce_persistencia()

        resultados = self.calcular_resultados_actuales(
            datos_seccion=datos_viga,
            tipo_seccion="viga",
            eje="x",
        )

        self.guardar_resultados_analisis(
            resultados=resultados,
            tipo_seccion="viga",
            eje="x",
        )

    @Slot()
    def mostrar_columna(self):
        self.ui.stackedWidget_seccion.setCurrentWidget(self.ui.pg_columna)

        if self.seccion_columna_controller is None:
            self.seccion_columna_controller = SeccionColumnaController(
                self.ui,
                self.seccion_columna_data,
                self.calcular_columna_data,
            )
        else:
            self.seccion_columna_controller.llenar_campos(self.seccion_columna_data)
            self.seccion_columna_controller._validar_sin_mostrar_mensaje()
            self.seccion_columna_controller.actualizar_resumen()

        self._actualizar_alias_nombre_seccion()
        self.mostrar_grafico_seccion()
        self.propiedades_columna()

        if not hasattr(self, "_lineedits_columna_conectados"):
            self._wire_dirty_lineedits(self.ui.pg_columna)
            self._lineedits_columna_conectados = True

    def propiedades_columna(self):
        controlador = getattr(self, "seccion_columna_controller", None)

        if controlador is not None and hasattr(controlador, "actualizar_resumen"):
            controlador.actualizar_resumen()

    @Slot()
    def mostrar_viga(self):
        self.ui.stackedWidget_seccion.setCurrentWidget(self.ui.pg_viga)

        if self.seccion_viga_controller is None:
            self.seccion_viga_controller = SeccionVigaController(
                self.ui,
                self.seccion_viga_data,
                self.calcular_viga_data,
            )
        else:
            self.seccion_viga_controller.llenar_campos(self.seccion_viga_data)
            self.seccion_viga_controller._validar_sin_mostrar_mensaje()
            self.seccion_viga_controller.actualizar_resumen()

        self._actualizar_alias_nombre_seccion()
        self.mostrar_grafico_seccion()
        self.propiedades_viga()

        if not hasattr(self, "_lineedits_viga_conectados"):
            self._wire_dirty_lineedits(self.ui.pg_viga)
            self._lineedits_viga_conectados = True

    def propiedades_viga(self):
        controlador = getattr(self, "seccion_viga_controller", None)

        if controlador is not None and hasattr(controlador, "actualizar_resumen"):
            controlador.actualizar_resumen()

    def menu_nuevo(self):
        if not self._maybe_save_changes():
            return
        self._set_default_data()
        # Limpiar ruta y resultados
        self._invalidar_asce_persistencia()
        self._project_path = None

        self.actualizar_estado_proyecto(
            marcar_dirty=True,
            invalidar_resultados=True,
        )

        # Refrescar UI
        self.actualizar_lineedit_materiales()
        self.ui.proyecto_nombre.setText(self.proyecto_data["proyecto_nombre"])
        self.ui.proyecto_ingeniero.setText(self.proyecto_data["proyecto_ingeniero"])
        self.ui.proyecto_seccion.setText(self.proyecto_data["proyecto_seccion"])
        # Forzar vista inicial
        idx = self.ui.seccion_analisis.findText("Columna")
        if idx >= 0:
            self.ui.seccion_analisis.setCurrentIndex(idx)
        self.mostrar_columna()
        self._clear_dirty()

    def menu_abrir(self):
        if not self._maybe_save_changes():
            return

        path, _ = QFileDialog.getOpenFileName(
            self,
            "Abrir proyecto",
            "",
            "Proyecto M-C (*.mcproj *.json);;Todos los archivos (*)",
        )

        if not path:
            return

        try:
            ruta = Path(path)

            with ruta.open("r", encoding="utf-8") as archivo:
                payload = json.load(archivo)

            self._apply_project_dict(payload)
            self._project_path = str(ruta)
            self._clear_dirty()

        except Exception as e:
            self._mensaje_archivo(
                "Error al abrir",
                f"No se pudo abrir el archivo.\n\n{e}",
                "abrir.png",
                QMessageBox.Critical,
            )

    def menu_guardar(self):
        if self._project_path:
            self._save_to_path(self._project_path)
        else:
            self._save_as_dialog()

    def menu_guardar_como(self):
        self._save_as_dialog()

    def menu_salir(self):
        self.close()

    # ---------------- Eventos de ventana ----------------
    def closeEvent(self, event):
        if self._maybe_save_changes():
            event.accept()
        else:
            event.ignore()


# ---------------- main ----------------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = VentanaPrincipal()
    window.show()
    sys.exit(app.exec())
