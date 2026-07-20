import os
from datetime import datetime
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.path import Path as MplPath
from matplotlib.collections import LineCollection
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak

from seccion import utilidades

# =============================================================================
# AJUSTES EDITABLES
# =============================================================================
# Margenes del documento
MARGEN_IZQ = 2.54 * cm
MARGEN_DER = 2.54 * cm
MARGEN_SUP = 2.54 * cm
MARGEN_INF = 2.54 * cm

ESP_COLUMNAS = 0.65 * cm

ANCHO_COLUMNA = None
ANCHO_CONTENIDO = None

# Colores principales
COLOR_TITULO_SECCION = colors.HexColor('#E6E6E6')
COLOR_TITULO_TABLA = colors.HexColor('#F0F0F0')
COLOR_COLUMNA_LABEL = colors.HexColor('#F7F7F7')
COLOR_BORDE = colors.HexColor('#B8B8B8')
COLOR_TEXTO = colors.HexColor('#111111')
COLOR_TEXTO_SECUNDARIO = colors.HexColor('#333333')
COLOR_LINEA_ENCABEZADO = colors.HexColor('#555555')
COLOR_FONDO = colors.white

# Fuentes
FUENTE_TEXTO = 'Helvetica'
FUENTE_NEGRITA = 'Helvetica-Bold'
FUENTE_CAPTION = 'Helvetica-Oblique'

# Tamaños de texto
TAM_TITULO_SECCION = 10.0
TAM_SUBTITULO = 8.6
TAM_TEXTO_NORMAL = 8.6
TAM_TEXTO_SMALL = 7.8
TAM_TABLA = 7.8
TAM_CAPTION = 7.4

TAM_ENCABEZADO_TITULO = 8.8
TAM_ENCABEZADO_SUBTITULO = 7.8
TAM_PIE = 7.0

# Espaciamientos generales
ESP_TITULO_TEXTO = 0.28 * cm
ESP_TEXTO_TABLA = 0.38 * cm
ESP_SUBTITULO_TABLA = 0.12 * cm
ESP_ENTRE_BLOQUES = 0.60 * cm
ESP_TABLAS_FIGURA = 0.45 * cm
ESP_FIGURA_CAPTION = 0.18 * cm
ESP_CAPTION_SIGUIENTE = 0.48 * cm

# Tablas
ALTO_FILA_TABLA = 0.55 * cm
PADDING_X = 0.16 * cm
PADDING_Y = 0.075 * cm

LINEA_GRID = 0.28
LINEA_HEADER = 0.45

ALTO_FILA_TABLA_MOD = None
ALTO_FILA_TABLA_SEC = 0.55 * cm
ALTO_FILA_TABLA_MAT = 0.60 * cm
ALTO_FILA_TABLA_CAR = 0.55 * cm
ALTO_FILA_TABLA_RES1 = 0.55 * cm
ALTO_FILA_TABLA_RES2 = 0.55 * cm
ALTO_FILA_TABLA_FORM = None
ALTO_FILA_TABLA_REG = 0.60 * cm

# Tamaño de imagen de sección
ANCHO_IMG_SECCION = 7.4 * cm
ALTO_IMG_SECCION = 7.4 * cm

ANCHO_GRAFICA_DOBLE = ANCHO_COLUMNA
ALTO_GRAFICA_DOBLE = 6.25 * cm

ANCHO_GRAFICA_GRANDE = 14.5 * cm
ALTO_GRAFICA_GRANDE = 7.5 * cm

ANCHO_GRAFICA_MEDIA = 12.5 * cm
ALTO_GRAFICA_MEDIA = 7.0 * cm

ESP_TEXTO_RESULTADOS = 0.30 * cm
ESP_ENTRE_TABLAS_RESULTADOS = 0.42 * cm

def actualizar_layout(doc):
    global ANCHO_CONTENIDO
    global ANCHO_COLUMNA
    global ANCHO_GRAFICA_DOBLE
    global ANCHO_GRAFICA_GRANDE

    ANCHO_CONTENIDO = doc.width
    ANCHO_COLUMNA = (ANCHO_CONTENIDO - ESP_COLUMNAS) / 2
    ANCHO_GRAFICA_DOBLE = ANCHO_COLUMNA
    ANCHO_GRAFICA_GRANDE = min(ANCHO_CONTENIDO, 14.5 * cm)

# =============================================================================
# Utilidades generales
# =============================================================================
def fmt_E(valor, dec=5):
    if valor is None or valor == '':
        return '-'

    try:
        numero = float(valor)
    except (TypeError, ValueError):
        return '-'

    if not np.isfinite(numero):
        return '-'

    texto = f"{numero:.{dec}f}"
    texto = texto.rstrip('0').rstrip('.')
    return texto if texto else '0'

def fmt(valor, dec=2):
    if valor is None or valor == '':
        return '-'

    try:
        numero = round(float(valor), dec)
    except (TypeError, ValueError):
        return '-'

    if not np.isfinite(numero):
        return '-'

    if numero.is_integer():
        return str(int(numero))
    return f'{numero:.{dec}f}'

def asegurar_carpeta(ruta):
    carpeta = os.path.dirname(os.path.abspath(ruta))
    if carpeta and (not os.path.exists(carpeta)):
        os.makedirs(carpeta, exist_ok=True)

def par(texto, estilo):
    if texto is None:
        texto = ' '
    return Paragraph(str(texto), estilo)

def imagen_ajustada(ruta, ancho_max, alto_max, alineacion='CENTER'):
    img = Image(ruta)
    img._restrictSize(ancho_max, alto_max)
    img.hAlign = alineacion
    return img

# =============================================================================
# ESTILOS DEL PDF
# =============================================================================
# Estilos de fuentes
def crear_estilos():
    base = getSampleStyleSheet()
    
    return {
    'TituloPortada': ParagraphStyle(
        'TituloPortada',
        parent=base['Title'],
        fontName=FUENTE_NEGRITA,
        fontSize=20,
        leading=24,
        alignment=TA_CENTER,
        spaceAfter=8,
        textColor=COLOR_TEXTO
        ),

    'SubtituloPortada': ParagraphStyle(
        'SubtituloPortada',
        parent=base['Normal'],
        fontName=FUENTE_TEXTO,
        fontSize=10.5,
        leading=13,
        alignment=TA_CENTER,
        textColor=COLOR_TEXTO_SECUNDARIO,
        spaceAfter=8
        ),

    'Normal': ParagraphStyle(
        'NormalCustom',
        parent=base['Normal'],
        fontName=FUENTE_TEXTO,
        fontSize=TAM_TEXTO_NORMAL,
        leading=11.5,
        alignment=TA_JUSTIFY,
        textColor=COLOR_TEXTO,
        spaceAfter=0
        ),

    'Subtitulo1': ParagraphStyle(
        'Subtitulo1',
        parent=base['Normal'],
        fontName=FUENTE_NEGRITA,
        fontSize=TAM_SUBTITULO,
        leading=11.2,
        alignment=TA_LEFT,
        textColor=COLOR_TEXTO,
        spaceBefore=0,
        spaceAfter=0
        ),

    'NormalSmall': ParagraphStyle(
        'NormalSmall',
        parent=base['Normal'],
        fontName=FUENTE_TEXTO,
        fontSize=TAM_TEXTO_SMALL,
        leading=9.8,
        alignment=TA_LEFT,
        textColor=COLOR_TEXTO
        ),

    'Nota': ParagraphStyle(
        'Nota',
        parent=base['Normal'],
        fontName=FUENTE_CAPTION,
        fontSize=TAM_TEXTO_SMALL,
        leading=9.6,
        textColor=COLOR_TEXTO_SECUNDARIO
        ),

    'IndiceTitulo': ParagraphStyle(
        'IndiceTitulo',
        parent=base['Heading1'],
        fontName=FUENTE_NEGRITA,
        fontSize=18,
        leading=22,
        alignment=TA_LEFT,
        textColor=COLOR_TEXTO
    ),

    'Caption': ParagraphStyle(
        'Caption',
        parent=base['Normal'],
        fontName=FUENTE_CAPTION,
        fontSize=TAM_CAPTION,
        leading=9.2,
        alignment=TA_CENTER,
        textColor=COLOR_TEXTO_SECUNDARIO
        )
    }

