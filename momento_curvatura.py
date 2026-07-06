import numpy as np
from scipy.optimize import root_scalar
from materiales import modelos
from seccion import utilidades

park = modelos.park
hognestad = modelos.hognestad
mander_u = modelos.mander_u
mander_c = modelos.mander_c
buscar_ecu = modelos.buscar_ecu

barras_columna = utilidades.barras_columna
barras_viga = utilidades.barras_viga
malla = utilidades.malla


def resultantes_hormigon(fibras, sigma_c, e0, phi, fc0, ec0, esp, Ec, datos_h):
    yi = fibras[:, 0]
    Ai = fibras[:, 1]

    ec = e0 - phi * yi
    sigma, Et = sigma_c(ec, fc0, ec0, esp, Ec, datos_h, 1)

    N = np.sum(sigma * Ai)
    M = np.sum(sigma * Ai * yi)

    return N, M, Et

def resultantes_acero(As, sigma_s, e0, phi, fy, fsu, Es, ey, esh, esu):
    yi = As[:, 0]
    Ai = As[:, 1]

    es = e0 - phi * yi
    sigma, Et = sigma_s(es, fy, fsu, Es, ey, esh, esu, 1)

    N = np.sum(sigma * Ai)
    M = np.sum(sigma * Ai * yi)

    return N, M, Et

def resultantes(e0, phi, cover, core, As, fc0, ec0, esp, Ec,
                fy, fsu, Es, ey, esh, esu, P, datos_h,
                sg_cover, sg_core):

    N_cover, M_cover, Kt_cover = resultantes_hormigon(cover, sg_cover, e0, phi, fc0, ec0, esp, Ec, datos_h)
    N_core, M_core, Kt_core = resultantes_hormigon(core, sg_core, e0, phi, fc0, ec0, esp, Ec, datos_h)
    N_steel, M_steel, Kt_steel = resultantes_acero(As, park, e0, phi, fy, fsu, Es, ey, esh, esu)

    N_int = N_cover + N_core + N_steel
    M_total = M_cover + M_core + M_steel

    R = N_int - P

    return R, M_total

def predecir_e0(phi_i, phi_prev, e0_prev,
                         cover, core, As,
                         fc0, ec0, esp, Ec,
                         fy, fsu, Es, ey, esh, esu,
                         datos_h, sg_cover, sg_core,
                         e0_min=None, e0_max=None):

    dphi = phi_i - phi_prev

    if abs(dphi) < 1e-12:
        return e0_prev

    # Deformaciones en el estado anterior
    ec_cover = e0_prev - phi_prev * cover[:, 0]
    ec_core = e0_prev - phi_prev * core[:, 0]
    es = e0_prev - phi_prev * As[:, 0]

    # Tangentes de materiales
    _, Et_cover = sg_cover(ec_cover, fc0, ec0, esp, Ec, datos_h, 1)
    _, Et_core = sg_core(ec_core, fc0, ec0, esp, Ec, datos_h, 1)
    _, Et_steel = park(es, fy, fsu, Es, ey, esh, esu, 1)

    # Rigideces tangentes de seccion
    EA = (
        np.sum(Et_cover * cover[:, 1]) +
        np.sum(Et_core * core[:, 1]) +
        np.sum(Et_steel * As[:, 1])
    )

    EAy = (
        np.sum(Et_cover * cover[:, 1] * cover[:, 0]) +
        np.sum(Et_core * core[:, 1] * core[:, 0]) +
        np.sum(Et_steel * As[:, 1] * As[:, 0])
    )

    if not np.isfinite(EA) or abs(EA) < 1e-12:
        return e0_prev

    de0 = (EAy / EA) * dphi

    if not np.isfinite(de0):
        return e0_prev

    e0_pred = e0_prev + de0

    if e0_min is not None and e0_max is not None:
        e0_pred = float(np.clip(e0_pred, e0_min, e0_max))

    return e0_pred

