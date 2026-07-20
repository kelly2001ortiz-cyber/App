import numpy as np
from scipy.optimize import root_scalar

from seccion import utilidades


barras_columna = utilidades.barras_columna


def prop_eje(b, h, eje):
    """Devuelve el ancho y la profundidad efectivos para el eje analizado."""
    eje = str(eje).strip().lower()

    if eje == "x":
        return b, h
    if eje == "y":
        return h, b

    raise ValueError(f"Eje de análisis no válido: {eje}")

def acero_bilineal(es, fy, Es):
    """Calcula el esfuerzo del acero mediante un modelo bilineal."""
    es = np.asarray(es, dtype=float)
    ey = fy / Es

    return np.where(
        np.abs(es) <= ey,
        Es * es,
        fy * np.sign(es),
    )

def hormigon_whitney(fc0, bw, d, c, beta_1):
    """Calcula las resultantes del bloque equivalente de Whitney."""
    a = beta_1 * c
    carga = 0.85 * fc0 * bw * a
    momento = carga * (d / 2.0 - a / 2.0)
    return carga, momento


def resultantes(bw, d, As, c, fc0, e_cu, fy, Es):
    """Calcula la carga axial y el momento nominal para una profundidad c."""
    beta_1 = np.clip(0.85 - 0.05 * (fc0 - 280.0) / 70.0, 0.65, 0.85)
    carga_hormigon, momento_hormigon = hormigon_whitney(
        fc0,
        bw,
        d,
        c,
        beta_1,
    )

    deformacion_acero = e_cu * (c + As[:, 0] - d / 2.0) / c
    esfuerzo_acero = acero_bilineal(deformacion_acero, fy, Es)

    carga_acero = np.sum(esfuerzo_acero * As[:, 1])
    momento_acero = np.sum(esfuerzo_acero * As[:, 1] * As[:, 0])

    return (
        carga_hormigon + carga_acero,
        momento_hormigon + momento_acero,
    )


def compresion_pura(bw, d, As, fc0, fy):
    """Calcula la resistencia nominal a compresión pura."""
    area_bruta = bw * d
    area_acero = np.sum(As[:, 1])
    return 0.85 * fc0 * (area_bruta - area_acero) + fy * area_acero


def tension_pura(As, fy):
    """Calcula la resistencia nominal a tracción pura."""
    return -fy * np.sum(As[:, 1])


def di(bw, d, As, fc0, e_cu, fy, Es, num_puntos_di):
    """Calcula las series nominales del diagrama de interacción."""
    def momento_para_c(c):
        return resultantes(bw, d, As, c, fc0, e_cu, fy, Es)[1]

    solucion = root_scalar(
        momento_para_c,
        bracket=[1e-6, 2.0 * d],
        method="brentq",
    )
    profundidades = np.linspace(1e-6, solucion.root, num_puntos_di)

    cargas = [tension_pura(As, fy)]
    momentos = [0.0]
    valores_c = [0.0]

    for c in profundidades[1:]:
        carga, momento = resultantes(
            bw,
            d,
            As,
            c,
            fc0,
            e_cu,
            fy,
            Es,
        )

        cargas.append(carga)
        momentos.append(momento)
        valores_c.append(c)

        if momento <= 0.0:
            break

    return (
        np.asarray(cargas, dtype=float) / 1e3,
        np.asarray(momentos, dtype=float) / 1e5,
        np.asarray(valores_c, dtype=float),
    )


def factor_phi(As, d, e_cu, c, fy, Es):
    """Calcula φ a partir de la deformación del acero más traccionado."""
    ey = fy / Es
    d_t = np.min(As[:, 0])
    c = np.asarray(c, dtype=float)

    es_t = -e_cu * (c + d_t - d / 2.0) / np.maximum(c, 1e-9)
    es_t = np.maximum(es_t, 0.0)

    return np.where(
        es_t <= ey,
        0.65,
        np.where(
            es_t >= ey + 0.003,
            0.90,
            0.65 + 0.25 * (es_t - ey) / 0.003,
        ),
    )


def d_iteracion(
    b,
    h,
    r,
    de,
    nb_x,
    nb_y,
    d_corner,
    d_edge,
    fc0,
    e_cu,
    fy,
    Es,
    eje,
    num_puntos_di,
):
    """Calcula las curvas con y sin φ y sus límites de compresión."""
    bw, d = prop_eje(b, h, eje)

    As = barras_columna(
        b,
        h,
        r,
        de,
        nb_x,
        nb_y,
        d_corner,
        d_edge,
        eje,
        True,
    )

    P, M, c = di(
        bw,
        d,
        As,
        fc0,
        e_cu,
        fy,
        Es,
        num_puntos_di,
    )

    phi = factor_phi(As, d, e_cu, c, fy, Es)
    P0 = compresion_pura(bw, d, As, fc0, fy) / 1e3

    Pn_max = 0.80 * P0
    phi_Pn_max = 0.65 * Pn_max

    return (
        P,
        M,
        phi * P,
        phi * M,
        Pn_max,
        phi_Pn_max,
    )


def _f(datos, clave):
    """Lee un dato numérico obligatorio desde un diccionario."""
    valor = datos.get(clave)

    if valor is None or valor == "":
        raise ValueError(f"Falta el dato '{clave}'")

    return float(valor)


def calcular_series_di(
    datos_hormigon,
    datos_acero,
    datos_seccion,
    eje,
    num_puntos_di,
):
    """Construye las series necesarias para mostrar el diagrama."""
    fc0 = _f(datos_hormigon, "esfuerzo_fc")
    e_cu = _f(datos_hormigon, "def_max_sin_confinar")

    fy = _f(datos_acero, "esfuerzo_fy")
    Es = _f(datos_acero, "modulo_Es")

    b = _f(datos_seccion, "columna_base")
    h = _f(datos_seccion, "columna_altura")
    r = _f(datos_seccion, "columna_recubrimiento")

    nb_x = int(_f(datos_seccion, "columna_varillas_x"))
    nb_y = int(_f(datos_seccion, "columna_varillas_y"))

    de = _f(datos_seccion, "columna_diametro_estribo") / 10.0
    d_edge = _f(datos_seccion, "columna_diametro_borde") / 10.0
    d_corner = _f(datos_seccion, "columna_diametro_esquina") / 10.0

    (
        P,
        M,
        phi_P,
        phi_M,
        Pn_max,
        phi_Pn_max,
    ) = d_iteracion(
        b,
        h,
        r,
        de,
        nb_x,
        nb_y,
        d_corner,
        d_edge,
        fc0,
        e_cu,
        fy,
        Es,
        str(eje).strip().lower(),
        num_puntos_di,
    )

    return {
        "sin_phi": (M, P),
        "con_phi": (phi_M, phi_P),
        "limites_compresion": {
            "sin_phi": float(Pn_max),
            "con_phi": float(phi_Pn_max),
        },
    }
