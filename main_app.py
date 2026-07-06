from PySide6.QtWidgets import (
    QMainWindow, QApplication, QDialog, QMessageBox, QFileDialog
)
from PySide6.QtCore import Slot
from PySide6.QtGui import QAction
import sys
import os
import json
import numpy as np

# ==== UIs (ajusta si tus nombres difieren) ====
from ui_ventana_principal import Ui_ventana_principal
from ui_ayuda import Ui_ayuda

# ==== Vistas/Controladores existentes (ajusta si difieren) ====
from class_material_hormigon import VentanaMaterialHormigon
from class_material_acero import VentanaMaterialAcero
from class_definir_fibras import VentanaDefinirFibras
from seccion_columna_controller import SeccionColumnaController
from seccion_viga_controller import SeccionVigaController
from class_mostrar_seccion import class_mostrar_seccion
from class_definir_asce import VentanaDefinirASCE
from class_calcular_asce import CalculadoraASCE
from momento_curvatura import calcular_series_mc
from diagrama_interaccion import calcular_series_di
from mostrar_mc_dialog import VentanaMostrarMC
from class_mostrar_DI import VentanaMostrarDI
from class_parametros_analisis import VentanaParametrosAnalisis
from class_curvas_materiales import CurvasMateriales
from class_exportar_reporte import VentanaExportarReporte

# ---------------- Ventanas auxiliares ----------------
class VentanaAyuda(QDialog):
    def __init__(self):
        super().__init__()
        self.ui = Ui_ayuda()
        self.ui.setupUi(self)
        self.setFixedSize(self.size())