def momrot(phi, cover, core, As, tol, fc0, ec0, esp, Ec,
           fy, fsu, Es, ey, esh, esu,
           P, datos_h, sg_cover, sg_core,
           e0_ref=None,
           usar_brent_global=False):

    def N_equilibrio(e0):
        N = resultantes(e0, phi, cover, core, As, fc0, ec0, esp, Ec,
                        fy, fsu, Es, ey, esh, esu, P, datos_h,
                        sg_cover, sg_core)[0]
        return N

    def M_equilibrio(e0):
        M = resultantes(e0, phi, cover, core, As, fc0, ec0, esp, Ec,
                        fy, fsu, Es, ey, esh, esu, P, datos_h,
                        sg_cover, sg_core)[1]
        return M

    def limites_e0():
        y_all = np.concatenate([
            cover[:, 0],
            core[:, 0],
            As[:, 0]
        ])

        q = -phi * y_all

        if datos_h is not None and len(datos_h) > 11 and datos_h[11] is not None:
            ecu = datos_h[11]
            eps_min = -max(abs(esp), abs(ecu))
        else:
            eps_min = -abs(esp)

        eps_max = abs(esu)

        e0_min = eps_min - np.max(q)
        e0_max = eps_max - np.min(q)

        if e0_min > e0_max:
            e0_min, e0_max = e0_max, e0_min

        return e0_min, e0_max

    def dR_de0(e0):
        ec_cover = e0 - phi * cover[:, 0]
        ec_core = e0 - phi * core[:, 0]
        es = e0 - phi * As[:, 0]

        _, Et_cover = sg_cover(ec_cover, fc0, ec0, esp, Ec, datos_h, 1)
        _, Et_core = sg_core(ec_core, fc0, ec0, esp, Ec, datos_h, 1)
        _, Et_steel = park(es, fy, fsu, Es, ey, esh, esu, 1)

        Kt = (
            np.sum(Et_cover * cover[:, 1]) +
            np.sum(Et_core * core[:, 1]) +
            np.sum(Et_steel * As[:, 1])
        )

        return Kt

    def buscar_e0_brentq(a, b, npts, e0_obj):
        if a > b:
            a, b = b, a

        e0_vals = np.linspace(a, b, npts)
        R_vals = np.array([N_equilibrio(e0) for e0 in e0_vals], dtype=float)

        roots = []

        for i in range(npts - 1):
            e1 = e0_vals[i]
            e2 = e0_vals[i + 1]

            R1 = R_vals[i]
            R2 = R_vals[i + 1]

            if not np.isfinite(R1) or not np.isfinite(R2):
                continue

            if abs(R1) <= tol:
                roots.append(e1)
                continue

            if abs(R2) <= tol:
                roots.append(e2)
                continue

            if R1 * R2 < 0.0:
                try:
                    sol = root_scalar(
                        N_equilibrio,
                        bracket=[e1, e2],
                        method="brentq"
                    )

                    if sol.converged:
                        r = sol.root
                        if abs(N_equilibrio(r)) <= tol:
                            roots.append(r)

                except ValueError:
                    pass

        if not roots:
            return None

        # Eliminar raices repetidas
        roots = np.array(sorted(roots), dtype=float)
        roots_unicas = [roots[0]]

        for r in roots[1:]:
            if abs(r - roots_unicas[-1]) > 1e-12:
                roots_unicas.append(r)

        roots_unicas = np.array(roots_unicas, dtype=float)

        root = float(roots_unicas[np.argmin(np.abs(roots_unicas - e0_obj))])

        return root

    def buscar_e0_brentq_local(e0_min, e0_max, e0_obj):
        rango = e0_max - e0_min
        
        if rango <= 0.0:
            return None

        e0_obj = float(np.clip(e0_obj, e0_min, e0_max))

        ventanas = [
            0.01 * rango,
            0.02 * rango,
            0.05 * rango,
            0.10 * rango,
            0.20 * rango,
            0.40 * rango,
            0.70 * rango,
        ]

        for ancho in ventanas:
            a = max(e0_min, e0_obj - ancho)
            b = min(e0_max, e0_obj + ancho)

            root = buscar_e0_brentq(a, b, 101, e0_obj)

            if root is not None:
                return root

        return None

    def buscar_e0_brentq_global(e0_min, e0_max, e0_obj):
        return buscar_e0_brentq(e0_min, e0_max, 501, e0_obj)

    def buscar_e0_newton(e0_min, e0_max, e0_obj):
        rango = e0_max - e0_min

        if rango <= 0:
            return None

        e0 = float(np.clip(e0_obj, e0_min, e0_max))

        max_iter = 100
        max_step = 0.01 * rango

        for _itr in range(max_iter):
            R = N_equilibrio(e0)

            if not np.isfinite(R):
                break

            if abs(R) <= tol:
                return e0

            Kt = dR_de0(e0)

            if Kt is None or not np.isfinite(Kt) or abs(Kt) < 1e-12:
                break

            de0 = -R / Kt

            if not np.isfinite(de0):
                break

            de0 = float(np.clip(de0, -max_step, max_step))

            if abs(de0) < 1e-12:
                break

            R_abs = abs(R)
            aceptado = False

            for _ in range(20):
                e0_trial = e0 + de0
                e0_trial = float(np.clip(e0_trial, e0_min, e0_max))

                if abs(e0_trial - e0) < 1e-12:
                    break

                R_trial = N_equilibrio(e0_trial)

                if not np.isfinite(R_trial):
                    de0 *= 0.5
                    continue

                if abs(R_trial) <= tol:
                    return e0_trial

                if abs(R_trial) < R_abs:
                    e0 = e0_trial
                    aceptado = True
                    break

                de0 *= 0.50

            if not aceptado:
                break

        R_final = N_equilibrio(e0)

        if np.isfinite(R_final) and abs(R_final) <= tol:
            return e0

        return None

    e0_min, e0_max = limites_e0()

    if e0_ref is None:
        e0_obj = 0.0
    else:
        e0_obj = e0_ref

    e0_obj = float(np.clip(e0_obj, e0_min, e0_max))

    e0 = buscar_e0_newton(e0_min, e0_max, e0_obj)

    if e0 is None:
        e0 = buscar_e0_brentq_local(e0_min, e0_max, e0_obj)

    if e0 is None and usar_brent_global:
        e0 = buscar_e0_brentq_global(e0_min, e0_max, e0_obj)

    if e0 is None:
        return None, None

    M = M_equilibrio(e0)

    return M, e0