# Estilos de tablas
def caja_titulo(texto):
    t = Table(
        [[texto]],
        colWidths=[ANCHO_CONTENIDO],
        hAlign='LEFT',
        )

    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), COLOR_TITULO_SECCION),
        ('TEXTCOLOR', (0, 0), (-1, -1), COLOR_TEXTO),
        ('FONTNAME', (0, 0), (-1, -1), FUENTE_NEGRITA),
        ('FONTSIZE', (0, 0), (-1, -1), TAM_TITULO_SECCION),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),

        ('LEFTPADDING', (0, 0), (-1, -1), PADDING_X),
        ('RIGHTPADDING', (0, 0), (-1, -1), PADDING_X),
        ('TOPPADDING', (0, 0), (-1, -1), PADDING_Y),
        ('BOTTOMPADDING', (0, 0), (-1, -1), PADDING_Y),

        ('BOX', (0, 0), (-1, -1), 0.25, COLOR_TITULO_SECCION),
        ]))

    return t

def _celda(texto, negrita=False, centro=False, size=None):
    estilo = ParagraphStyle(
        'CeldaTabla',
        fontName=FUENTE_NEGRITA if negrita else FUENTE_TEXTO,
        fontSize=size,
        leading=size + 2.1,
        alignment=TA_CENTER if centro else TA_LEFT,
        textColor=COLOR_TEXTO,
        )

    return Paragraph(str(texto), estilo)

def _celda_formula(texto, negrita=False, centro=False, formula=False):
    estilo = ParagraphStyle(
        'CeldaFormula',
        fontName=FUENTE_NEGRITA if negrita else FUENTE_TEXTO,
        fontSize=TAM_TABLA,
        leading=TAM_TABLA + 2.1,
        alignment=TA_CENTER if centro else TA_LEFT,
        textColor=COLOR_TEXTO
    )

    if formula:
        estilo.fontName = FUENTE_TEXTO
        estilo.fontSize = TAM_TABLA
        estilo.leading = TAM_TABLA + 2.2
        estilo.alignment = TA_CENTER

    return Paragraph(str(texto), estilo)

def tabla_pares(items, colWidths=None, hAlign='LEFT', rowHeights=None):
    data = [[
        _celda('Parámetro', negrita=True, centro=True, size=TAM_TABLA),
        _celda('Valor', negrita=True, centro=True, size=TAM_TABLA)
        ]
    ]
    
    for k, v in items:
        data.append([
            _celda(k, negrita=False, centro=False, size=TAM_TABLA),
            _celda(v, negrita=False, centro=False, size=TAM_TABLA)
        ])
    
    t = Table(
        data,
        colWidths=colWidths,
        rowHeights=rowHeights,
        hAlign=hAlign)

    t.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), LINEA_GRID, COLOR_BORDE),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),

        ('BACKGROUND', (0, 0), (-1, 0), COLOR_TITULO_TABLA),
        ('FONTNAME', (0, 0), (-1, 0), FUENTE_NEGRITA),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('LINEBELOW', (0, 0), (-1, 0), LINEA_HEADER, COLOR_BORDE),

        ('LEFTPADDING', (0, 0), (-1, -1), PADDING_X),
        ('RIGHTPADDING', (0, 0), (-1, -1), PADDING_X),
        ('TOPPADDING', (0, 0), (-1, -1), PADDING_Y),
        ('BOTTOMPADDING', (0, 0), (-1, -1), PADDING_Y),
    ]))

    return t

def tabla_resultados(data, colWidths=None, rowHeights=None):
    data2 = []
    
    for i, fila in enumerate(data):
        data2.append([_celda(c, negrita=i == 0, centro=i == 0, size=TAM_TABLA) for c in fila])
    
    t = Table(
        data2,
        colWidths=colWidths,
        hAlign='LEFT',
        repeatRows=1,
        rowHeights=rowHeights)

    estilo = [
        ('FONTNAME', (0, 0), (-1, -1), FUENTE_TEXTO),
        ('FONTSIZE', (0, 0), (-1, -1), TAM_TABLA),
        ('LEADING', (0, 0), (-1, -1), TAM_TABLA + 1.6),
        ('GRID', (0, 0), (-1, -1), LINEA_GRID, COLOR_BORDE),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        
        ('LEFTPADDING', (0, 0), (-1, -1), PADDING_X),
        ('RIGHTPADDING', (0, 0), (-1, -1), PADDING_X),
        ('TOPPADDING', (0, 0), (-1, -1), PADDING_Y),
        ('BOTTOMPADDING', (0, 0), (-1, -1), PADDING_Y),
        
        ('BACKGROUND', (0, 0), (-1, 0), COLOR_TITULO_TABLA),
        ('TEXTCOLOR', (0, 0), (-1, 0), COLOR_TEXTO),
        ('FONTNAME', (0, 0), (-1, 0), FUENTE_NEGRITA),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('LINEBELOW', (0, 0), (-1, 0), LINEA_HEADER, COLOR_BORDE),
        ]

    t.setStyle(TableStyle(estilo))

    return t

def tabla_reporte(titulo, filas, colWidths, hAlign='LEFT', rowHeights=None):
    data = []

    if titulo:
        data.append([
            _celda(titulo, negrita=True, centro=True, size=TAM_TABLA),
            ' '
            ])

    for etiqueta, valor in filas:
        data.append([
            _celda(etiqueta, negrita=True, centro=False, size=TAM_TABLA),
            _celda(valor, negrita=False, centro=False, size=TAM_TABLA)
            ])

    t = Table(
        data,
        colWidths=colWidths,
        rowHeights=rowHeights,
        hAlign=hAlign,
        )

    fila_inicio = 1 if titulo else 0

    estilo = [
        ('GRID', (0, 0), (-1, -1), LINEA_GRID, COLOR_BORDE),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),

        ('BACKGROUND', (0, fila_inicio), (0, -1), COLOR_COLUMNA_LABEL),
        ('TEXTCOLOR', (0, 0), (-1, -1), COLOR_TEXTO),

        ('LEFTPADDING', (0, 0), (-1, -1), PADDING_X),
        ('RIGHTPADDING', (0, 0), (-1, -1), PADDING_X),
        ('TOPPADDING', (0, 0), (-1, -1), PADDING_Y),
        ('BOTTOMPADDING', (0, 0), (-1, -1), PADDING_Y),
        ]

    if titulo:
        estilo += [
            ('SPAN', (0, 0), (1, 0)),
            ('BACKGROUND', (0, 0), (1, 0), COLOR_TITULO_TABLA),
            ('ALIGN', (0, 0), (1, 0), 'CENTER'),
            ('LINEBELOW', (0, 0), (-1, 0), LINEA_HEADER, COLOR_BORDE),
            ]

    t.setStyle(TableStyle(estilo))

    return t

def bloque_vertical(titulo, contenido, estilos):
    t = Table([
        [par(titulo, estilos['Subtitulo1'])],
        [contenido]],
        colWidths=[ANCHO_COLUMNA],
        hAlign='LEFT'
    )

    t.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),

        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),

        # Espacio entre título y contenido
        ('BOTTOMPADDING', (0, 0), (0, 0), ESP_SUBTITULO_TABLA),
    ]))

    return t

