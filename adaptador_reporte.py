from datetime import datetime
import numpy as np

from seccion import utilidades

def extraer_geometria(
    tipo,
    eje,
    seccion_columna_data,
    seccion_viga_data,
    capas_fibras_data,
    ):

    nf_x = int(float(capas_fibras_data['fibras_x']))
    nf_y = int(float(capas_fibras_data['fibras_y']))

    if tipo == 'Columna':
        b = float(seccion_columna_data['columna_base'])
        h = float(seccion_columna_data['columna_altura'])
        r = float(seccion_columna_data['columna_recubrimiento'])
        de = float(seccion_columna_data['columna_diametro_estribo']) / 10.0
        Sc = float(seccion_columna_data['columna_espaciamiento_estribo'])

        d_edge = int(float(seccion_columna_data['columna_diametro_borde'])) / 10.0
        d_corner = int(float(seccion_columna_data['columna_diametro_esquina'])) / 10.0
        
        nb_x = int(float(seccion_columna_data['columna_varillas_x']))
        nb_y = int(float(seccion_columna_data['columna_varillas_y']))
        
        nr_x = int(float(seccion_columna_data['columna_ramales_x']))
        nr_y = int(float(seccion_columna_data['columna_ramales_y']))
        
        conf = int(float(capas_fibras_data['confinado']))

        barras_2d = utilidades.barras_columna(b, h, r, de, nb_x, nb_y, d_corner, d_edge, eje, False)
        nb = len(barras_2d)

        arreglo = f"{nb_x} capas en X y {nb_y} capas en Y"
        armado = f"4Ø{int(d_corner*10)}mm + {nb - 4}Ø{int(d_edge*10)}mm"
        armado_e = f"Ø{int(de*10)}mm@{int(Sc)}cm; Ramales: {nr_x}X + {nr_y}Y"

        As = 4 * np.pi * d_corner**2 / 4 + (nb - 4) * np.pi * d_edge**2 / 4
        Ag = b * h
        cuantia = f"ρ<sub>Tot</sub> = {round(As / Ag * 100, 2)} %"

        return {
            'tipo': tipo,
            'b': b,
            'h': h,
            'r': r,
            'de': de,
            'Sc': Sc,

            'nf_x': nf_x,
            'nf_y': nf_y,

            'conf': bool(conf),

            'barras_2d': np.asarray(barras_2d, dtype=float),
            'nb': nb,

            'arreglo': arreglo,
            'armado': armado,
            'armado_e': armado_e,
            'cuantia': cuantia,
            }

    if tipo == 'Viga':        
        b = float(seccion_viga_data['viga_base'])
        h = float(seccion_viga_data['viga_altura'])
        r = float(seccion_viga_data['viga_recubrimiento'])
        de = float(seccion_viga_data['viga_diametro_estribo']) / 10.0
        Sc = '0.0'
        
        d_sup = float(seccion_viga_data['viga_diametro_superior']) / 10.0
        d_inf = float(seccion_viga_data['viga_diametro_inferior']) / 10.0 
        
        nb_sup = int(float(seccion_viga_data['viga_varillas_superiores']))
        nb_inf = int(float(seccion_viga_data['viga_varillas_inferiores']))

        conf = int(float(capas_fibras_data['confinado']))
        
        barras_2d = utilidades.barras_viga(b, h, r, de, nb_sup, nb_inf, d_sup, d_inf, eje, False)
        nb = len(barras_2d)

        diametro_reporte = d_inf
        arreglo = f"{nb_sup} barras superiores + {nb_inf} inferiores"
        armado = f"{nb_sup}Ø{int(d_sup*10)}mm + {nb_inf}Ø{int(d_inf*10)}mm"
        armado_e = f"Ø{int(de*10)}mm"

        h_sup = h - de - r - d_sup / 2
        h_inf = h - de - r - d_inf / 2
        Ag_sup = b * h_sup
        Ag_inf = b * h_inf
        As_sup = nb_sup * np.pi * d_sup**2 / 4
        As_inf = nb_inf * np.pi * d_inf**2 / 4
        cuantia = f"ρ<sub>Sup</sub> = {round(As_sup / Ag_sup * 1000, 2)} ‰ + ρ<sub>Inf</sub> = {round(As_inf / Ag_inf * 1000, 2)} ‰"

        return {
            'tipo': tipo,
            'b': b,
            'h': h,
            'r': r,
            'de': de,
            'Sc': Sc,

            'nf_x': nf_x,
            'nf_y': nf_y,

            'conf': bool(conf),

            'barras_2d': np.asarray(barras_2d, dtype=float),
            'nb': nb,

            'arreglo': arreglo,
            'armado': armado,
            'armado_e': armado_e,
            'cuantia': cuantia,
            }