def diagrama_MC(cover, core, As, tol, fc0, ec0, esp, Ec,
                fy, fsu, Es, ey, esh, esu,
                P, datos_h, sg_cover, sg_core, n,
                phi_max=None,
                usar_brent_global=False):

    n = int(n)

    # Curvatura maxima predeterminada
    if phi_max is None:
        y_max = np.max(np.abs(As[:, 0]))
        phi_max = esu / y_max

    # Curvaturas calculadas
    a = phi_max / ((n - 1) * (1 + (n - 2) / 2 * (0.5)))
    b = 0.5 * a

    phi_vec = [0.0]

    for i in range(1, n):
        phi_i = i * a + i * (i - 1) / 2 * b
        phi_vec.append(phi_i)

    # Primer punto en phi = 0
    M_0, e0_0 = momrot(
        0.0,
        cover, core, As, tol, fc0, ec0, esp, Ec,
        fy, fsu, Es, ey, esh, esu,
        P, datos_h, sg_cover, sg_core,
        e0_ref=0.0,
        usar_brent_global=True
    )

    # Inicializar resultados
    phi_vals = [0.0]
    M_vals = [-M_0]
    e0_vals = [e0_0]
    c_vals = [0.0]

    # Recorrido incremental
    for phi_i in phi_vec[1:]:

        phi_prev = phi_vals[-1]
        e0_prev = e0_vals[-1]

        e0_ref = predecir_e0(
            phi_i, phi_prev, e0_prev,
            cover, core, As,
            fc0, ec0, esp, Ec,
            fy, fsu, Es, ey, esh, esu,
            datos_h, sg_cover, sg_core
        )

        M_i, e0_i = momrot(
            phi_i,
            cover, core, As, tol, fc0, ec0, esp, Ec,
            fy, fsu, Es, ey, esh, esu,
            P, datos_h, sg_cover, sg_core,
            e0_ref=e0_ref,
            usar_brent_global=usar_brent_global
        )

        if M_i is None:
            break

        M_i = -M_i

        if M_i < 0.0:
            break

        phi_vals.append(phi_i)
        M_vals.append(M_i)
        c_vals.append(e0_i/phi_i)
        e0_vals.append(e0_i)

    M_arr = np.array(M_vals, dtype=float)
    phi_arr = np.array(phi_vals, dtype=float)
    c_arr = np.array(c_vals, dtype=float)

    return M_arr, phi_arr, c_arr