# ---------------- Ventana principal ----------------
class VentanaPrincipal(QMainWindow):
    DATA_KEYS = (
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
        self._set_data("material_hormigon_data", value if isinstance(value, dict) else {})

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
        res = self.resultados_analisis_data or {}
        return res.get(key, default)

    def _set_resultado(self, key, value):
        res = self.resultados_analisis_data
        if not isinstance(res, dict):
            res = {}
            self.resultados_analisis_data = res
        res[key] = value

    @property
    def mc_matriz(self):
        valor = self._get_resultado("mc_matriz", None)
        if isinstance(valor, list):
            return np.array(valor, dtype=float)
        return valor

    @mc_matriz.setter
    def mc_matriz(self, value):
        self._set_resultado("mc_matriz", value)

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
    def di_matriz(self):
        valor = self._get_resultado("di_matriz", None)
        if isinstance(valor, list):
            return np.array(valor, dtype=float)
        return valor

    @di_matriz.setter
    def di_matriz(self, value):
        self._set_resultado("di_matriz", value)

    @property
    def di_series(self):
        return self._get_resultado("di_series", {}) or {}

    @di_series.setter
    def di_series(self, value):
        self._set_resultado("di_series", value if isinstance(value, dict) else {})

    def _json_safe(self, valor):
        if isinstance(valor, np.ndarray):
            return valor.tolist()

        if isinstance(valor, np.integer):
            return int(valor)

        if isinstance(valor, np.floating):
            return float(valor)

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
            "mc_matriz": resultados.get("mc_matriz"),
            "mc_series": resultados.get("mc_series", {}),
            "mc_parametros": resultados.get("mc_parametros", {}),
            "di_matriz": resultados.get("di_matriz"),
            "di_series": resultados.get("di_series", {}),
        }

        self.actualizar_estado_proyecto(
            marcar_dirty=True,
            invalidar_resultados=False
        )


    # Abre la ventana de exportación del reporte.
    def abrir_exportar_reporte(self):
        if not self.mc_series:
            QMessageBox.warning(
                self,
                "Sin resultados",
                "Primero debes calcular el diagrama momento-curvatura antes de exportar el reporte."
            )
            return

        ventana = VentanaExportarReporte(
            main_window=self,
            parent=self
        )

        ventana.exec()


    def __init__(self):
        super().__init__()
        self.ui = Ui_ventana_principal()
        self.ui.setupUi(self)
        self.showMaximized()

        self.ui._owner = self
        # ====== Estado de archivo/proyecto ======
        self._project_path = None          # ruta actual del .mcproj
        self._is_dirty = False             # hay cambios no guardados
        self._app_title = "Diagrama M-C"   # título base de la app (ajusta si quieres)
        self._update_window_title()

        # ====== Datos iniciales de ejemplo ======
        self._set_default_data()

        # ====== Ventanas auxiliares ======
        self.ventana_ayuda = VentanaAyuda()

        # Estado central del proyecto
        self.actualizar_estado_proyecto(
            marcar_dirty=False,
            invalidar_resultados=False,
            )

        # ====== Inicializar interfaz ======
        self.actualizar_lineedit_materiales()
        self.conectar_lineedits_proyecto()

        # Para desahabilitar la direccion en viga
        self.ui.seccion_analisis.currentIndexChanged.connect(self.actualizar_direccion)
        self.actualizar_direccion()

        # Menús (ajusta nombres si difieren en tu UI)
        self.ui.actionHormig_n_2.triggered.connect(self.abrir_material_hormigon)
        self.ui.actionAcero_2.triggered.connect(self.abrir_material_acero)
        self.ui.actionDocumentaci_n.triggered.connect(self.abrir_documentacion)
        self.ui.actionDiagrama_ASCE.triggered.connect(self.abrir_definir_asce)
        self.ui.actionCapas_de_Fibras.triggered.connect(self.abrir_definir_fibras)
        self.ui.actionDiagrama_de_iteracion.triggered.connect(self.abrir_mostrar_di)
        self.ui.actionDiagrama_M_C.triggered.connect(self.abrir_mostrar_mc)
        # En la nueva ventana principal integrada ya no existen las acciones
        # Proyecto/Sección. Se conectan solo si una UI antigua las conserva.
        if hasattr(self.ui, "actionProyecto"):
            self.ui.actionProyecto.triggered.connect(self.mostrar_proyecto)
        if hasattr(self.ui, "actionSeccion"):
            self.ui.actionSeccion.triggered.connect(self.mostrar_seccion)
        self.ui.seccion_analisis.currentTextChanged.connect(self.cambiar_pagina_analisis)
        self.ui.seccion_analisis.currentTextChanged.connect(self.invalidar_resultados_y_apagar_fibras)
        self.ui.direccion_analisis.currentTextChanged.connect(self.invalidar_resultados_y_apagar_fibras)
        self.ui.actionCapas_de_Fibras_2.toggled.connect(self.mostrar_fibras)

        # === Acciones de archivo ===
        # Asegúrate de tener estas acciones en tu .ui: actionNuevo, actionAbrir, actionGuardar, actionGuardar_como, actionSalir
        if hasattr(self.ui, "actionNuevo"):
            self.ui.actionNuevo.triggered.connect(self.menu_nuevo)
        if hasattr(self.ui, "actionAbrir"):
            self.ui.actionAbrir.triggered.connect(self.menu_abrir)
        if hasattr(self.ui, "actionGuardar"):
            self.ui.actionGuardar.triggered.connect(self.menu_guardar)
        if hasattr(self.ui, "actionGuardar_como"):
            self.ui.actionGuardar_como.triggered.connect(self.menu_guardar_como)
        if hasattr(self.ui, "actionSalir"):
            self.ui.actionSalir.triggered.connect(self.menu_salir)
        
        if hasattr(self.ui, "actionExportar_PDF"):
            self.ui.actionExportar_PDF.triggered.connect(self.abrir_exportar_reporte)

        # Acción creada desde el main para no depender de cambios manuales en el .ui
        self.configurar_accion_parametros_analisis()

        # Controladores de sección
        self.seccion_columna_controller = None
        self.seccion_viga_controller = None

        # Visor actual de la sección
        self._visor_seccion = None

        # Página inicial
        self.mostrar_columna()

    # ---------------- Utilidades de estado/archivo ----------------
    def _set_default_data(self):
        """Inicializa los diccionarios de datos por defecto."""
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
                'modelo_hormigon': 'Hognestad',
                'modelo_acero': 'Park',
                },
            "parametros_analisis_data": {
                "num_puntos_ed": "50",
                "num_puntos_di": "50",
                "num_puntos_mc": "50",
                "curvatura_max_modo": "auto",
                "curvatura_max_manual": "",
                },
        }

    def _wire_asce_dirty_signals(self, dlg):
        def _c(sig):
            try:
                sig.connect(self._mark_dirty)
            except Exception:
                pass

        # LineEdits relevantes (solo cambios del usuario)
        for name in (
            "def_max_asce", "def_ultima_asce", "def_fluencia_asce", "axial_columna_asce",
            "long_viga_asce", "corte_viga_asce",
        ):
            le = getattr(dlg.ui, name, None)
            if le is not None:
                _c(le.textEdited)
                
        # Check de curvatura
        chk = getattr(dlg.ui, "checkBox_curvatura", None)
        if chk is not None:
            _c(chk.stateChanged)

        # Botones de cálculo (persisten curvas)
        for btn_name in ("btn_calcular_rotacion", "btn_calcular_curvatura"):
            btn = getattr(dlg.ui, btn_name, None)
            if btn is not None:
                _c(btn.clicked)

    def _wire_dirty_lineedits(self, parent):
        """Conecta todos los QLineEdit dentro del widget `parent` a _mark_dirty()."""
        from PySide6.QtWidgets import QLineEdit
        for le in parent.findChildren(QLineEdit):
            le.textEdited.connect(self._mark_dirty)

    def _mark_dirty(self, *args, **kwargs):
        if not self._is_dirty:
            self._is_dirty = True
            self._update_window_title()

    def _clear_dirty(self):
        self._is_dirty = False
        self._update_window_title()

    def _update_window_title(self):
        name = os.path.basename(self._project_path) if self._project_path else "Sin título.mcproj"
        mark = "*" if self._is_dirty else ""
        self.setWindowTitle(f"{self._app_title} - {name}{mark}")

    def _invalidar_asce_persistencia(self):
        if not hasattr(self, "asce_data") or not isinstance(self.asce_data, dict):
            return
        for k in ("_asce_plot_kind", "_asce_plot_x", "_asce_plot_y",
                  "_asce_plot_xlabel", "_asce_plot_ylabel", "_asce_mat_signature"):
            # poner en None o eliminar; cualquiera sirve. Aquí, None.
            if k in self.asce_data:
                self.asce_data[k] = None

    def _project_to_dict(self):
        """
        Empaqueta todo el estado actual del proyecto.
        """
        self.actualizar_estado_proyecto(
            marcar_dirty=False,
            invalidar_resultados=False
        )
        return self._json_safe(self.estado_proyecto_data)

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

        # Guardamos temporalmente los resultados
        resultados_cargados = payload.get("resultados_analisis_data", None)

        # Refrescar campos visibles del proyecto
        self.ui.proyecto_nombre.setText(str(self.proyecto_data.get("proyecto_nombre")))
        self.ui.proyecto_ingeniero.setText(str(self.proyecto_data.get("proyecto_ingeniero")))
        self.ui.proyecto_seccion.setText(str(self.proyecto_data.get("proyecto_seccion")))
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
        if str(tipo).strip().lower() == "columna":
            self.mostrar_columna()
        if str(tipo).strip().lower() == "viga":
            self.mostrar_viga()

        # Restaurar resultados calculados
        self.resultados_analisis_data = resultados_cargados

        self.actualizar_estado_proyecto(
            marcar_dirty=False,
            invalidar_resultados=False,
            )

    def _maybe_save_changes(self) -> bool:
        """Si hay cambios no guardados, pregunta. True si se puede continuar, False si se cancela."""
        if not self._is_dirty:
            return True
        
        msg = QMessageBox(self)
        msg.setWindowTitle("Cambios no guardados")
        msg.setText("Tienes cambios sin guardar.\n¿Deseas guardar antes de continuar?")

        # Botones
        guardar_btn = msg.addButton("Guardar", QMessageBox.ButtonRole.AcceptRole)
        descartar_btn = msg.addButton("Descartar", QMessageBox.ButtonRole.DestructiveRole)
        cancelar_btn = msg.addButton("Cancelar", QMessageBox.ButtonRole.RejectRole)

        msg.setDefaultButton(guardar_btn)
        msg.exec()

        if msg.clickedButton() == guardar_btn:
            return self._handle_save_flow()
        elif msg.clickedButton() == descartar_btn:
            return True
        else:
            return False

    def _handle_save_flow(self) -> bool:
        """Gestiona Guardar/Guardar como, devolviendo True si se guardó o False si falló/canceló."""
        if self._project_path:
            return self._save_to_path(self._project_path)
        else:
            return self._save_as_dialog()

    def _save_as_dialog(self) -> bool:
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Guardar como",
            self._suggested_filename(),
            "Proyecto M-C (*.mcproj);;JSON (*.json);;Todos los archivos (*)"
            )
        if not path:
            return False
        if not (path.endswith(".mcproj") or path.endswith(".json")):
            path += ".mcproj"
        ok = self._save_to_path(path)
        if ok:
            self._project_path = path
            self._clear_dirty()
        return ok

    def _save_to_path(self, path: str) -> bool:
        try:
            payload = self._project_to_dict()
            with open(path, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=2)
            self._project_path = path
            self._clear_dirty()
            return True
        except Exception as e:
            QMessageBox.critical(self, "Error al guardar", f"No se pudo guardar el archivo.\n\n{e}")
            return False

    def _suggested_filename(self) -> str:
        base = self.proyecto_data.get("proyecto_seccion", "Proyecto_MC")
        return f"{base}.mcproj"

    # ---------------- Navegación/secciones ----------------
    def actualizar_direccion(self):
        tipo = self.ui.seccion_analisis.currentText()
        if tipo == "Viga":
            self.ui.direccion_analisis.setCurrentText("Dirección X")
            self.ui.direccion_analisis.setEnabled(False)
            self.ui.actionDiagrama_de_iteracion.setEnabled(False)

        if tipo == "Columna":
            self.ui.direccion_analisis.setEnabled(True)
            self.ui.actionDiagrama_de_iteracion.setEnabled(True)

    def cambiar_pagina_analisis(self, texto):
        if texto.lower() == "columna":
            self.ui.stackedWidget.setCurrentWidget(self.ui.pg_p_columna)
            self.mostrar_columna()
            if hasattr(self.ui, "texto_seccion"):
                self.ui.texto_seccion.setText("COLUMNA")
        elif texto.lower() == "viga":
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

        Evita acumulación de widgets, figuras de Matplotlib y eventos pendientes.
        No se llama show() ni close() para evitar parpadeos visuales.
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
        confinado = bool(self.capas_fibras_data.get("confinado", False))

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

    def _quitar_widget_fibras(self):
        """
        Se deja por compatibilidad, pero ya no se usa un visor separado de fibras.
        """
        self.limpiar_contenedor_seccion()

    def conectar_lineedits_proyecto(self):
        self.ui.proyecto_nombre.textChanged.connect(
            lambda text: self._on_change_and_set(self.actualizar_proyecto_data, "proyecto_nombre", text)
        )
        self.ui.proyecto_ingeniero.textChanged.connect(
            lambda text: self._on_change_and_set(self.actualizar_proyecto_data, "proyecto_ingeniero", text)
        )
        self.ui.proyecto_seccion.textChanged.connect(
            lambda text: self._on_change_and_set(self.actualizar_proyecto_data, "proyecto_seccion", text)
        )

    def _on_change_and_set(self, setter, key, value):
        setter(key, value)
        self.actualizar_estado_proyecto(
            marcar_dirty=True,
            invalidar_resultados=False,
            )

    def actualizar_proyecto_data(self, clave, valor):
        self.proyecto_data[clave] = valor

    def actualizar_resumen_activo(self):
        """Actualiza el resumen desde el controlador activo.

        El main no calcula ni escribe directamente los valores del resumen;
        solo pide al controlador de la sección actual que lo refresque.
        """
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
    def _wrap_dirty(self, fn):
        def inner(datos):
            fn(datos)
        return inner

    def _datos_seccion_actual(self):
        tipo = (self.ui.seccion_analisis.currentText() or "").strip().lower()

        if tipo == "viga":
            return self.seccion_viga_data

        return self.seccion_columna_data


    def actualizar_material_hormigon_data(self, datos):
        self.material_hormigon_data = datos.copy()
        self.actualizar_lineedit_materiales()
        # Invalida resultados para forzar "Calcular" otra vez
        self.invalidar_resultados_y_apagar_fibras()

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

    def actualizar_material_acero_data(self, datos):
        self.material_acero_data = datos.copy()
        self.actualizar_lineedit_materiales()
        self.invalidar_resultados_y_apagar_fibras()

    def abrir_documentacion(self):
        self.ventana_ayuda.exec()

    def configurar_accion_parametros_analisis(self):
        """
        Crea y conecta la acción Parámetros de análisis en el menú Definir.

        Se crea desde el main para no modificar obligatoriamente el archivo .ui.
        """
        if hasattr(self.ui, "actionParametros_Analisis"):
            accion = self.ui.actionParametros_Analisis
        else:
            accion = QAction("Parámetros de análisis", self)
            accion.setObjectName("actionParametros_Analisis")
            self.ui.actionParametros_Analisis = accion

            menu_definir = getattr(self.ui, "menuDefinir", None)

            if menu_definir is not None:
                accion_referencia = getattr(self.ui, "actionCapas_de_Fibras", None)

                if accion_referencia is not None:
                    menu_definir.insertAction(accion_referencia, accion)
                else:
                    menu_definir.addAction(accion)

        try:
            accion.triggered.disconnect()
        except Exception:
            pass

        accion.triggered.connect(self.abrir_parametros_analisis)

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
        # Poblar SIEMPRE los 3 lineedits de solo-lectura desde los diccionarios de materiales
        self.asce_data["def_max_asce"] = str(self.material_hormigon_data.get("def_max_sin_confinar", ""))
        self.asce_data["def_ultima_asce"] = str(self.material_hormigon_data.get("def_ultima_sin_confinar", ""))
        self.asce_data["def_fluencia_asce"] = str(self.material_acero_data.get("def_fluencia_acero", ""))
              
        # Determinar sección actual y dict de sección a inyectar
        seccion_actual = self.ui.seccion_analisis.currentText()
        if (seccion_actual or "").strip().lower() == "viga":
            datos_seccion = self.seccion_viga_data
            self.asce_data["axial_columna_asce"] = "0"
        else:
            datos_seccion = self.seccion_columna_data
            self.asce_data["axial_columna_asce"] = str(datos_seccion.get("columna_carga_axial", ""))

        # Crear el diálogo pasando self.asce_data por referencia
        #    (El diálogo actualizará este dict en tiempo real)
        self.ventana_definir_asce = VentanaDefinirASCE(seccion_actual, self.asce_data, parent=self)

        # Inyectar referencias necesarias para cálculo/graficación
        self.ventana_definir_asce._calc_asce = CalculadoraASCE()
        self.ventana_definir_asce._tipo_seccion = seccion_actual
        self.ventana_definir_asce._direccion = self.ui.direccion_analisis   # combobox de dirección (para columnas)
        self.ventana_definir_asce._datos_hormigon = self.material_hormigon_data
        self.ventana_definir_asce._datos_acero = self.material_acero_data
        self.ventana_definir_asce._datos_seccion = datos_seccion

        # (Opcional) refrescar visualmente los 3 campos de solo-lectura por si el UI los muestra
        self.ventana_definir_asce.ui.def_max_asce.setText(self.asce_data["def_max_asce"])
        self.ventana_definir_asce.ui.def_ultima_asce.setText(self.asce_data["def_ultima_asce"])
        self.ventana_definir_asce.ui.def_fluencia_asce.setText(self.asce_data["def_fluencia_asce"])
        self.ventana_definir_asce.ui.axial_columna_asce.setText(self.asce_data["axial_columna_asce"])

        # Ya no usamos callbacks de guardado/cancelado → elimina esta línea:
        self._wire_asce_dirty_signals(self.ventana_definir_asce)
        # Abrir modal; al cerrar, self.asce_data ya quedó actualizada en tiempo real
        self.ventana_definir_asce.exec()

    def invalidar_resultados_y_apagar_fibras(self):
        self.apagar_fibras(redibujar=False)

        self.actualizar_estado_proyecto(
            marcar_dirty=True,
            invalidar_resultados=True,
        )

    def abrir_definir_fibras(self):
        ventana = VentanaDefinirFibras(
            datos_fibras=self.capas_fibras_data,
            parent=self
        )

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

        # En la UI integrada no hay páginas Proyecto/Sección separadas.
        # Se conserva la compatibilidad con interfaces antiguas.
        if hasattr(self.ui, "stackedWidget_proyecto"):
            self.ui.stackedWidget_proyecto.setCurrentIndex(1)

        # Dibujar directamente la sección con fibras
        self.mostrar_grafico_seccion(mostrar_rejilla=True)

    def abrir_mostrar_di(self):
        if not getattr(self, "di_series", None):
            QMessageBox.warning(self, "Diagrama de Interacción", "Primero presiona Calcular para generar el DI.")
            return
        self.ventana_mostrar_di = VentanaMostrarDI(
            self.seccion_columna_data,
            di_matriz=self.di_matriz,
            di_series=self.di_series,
            parent=self,
            )
        self.ventana_mostrar_di.exec()

    def abrir_mostrar_mc(self):
        if not getattr(self, "mc_series", None):
            QMessageBox.warning(self, "Diagrama M–C", "Primero presiona Calcular para generar las curvas.")
            return

        texto = self.ui.seccion_analisis.currentText()

        dlg = VentanaMostrarMC(self.seccion_columna_data, self.seccion_viga_data, self.mc_series, self.mc_parametros, tipo_seccion=texto.lower(), parent=self)
        dlg.exec()

    # ---------------- Vistas secciones / propiedades ----------------
    @Slot()
    def mostrar_proyecto(self):
        """Compatibilidad con la UI antigua.

        En la UI actual, Proyecto y Sección están integrados en la ventana
        principal, por lo que esta función solo refresca materiales y resumen.
        """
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
        """Compatibilidad con la UI antigua.

        En la UI actual no se cambia de página, solo se redibuja la sección
        activa.
        """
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

    def _to_float(self, valor, default=0.0):
        try:
            if valor is None or str(valor).strip() == "":
                return default
            return float(valor)
        except (TypeError, ValueError):
            return default

    def _to_int(self, valor, default=0):
        try:
            if valor is None or str(valor).strip() == "":
                return default
            return int(float(valor))
        except (TypeError, ValueError):
            return default

    def parametros_analisis_normalizados(self):
        """
        Devuelve los parámetros de análisis ya validados por la ventana,
        convertidos al tipo numérico que usan las rutinas de cálculo.
        """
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
        Calcula únicamente el diagrama momento-curvatura de la sección actual.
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
        Calcula únicamente el diagrama de interacción de la columna actual.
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
        Coordina los cálculos desde el main sin mezclar M-C con D.I.
        """
        mc_series, mc_parametros = self.calcular_mc_actual(
            datos_seccion=datos_seccion,
            tipo_seccion=tipo_seccion,
            eje=eje,
        )

        resultados = {
            "mc_matriz": None,
            "mc_series": mc_series,
            "mc_parametros": mc_parametros,
            "di_matriz": None,
            "di_series": {},
        }

        if str(tipo_seccion).strip().lower() == "columna":
            di_matriz, di_series = self.calcular_di_actual(
                datos_seccion=datos_seccion,
                eje=eje,
            )
            resultados["di_matriz"] = di_matriz
            resultados["di_series"] = di_series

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

    # Redibuja las secciones
    def redibujar_columna_desde_ui(self):
        self.seccion_columna_data.update({
            "columna_base": self._texto_ui(self.ui.columna_base),
            "columna_altura": self._texto_ui(self.ui.columna_altura),
            "columna_varillas_x": self._texto_ui(self.ui.columna_varillas_x),
            "columna_varillas_y": self._texto_ui(self.ui.columna_varillas_y),
            "columna_diametro_borde": self._texto_ui(self.ui.columna_diametro_borde),
            "columna_recubrimiento": self._texto_ui(self.ui.columna_recubrimiento),
            "columna_ramales_x": self._texto_ui(self.ui.columna_ramales_x),
            "columna_ramales_y": self._texto_ui(self.ui.columna_ramales_y),
            "columna_diametro_estribo": self._texto_ui(self.ui.columna_diametro_estribo),
            "columna_espaciamiento_estribo": self._texto_ui(self.ui.columna_espaciamiento_estribo),
            "columna_diametro_esquina": self._texto_ui(self.ui.columna_diametro_esquina),
            "columna_carga_axial": self._texto_ui(self.ui.columna_carga_axial),
        })

        if (self.ui.seccion_analisis.currentText() or "").strip().lower() == "columna":
            self.mostrar_grafico_seccion()
            self.propiedades_columna()

        self.invalidar_resultados_y_apagar_fibras()
        self._invalidar_asce_persistencia()

    def redibujar_viga_desde_ui(self):
        self.seccion_viga_data.update({
            "viga_base": self._texto_ui(self.ui.viga_base),
            "viga_altura": self._texto_ui(self.ui.viga_altura),
            "viga_recubrimiento": self._texto_ui(self.ui.viga_recubrimiento),
            "viga_varillas_inferiores": self._texto_ui(self.ui.viga_varillas_inferiores),
            "viga_diametro_inferior": self._texto_ui(self.ui.viga_diametro_inferior),
            "viga_varillas_superiores": self._texto_ui(self.ui.viga_varillas_superiores),
            "viga_diametro_superior": self._texto_ui(self.ui.viga_diametro_superior),
            "viga_diametro_estribo": self._texto_ui(self.ui.viga_diametro_estribo),
            "viga_espaciamiento_estribo": self._texto_ui(self.ui.viga_espaciamiento_estribo),
        })

        if (self.ui.seccion_analisis.currentText() or "").strip().lower() == "viga":
            self.mostrar_grafico_seccion()
            self.propiedades_viga()

        self.invalidar_resultados_y_apagar_fibras()
        self._invalidar_asce_persistencia()  

    def calcular_columna_data(self, datos):
        self.seccion_columna_data = datos.copy()

        self.calcular_materiales()
        self.mostrar_grafico_seccion()
        self.propiedades_columna()
        self._invalidar_asce_persistencia()

        direccion_txt = self.ui.direccion_analisis.currentText().strip().lower()
        eje = "x" if direccion_txt.endswith("x") else "y"

        resultados = self.calcular_resultados_actuales(
            datos_seccion=self.seccion_columna_data,
            tipo_seccion="columna",
            eje=eje,
        )

        self.guardar_resultados_analisis(
            resultados=resultados,
            tipo_seccion="columna",
            eje=eje,
        )

    def calcular_viga_data(self, datos):
        self.seccion_viga_data = datos.copy()

        self.calcular_materiales()
        self.mostrar_grafico_seccion()
        self.propiedades_viga()
        self._invalidar_asce_persistencia()

        resultados = self.calcular_resultados_actuales(
            datos_seccion=self.seccion_viga_data,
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
        self.seccion_columna_controller = SeccionColumnaController(
            self.ui,
            self.seccion_columna_data,
            self._wrap_dirty(self.calcular_columna_data)
            )

        self.ui.disenar_columna_nombre.setText(str(self.proyecto_data.get("proyecto_seccion", "")))
        self.mostrar_grafico_seccion()
        self.propiedades_columna()
        
        # Conecta todos los lineedit de pg_columna
        if not hasattr(self, "_lineedits_columna_conectados"):
            self._wire_dirty_lineedits(self.ui.pg_columna)
            self._lineedits_columna_conectados = True

    def propiedades_columna(self):
        """El resumen de columna se actualiza desde SeccionColumnaController."""
        controlador = getattr(self, "seccion_columna_controller", None)

        if controlador is not None and hasattr(controlador, "actualizar_resumen"):
            controlador.actualizar_resumen()

    def actualizar_seccion_columna_data(self, datos):
        self.seccion_columna_data = datos.copy()

        self.mostrar_grafico_seccion()
        self.propiedades_columna()

        self.invalidar_resultados_y_apagar_fibras()
        self._invalidar_asce_persistencia()

    @Slot()
    def mostrar_viga(self):
        self.ui.stackedWidget_seccion.setCurrentWidget(self.ui.pg_viga)
        self.seccion_viga_controller = SeccionVigaController(
            self.ui,
            self.seccion_viga_data,
            self._wrap_dirty(self.calcular_viga_data)
            )

        self.ui.disenar_viga_nombre.setText(str(self.proyecto_data.get("proyecto_seccion", "")))
        self.mostrar_grafico_seccion()
        self.propiedades_viga()
        
        # Conecta todos los lineedit de pg_viga
        if not hasattr(self, "_lineedits_viga_conectados"):
            self._wire_dirty_lineedits(self.ui.pg_viga)
            self._lineedits_viga_conectados = True

    def propiedades_viga(self):
        """El resumen de viga se actualiza desde SeccionVigaController."""
        controlador = getattr(self, "seccion_viga_controller", None)

        if controlador is not None and hasattr(controlador, "actualizar_resumen"):
            controlador.actualizar_resumen()

    def actualizar_seccion_viga_data(self, datos):
        self.seccion_viga_data = datos.copy()

        self.mostrar_grafico_seccion()
        self.propiedades_viga()

        self.invalidar_resultados_y_apagar_fibras()
        self._invalidar_asce_persistencia()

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
            "Proyecto M-C (*.mcproj *.json);;Todos los archivos (*)"
        )
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                payload = json.load(f)
            self._apply_project_dict(payload)
            self._project_path = path
            self._clear_dirty()
        except Exception as e:
            QMessageBox.critical(self, "Error al abrir", f"No se pudo abrir el archivo.\n\n{e}")

    def menu_guardar(self):
        if self._project_path:
            self._save_to_path(self._project_path)
        else:
            self._save_as_dialog()

    def menu_guardar_como(self):
        self._save_as_dialog()

    def menu_salir(self):
        # Salir ventana principal (respetando cambios)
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