# =============================================================================
# MATERIALES
# =============================================================================
def extraer_materiales(datos_hormigon, datos_acero):
    fc0 = float(datos_hormigon['esfuerzo_fc'])
    Ec = float(datos_hormigon['modulo_Ec'])
    ec0 = float(datos_hormigon['def_max_sin_confinar'])
    esp = float(datos_hormigon['def_ultima_sin_confinar'])
   
    fcc = float(datos_hormigon['esfuerzo_fc'])
    ecu = float(datos_hormigon['def_ultima_confinada'])

    fy = float(datos_acero['esfuerzo_fy'])
    fsu = float(datos_acero['esfuerzo_ultimo_acero'])
    Es = float(datos_acero['modulo_Es'])
    ey = float(datos_acero['def_fluencia_acero'])
    esh = float(datos_acero['def_inicio_endurecimiento'])
    esu = float(datos_acero['def_ultima_acero'])

    return {
        'fc0': fc0,
        'Ec': Ec,
        'ec0': ec0,
        'esp': esp,
        'fcc': fcc,
        'ecu': ecu,
        'fy': fy,
        'fsu': fsu,
        'Es': Es,
        'ey': ey,
        'esh': esh,
        'esu': esu,
    }

# =============================================================================
# Lectura de curvas esfeurezo deformacion de los materiales
# =============================================================================
def extraer_esfuerzo_deformacion(
    datos_curvas_materiales,
    modelo_hormigon,
    modelo_acero,
    ):

    ec = datos_curvas_materiales[modelo_hormigon][0] 
    fc = datos_curvas_materiales[modelo_hormigon][1]

    es  = datos_curvas_materiales[modelo_acero][0]
    fs = datos_curvas_materiales[modelo_acero][1]

    return {
        'hormigon': {
            'deformacion': ec.tolist(),
            'esfuerzo': fc.tolist(),
        },
        'acero': {
            'deformacion': es.tolist(),
            'esfuerzo': fs.tolist(),
        },
    }


# =============================================================================
# PUNTOS CARACTERISTICOS DEL DIAGRAMA M-C
# =============================================================================
def _valor_float(valor, default=None):
    try:
        if valor is None or valor == "":
            return default
        valor = float(valor)
        if not np.isfinite(valor):
            return default
        return valor
    except (TypeError, ValueError):
        return default


def _valor_punto(punto, clave, default=None):
    if not isinstance(punto, dict):
        return default
    return _valor_float(punto.get(clave), default)



def _texto_control(etiqueta):
    return etiqueta

def _obtener_puntos_caracteristicos(puntos_caracteristicos, modelo_hormigon):
    if not isinstance(puntos_caracteristicos, dict):
        raise ValueError("No existen parametros caracteristicos de momento-curvatura.")

    if modelo_hormigon not in puntos_caracteristicos:
        raise ValueError(
            f"No existen parametros caracteristicos para el modelo '{modelo_hormigon}'."
        )

    puntos_modelo = puntos_caracteristicos[modelo_hormigon]

    for clave in ("Fluencia", "Maximo", "Ultimo"):
        if clave not in puntos_modelo:
            raise ValueError(
                f"Falta el punto caracteristico '{clave}' para el modelo '{modelo_hormigon}'."
            )

    return (
        puntos_modelo["Fluencia"],
        puntos_modelo["Maximo"],
        puntos_modelo["Ultimo"],
    )