# PARAMETROS CARACTERISTICOS DE LA CURVA M-PHI
FRACCION_KI_SECANTE = 0.60
FRACCION_FALLA = 0.80
FRACCION_ZONA_MAX_FALLA = 0.95
FRACCION_KT_MAX = 0.02
MIN_PUNTOS_CURVA = 4

def _limpiar_curva(phi_raw, M_raw):
    """Limpia la curva M-phi sin alterar su sentido físico."""
    phi = np.asarray(phi_raw, dtype=float).ravel()
    M = np.asarray(M_raw, dtype=float).ravel()

    mask = np.isfinite(phi) & np.isfinite(M) & (phi >= 0)
    phi = phi[mask]
    M = M[mask]

    if len(phi) < MIN_PUNTOS_CURVA:
        raise ValueError("La curva momento-curvatura tiene pocos puntos validos.")

    # Si la curva llega con momento dominante negativo, se trabaja con magnitud.
    if np.nanmax(M) <= 0 or abs(np.nanmin(M)) > 1.05 * abs(np.nanmax(M)):
        M = np.abs(M)

    M = np.where(np.abs(M) < 1e-12, 0.0, M)
    mask = M >= 0
    phi = phi[mask]
    M = M[mask]

    if len(phi) < MIN_PUNTOS_CURVA:
        raise ValueError("La curva momento-curvatura tiene pocos puntos validos despues de limpiar.")

    # Mantiene el orden de calculo. Solo ordena si la curvatura retrocede.
    if np.any(np.diff(phi) < -1e-12):
        idx = np.argsort(phi)
        phi = phi[idx]
        M = M[idx]

    # Curvaturas repetidas: conservar el ultimo valor leido/calculado.
    phi_limpia = []
    M_limpia = []
    for phii, Mi in zip(phi, M):
        if phi_limpia and abs(phii - phi_limpia[-1]) < 1e-14:
            M_limpia[-1] = Mi
        else:
            phi_limpia.append(phii)
            M_limpia.append(Mi)

    phi = np.array(phi_limpia, dtype=float)
    M = np.array(M_limpia, dtype=float)

    if len(phi) < MIN_PUNTOS_CURVA:
        raise ValueError("La curva momento-curvatura tiene pocos puntos validos despues de eliminar repetidos.")

    if phi[0] > 0:
        phi = np.insert(phi, 0, 0.0)
        M = np.insert(M, 0, 0.0)

    return phi, M

def _interp(phi, M, phi_obj):
    phi = np.asarray(phi, dtype=float)
    M = np.asarray(M, dtype=float)
    if np.any(np.diff(phi) < 0):
        idx = np.argsort(phi)
        return float(np.interp(phi_obj, phi[idx], M[idx]))
    return float(np.interp(phi_obj, phi, M))



def _interp_c(phi_raw, c_raw, phi_obj):
    """Interpola la profundidad del eje neutro en una curvatura dada."""
    if c_raw is None:
        return None

    phi = np.asarray(phi_raw, dtype=float).ravel()
    c = np.asarray(c_raw, dtype=float).ravel()

    n = min(len(phi), len(c))
    if n == 0:
        return None

    phi = phi[:n]
    c = c[:n]

    mask = np.isfinite(phi) & np.isfinite(c)
    phi = phi[mask]
    c = c[mask]

    if len(phi) == 0:
        return None

    if len(phi) == 1:
        return float(c[0])

    if np.any(np.diff(phi) < 0):
        idx = np.argsort(phi)
        phi = phi[idx]
        c = c[idx]

    phi_unica = []
    c_unica = []
    for phii, ci in zip(phi, c):
        if phi_unica and abs(phii - phi_unica[-1]) < 1e-14:
            c_unica[-1] = ci
        else:
            phi_unica.append(phii)
            c_unica.append(ci)

    phi = np.array(phi_unica, dtype=float)
    c = np.array(c_unica, dtype=float)

    return float(np.interp(phi_obj, phi, c))

