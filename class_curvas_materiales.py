import numpy as np
from materiales import modelos


class CurvasMateriales:
    """
    Calcula las curvas esfuerzo-deformación de hormigón y acero

    """
    PUNTOS_ED_DEFAULT = 50

    def __init__(
        self,
        datos_hormigon=None,
        datos_acero=None,
        datos_seccion=None,
        parametros_analisis=None,
    ):
        self.datos_hormigon = datos_hormigon or {}
        self.datos_acero = datos_acero or {}
        self.datos_seccion = datos_seccion or {}
        self.parametros_analisis = parametros_analisis or {}

        self.n = self._obtener_num_puntos()

    # -------------------------------------------------------------------------
    # LECTURA NUMÉRICA
    # -------------------------------------------------------------------------
    @staticmethod
    def _numero(datos, clave, default=None):
        valor = datos.get(clave, default)

        if valor is None or str(valor).strip() == "":
            if default is None:
                raise ValueError(f"Falta el dato requerido: {clave}")
            valor = default

        return float(str(valor).replace(",", "."))

    @staticmethod
    def _entero(datos, clave, default=None):
        return int(round(CurvasMateriales._numero(datos, clave, default)))

    def _obtener_num_puntos(self):
        try:
            n = self._entero(
                self.parametros_analisis,
                "num_puntos_ed",
                self.PUNTOS_ED_DEFAULT,
            )
        except Exception:
            n = self.PUNTOS_ED_DEFAULT

        return max(n, 2)

    # -------------------------------------------------------------------------
    # PAQUETES DE DATOS
    # -------------------------------------------------------------------------
    def _datos_hormigon_basicos(self):
        return {
            "fc0": self._numero(self.datos_hormigon, "esfuerzo_fc"),
            "Ec": self._numero(self.datos_hormigon, "modulo_Ec"),
            "ec0": self._numero(self.datos_hormigon, "def_max_sin_confinar"),
            "esp": self._numero(self.datos_hormigon, "def_ultima_sin_confinar"),
            "ecu_lim": self._numero(
                self.datos_hormigon,
                "def_ultima_confinada_lim",
                0.05,
            ),
        }

    def _datos_acero_basicos(self):
        return {
            "fy": self._numero(self.datos_acero, "esfuerzo_fy"),
            "fsu": self._numero(self.datos_acero, "esfuerzo_ultimo_acero"),
            "Es": self._numero(self.datos_acero, "modulo_Es"),
            "ey": self._numero(self.datos_acero, "def_fluencia_acero"),
            "esh": self._numero(self.datos_acero, "def_inicio_endurecimiento"),
            "esu": self._numero(self.datos_acero, "def_ultima_acero"),
        }

    def _datos_columna_mander(self, fyh):
        b = self._numero(self.datos_seccion, "columna_base")
        h = self._numero(self.datos_seccion, "columna_altura")
        r = self._numero(self.datos_seccion, "columna_recubrimiento")
        sc = self._numero(self.datos_seccion, "columna_espaciamiento_estribo")
        de = self._numero(self.datos_seccion, "columna_diametro_estribo") / 10.0
        d_edge = self._numero(self.datos_seccion, "columna_diametro_borde") / 10.0
        d_corner = self._numero(self.datos_seccion, "columna_diametro_esquina") / 10.0
        nl_x = self._entero(self.datos_seccion, "columna_ramales_x")
        nl_y = self._entero(self.datos_seccion, "columna_ramales_y")
        nb_x = self._entero(self.datos_seccion, "columna_varillas_x")
        nb_y = self._entero(self.datos_seccion, "columna_varillas_y")
        nb = (nb_x - 2) * 2 + nb_y * 2

        ecu = None
        fcc = None

        return (
            fyh,
            b,
            h,
            r,
            sc,
            de,
            d_corner,
            d_edge,
            nb,
            nl_x,
            nl_y,
            ecu,
            fcc,
        )

    @staticmethod
    def _reemplazar_ecu_en_datos_mander(datos_h, ecu):
        fyh, b, h, r, sc, de, d_corner, d_edge, nb, nl_x, nl_y, _, fcc = datos_h

        return (
            fyh,
            b,
            h,
            r,
            sc,
            de,
            d_corner,
            d_edge,
            nb,
            nl_x,
            nl_y,
            ecu,
            fcc,
        )

    # -------------------------------------------------------------------------
    # GENERACIÓN DE EJES
    # -------------------------------------------------------------------------
    def _deformaciones_compresion(self, deformacion_ultima):
        return np.linspace(-float(deformacion_ultima), 0.0, self.n)

    def _deformaciones_acero(self, acero):
        n_base = max(self.n - 5, 1)

        deformaciones = np.linspace(-acero["esu"], acero["esu"], n_base)
        puntos_caracteristicos = np.array(
            [
                0.0,
                -acero["esh"],
                acero["esh"],
                -acero["ey"],
                acero["ey"],
            ],
            dtype=float,
        )

        deformaciones = np.concatenate((deformaciones, puntos_caracteristicos))
        deformaciones.sort()

        return deformaciones

    @staticmethod
    def _a_primer_cuadrante(deformacion, esfuerzo):
        return -deformacion, -esfuerzo

    # -------------------------------------------------------------------------
    # CURVAS
    # -------------------------------------------------------------------------
    def park(self):
        acero = self._datos_acero_basicos()
        es = self._deformaciones_acero(acero)

        fs, _ = modelos.park(
            es,
            acero["fy"],
            acero["fsu"],
            acero["Es"],
            acero["ey"],
            acero["esh"],
            acero["esu"],
        )

        return es, fs

    def hognestad(self):
        hormigon = self._datos_hormigon_basicos()
        ec = self._deformaciones_compresion(hormigon["esp"])

        fc, _ = modelos.hognestad(
            ec,
            hormigon["fc0"],
            hormigon["ec0"],
            hormigon["esp"],
            hormigon["Ec"],
        )

        return self._a_primer_cuadrante(ec, fc)

    def mander_no_confinado(self):
        hormigon = self._datos_hormigon_basicos()
        ec = self._deformaciones_compresion(hormigon["esp"])

        fc, _ = modelos.mander_u(
            ec,
            hormigon["fc0"],
            hormigon["ec0"],
            hormigon["esp"],
            hormigon["Ec"],
        )

        return self._a_primer_cuadrante(ec, fc)

    def mander_confinado(self):
        hormigon = self._datos_hormigon_basicos()
        acero = self._datos_acero_basicos()
        datos_h = self._datos_columna_mander(fyh=acero["fy"])

        ecu = modelos.buscar_ecu(
            fc0=hormigon["fc0"],
            ec0=hormigon["ec0"],
            esp=hormigon["esp"],
            Ec=hormigon["Ec"],
            fy=acero["fy"],
            fsu=acero["fsu"],
            Es=acero["Es"],
            ey=acero["ey"],
            esh=acero["esh"],
            esu=acero["esu"],
            datos_h=datos_h,
            ecu_lim=hormigon["ecu_lim"],
        )

        datos_h = self._reemplazar_ecu_en_datos_mander(datos_h, ecu)
        ec = self._deformaciones_compresion(ecu)

        fc, _ = modelos.mander_c(
            ec,
            hormigon["fc0"],
            hormigon["ec0"],
            hormigon["esp"],
            hormigon["Ec"],
            datos_h,
            1,
        )

        return self._a_primer_cuadrante(ec, fc)
