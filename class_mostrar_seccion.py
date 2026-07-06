from PySide6.QtWidgets import QWidget, QLayout, QVBoxLayout

from grafico_seccion import dibujar_seccion


class class_mostrar_seccion:
    def __init__(
        self,
        ui,
        seccion_columna_data: dict,
        seccion_viga_data: dict,
        capas_fibras_data: dict,
        datos_seccion: dict,
        config=None,
    ):
        self.ui = ui
        self.seccion_columna_data = seccion_columna_data
        self.seccion_viga_data = seccion_viga_data
        self.capas_fibras_data = capas_fibras_data
        self.datos_seccion = datos_seccion
        self.config = config

        self._fib_widget = None

    def mostrar(self):
        tipo = (self.ui.seccion_analisis.currentText() or "").strip().lower()

        nf_x = self._to_int(self.capas_fibras_data.get("fibras_x", 0))
        nf_y = self._to_int(self.capas_fibras_data.get("fibras_y", 0))

        seccion = True
        armado = True
        rejilla = False
        ejes = True
        confinado = True
        estribo = True

        if self.config is not None:
            seccion = bool(self.config.get("seccion", seccion))
            armado = bool(self.config.get("armado", armado))
            rejilla = bool(self.config.get("rejilla", rejilla))
            ejes = bool(self.config.get("ejes", ejes))
            estribo = bool(self.config.get("estribo", estribo))
            confinado = bool(self.config.get("confinado", confinado))

        if tipo == "columna":
            data = self._crear_data_columna(nf_x, nf_y, confinado)

        elif tipo == "viga":
            data = self._crear_data_viga(nf_x, nf_y, confinado)

        else:
            raise ValueError(f"Tipo de sección no reconocido: {tipo}")

        config_lista = [seccion, armado, rejilla, ejes, estribo]
        self._montar_seccion(data, tipo, config_lista)

    def _crear_data_columna(self, nf_x, nf_y, confinado):
        b = self._to_float(self.seccion_columna_data.get("columna_base", 0))
        h = self._to_float(self.seccion_columna_data.get("columna_altura", 0))
        r = self._to_float(self.seccion_columna_data.get("columna_recubrimiento", 0))
        de = self._to_float(self.seccion_columna_data.get("columna_diametro_estribo", 0)) / 10

        d_edge = self._to_float(self.seccion_columna_data.get("columna_diametro_borde", 0)) / 10
        d_corner = self._to_float(self.seccion_columna_data.get("columna_diametro_esquina", 0)) / 10

        nb_x = self._to_int(self.seccion_columna_data.get("columna_varillas_x", 0))
        nb_y = self._to_int(self.seccion_columna_data.get("columna_varillas_y", 0))

        conf = int(bool(confinado))

        return [
            b,
            h,
            r,
            de,
            d_edge,
            d_corner,
            nb_x,
            nb_y,
            nf_x,
            nf_y,
            conf,
        ]

    def _crear_data_viga(self, nf_x, nf_y, confinado):
        b = self._to_float(self.seccion_viga_data.get("viga_base", 0))
        h = self._to_float(self.seccion_viga_data.get("viga_altura", 0))
        r = self._to_float(self.seccion_viga_data.get("viga_recubrimiento", 0))
        de = self._to_float(self.seccion_viga_data.get("viga_diametro_estribo", 0)) / 10

        d_sup = self._to_float(self.seccion_viga_data.get("viga_diametro_superior", 0)) / 10
        d_inf = self._to_float(self.seccion_viga_data.get("viga_diametro_inferior", 0)) / 10

        nb_sup = self._to_int(self.seccion_viga_data.get("viga_varillas_superiores", 0))
        nb_inf = self._to_int(self.seccion_viga_data.get("viga_varillas_inferiores", 0))

        conf = int(bool(confinado))

        return [
            b,
            h,
            r,
            de,
            d_sup,
            d_inf,
            nb_sup,
            nb_inf,
            nf_x,
            nf_y,
            conf,
        ]

    def _montar_seccion(self, data, tipo, config):
        container = self.ui.cuadricula_seccion

        if isinstance(container, QLayout):
            layout = container
            parent_widget = layout.parentWidget()

        elif isinstance(container, QWidget):
            parent_widget = container
            layout = container.layout()

            if layout is None:
                layout = QVBoxLayout(container)
                layout.setContentsMargins(0, 0, 0, 0)
                layout.setSpacing(0)
                container.setLayout(layout)

        else:
            raise TypeError(
                "ui.cuadricula_seccion debe ser un QLayout o un QWidget con layout."
            )

        self._clear_layout(layout)

        self._fib_widget = dibujar_seccion(
            data,
            tipo,
            config,
            parent=parent_widget,
         )

        layout.addWidget(self._fib_widget)

    def _clear_layout(self, layout: QLayout):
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

    def liberar(self):
        if self._fib_widget is not None:
            try:
                if hasattr(self._fib_widget, "liberar_figura"):
                    self._fib_widget.liberar_figura()
            except Exception:
                pass

            self._fib_widget.setParent(None)
            self._fib_widget.deleteLater()
            self._fib_widget = None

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