def _primer_cruce_ascendente_phi(phi, M, M_objetivo, idx_fin):
    idx_fin = max(1, int(idx_fin))
    for i in range(0, idx_fin):
        if M[i] <= M_objetivo <= M[i + 1]:
            if abs(M[i + 1] - M[i]) < 1e-14:
                return float(phi[i + 1])
            return float(phi[i] + (M_objetivo - M[i]) * (phi[i + 1] - phi[i]) / (M[i + 1] - M[i]))
    j = int(np.argmin(np.abs(M[:idx_fin + 1] - M_objetivo)))
    return float(phi[j])

def _primer_cruce_descendente_phi(phi, M, M_objetivo, idx_inicio):
    for i in range(int(idx_inicio), len(M) - 1):
        if M[i] >= M_objetivo and M[i + 1] <= M_objetivo:
            if abs(M[i + 1] - M[i]) < 1e-14:
                return float(phi[i + 1]), True
            return float(phi[i] + (M_objetivo - M[i]) * (phi[i + 1] - phi[i]) / (M[i + 1] - M[i])), True
    return float(phi[-1]), False

def _area_hasta(phi, M, phi_ref):
    phi_area = []
    M_area = []
    for phii, Mi in zip(phi, M):
        if phii < phi_ref - 1e-14:
            phi_area.append(phii)
            M_area.append(Mi)
        else:
            break
    phi_area.append(phi_ref)
    M_area.append(_interp(phi, M, phi_ref))
    return float(np.trapz(M_area, phi_area))

def _calcular_punto_falla(phi, M, M_max, idx_peak):
    M_zona_max = FRACCION_ZONA_MAX_FALLA * M_max
    M_falla = FRACCION_FALLA * M_max

    idx_zona = np.where(M >= M_zona_max)[0]
    idx_inicio = int(idx_zona[-1]) if len(idx_zona) else int(idx_peak)

    phi_f, ok = _primer_cruce_descendente_phi(phi, M, M_falla, idx_inicio)
    if ok:
        return phi_f, float(M_falla), "cruce_80_descendente"
    return float(phi[-1]), float(M[-1]), "ultimo_punto_sin_cruce_80"

def _calcular_phi_y_bilineal_area(phi, M, Ki, phi_f, M_f, phi_peak):
    area_ref = _area_hasta(phi, M, phi_f)
    denom = Ki * phi_f - M_f
    if denom <= 1e-14:
        return None

    # Igualdad de areas entre curva real y bilineal hasta phi_f.
    phi_y = (2.0 * area_ref - M_f * phi_f) / denom
    limite = min(0.999 * phi_peak, 0.999 * phi_f)

    if not np.isfinite(phi_y) or phi_y <= 1e-14:
        return None

    return float(np.clip(phi_y, 1e-12, max(limite, 1e-12)))

def _calcular_phi_max_por_kt(phi, M, idx_peak, Ki, phi_y):
    return float(phi[idx_peak]), "coordenada_momento_maximo"

def extraer_parametros_caracteristicos_mc(phi, M, c=None):
    phi_raw = np.asarray(phi, dtype=float).ravel()
    phi, M = _limpiar_curva(phi, M)

    idx_peak = int(np.argmax(M))
    phi_peak = float(phi[idx_peak])
    M_max = float(M[idx_peak])

    if idx_peak < 1 or M_max <= 0:
        raise ValueError("No se pudo identificar una rama ascendente valida en la curva M-phi.")

    # Rigidez inicial: secante al 55% de la resistencia maxima.
    M_Ki = FRACCION_KI_SECANTE * M_max
    phi_Ki = _primer_cruce_ascendente_phi(phi, M, M_Ki, idx_peak)
    if abs(phi_Ki) < 1e-14:
        raise ValueError("No se pudo calcular Ki porque phi_Ki es cero.")
    Ki = float(M_Ki / phi_Ki)

    # Punto ultimo/falla.
    phi_f, M_f, _ = _calcular_punto_falla(phi, M, M_max, idx_peak)

    # Punto de fluencia.
    phi_y = _calcular_phi_y_bilineal_area(phi, M, Ki, phi_f, M_f, phi_peak)
    if phi_y is None:
        phi_y = phi_Ki / FRACCION_KI_SECANTE
        phi_y = float(np.clip(phi_y, 1e-12, min(0.999 * phi_peak, 0.999 * phi_f)))
    M_y = float(_interp(phi, M, phi_y))

    # Curvatura maxima caracteristica.
    phi_max, _ = _calcular_phi_max_por_kt(phi, M, idx_peak, Ki, phi_y)

    c_y = _interp_c(phi_raw, c, phi_y)
    c_max = _interp_c(phi_raw, c, phi_max)
    c_u = _interp_c(phi_raw, c, phi_f)

    return {
        "Rigidez": Ki,
        "Fluencia": {
            "phi": float(phi_y),
            "M": M_y,
            "c": c_y,
        },
        "Maximo": {
            "phi": float(phi_max),
            "M": M_max,
            "c": c_max,
        },
        "Ultimo": {
            "phi": float(phi_f),
            "M": float(M_f),
            "c": c_u,
        },
        "Ductilidad": float(phi_f / phi_y) if phi_y > 0 else np.inf,
    }