def bloque_doble(izquierda, derecha):
    t = Table(
        [[izquierda, '', derecha]],
        colWidths=[ANCHO_COLUMNA, ESP_COLUMNAS, ANCHO_COLUMNA],
        hAlign='LEFT'
    )

    t.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),

        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0)
    ]))

    return t

def tabla_formula(data, colWidths=None, hAlign=None, rowHeights=None):
    t = Table(
        data,
        colWidths=colWidths,
        hAlign=hAlign,
        rowHeights=rowHeights
    )

    t.setStyle(TableStyle([
        # Bordes generales
        ('GRID', (0, 0), (-1, -1), LINEA_GRID, COLOR_BORDE),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),

        # Encabezado principal
        ('BACKGROUND', (0, 0), (-1, 0), COLOR_TITULO_TABLA),
        ('LINEBELOW', (0, 0), (-1, 0), LINEA_HEADER, COLOR_BORDE),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),

        # Grupos
        ('SPAN', (0, 1), (-1, 1)),
        ('SPAN', (0, 6), (-1, 6)),
        ('BACKGROUND', (0, 1), (-1, 1), COLOR_COLUMNA_LABEL),
        ('BACKGROUND', (0, 6), (-1, 6), COLOR_COLUMNA_LABEL),
        ('ALIGN', (0, 1), (-1, 1), 'CENTER'),
        ('ALIGN', (0, 6), (-1, 6), 'CENTER'),

        # Primera columna de datos
        ('BACKGROUND', (0, 2), (0, 5), colors.white),
        ('BACKGROUND', (0, 7), (0, -1), colors.white),

        # Padding uniforme
        ('LEFTPADDING', (0, 0), (-1, -1), PADDING_X),
        ('RIGHTPADDING', (0, 0), (-1, -1), PADDING_X),
        ('TOPPADDING', (0, 0), (-1, -1), PADDING_Y),
        ('BOTTOMPADDING', (0, 0), (-1, -1), PADDING_Y),
        ]))

    return t

# =============================================================================
# ENCABEZADO Y PIE DE PAGINA
# =============================================================================
def encabezado_pie(canvas, doc, datos):
    page = canvas.getPageNumber()
    w, h = A4

    x_izq = doc.leftMargin
    x_der = w - doc.rightMargin

    proyecto = datos.get('proyecto', {})
    analisis = datos.get('analisis', {})
    
    # Encabezado de pagina
    if page >= 3:
        canvas.saveState()

        y_titulo = h - 1.25 * cm
        y_subtitulo = h - 1.70 * cm
        y_linea = h - 1.90 * cm

        # Titulo izquierdo
        canvas.setFillColor(COLOR_TEXTO)
        canvas.setFont(FUENTE_NEGRITA, TAM_ENCABEZADO_TITULO)
        canvas.drawString(
            x_izq,
            y_titulo,
            proyecto.get('nombre'),
            )

        # Subtitulo izquierdo
        canvas.setFont(FUENTE_TEXTO, TAM_ENCABEZADO_SUBTITULO)
        canvas.drawString(
            x_izq,
            y_subtitulo,
            f"Analisis: {analisis.get('tipo')} | "
            f"Eje de análisis: {analisis.get('eje')} "
            )

        # Numero de pagina derecha
        canvas.setFont(FUENTE_TEXTO, TAM_ENCABEZADO_SUBTITULO)
        canvas.drawRightString(
            x_der,
            y_titulo,
            f'Pagina {page}'
            )

        # Feha derecha
        canvas.setFont(FUENTE_TEXTO, TAM_ENCABEZADO_SUBTITULO)
        canvas.drawRightString(
            x_der,
            y_subtitulo,
            proyecto.get('fecha')
            )

        # Linea inferior encabezado
        canvas.setStrokeColor(COLOR_LINEA_ENCABEZADO)
        canvas.setLineWidth(0.45)
        canvas.line(
            x_izq,
            y_linea,
            x_der,
            y_linea,
            )

        canvas.restoreState()
    
    # Pie de pagina
    if page >= 2:
        canvas.saveState()

        y_linea_pie = 1.25 * cm
        y_pie = 0.85 * cm

        canvas.setStrokeColor(COLOR_LINEA_ENCABEZADO)
        canvas.setLineWidth(0.35)
        canvas.line(
            x_izq,
            y_linea_pie,
            x_der,
            y_linea_pie,
            )

        canvas.setFillColor(COLOR_TEXTO_SECUNDARIO)
        canvas.setFont(FUENTE_TEXTO, TAM_PIE)
        canvas.drawString(
            x_izq,
            y_pie,
            'Reporte de resultados - Momento-curvatura',
            )
        
        canvas.drawRightString(
            x_der,
            y_pie,
            f'Pagina {page}'
            )

        canvas.restoreState()

# =============================================================================
# HOJA 1 - PORTADA
# =============================================================================
def linea_portada(grosor=0.05 * cm):
    t = Table(
        [['']],
        colWidths=[ANCHO_CONTENIDO],
        rowHeights=[grosor],
        hAlign='LEFT'
    )

    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), COLOR_LINEA_ENCABEZADO),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))

    return t

def construir_portada(story, datos, estilos, ruta_seccion):
    proyecto = datos.get('proyecto', {})
    analisis = datos.get('analisis', {})
    sec = datos.get('seccion', {})

    story.append(Spacer(1, 1.75 * cm))
    story.append(par('MocaPy v1.0', estilos['TituloPortada']))
    
    story.append(Spacer(1, 2.50 * cm))
    
    story.append(linea_portada())
    story.append(Spacer(1, 0.28 * cm))

    story.append(par(
        'REPORTE DE RESULTADOS',
        estilos['SubtituloPortada']
        ))

    story.append(par(
        'Análisis momento-curvatura de secciones de hormigón armado',
        estilos['SubtituloPortada']
        ))
    
    story.append(Spacer(1, 0.18 * cm))
    story.append(linea_portada())

    story.append(Spacer(1, 2.40 * cm))
    story.append(
        imagen_ajustada(
            ruta_seccion,
            8 * cm,
            8 * cm,
            'CENTER'
            ))

    story.append(Spacer(1, 5.40 * cm))
    nota = (
        'El presente reporte resume los resultados numéricos y graficos '
        'del análisis. Se omite el desarrollo iterativo interno para '
        'concentrar el documento en la interpretacion de la respuesta, '
        'puntos característicos, indicadores y condicion de falla.')

    story.append(par(nota, estilos['Nota']))
    story.append(PageBreak())

# =============================================================================
# HOJA 2 - INDICE
# =============================================================================
def _estilos_indice():
    estilo_texto = ParagraphStyle(
        'IndiceTexto',
        fontName=FUENTE_TEXTO,
        fontSize=9.6,
        leading=13,
        alignment=TA_LEFT,
        textColor=COLOR_TEXTO
    )

    estilo_pagina = ParagraphStyle(
        'IndicePagina',
        fontName=FUENTE_TEXTO,
        fontSize=9.6,
        leading=13,
        alignment=TA_RIGHT,
        textColor=COLOR_TEXTO
    )

    return estilo_texto, estilo_pagina

def _fila_indice(texto, pagina, nivel=0):
    estilo_texto, estilo_pagina = _estilos_indice()

    return [
        Paragraph(texto, estilo_texto),
        Paragraph(str(pagina), estilo_pagina)
        ]

