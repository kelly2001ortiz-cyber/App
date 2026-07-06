import numpy as np
from materiales import modelos


class CurvasMateriales:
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

        self.n = int(self.parametros_analisis["num_puntos_ed"])

    @staticmethod
    def _f(datos, clave):
        return float(datos.get(clave))

    def _datos_hormigon_basicos(self):
        return {
            "fc0": self._f(self.datos_hormigon, "esfuerzo_fc"),
            "Ec": self._f(self.datos_hormigon, "modulo_Ec"),
            "ec0": self._f(self.datos_hormigon, "def_max_sin_confinar"),
            "esp": self._f(self.datos_hormigon, "def_ultima_sin_confinar"),
            "ecu_lim": self._f(self.datos_hormigon, "def_ultima_confinada_lim"),
        }

    def _datos_acero_basicos(self):
        fy = self._f(self.datos_acero, "esfuerzo_fy")
        Es = self._f(self.datos_acero, "modulo_Es")

        return {
            "fy": fy,
            "fsu": self._f(self.datos_acero, "esfuerzo_ultimo_acero"),
            "Es": Es,
            "ey": self._f(self.datos_acero, "def_fluencia_acero"),
            "esh": self._f(self.datos_acero, "def_inicio_endurecimiento"),
            "esu": self._f(self.datos_acero, "def_ultima_acero"),
        }

    def _datos_columna_mander(self, fyh):
        b = self._f(self.datos_seccion, "columna_base")
        h = self._f(self.datos_seccion, "columna_altura")
        r = self._f(self.datos_seccion, "columna_recubrimiento")
        Sc = self._f(self.datos_seccion, "columna_espaciamiento_estribo")
        de = self._f(self.datos_seccion, "columna_diametro_estribo") / 10.0
        d_edge = self._f(self.datos_seccion, "columna_diametro_borde") / 10.0
        d_corner = self._f(self.datos_seccion, "columna_diametro_esquina") / 10.0
        nl_x = int(self._f(self.datos_seccion, "columna_ramales_x"))
        nl_y = int(self._f(self.datos_seccion, "columna_ramales_y"))
        nb_x = int(self._f(self.datos_seccion, "columna_varillas_x"))
        nb_y = int(self._f(self.datos_seccion, "columna_varillas_y"))
        nb = (nb_x - 2) * 2 + nb_y * 2

        ecu = None
        fcc = None

        return (
            fyh,
            b,
            h,
            r,
            Sc,
            de,
            d_corner,
            d_edge,
            nb,
            nl_x,
            nl_y,
            ecu,
            fcc,
        )

    def park(self):
        acero = self._datos_acero_basicos()

        n_base = max(self.n - 5, 1)
        es = np.linspace(-acero["esu"], acero["esu"], n_base)
        es = np.concatenate((es, [0.0, -acero["esh"], acero["esh"], -acero["ey"], acero["ey"]]))
        es.sort()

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
        h = self._datos_hormigon_basicos()

        ec = np.linspace(-h["esp"], 0.0, self.n)
        fc, _ = modelos.hognestad(ec, h["fc0"], h["ec0"], h["esp"], h["Ec"])

        return -ec, -fc

    def mander_no_confinado(self):
        h = self._datos_hormigon_basicos()

        ec = np.linspace(-h["esp"], 0.0, self.n)
        fc, _ = modelos.mander_u(ec, h["fc0"], h["ec0"], h["esp"], h["Ec"])

        return -ec, -fc

    def mander_confinado(self):
        h = self._datos_hormigon_basicos()
        acero = self._datos_acero_basicos()

        datos_h = self._datos_columna_mander(fyh=acero["fy"])

        ecu = modelos.buscar_ecu(
            fc0=h["fc0"],
            ec0=h["ec0"],
            esp=h["esp"],
            Ec=h["Ec"],
            fy=acero["fy"],
            fsu=acero["fsu"],
            Es=acero["Es"],
            ey=acero["ey"],
            esh=acero["esh"],
            esu=acero["esu"],
            datos_h=datos_h,
            ecu_lim=h["ecu_lim"],
        )

        fyh, b, h_col, r, Sc, de, d_corner, d_edge, nb, nl_x, nl_y, _, fcc = datos_h
        datos_h = (fyh, b, h_col, r, Sc, de, d_corner, d_edge, nb, nl_x, nl_y, ecu, fcc)

        ec = np.linspace(-ecu, 0.0, self.n)
        fc, _ = modelos.mander_c(ec, h["fc0"], h["ec0"], h["esp"], h["Ec"], datos_h, 1)

        return -ec, -fc