MODELOS_HORMIGON = {
    "hognestad": hognestad,
    "mander_u": mander_u,
    "mander_c": mander_c,
}

def _f(datos, clave, default=None):
    valor = datos.get(clave, default)
    if valor is None or valor == "":
        raise ValueError(f"Falta el dato '{clave}'")
    return float(valor)

def _normalizar_texto(valor):
    return str(valor).strip().lower()

def _normalizar_tipo(tipo):
    t = _normalizar_texto(tipo)
    if "col" in t:
        return "columna"
    if "vig" in t:
        return "viga"
    raise ValueError(f"Tipo de seccion no valido: {tipo}")

def _normalizar_eje(eje):
    e = _normalizar_texto(eje)
    if e in ("x", "eje x", "direccion x", "dirección x") or e.endswith(" x"):
        return "x"
    if e in ("y", "eje y", "direccion y", "dirección y") or e.endswith(" y"):
        return "y"
    raise ValueError(f"Eje de analisis no valido: {eje}")

def _sigma_hormigon_seguro(nombre_modelo):
    nombre = _normalizar_texto(nombre_modelo)
    try:
        return MODELOS_HORMIGON[nombre]
    except KeyError as exc:
        raise ValueError(f"Modelo de hormigon no valido: {nombre_modelo}") from exc

def _malla_confinada(modelo_cover, modelo_core):

    modelo_cover = _normalizar_texto(modelo_cover)
    modelo_core = _normalizar_texto(modelo_core)

    return modelo_cover == "mander_c" or modelo_core == "mander_c"

def _datos_hormigon(datos_hormigon):
    fc0 = _f(datos_hormigon, "esfuerzo_fc")
    Ec = _f(datos_hormigon, "modulo_Ec")
    ec0 = _f(datos_hormigon, "def_max_sin_confinar")
    esp = _f(datos_hormigon, "def_ultima_sin_confinar")
    ecu_lim = _f(datos_hormigon, "def_ultima_confinada_lim")
    return fc0, ec0, esp, Ec, ecu_lim

def _datos_acero(datos_acero):
    fy = _f(datos_acero, "esfuerzo_fy")
    fsu = _f(datos_acero, "esfuerzo_ultimo_acero")
    Es = _f(datos_acero, "modulo_Es")
    ey = _f(datos_acero, "def_fluencia_acero")
    esh = _f(datos_acero, "def_inicio_endurecimiento")
    esu = _f(datos_acero, "def_ultima_acero")
    return fy, fsu, Es, ey, esh, esu

def _datos_columna(datos_seccion):
    b = _f(datos_seccion, "columna_base")
    h = _f(datos_seccion, "columna_altura")
    r = _f(datos_seccion, "columna_recubrimiento")
    nb_x = int(_f(datos_seccion, "columna_varillas_x"))
    nb_y = int(_f(datos_seccion, "columna_varillas_y"))
    de = _f(datos_seccion, "columna_diametro_estribo") / 10.0
    Sc = _f(datos_seccion, "columna_espaciamiento_estribo")
    d_edge = _f(datos_seccion, "columna_diametro_borde") / 10.0
    d_corner = _f(datos_seccion, "columna_diametro_esquina") / 10.0
    nr_x = int(_f(datos_seccion, "columna_ramales_x"))
    nr_y = int(_f(datos_seccion, "columna_ramales_y"))
    P = _f(datos_seccion, "columna_carga_axial", 0.0)
    nb = (nb_x - 2) * 2 + nb_y * 2
    return b, h, r, nb_x, nb_y, de, Sc, d_edge, d_corner, nr_x, nr_y, P, nb