def construir_indice(story, estilos, include_formulas):
    story.append(Spacer(1, 0.45 * cm))
    story.append(par('Índice', estilos['IndiceTitulo']))
    story.append(Spacer(1, 0.65 * cm))

    filas = [
        _fila_indice('1. Información del análisis', '3'),
        _fila_indice('2. Sección transversal y discretización', '3'),
        _fila_indice('3. Materiales y modelos constitutivos', '4'),
        _fila_indice('4. Diagrama momento-curvatura', '4'),
        _fila_indice('5. Condiciones de carga y control', '5'),
        _fila_indice('6. Resultados principales', '5'),
        _fila_indice('7. Formulación resumida empleada', '6'),
        _fila_indice('8. Registro resumido de puntos obtenidos', '7'),
    ]

    tabla = Table(
        filas,
        colWidths=[
            0.88 * ANCHO_CONTENIDO,
            0.12 * ANCHO_CONTENIDO
        ],
        hAlign='CENTER'
    )

    tabla.setStyle(TableStyle([
        # Sin bordes ni líneas horizontales
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),

        # Alineación
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),

        # Espaciado interno
        ('LEFTPADDING', (0, 0), (-1, -1), PADDING_X),
        ('RIGHTPADDING', (0, 0), (-1, -1), PADDING_X),
        ('TOPPADDING', (0, 0), (-1, -1), PADDING_Y),
        ('BOTTOMPADDING', (0, 0), (-1, -1), PADDING_Y)
        ]))

    story.append(tabla)

    story.append(PageBreak())

# =============================================================================
# HOJA 3 - INFORMACION DEL ANALISIS
# =============================================================================
def construir_resumen_analisis(story, datos, estilos):
    proyecto = datos.get('proyecto', {})
    analisis = datos.get('analisis', {})
    sec = datos.get('seccion', {})
    res = datos.get('resultados', {})

    story.append(caja_titulo('1. Informacion del modelo'))
    story.append(Spacer(1, ESP_TITULO_TEXTO))

    texto = (
        f'El analisis momento-curvatura permite evaluar la respuesta no lineal '
        f'de una seccion de hormigon armado ante incrementos progresivos de curvatura, '
        f'manteniendo constante la carga axial especificada. En este reporte se '
        f'resumen los datos principales del modelo, la discretizacion del a seccion y '
        f'los resultados relevantes asociados a capacidad, rigidez y ductilidad.'
        )

    story.append(par(texto, estilos['Normal']))
    story.append(Spacer(1, ESP_TEXTO_TABLA))

    story.append(par('1.1 Informacion general del modelo', estilos['Subtitulo1']))

    tabla_inf = tabla_reporte(
        titulo=None,
        filas=[
            ('Proyecto', proyecto.get('nombre')),
            ('Responsable', proyecto.get('ingeniero')),
            ('Archivo', proyecto.get('archivo')),
            ('Tipo de elemento', analisis.get('elemento')),
            ('Eje de flexion', analisis.get('eje')),
            ('Seccion', proyecto.get('seccion')),
            ('Modelo de hormigon', analisis.get('modelo_hormigon')),
            ('Modelo de acero', analisis.get('modelo_acero')),
            ('Carga axial aplicada', f"{fmt(analisis.get('carga_axial'), 2)} kg")
            ],
            colWidths=[
                0.43 * ANCHO_COLUMNA,
                0.57 * ANCHO_COLUMNA,
                ],
            hAlign="LEFT",
            rowHeights=ALTO_FILA_TABLA_MOD,
        )

    story.append(tabla_inf)
    story.append(Spacer(1, ESP_ENTRE_BLOQUES))

# =============================================================================
# HOJA 3.5 - SECCION TRANSVERSAL Y DISCRETIZACION
# =============================================================================
def construir_seccion(story, datos, estilos, ruta_seccion):
    sec = datos.get('seccion')
    ref = datos.get('refuerzo')

    story.append(caja_titulo('2. Sección transversal y discretización'))
    story.append(Spacer(1, ESP_TITULO_TEXTO))

    texto = (
        'La sección transversal se discretiza mediante fibras de hormigón y acero, '
        'permitiendo integrar las resultantes internas en cada incremento de curvatura. '
        'En esta sección se presentan las dimensiones geométricas, el refuerzo longitudinal, '
        'la cuantía de acero y la configuración utilizada para el análisis.'
        )

    story.append(par(texto, estilos['Normal']))
    story.append(Spacer(1, ESP_TEXTO_TABLA))

    tabla_sec = tabla_reporte(
        titulo="Geometría y discretización",
        filas=[
            ('Tipo de seccion', sec.get('tipo')),
            ('Base', f"{fmt(sec.get('b'), 2)} cm"),
            ('Altura', f"{fmt(sec.get('h'), 2)} cm"),
            ('Recubrimiento', f"{fmt(sec.get('recubrimiento'), 2)} cm"),
            ('Fibras en X', sec.get('nx_fibras')),
            ('Fibras en Y', sec.get('ny_fibras')),
            ],
        colWidths=[
            0.45 * ANCHO_COLUMNA,
            0.55 * ANCHO_COLUMNA
            ],
        hAlign="CENTER",
        rowHeights=ALTO_FILA_TABLA_SEC,
        )

    if sec.get('tipo') == 'Columna':
        tabla_ref = tabla_reporte(
            titulo='Refuerzo',
            filas = [
                ('Arreglo', ref.get('arreglo')),
                ('Total de barras', ref.get('n_total')),
                ('Armado', ref.get('armado')),
                ('Area total', f"{fmt(ref.get('area_total'), 2)} cm²"),
                ('Cuantia long.', ref.get('cuantia')),
                ('Estribos', ref.get('armado_e')),
                ],
            colWidths=[
                0.35 * ANCHO_COLUMNA,
                0.65 * ANCHO_COLUMNA
                ],
            hAlign="CENTER",
            rowHeights=ALTO_FILA_TABLA_SEC,
            )

    if sec.get('tipo') == 'Viga':
        tabla_ref = tabla_reporte(
            titulo='Refuerzo longitudinal',
            filas = [
                ('Arreglo', ref.get('arreglo')),
                ('Total de barras', ref.get('n_total')),
                ('Armado', ref.get('armado')),
                ('Area total', f"{fmt(ref.get('area_total'), 2)} cm²"),
                ('Cuantia long.', ref.get('cuantia')),
                ('Estribos', ref.get('armado_e')),
                ],
            colWidths=[
                0.35 * ANCHO_COLUMNA,
                0.65 * ANCHO_COLUMNA
                ],
            hAlign="CENTER",
            rowHeights=ALTO_FILA_TABLA_SEC,
            )

    tabla_layout = Table(
        [[tabla_sec, ' ' ,tabla_ref]],
        colWidths=[
            ANCHO_COLUMNA,
            ESP_COLUMNAS,
            ANCHO_COLUMNA
            ],
        hAlign='LEFT',
        )

    tabla_layout.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),

        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
        ]))

    story.append(tabla_layout)
    story.append(Spacer(1, ESP_TABLAS_FIGURA))

    story.append(
        imagen_ajustada(
            ruta_seccion,
            ANCHO_IMG_SECCION,
            ALTO_IMG_SECCION,
            'CENTER'
            )
        )

    story.append(Spacer(1, ESP_FIGURA_CAPTION))

    story.append(par(
        (f"Figura 2. Sección de la {sec.get('tipo')}."),
        estilos['Caption']
        )
    )
    
    story.append(PageBreak())