# =============================================================================
# FUNCIÓN PRINCIPAL PARA PDF
# =============================================================================
def datos_reporte(main_window, opciones_exportacion):
    proyecto_data = main_window.proyecto_data
    seccion_columna_data = main_window.seccion_columna_data
    seccion_viga_data = main_window.seccion_viga_data
    capas_fibras_data = main_window.capas_fibras_data
    datos_hormigon = main_window.material_hormigon_data
    datos_acero = main_window.material_acero_data
    datos_momento_curvatura = main_window.mc_series
    datos_curvas_materiales = main_window.curvas_materiales
    puntos_caracteristicos = main_window.mc_parametros

    tipo = main_window.seleccion_data['tipo_seccion']
    direccion = str(main_window.seleccion_data['direccion_analisis']).strip().lower()
    eje = 'x' if direccion.endswith('x') else 'y'

    # Modelo de materiales
    modelo_hormigon = opciones_exportacion['modelo_hormigon']
    modelo_acero = opciones_exportacion['modelo_acero']

    # Geometria y el armado de la seccion
    geometria = extraer_geometria(
        tipo,
        eje,
        seccion_columna_data,
        seccion_viga_data,
        capas_fibras_data,
        )

    # Parametros de materiales guardados en la interfaz
    materiales = extraer_materiales(
        datos_hormigon,
        datos_acero,
        )

    # Se importa el diagrama momento-curvatura
    M = datos_momento_curvatura[modelo_hormigon][1]
    phi = datos_momento_curvatura[modelo_hormigon][0]

    # Se importan las curvas esfuerzo-deformacion
    curvas_materiales = extraer_esfuerzo_deformacion(
        datos_curvas_materiales,
        modelo_hormigon,
        modelo_acero,
        )

    # Se importan los puntos caracteristicos
    fluencia, maximo, ultimo = _obtener_puntos_caracteristicos(
        puntos_caracteristicos,
        modelo_hormigon,
    )

    My = _valor_punto(fluencia, 'M', 0.0)
    phiy = _valor_punto(fluencia, 'phi', 0.0)

    Mmax = _valor_punto(maximo, 'M', 0.0)
    phimax = _valor_punto(maximo, 'phi', 0.0)

    Mu = _valor_punto(ultimo, 'M', 0.0)
    phiu = _valor_punto(ultimo, 'phi', 0.0)

    c_y = _valor_punto(fluencia, 'c')
    c_max = _valor_punto(maximo, 'c')
    c_u = _valor_punto(ultimo, 'c')


    # Se calculan solo indicadores globales
    energia = float(np.sum(0.5 * (M[1:] + M[:-1]) * np.diff(phi)))
    rigidez = My / phiy if abs(phiy) > 1e-14 else 0.0
    ductilidad = phiu / phiy if abs(phiy) > 1e-14 else 0.0
    sobrer = Mmax / My if abs(My) > 1e-14 else 0.0
    reduccion = (Mmax - Mu) / Mmax * 100 if abs(Mmax) > 1e-14 else 0.0

    barras_2d = geometria['barras_2d']
    As_total = float(np.sum(barras_2d[:, 2]))
    Ag = geometria['b'] * geometria['h']

    if tipo == 'Columna':
        elemento = 'Columna rectangular'
    else:
        elemento = 'Viga rectangular'

    proyecto_nombre = proyecto_data['proyecto_nombre']
    proyecto_ingeniero = proyecto_data['proyecto_ingeniero']
    proyecto_seccion = proyecto_data['proyecto_seccion']

    P = float(seccion_columna_data['columna_carga_axial']) if tipo == 'Columna' else 0.0

    return {
        'configuracion': {
            'include_formulas': True,
            'config_seccion': [
                True,
                True,
                True,
                True,
                ],
            },
        'proyecto': {
            'programa': 'MC Analysis',
            'nombre': proyecto_nombre,
            'ingeniero': proyecto_ingeniero,
            'seccion': proyecto_seccion,
            'archivo': opciones_exportacion['nombre_archivo'],
            'fecha': datetime.now().strftime('%d/%m/%Y'),
            'version': 'v1.0',
            },
        'analisis': {
            'tipo': 'Momento-curvatura',
            'elemento': elemento,
            'eje': f'Eje {eje.upper()}',
            'modelo_hormigon': modelo_hormigon,
            'modelo_acero': modelo_acero,
            'carga_axial': P,
            'puntos': int(len(M)),
            'incremento_curvatura': float(np.mean(np.diff(phi))),
            'sentido_curvatura': main_window.seleccion_data['direccion_analisis'],
            },
        'seccion': {
            'tipo': tipo,
            'b': geometria['b'],
            'h': geometria['h'],
            'recubrimiento': geometria['r'],
            'de': geometria['de'],
            'area': Ag,
            'nx_fibras': geometria['nf_x'],
            'ny_fibras': geometria['nf_y'],
            },
        'refuerzo': {
            'n_total': int(len(barras_2d)),
            'area_total': As_total,
            'arreglo': geometria['arreglo'],
            'armado': geometria['armado'],
            'armado_e': geometria['armado_e'],
            'cuantia': geometria['cuantia'],
            'barras_2d': barras_2d,
            'conf': geometria['conf'],
            },
        'materiales': {
            'hormigon': {
                'fc': materiales['fc0'],
                'fcc': materiales['fcc'],
                'Ec': materiales['Ec'],
                'eco': materiales['ec0'],
                'esp': materiales['esp'],
                'ecu': materiales['ecu'],
            },
            'acero': {
                'fy': materiales['fy'],
                'Es': materiales['Es'],
                'ey': materiales['ey'],
                'esh': materiales['esh'],
                'esu': materiales['esu'],
                'fsu': materiales['fsu'],
                },
            },
        'curvas_materiales': curvas_materiales,
        'resultados': {
            'momento_fluencia': My,
            'curvatura_fluencia': phiy,
            'momento_maximo': Mmax,
            'curvatura_maxima': phimax,
            'momento_ultimo': Mu,
            'curvatura_ultima': phiu,
            'ductilidad_curvatura': ductilidad,
            'rigidez_efectiva': rigidez,
            'energia': energia,
            'sobreresistencia': sobrer,
            'reduccion_postmax': reduccion,
            'relacion_mu_my': Mu / My if abs(My) > 1e-14 else 0.0,
            'falla': _texto_control('Criterio ultimo'),
            'c_fluencia': c_y,
            'c_maximo': c_max,
            'c_ultimo': c_u,
            'control_fluencia': _texto_control('Fluencia equivalente'),
            'control_maximo': _texto_control('Momento maximo'), 
            },
        'curva': {
            'curvatura': phi.tolist(),
            'momento': M.tolist(),
            'curvatura_bilineal': [
                0.0,
                phiy,
                phiu,
            ],
            'momento_bilineal': [
                    0.0,
                    My,
                    Mu,
                    ],
                },
        }