def _preparar_columna(datos_seccion, datos_fibras, eje, conf_malla):
    nf_x = int(_f(datos_fibras, "fibras_x"))
    nf_y = int(_f(datos_fibras, "fibras_y"))
    b, h, r, nb_x, nb_y, de, Sc, d_edge, d_corner, nr_x, nr_y, P, nb = _datos_columna(datos_seccion)
    As_malla = barras_columna(b, h, r, de, nb_x, nb_y, d_corner, d_edge, eje, False)
    cover, core = malla(b, h, r, de, nf_x, nf_y, eje, As_malla, conf_malla, True)
    As = barras_columna(b, h, r, de, nb_x, nb_y, d_corner, d_edge, eje, True)
    return cover, core, As, P, (b, h, r, de, Sc, d_corner, d_edge, nb, nr_x, nr_y)

def _preparar_viga(datos_seccion, datos_fibras, eje, conf_malla=False):
    nf_x = int(_f(datos_fibras, "fibras_x"))
    nf_y = int(_f(datos_fibras, "fibras_y"))
    b = _f(datos_seccion, "viga_base")
    h = _f(datos_seccion, "viga_altura")
    r = _f(datos_seccion, "viga_recubrimiento")
    de = _f(datos_seccion, "viga_diametro_estribo") / 10.0
    nb_sup = int(_f(datos_seccion, "viga_varillas_superiores"))
    nb_inf = int(_f(datos_seccion, "viga_varillas_inferiores"))
    d_sup = _f(datos_seccion, "viga_diametro_superior") / 10.0
    d_inf = _f(datos_seccion, "viga_diametro_inferior") / 10.0

    As_malla = barras_viga(b, h, r, de, nb_sup, nb_inf, d_sup, d_inf, eje, False)
    cover, core = malla(b, h, r, de, nf_x, nf_y, eje, As_malla, conf_malla, True)
    As = barras_viga(b, h, r, de, nb_sup, nb_inf, d_sup, d_inf, eje, True)
    return cover, core, As, 0.0, None

def _datos_h_inicial_columna(fy, datos_base_columna):
    b, h, r, de, Sc, d_corner, d_edge, nb, nr_x, nr_y = datos_base_columna
    ecu = None
    fcc = None
    return (fy, b, h, r, Sc, de, d_corner, d_edge, nb, nr_x, nr_y, ecu, fcc)

def _datos_h_mander_columna(
        fc0, ec0, esp, Ec,
        fy, fsu, Es, ey, esh, esu,
        datos_base_columna,
        ecu_lim):

    datos_h = _datos_h_inicial_columna(fy, datos_base_columna)

    ecu = buscar_ecu(
        fc0=fc0,
        ec0=ec0,
        esp=esp,
        Ec=Ec,
        fy=fy,
        fsu=fsu,
        Es=Es,
        ey=ey,
        esh=esh,
        esu=esu,
        datos_h=datos_h,
        ecu_lim=ecu_lim,
    )

    b, h, r, de, Sc, d_corner, d_edge, nb, nr_x, nr_y = datos_base_columna
    fcc = None
    datos_h = (fy, b, h, r, Sc, de, d_corner, d_edge, nb, nr_x, nr_y, ecu, fcc)

    fcc = mander_c(0, fc0, ec0, esp, Ec, datos_h, 3)
    datos_h = (fy, b, h, r, Sc, de, d_corner, d_edge, nb, nr_x, nr_y, ecu, fcc)

    return datos_h, ecu, fcc

def _parametros_mc(parametros_analisis):
    return int(parametros_analisis["num_puntos_mc"])

def _phi_max_analisis(parametros_analisis):
    if parametros_analisis["curvatura_max_modo"] != "manual":
        return None

    # La interfaz guarda la curvatura en 1/m; el cálculo interno usa 1/cm.
    return float(parametros_analisis["curvatura_max_manual"]) / 100.0