# =============================================================================
# HOJA 4 - MATERIALES Y CARGA
# =============================================================================
def construir_materiales_y_carga(story, datos, estilos, ruta_hormigon, ruta_acero):
    mat = datos.get('materiales')
    analisis = datos.get('analisis')
    hormigon = mat.get('hormigon')
    acero = mat.get('acero')

    story.append(caja_titulo('3. Materiales y modelos constitutivos'))
    story.append(Spacer(1, ESP_TITULO_TEXTO))

    texto = (
        'Los materiales se incorporan mediante modelos constitutivos seleccionados '
        'por el usuario. En esta sección se reportan los parámetros de entrada que '
        'controlan la respuesta esfuerzo-deformación del hormigón y del acero.'
        )
    story.append(par(texto, estilos['Normal']))
    story.append(Spacer(1, ESP_TEXTO_TABLA))

    tabla_h = tabla_pares([
        ("f'<sub>c</sub>", f"{fmt(hormigon.get('fc'), 2)} kg/cm²"),
        ('E<sub>c</sub>', f"{fmt(hormigon.get('Ec'), 2)} kg/cm²"),
        ("f'<sub>cc</sub>", f"{fmt(hormigon.get('fcc'), 2)} kg/cm²"),
        ('ε<sub>sp</sub>', f"{fmt_E(hormigon.get('esp'), 5)} mm/mm"),
        ('ε<sub>cc</sub>', f"{fmt_E(hormigon.get('esp'), 5)} mm/mm"),
        ('ε<sub>cu</sub>', f"{fmt_E(hormigon.get('ecu'), 5)} mm/mm"),
        ],
        colWidths=[
            0.45 * ANCHO_COLUMNA,
            0.55 * ANCHO_COLUMNA
            ],
        hAlign='LEFT',
        rowHeights=ALTO_FILA_TABLA_MAT,
        )

    tabla_a = tabla_pares([
        ('f<sub>y</sub>', f"{fmt(acero.get('fy'), 2)} kg/cm²"),
        ('E<sub>s</sub>', f"{fmt(acero.get('Es'), 2)} kg/cm²"),
        ('f<sub>su</sub>', f"{fmt(acero.get('fsu'), 2)} kg/cm²"),
        ('ε<sub>y</sub>', f"{fmt_E(acero.get('ey'), 5)} mm/mm"),
        ('ε<sub>sh</sub>', f"{fmt_E(acero.get('esh'), 5)} mm/mm"),
        ('ε<sub>su</sub>', f"{fmt_E(acero.get('esu'), 5)} mm/mm"),
        ],
        colWidths=[
            0.45 * ANCHO_COLUMNA,
            0.55 * ANCHO_COLUMNA
            ],
        hAlign='LEFT',
        rowHeights=ALTO_FILA_TABLA_MAT,
        )

    bloque_tablas = bloque_doble(
        bloque_vertical('3.1 Hormigón', tabla_h, estilos),
        bloque_vertical('3.2 Acero', tabla_a, estilos)
    )

    story.append(bloque_tablas)
    story.append(Spacer(1, ESP_TABLAS_FIGURA))

    img_hormigon = imagen_ajustada(
        ruta_hormigon,
        ANCHO_GRAFICA_DOBLE,
        ALTO_GRAFICA_DOBLE,
        'CENTER'
    )

    img_acero = imagen_ajustada(
        ruta_acero,
        ANCHO_GRAFICA_DOBLE,
        ALTO_GRAFICA_DOBLE,
        'CENTER'
    )

    story.append(bloque_doble(img_hormigon, img_acero))
    story.append(Spacer(1, ESP_FIGURA_CAPTION))

    story.append(par(
        'Figura 3. Curvas constitutivas referenciales generadas a partir de los parámetros de entrada.',
        estilos['Caption']
    ))

    story.append(Spacer(1, ESP_CAPTION_SIGUIENTE))

# =============================================================================
# HOJA 4.5 - CURVA MOMENTO-CURVATURA
# =============================================================================
def construir_curva_mc(story, datos, estilos, ruta_mc):
    res = datos.get('resultados', {})

    story.append(caja_titulo('4. Diagrama momento-curvatura'))
    story.append(Spacer(1, ESP_TITULO_TEXTO))

    story.append(imagen_ajustada(
        ruta_mc,
        ANCHO_GRAFICA_GRANDE,
        ALTO_GRAFICA_GRANDE,
        'CENTER'
        )
    )

    story.append(Spacer(1, ESP_FIGURA_CAPTION))

    story.append(par(
        'Figura 4. Curva momento-curvatura.',
        estilos['Caption']
        ))

    story.append(Spacer(1, ESP_TEXTO_TABLA))

    m_max = fmt(res.get('momento_maximo'), 2)
    curv_ult = fmt(res.get('curvatura_ultima'), 5)

    texto = (
        f"La curva alcanza un momento maximo de {m_max} Ton-m "
        f"y una curvatura ultima de {curv_ult} 1/m."
        )
    
    story.append(par(texto, estilos['Normal']))

    story.append(PageBreak())

# =============================================================================
# HOJA 4.8 - CONDICIONES DE CARGA Y CONTROL
# =============================================================================
def construir_carga_control(story, datos, estilos):
    analisis = datos.get('analisis', {})

    story.append(caja_titulo('5. Condiciones de carga y control'))
    story.append(Spacer(1, ESP_TITULO_TEXTO))

    phi_d = fmt_E(analisis.get('incremento_curvatura'), 5)

    data_control = [
        ['Carga axial aplicada', 'Número de puntos', 'Incremento de curvatura'],
        [(f"{fmt(analisis.get('carga_axial'), 2)} kg"),
        (analisis.get('puntos')),
        (f"{fmt_E(analisis.get('incremento_curvatura'), 5)} 1/m")]]

    story.append(tabla_resultados(
        data_control,
        colWidths=[
            0.35 * ANCHO_CONTENIDO,
            0.30 * ANCHO_CONTENIDO,
            0.35 * ANCHO_CONTENIDO,
            ],
            rowHeights=ALTO_FILA_TABLA_CAR,
            )
        )

    story.append(Spacer(1, ESP_CAPTION_SIGUIENTE))

# =============================================================================
# HOJA 5 - RESULTADOS PRINCIPALES
# =============================================================================
def construir_resultados(story, datos, estilos):
    res = datos.get('resultados', {})

    story.append(caja_titulo('6. Resultados principales'))
    story.append(Spacer(1, ESP_TITULO_TEXTO))

    story.append(par(
        'Los resultados se organizan por puntos caracteristicos de la curva. '
        'La fluencia identifica el inicio de la respuesta inelastica equivalente; '
        'el momento máximo representa la mayor capacidad flexional, '
        'y el momento último se asocia con el criterio de falla definido '
        'para el analisis.',
        estilos['Normal']
        ))

    story.append(Spacer(1, ESP_TEXTO_RESULTADOS))

    data_res = [
        ['Punto',
        'Momento [Ton-m]',
        'Curvatura [1/m]',
        'Eje neutro [cm]',
        'Deformacion control'],

        ['Fluencia',
        fmt(res.get('momento_fluencia'), 2),
        fmt(res.get('curvatura_fluencia'), 5),
        fmt(res.get('c_fluencia'), 2),
        res.get('control_fluencia',
        'Acero / criterio equivalente')],

        ['Máximo',
        fmt(res.get('momento_maximo'), 2),
        fmt(res.get('curvatura_maxima'), 5),
        fmt(res.get('c_maximo'), 2),
        res.get('control_maximo',
        'Maxima resistencia')],

        ['Último',
        fmt(res.get('momento_ultimo'), 2),
        fmt(res.get('curvatura_ultima'), 5),
        fmt(res.get('c_ultimo'), 2),
        res.get('falla', 'Criterio ultimo')]]

    story.append(tabla_resultados(
        data_res,
        colWidths=[
            0.18 * ANCHO_CONTENIDO,
            0.18 * ANCHO_CONTENIDO,
            0.18 * ANCHO_CONTENIDO,
            0.18 * ANCHO_CONTENIDO,
            0.28 * ANCHO_CONTENIDO,
            ],
            rowHeights=ALTO_FILA_TABLA_RES1
            ))

    story.append(Spacer(1, ESP_ENTRE_TABLAS_RESULTADOS))

    data_ind = [
        ['Indicador', 'Simbolo', 'Valor', 'Uso en el reporte'],

        ['Rigidez efectiva',
        'EI<sub>eff</sub>',
        f"{fmt(res.get('rigidez_efectiva'), 2)} Ton-m²",
        'Pendiente secante equivalente'],

        ['Ductilidad de curvatura',
        'μ<sub>φ</sub>',
        f"{fmt(res.get('ductilidad_curvatura'), 2)}",
        'Capacidad de deformacion no lineal'],

        ['Energia por unidad de longitud',
        'E',
        f"{fmt(res.get('energia'), 2)} Ton",
        'Area bajo la curva M-φ'],

        ['Sobreresistencia',
        'Ω',
        f"{fmt(res.get('sobreresistencia'), 2)}",
        'Relacion M<sub>max</sub>/M<sub>y</sub>'],
        
        ['Reduccion post-maxima',
        'ΔM',
        f"{fmt(res.get('reduccion_postmax'), 2)} %",
        'Perdida entre M<sub>max</sub> y M<sub>u</sub>']]
    
    story.append(tabla_resultados(
        data_ind,
        colWidths=[
            0.30 * ANCHO_CONTENIDO,
            0.15 * ANCHO_CONTENIDO,
            0.20 * ANCHO_CONTENIDO,
            0.35 * ANCHO_CONTENIDO,
            ],
            rowHeights=ALTO_FILA_TABLA_RES2,
            ))

    story.append(PageBreak())

# =============================================================================
# HOJA 6 - FORMULACION RESUMIDA
# =============================================================================
def construir_formulas(story, estilos):
    story.append(caja_titulo('7. Formulacion resumida'))
    story.append(Spacer(1, ESP_TITULO_TEXTO))

    story.append(par(
        'Las expresiones siguientes se incluyen como referencia general del reporte. '
        'Sintetizan las relaciones principales empleadas para obtener '
        'la respuesta momento-curvatura de la sección.',
        estilos['Normal']
        ))

    story.append(Spacer(1, ESP_TEXTO_TABLA))

    data = [
        [_celda_formula('Concepto', True, True),
        _celda_formula('Expresión general', True, True),
        _celda_formula('Descripción', True, True)],

        [ _celda_formula('Relaciones base del método de fibras', True, True),
        '',
        ''],

        [_celda_formula('Compatibilidad'),
        _celda_formula(
            'ε<sub>i</sub> = ε<sub>0</sub> + φ · y<sub>i</sub>',
            formula=True),
        _celda_formula(
            'Define la deformación unitaria de cada fibra en función de la '
            'deformación de referencia, la curvatura y su posición.')],

        [_celda_formula('Resultante axial'),
        _celda_formula(
            'N<sub>int</sub> = Σ(σ<sub>ci</sub> · A<sub>ci</sub>) + '
            'Σ(σ<sub>si</sub> · A<sub>si</sub>)',
            formula=True),
        _celda_formula(
            'Integra las fuerzas internas del hormigón y del acero para '
            'verificar el equilibrio axial.')],

        [_celda_formula('Momento resistente'),
        _celda_formula(
            'M<sub>int</sub> = Σ(σ<sub>ci</sub> · A<sub>ci</sub> · y<sub>i</sub>) + '
            'Σ(σ<sub>si</sub> · A<sub>si</sub> · y<sub>i</sub>)',
            formula=True),
        _celda_formula(
            'Calcula el momento interno mediante la integración de fuerzas '
            'por su brazo mecánico.')],

        [ _celda_formula('Equilibrio axial'),
         _celda_formula(
            'R<sub>N</sub> = N<sub>int</sub> - P<sub>aplicada</sub> ≈ 0',
            formula=True),
        _celda_formula(
            'Condición de convergencia empleada para encontrar la posición '
            'compatible del eje neutro.')],

        [_celda_formula('Indicadores derivados de la curva M-φ', True, True),
        '',
        ''],

        [_celda_formula('Rigidez efectiva'),
        _celda_formula(
            'EI<sub>eff</sub> = M<sub>y</sub> / φ<sub>y</sub>',
            formula=True),
        _celda_formula(
            'Rigidez secante asociada al punto de fluencia de la respuesta.')],

        [_celda_formula('Ductilidad de curvatura'),
        _celda_formula(
            'μ<sub>φ</sub> = φ<sub>u</sub> / φ<sub>y</sub>',
             formula=True),
        _celda_formula(
            'Relación entre la curvatura última y la curvatura de fluencia.')],

        [ _celda_formula('Sobrerresistencia'),
        _celda_formula(
            'Ω = M<sub>max</sub> / M<sub>y</sub>',
            formula=True),
        _celda_formula(
            'Relación entre la máxima capacidad flexional y el momento de fluencia.')]
    ]

    story.append(tabla_formula(
        data,
        colWidths=[
            0.24 * ANCHO_CONTENIDO,
            0.34 * ANCHO_CONTENIDO,
            0.42 * ANCHO_CONTENIDO,
        ],
        hAlign='LEFT',
        rowHeights=ALTO_FILA_TABLA_FORM,
    ))

    story.append(PageBreak())

# =============================================================================
# HOJA 7 - REGISTRO RESUMIDO DE PUNTOS
# =============================================================================
def construir_registro_puntos(story, datos, estilos, n_puntos=30):
    curva = datos.get('curva', {})

    m = np.array(curva.get('momento', []), dtype=float)
    phi = np.array(curva.get('curvatura', []), dtype=float)

    story.append(caja_titulo('8. Registro resumido de puntos obtenidos'))
    story.append(Spacer(1, ESP_TITULO_TEXTO))

    story.append(par(
        'La tabla presenta un registro compacto de la curva calculada. '
        'Para reportes extensos, esta seccion puede reemplazarse por '
        'una tabla exportada desde el programa con todos los puntos de analisis', 
        estilos['Normal']
        ))

    story.append(Spacer(1, ESP_TEXTO_TABLA))

    rows = [['Punto', 'Curvatura [1/m]', 'Momento [Ton-m]']]
    
    n = min(len(phi), len(m))

    if n <= n_puntos:
        indices = list(range(n))
    else:
        indices = np.linspace(0, n - 1, n_puntos, dtype=int)
        indices = sorted(set(indices))

    for i in indices:
        rows.append([
            str(i + 1),
            fmt(phi[i], 5),
            fmt(m[i], 3)
        ])

    story.append(tabla_resultados(
        rows,
        colWidths=[
            0.15 * ANCHO_CONTENIDO,
            0.15 * ANCHO_CONTENIDO,
            0.20 * ANCHO_CONTENIDO
        ],
        rowHeights=ALTO_FILA_TABLA_REG,
    ))

    story.append(Spacer(1, ESP_TEXTO_TABLA))

    nota = (
        f'Nota: se muestran como máximo {n_puntos} puntos distribuidos a lo largo de '
        'la curva calculada. El registro completo puede exportarse desde el programa '
        'principal en formato Excel o CSV.'
    )

    story.append(par(nota, estilos['Nota']))

    story.append(PageBreak())

# =============================================================================
# ENSAMBLAJE DEL REPORTE PDF
# =============================================================================
def preparar_imagenes(datos, base_dir):
    imgs = datos.setdefault('imagenes', {})
    rutas = {
        'seccion': os.path.join(base_dir, '_seccion_reporte_.png'),
        'seccion_portada': os.path.join(base_dir, '_seccion_portada_.png'),
        'momento_curvatura': os.path.join(base_dir, '_momento_curvatura_.png'),
        'hormigon': os.path.join(base_dir, '_curvas_hormigon.png'),
        'acero': os.path.join(base_dir, '_curvas_acero.png')}

    dibujar_seccion(datos, rutas['seccion'], portada=False)
    dibujar_seccion(datos, rutas['seccion_portada'], portada=True)
    dibujar_momento_curvatura(datos, rutas['momento_curvatura'])
    dibujar_curvas_materiales(datos, rutas['hormigon'])
    dibujar_curvas_materiales(datos, rutas['acero'])

    return rutas