def calcular_momento_curvatura(datos_hormigon, datos_acero, datos_seccion,
                               datos_fibras, tipo_seccion, eje,
                               modelo_cover, modelo_core, parametros_analisis):
    
    tol = 1e-3
    tipo = _normalizar_tipo(tipo_seccion)
    eje = _normalizar_eje(eje)
    modelo_cover = _normalizar_texto(modelo_cover)
    modelo_core = _normalizar_texto(modelo_core)
    n_mc = _parametros_mc(parametros_analisis)
    phi_max = _phi_max_analisis(parametros_analisis)

    fc0, ec0, esp, Ec, ecu_lim = _datos_hormigon(datos_hormigon)
    fy, fsu, Es, ey, esh, esu = _datos_acero(datos_acero)

    if tipo == "viga" and (modelo_cover == "mander_c" or modelo_core == "mander_c"):
        raise ValueError("Mander confinado no esta habilitado para vigas en esta integracion.")

    conf_malla = _malla_confinada(modelo_cover, modelo_core)

    if tipo == "columna":
        cover, core, As, P_real, datos_base_columna = _preparar_columna(
            datos_seccion, datos_fibras, eje, conf_malla
        )
    else:
        cover, core, As, P_real, datos_base_columna = _preparar_viga(
            datos_seccion, datos_fibras, eje, conf_malla
        )

    datos_h = None
    ecu_diagrama = esp
    fcc_confinada = None

    if tipo == "columna":
        datos_h = _datos_h_inicial_columna(fy, datos_base_columna)
        if modelo_cover == "mander_c" or modelo_core == "mander_c":
            datos_h, ecu_diagrama, fcc_confinada = _datos_h_mander_columna(
                fc0, ec0, esp, Ec,
                fy, fsu, Es, ey, esh, esu,
                datos_base_columna,
                ecu_lim,
            )
    else:
        datos_h = None
        ecu_diagrama = esp

    M, phi, c = diagrama_MC(
        cover, core, As, tol, fc0, ec0, esp, Ec,
        fy, fsu, Es, ey, esh, esu,
        P_real, datos_h,
        _sigma_hormigon_seguro(modelo_cover),
        _sigma_hormigon_seguro(modelo_core),
        n_mc,
        phi_max=phi_max,
    )

    phi_fin = phi * 100.0
    M_fin = M / 1e5

    try:
        parametros_mc = extraer_parametros_caracteristicos_mc(phi_fin, M_fin, c)
    except Exception as exc:
        parametros_mc = {
            "error": str(exc),
            "punto_final_analisis": {
                "phi": float(phi_fin[-1]) if len(phi_fin) else None,
                "M": float(M_fin[-1]) if len(M_fin) else None,
            },
        }

    if fcc_confinada is not None:
        parametros_mc["ecu_confinada"] = float(ecu_diagrama)
        parametros_mc["ecu_limite"] = float(ecu_lim)
        parametros_mc["fcc_confinada"] = float(fcc_confinada)

    return phi_fin, M_fin, c, parametros_mc

def calcular_series_mc(
    datos_hormigon,
    datos_acero,
    datos_seccion,
    datos_fibras,
    tipo_seccion,
    eje,
    parametros_analisis,
    ):

    tipo = _normalizar_tipo(tipo_seccion)
    eje = _normalizar_eje(eje)
    configs = [
        ("Hognestad", "hognestad", "hognestad"),
        ("Mander no confinado", "mander_u", "mander_u"),
    ]
    if tipo == "columna":
        configs.append(("Mander confinado", "mander_u", "mander_c"))

    series = {}
    parametros = {}
    for nombre, cover_model, core_model in configs:
        phi, M, _, p = calcular_momento_curvatura(
            datos_hormigon,
            datos_acero,
            datos_seccion,
            datos_fibras,
            tipo,
            eje,
            cover_model,
            core_model,
            parametros_analisis,
            )

        series[nombre] = (phi, M)
        parametros[nombre] = p

    return series, parametros

def diagrama_MC_unico(cover, core, As, tol, fc0, ec0, esp, Ec,
                      fy, fsu, Es, ey, esh, esu,
                      P, datos_h, sg_cover, sg_core, n=100, ecu=None):
    return diagrama_MC(
        cover, core, As, tol, fc0, ec0, esp, Ec,
        fy, fsu, Es, ey, esh, esu,
        P, datos_h, sg_cover, sg_core, n
    )