def crear_reporte(datos, archivo_salida):
    asegurar_carpeta(archivo_salida)

    base_dir = os.path.dirname(os.path.abspath(archivo_salida)) or '.'
    rutas = preparar_imagenes(datos, base_dir)
    estilos = crear_estilos()

    doc = SimpleDocTemplate(
        archivo_salida,
        pagesize=A4,
        leftMargin=MARGEN_IZQ,
        rightMargin=MARGEN_DER,
        topMargin=MARGEN_SUP,
        bottomMargin=MARGEN_INF,
        title='Reporte de resultados - Momento curvatura',
        author=datos['proyecto']['ingeniero'],
    )

    actualizar_layout(doc)

    story = []
    include_formulas = bool(datos['configuracion']['include_formulas'])

    construir_portada(
        story,
        datos,
        estilos,
        rutas['seccion_portada'],
    )

    construir_indice(
        story,
        estilos,
        include_formulas,
    )

    construir_resumen_analisis(
        story,
        datos,
        estilos,
    )

    construir_seccion(
        story,
        datos,
        estilos,
        rutas['seccion'],
    )

    construir_materiales_y_carga(
        story,
        datos,
        estilos,
        rutas['hormigon'],
        rutas['acero'],
    )

    construir_curva_mc(
        story,
        datos,
        estilos,
        rutas['momento_curvatura'],
    )

    construir_carga_control(
        story,
        datos,
        estilos,
    )

    construir_resultados(
        story,
        datos,
        estilos,
    )

    construir_formulas(
        story,
        estilos,
    )

    construir_registro_puntos(
        story,
        datos,
        estilos,
    )

    doc.build(
        story,
        onFirstPage=lambda canvas, d: encabezado_pie(canvas, d, datos),
        onLaterPages=lambda canvas, d: encabezado_pie(canvas, d, datos),
    )

    return archivo_salida

# =============================================================================
# GRAFICAS
# =============================================================================
def dibujar_seccion(datos, ruta_salida, portada=False):
    asegurar_carpeta(ruta_salida)

    sec = datos['seccion']
    ref = datos.get('refuerzo')
    configuracion = datos['configuracion']

    b = float(sec['b'])
    h = float(sec['h'])
    r = float(sec['recubrimiento'])
    de = float(sec['de'])
    nf_x = int(sec['nx_fibras'])
    nf_y = int(sec['ny_fibras'])
    confinado = bool(ref['conf'])

    barras_2d = np.asarray(ref['barras_2d'], dtype=float)

    config_seccion = configuracion['config_seccion']
    mostrar_seccion = bool(config_seccion[0])
    mostrar_armado = bool(config_seccion[1])
    mostrar_ejes = bool(config_seccion[3])

    # Parametros de estilo
    COLOR_RECUBRIMIENTO = '#BFEFF2'
    COLOR_NUCLEO = '#F3F1A8'
    COLOR_CONTORNO = '#444444'
    COLOR_ESTRIBO = '#777777'
    COLOR_EJES = '#22AA22'
    COLOR_COTAS = '#333333'
    COLOR_FONDO = 'white'

    LW_CONTORNO = 1.0
    LW_ESTRIBO = 1.0
    LW_COTAS = 1.2
    LW_EJES = 1.2

    ALPHA_RECUBRIMIENTO = 1
    ALPHA_NUCLEO = 1

    FS_COTAS = 14
    FS_EJES = 12

    # Tamaño de figura
    fig_size = (6.5, 6.5)

    fig, ax = plt.subplots(figsize=fig_size, dpi=220)

    # Geometria
    x_min = -b / 2
    x_max =  b / 2
    y_min = -h / 2
    y_max =  h / 2

    rec_cl = r + de / 2

    x_core_min = x_min + rec_cl
    x_core_max = x_max - rec_cl
    y_core_min = y_min + rec_cl
    y_core_max = y_max - rec_cl

    if not confinado:
        COLOR_NUCLEO = COLOR_RECUBRIMIENTO

    # ---------------------------------------------------------
    # Dibujar cotas
    # ---------------------------------------------------------
    def dibujar_cota_vertical(x, y0, y1, texto, offset_texto=1.0):
        # líneas de extensión
        ax.plot([x - 1.2, x + 1.2], [y0, y0], color=COLOR_COTAS, linewidth=LW_COTAS, zorder=30)
        ax.plot([x - 1.2, x + 1.2], [y1, y1], color=COLOR_COTAS, linewidth=LW_COTAS, zorder=30)

        # línea de cota con flechas
        ax.add_patch(
            patches.FancyArrowPatch(
            (x, y0),
            (x, y1),
            arrowstyle="<->",
            mutation_scale=16,
            linewidth=LW_COTAS,
            color=COLOR_COTAS,
            shrinkA=0,
            shrinkB=0,
            zorder=31
            )
        )

        ax.text(
            x - offset_texto, (y0 + y1) / 2,
            texto,
            ha='right', va='center',
            fontsize=FS_COTAS, color=COLOR_COTAS, fontstyle='italic'
        )

    def dibujar_cota_horizontal(y, x0, x1, texto, offset_texto=1.0):
        # líneas de extensión
        ax.plot([x0, x0], [y - 1.2, y + 1.2], color=COLOR_COTAS, linewidth=LW_COTAS, zorder=30)
        ax.plot([x1, x1], [y - 1.2, y + 1.2], color=COLOR_COTAS, linewidth=LW_COTAS, zorder=30)

        # línea de cota con flechas
        ax.add_patch(
            patches.FancyArrowPatch(
            (x0, y),
            (x1, y),
            arrowstyle="<->",
            mutation_scale=16,
            linewidth=LW_COTAS,
            color=COLOR_COTAS,
            shrinkA=0,
            shrinkB=0,
            zorder=31
            )
        )

        ax.text(
            (x0 + x1) / 2, y + offset_texto,
            texto,
            ha='center', va='bottom',
            fontsize=FS_COTAS, color=COLOR_COTAS, fontstyle='italic'
        )

    def dibujar_llamada_rec(texto, offset_texto=1.5):
        # punto de referencia en el borde exterior del estribo
        x_ref0 = x_core_max + de_med
        y_ref0 = y_core_max - 0.12 * h

        x_ref1 = x_ref0 + r

        x_ref2 = x_ref1 + 3.0

        x_text = x_ref2 + 4.0
        y_text = y_ref0 - 0.85

        # línea de cota con flechas
        ax.add_patch(
            patches.FancyArrowPatch(
            (x_ref0, y_ref0),
            (x_ref1, y_ref0),
            arrowstyle="<->",
            mutation_scale=16,
            linewidth=LW_COTAS,
            color=COLOR_COTAS,
            shrinkA=0,
            shrinkB=0,
            zorder=35
            )
        )

        # líneas de extensión
        ax.plot([x_ref1, x_ref2], [y_ref0, y_ref0], color=COLOR_COTAS, linewidth=LW_COTAS, zorder=30)
        ax.plot([x_ref0, x_ref0], [y_ref0 - 1.2, y_ref0 + 1.2], color=COLOR_COTAS, linewidth=LW_COTAS, zorder=30)
        ax.plot([x_ref1, x_ref1], [y_ref0 - 1.2, y_ref0 + 1.2], color=COLOR_COTAS, linewidth=LW_COTAS, zorder=30)

        ax.text(
            x_text + offset_texto,
            y_text,
            texto,
            ha='center', va='bottom',
            fontsize=FS_COTAS, color=COLOR_COTAS, fontstyle='italic'
        )

    # ---------------------------------------------------------
    # Dibujar la seccion
    # ---------------------------------------------------------
    if mostrar_seccion:
        # Recubrimiento exterior
        ax.add_patch(
            patches.Rectangle(
                (x_min, y_min),
                x_max - x_min,
                y_max - y_min,
                facecolor=COLOR_RECUBRIMIENTO,
                edgecolor=COLOR_CONTORNO,
                linewidth=LW_CONTORNO,
                alpha=ALPHA_RECUBRIMIENTO,
                zorder=1
            )
        )

        # Núcleo
        ax.add_patch(
            patches.Rectangle(
                (x_core_min, y_core_min),
                (x_core_max - x_core_min),
                (y_core_max - y_core_min),
                facecolor=COLOR_NUCLEO,
                edgecolor=COLOR_CONTORNO if confinado else 'none',
                linewidth=LW_CONTORNO,
                alpha=ALPHA_NUCLEO,
                zorder=2
            )
        )

        # Estribo como referencia visual
        de_med = de / 2

        ax.add_patch(
            patches.Rectangle(
                (x_core_min - de_med, y_core_min - de_med),
                (x_core_max - x_core_min) + de,
                (y_core_max - y_core_min) + de,
                fill=False,
                edgecolor=COLOR_ESTRIBO,
                linewidth=LW_ESTRIBO,
                linestyle='--',
                zorder=4
            )
        )

        ax.add_patch(
            patches.Rectangle(
                (x_core_min + de_med, y_core_min + de_med),
                (x_core_max - x_core_min) - de,
                (y_core_max - y_core_min) - de,
                fill=False,
                edgecolor=COLOR_ESTRIBO,
                linewidth=LW_ESTRIBO,
                linestyle='--',
                zorder=4
            )
        )

    # ---------------------------------------------------------
    # Barras longitudinales
    # ---------------------------------------------------------
    if mostrar_armado:
        radios = np.sqrt(barras_2d[:, 2] / np.pi)

        for (xs, ys, _), rb in zip(barras_2d, radios):
            ax.add_patch(
                patches.Circle(
                    (xs, ys),
                    rb,
                    facecolor='black',
                    edgecolor='black',
                    linewidth=0.0,
                    zorder=10
                    )
                )

    # ---------------------------------------------------------
    # Ejes locales X-Y
    # ---------------------------------------------------------
    if mostrar_ejes:
        lx = 0.10 * b
        ly = 0.10 * h

        ax.add_patch(
            patches.FancyArrowPatch(
                (0,  0),
                (lx, 0),
                arrowstyle='-|>',
                mutation_scale=14,
                linewidth=LW_EJES,
                color=COLOR_EJES,
                shrinkA=0,
                shrinkB=0,
                zorder=20
                )
            )

        ax.add_patch(
            patches.FancyArrowPatch(
                (0, 0),
                (0, ly),
                arrowstyle='-|>',
                mutation_scale=14,
                linewidth=LW_EJES,
                color=COLOR_EJES,
                shrinkA=0,
                shrinkB=0,
                zorder=20
                )
            )

        ax.text(
            lx + 0.6,
            0,
            "X",
            color=COLOR_EJES,
            fontsize=FS_EJES,
            va='center',
            ha='left',
            fontstyle='italic',
            zorder=21)

        ax.text(
            0,
            ly + 0.6,
            "Y",
            color=COLOR_EJES,
            fontsize=FS_EJES, 
            va='bottom',
            ha='center',
            fontstyle='italic',
            zorder=21
            )

    # -------------------------------------------------------------------------
    # COTAS PRINCIPALES
    # -------------------------------------------------------------------------
    if not portada:
        x_cota_izq = x_min - 4.5
        y_cota_inf = y_min - 4.5

        dibujar_cota_vertical(
            x=x_cota_izq,
            y0=y_min,
            y1=y_max,
            texto=f'h = {h:.0f} cm'
            )

        dibujar_cota_horizontal(
            y=y_cota_inf,
            x0=x_min,
            x1=x_max,
            texto=f'b = {b:.0f} cm'
            )

        dibujar_llamada_rec(
            texto=f'rec = {r:.0f} cm'
            )

    # ---------------------------------------------------------
    # Formato del espacio de dibujo
    # ---------------------------------------------------------
    ax.set_aspect('equal', adjustable="box", anchor='C')
    ax.margins(0, 0)

    ax.set_xticks([])
    ax.set_yticks([])

    for spine in ax.spines.values():
        spine.set_visible(False)

    ax.set_facecolor(COLOR_FONDO)
    ax.set_axis_off()

    # ---------------------------------------------------------
    # Guardar grafico
    # ---------------------------------------------------------
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    fig.savefig(ruta_salida, bbox_inches='tight', pad_inches=0.05, facecolor='white')
    plt.close(fig)
    return ruta_salida

# ---------------------------------------------------------
# Grafico momento-curvatura
# ---------------------------------------------------------
def dibujar_momento_curvatura(datos, ruta_salida):
    """
    Crea grafica momento-curvatura

    """

    asegurar_carpeta(ruta_salida)

    curva = datos.get('curva', {})
    res = datos.get('resultados', {})
    
    phi = np.array(curva.get('curvatura', []), dtype=float)
    m = np.array(curva.get('momento', []), dtype=float)
    
    fig, ax = plt.subplots(figsize=(7.2, 4.5), dpi=220)
    ax.plot(
        phi,
        m,
        linewidth=1.5,
        color='black',
        linestyle='-',
        label='Curva momento-curvatura')
    
    puntos = [
        (res.get('curvatura_fluencia'),
         res.get('momento_fluencia')),
        (res.get('curvatura_maxima'),
         res.get('momento_maximo')),
        (res.get('curvatura_ultima'),
         res.get('momento_ultimo'))]

    ax.grid(True, linestyle='--', linewidth=0.45, alpha=0.55)
    ax.set_xlabel("Curvatura, phi [1/m]")
    ax.set_ylabel("Momento [Ton-m]")

    ax.set_xlim(0)
    ax.set_ylim(0)

    ax.margins(0.10, 0.10)
    
    plt.tight_layout(pad=0.25)
    fig.savefig(ruta_salida, bbox_inches='tight', pad_inches=0.05)
    plt.close(fig)
    
    return ruta_salida

# ---------------------------------------------------------
# Graficos esfuerzo-deforamcion
# ---------------------------------------------------------
def dibujar_curvas_materiales(datos, ruta_salida):
    """
    Genera las curvas esfuerzo-deformacion.

    """
    asegurar_carpeta(ruta_salida)

    curvas = datos['curvas_materiales']
    fig, ax = plt.subplots(figsize=(7.2, 4.5), dpi=220)

    if 'hormigon' in ruta_salida.lower():
        # Hormigon
        ax.plot(
            curvas['hormigon']['deformacion'],
            curvas['hormigon']['esfuerzo'],
            linewidth=1.5,
            color='black',
            linestyle='-',
            )

    if 'acero' in ruta_salida.lower():
        # Acero
        ax.plot(
            curvas['acero']['deformacion'],
            curvas['acero']['esfuerzo'],
            linewidth=1.5,
            color='black',
            linestyle='-',
            )

    ax.grid(True, linestyle='--', linewidth=0.45, alpha=0.55)
    ax.set_xlabel("Deformacion unitaria [mm/mm]")
    ax.set_ylabel("Esfuerzo [kg/cm²]")

    ax.set_xlim(0)
    ax.set_ylim(0)

    ax.margins(0.10, 0.10)

    plt.tight_layout(pad=0.25)
    fig.savefig(ruta_salida, bbox_inches='tight', pad_inches=0.05)
    plt.close(fig)
    return ruta_salida
