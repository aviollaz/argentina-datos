#!/usr/bin/env python3
"""Descarga las series mensuales y trimestrales y arma datos_detalle.csv.

Solo usa la biblioteca estándar. Si una serie falla la descarga o algún control,
se conserva la versión anterior de esa serie y el script termina con código 1
(el workflow abre un aviso). Las demás series se actualizan igual.
"""
import csv, io, json, math, os, sys, time, urllib.request
from datetime import date

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, 'datos_detalle.csv')
CAMPOS = ['indicador', 'periodo', 'valor', 'unidad', 'fuente']
UA = 'argentina-datos/1.0 (+https://github.com/aviollaz/argentina-datos)'
DESDE = 2000


def bajar(url, intentos=3):
    for i in range(intentos):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            return urllib.request.urlopen(req, timeout=90).read().decode('utf-8')
        except Exception:
            if i == intentos - 1:
                raise
            time.sleep(4 * (i + 1))


def datosgob(serie, desde='1999-01-01'):
    """{(año, mes): valor} de una serie de datos.gob.ar."""
    t = bajar('https://apis.datos.gob.ar/series/api/series/?ids=%s&start_date=%s&limit=1000&format=csv' % (serie, desde))
    r = {}
    for f in list(csv.reader(io.StringIO(t)))[1:]:
        if len(f) > 1 and f[1] != '':
            r[(int(f[0][:4]), int(f[0][5:7]))] = float(f[1])
    if not r:
        raise ValueError('serie vacía: ' + serie)
    return r


mes = lambda a, m: '%d-%02d' % (a, m)
tri = lambda a, m: '%d-T%d' % (a, (m - 1) // 3 + 1)


def manuales(ind):
    with open(os.path.join(RAIZ, 'datos_manuales.csv'), encoding='utf-8') as f:
        return [r for r in csv.DictReader(f) if r['indicador'] == ind]


def sumar_manuales(ind, filas):
    """Agrega datos cargados a mano solo donde la fuente automática no los tiene."""
    hay = {f[0] for f in filas}
    return filas + [(r['periodo'], float(r['valor']), r['fuente']) for r in manuales(ind) if r['periodo'] not in hay]


def inflacion():
    filas = []
    # 2000-2006: IPC-GBA, encadenando variaciones mensuales
    v = datosgob('96.3_INGV_2008_M_20')
    nivel, x = {(1998, 12): 1.0}, 1.0
    for k in sorted(v):
        x *= 1 + v[k] / 100
        nivel[k] = x
    for a in range(2000, 2007):
        for m in range(1, 13):
            filas.append((mes(a, m), (nivel[(a, m)] / nivel[(a - 1, m)] - 1) * 100, 'INDEC, IPC-GBA (datos.gob.ar 96.3_INGV_2008_M_20)'))
    # 2007-2017: deflactor del PBI, trimestral
    d = datosgob('113.2_IOGP_2004_T_21', '2004-01-01')
    for (a, m) in sorted(d):
        if 2007 <= a <= 2017:
            filas.append((tri(a, m), (d[(a, m)] / d[(a - 1, m)] - 1) * 100, 'INDEC, deflactor del PBI (datos.gob.ar 113.2_IOGP_2004_T_21)'))
    # desde dic-2017: IPC nacional
    n = datosgob('148.3_INIVELNAL_DICI_M_26', '2016-12-01')
    for r in manuales('ipc_nacional_nivel'):
        n.setdefault((int(r['periodo'][:4]), int(r['periodo'][5:7])), float(r['valor']))
    for (a, m) in sorted(n):
        if (a - 1, m) in n:
            filas.append((mes(a, m), (n[(a, m)] / n[(a - 1, m)] - 1) * 100, 'INDEC, IPC nacional (datos.gob.ar 148.3_INIVELNAL_DICI_M_26)'))
    return filas


def desempleo():
    # 2000-2002: EPH puntual, onda de octubre, tomada de datos.csv (datos.gob.ar no tiene el total)
    with open(os.path.join(RAIZ, 'datos.csv'), encoding='utf-8') as f:
        filas = [('%s-10' % r['anio'], float(r['valor']), r['fuente']) for r in csv.DictReader(f)
                 if r['indicador'] == 'desempleo' and int(r['anio']) <= 2002]
    filas += [(tri(a, m), v * 100, 'INDEC, EPH continua (datos.gob.ar 42.3_EPH_PUNTUATAL_0_M_30)')
              for (a, m), v in datosgob('42.3_EPH_PUNTUATAL_0_M_30').items()]
    return sumar_manuales('desempleo', filas)


def informalidad():
    return sumar_manuales('informalidad_asalariados', [
        (tri(a, m), v * 100, 'INDEC, EPH continua (datos.gob.ar 52.2_ASDJ_0_0_37)')
        for (a, m), v in datosgob('52.2_ASDJ_0_0_37').items()])


def terminos():
    # 2018 se omite: los niveles trimestrales de datos.gob.ar no coinciden con las variaciones
    # interanuales publicadas en el mismo archivo ni con el dato anual (131,4)
    return [(tri(a, m), v, 'INDEC, índice 2004=100 (datos.gob.ar 82.2_ITI_2004_T_27)')
            for (a, m), v in datosgob('82.2_ITI_2004_T_27', '2000-01-01').items() if a != 2018]


def riesgo_pais():
    ult = {}
    for r in json.loads(bajar('https://api.argentinadatos.com/v1/finanzas/indices/riesgo-pais')):
        k = r['fecha'][:7]
        if int(k[:4]) >= DESDE and (k not in ult or r['fecha'] > ult[k][0]):
            ult[k] = (r['fecha'], float(r['valor']))
    return [(k, v, 'EMBI de JP Morgan, dato del %s (ArgentinaDatos)' % f) for k, (f, v) in ult.items()]


def reservas():
    filas = {mes(a, m): (v / 1000, 'BCRA, fin de mes (datos.gob.ar 174.1_RRVAS_IDOS_0_0_36)')
             for (a, m), v in datosgob('174.1_RRVAS_IDOS_0_0_36', '2000-01-01').items()}
    # meses que faltan: último día de la serie diaria (la mensual 92.1 es un promedio y no sirve acá)
    t = bajar('https://apis.datos.gob.ar/series/api/series/?ids=92.2_RESERVAS_IRES_0_0_32_40&start_date=%d-01-01&limit=1000&format=csv' % (date.today().year - 1))
    diario = {}
    for f in list(csv.reader(io.StringIO(t)))[1:]:
        if len(f) > 1 and f[1] != '':
            diario[f[0][:7]] = (f[0], float(f[1]))
    for k, (f, v) in diario.items():
        filas.setdefault(k, (v / 1000, 'BCRA, dato del %s (datos.gob.ar 92.2_RESERVAS_IRES_0_0_32_40)' % f))
    try:  # el BCRA publica a diario; completa lo que datos.gob.ar todavía no tiene
        dd = json.loads(bajar('https://api.bcra.gob.ar/estadisticas/v4.0/Monetarias/1?limit=500'))['results'][0]['detalle']
        nuevos = {}
        for r in dd:
            k = r['fecha'][:7]
            if k not in filas and (k not in nuevos or r['fecha'] > nuevos[k][0]):
                nuevos[k] = (r['fecha'], float(r['valor']))
        for k, (f, v) in nuevos.items():
            filas[k] = (v / 1000, 'BCRA, API de estadísticas monetarias, dato del ' + f)
    except Exception as e:
        print('aviso: API del BCRA no disponible (%s); se usa solo datos.gob.ar' % e)
    return [(k, v, f) for k, (v, f) in filas.items()]


def soja():
    t = bajar('https://fred.stlouisfed.org/graph/fredgraph.csv?id=PSOYBUSDM')
    return [(f[0][:7], float(f[1]), 'FMI, Global price of Soybeans (FRED: PSOYBUSDM)')
            for f in list(csv.reader(io.StringIO(t)))[1:] if f[1] not in ('', '.') and int(f[0][:4]) >= DESDE]


# ---------- series que combinan varias fuentes ----------
_memo = {}


def una_vez(clave, fn):
    if clave not in _memo:
        _memo[clave] = fn()
    return _memo[clave]


def anual(ind):
    with open(os.path.join(RAIZ, 'datos.csv'), encoding='utf-8') as f:
        return {int(r['anio']): float(r['valor']) for r in csv.DictReader(f) if r['indicador'] == ind}


def con_manuales(ind, d):
    """Completa {(año, mes): valor} con lo cargado a mano que la fuente todavía no tiene."""
    d = dict(d)
    for r in manuales(ind):
        d.setdefault((int(r['periodo'][:4]), int(r['periodo'][5:7])), float(r['valor']))
    return d


def previo(k, n):
    i = k[0] * 12 + k[1] - 1 - n
    return (i // 12, i % 12 + 1)


def pbi_nominal():
    """PBI a precios corrientes, anualizado, por mes: {(año, mes): millones de pesos}."""
    n = datosgob('4.4_OGP_2004_T_17', '2004-01-01')
    v = datosgob('2.4_OGP_1993_T_17')
    q = (1, 4, 7, 10)
    empalme = sum(n[(2004, m)] for m in q) / sum(v[(2004, m)] for m in q)
    t = {k: x * empalme for k, x in v.items() if k[0] < 2004}
    t.update(n)
    # trimestres todavía no publicados: se proyectan con la última variación interanual
    u = max(t)
    g = t[u] / t[(u[0] - 1, u[1])]
    for i in range(1, 4):
        k = previo(u, -3 * i)
        t[k] = t[(k[0] - 1, k[1])] * g
    return {(a, m + i): x for (a, m), x in t.items() for i in range(3)}


def suma_12_sobre_pbi(flujo):
    """Suma de los últimos 12 meses en % del PBI de esos 12 meses, donde no falta ninguno."""
    pbi = una_vez('pbi', pbi_nominal)
    r = {}
    for k in sorted(flujo):
        vent = [previo(k, i) for i in range(12)]
        if all(x in flujo and x in pbi for x in vent):
            r[k] = sum(flujo[x] for x in vent) / (sum(pbi[x] for x in vent) / 12) * 100
    return r


def fiscal():
    # 2000-2006: solo trimestral (se reparte en partes iguales y se usa el cierre de cada trimestre)
    t = datosgob('379.4_RESULTADO_006__23_0')
    viejo = {(a, m + i): v / 3 for (a, m), v in t.items() for i in range(3)}
    viejo.update(datosgob('379.8_RESULTADO_014__23_17', '2007-01-01'))
    nuevo = datosgob('379.9_RESULTADO_017__18_38', '2015-01-01')
    # sep-2021: los DEG que giró el FMI se registraron como ingreso; Economía informa el año sin ellos
    nuevo[(2021, 9)] -= 427401
    nuevo = con_manuales('resultado_financiero_millones', nuevo)
    filas = []
    for (a, m), v in suma_12_sobre_pbi(viejo).items():
        if a < 2007 and m % 3 == 0 and a >= DESDE:
            filas.append((tri(a, m), v, 'Ministerio de Economía, base caja, metodología 1993-2006 (datos.gob.ar 379.4_RESULTADO_006__23_0) y PBI del INDEC'))
        elif a >= 2007 and (m % 3 == 0 if a == 2007 and m < 12 else True):
            f = 'Ministerio de Economía, base caja, metodología 2007-2014 (datos.gob.ar 379.8_RESULTADO_014__23_17) y PBI del INDEC'
            filas.append((tri(a, m) if a == 2007 and m < 12 else mes(a, m), v, f))
    filas += [(mes(a, m), v, 'Ministerio de Economía, base caja, metodología 2017 (datos.gob.ar 379.9_RESULTADO_017__18_38) y PBI del INDEC')
              for (a, m), v in suma_12_sobre_pbi(nuevo).items()]
    return filas


def bcra_mensual(var, desde):
    """Suma por mes una serie diaria de la API del BCRA. Deja afuera el mes en curso."""
    t = bajar('https://api.bcra.gob.ar/estadisticas/v4.0/Monetarias/%d?desde=%s&limit=3000' % (var, desde))
    r = {}
    for f in json.loads(t)['results'][0]['detalle']:
        k = (int(f['fecha'][:4]), int(f['fecha'][5:7]))
        r[k] = r.get(k, 0) + float(f['valor'])
    hoy = date.today()
    return {k: v for k, v in r.items() if k < (hoy.year, hoy.month)}


def emision():
    # antes de 2013 la serie de utilidades está vacía, así que el total quedaría incompleto
    ad = datosgob('331.1_OTRAS_OPERIOS__58', '2013-01-01')
    ut = datosgob('331.1_OTRAS_OPERDES__39', '2013-01-01')
    flujo = {k: v + ut.get(k, 0) for k, v in ad.items()}
    u = max(flujo)
    sig = previo(u, -1)
    try:  # datos.gob.ar viene con meses de atraso; el BCRA lo publica a diario
        d = '%d-%02d-01' % sig
        a2, u2 = bcra_mensual(49, d), bcra_mensual(50, d)
        flujo.update({k: v + u2[k] for k, v in a2.items() if k in u2})
    except Exception as e:
        print('aviso: API del BCRA no disponible (%s); emisión solo hasta %s' % (e, mes(*u)))
    return [(mes(a, m), v, 'BCRA, factores de explicación de la base monetaria (%s) y PBI del INDEC' %
             ('datos.gob.ar 331.1' if (a, m) <= u else 'API del BCRA, variables 49 y 50'))
            for (a, m), v in suma_12_sobre_pbi(flujo).items()]


def ripte():
    d = {}
    for k, v in sorted(datosgob('158.1_REPTE_0_0_5').items()):
        # datos.gob.ar a veces repite un valor viejo en el último mes: no se toma
        if k >= (2010, 1) and any(d.get(previo(k, i)) == v for i in (1, 2, 3)):
            continue
        d[k] = v
    return con_manuales('ripte', d)


def cotizaciones(casa):
    d = {}
    for r in json.loads(bajar('https://api.argentinadatos.com/v1/cotizaciones/dolares/' + casa)):
        d.setdefault((int(r['fecha'][:4]), int(r['fecha'][5:7])), []).append(float(r['venta']))
    return {k: sum(v) / len(v) for k, v in d.items()}


def oficial_mensual():
    """Promedio mensual del dólar oficial minorista (datos.gob.ar, con centavos), 2000-2015."""
    d = {}
    for a in range(2000, 2016, 2):
        t = bajar('https://apis.datos.gob.ar/series/api/series/?ids=175.1_DR_ESTANSE_0_0_20&start_date=%d-01-01&end_date=%d-12-31&limit=1000&format=csv' % (a, a + 1))
        for f in list(csv.reader(io.StringIO(t)))[1:]:
            if len(f) > 1 and f[1] != '':
                d.setdefault((int(f[0][:4]), int(f[0][5:7])), []).append(float(f[1]))
    return {k: sum(v) / len(v) for k, v in d.items()}


def brecha():
    blue, of = una_vez('blue', lambda: cotizaciones('blue')), cotizaciones('oficial')
    viejo = una_vez('oficial', oficial_mensual)
    return [(mes(a, m), (b / (viejo[(a, m)] if a < 2016 else of[(a, m)]) - 1) * 100,
             'Cálculo propio, promedios del mes: blue (ArgentinaDatos) y oficial (%s)' %
             ('datos.gob.ar 175.1_DR_ESTANSE_0_0_20' if a < 2016 else 'ArgentinaDatos'))
            # antes del cepo (nov-2011) la brecha era menor que el redondeo del blue a pesos enteros
            for (a, m), b in blue.items() if (a, m) >= (2011, 11) and (a < 2016 or (a, m) in of)]


def salario_usd():
    blue, viejo = una_vez('blue', lambda: cotizaciones('blue')), una_vez('oficial', oficial_mensual)
    return [(mes(a, m), w / (viejo if a < 2011 else blue)[(a, m)],
             'Cálculo propio: RIPTE ÷ dólar %s, promedio del mes' % ('oficial (datos.gob.ar)' if a < 2011 else 'blue (ArgentinaDatos)'))
            for (a, m), w in una_vez('ripte', ripte).items() if a >= DESDE and (a, m) in (viejo if a < 2011 else blue)]


def precios():
    """Nivel de precios mensual coherente con el gráfico anual.

    Hasta 2006 y desde dic-2016 es el IPC del INDEC. En 2007-2016 cada año sube lo mismo que en
    la serie anual (fuentes alternativas) y el deflactor del PBI reparte esa suba dentro del año.
    """
    v = datosgob('96.3_INGV_2008_M_20')
    p, x = {}, 1.0
    for k in sorted(v):
        if k <= (2006, 12):
            x *= 1 + v[k] / 100
            p[k] = x
    d = datosgob('113.2_IOGP_2004_T_21', '2004-01-01')
    ln = {}
    puntos = sorted((a * 12 + m, math.log(z)) for (a, m), z in d.items())  # m+1 es el mes central, base 0
    for (i, y), (j, z) in zip(puntos, puntos[1:]):
        for n in range(i, j):
            ln[(n // 12, n % 12 + 1)] = y + (z - y) * (n - i) / (j - i)
    an = anual('inflacion')
    for a in range(2007, 2017):
        b0, b1 = ln[(a - 1, 12)], ln[(a, 12)]
        falta = math.log(1 + an[a] / 100) - (b1 - b0)
        for m in range(1, 13):
            p[(a, m)] = p[(a - 1, 12)] * math.exp(ln[(a, m)] - b0 + falta * m / 12)
    n = con_manuales('ipc_nacional_nivel', datosgob('148.3_INIVELNAL_DICI_M_26', '2016-12-01'))
    b = p[(2016, 12)] / n[(2016, 12)]
    p.update({k: z * b for k, z in n.items() if k > (2016, 12)})
    return p


def salario_real():
    p, r = precios(), una_vez('ripte', ripte)
    reg = {k: r[k] / p[k] for k in r if k in p}
    v = datosgob('56.2_SPNRMD_2012_M_32')
    n = con_manuales('salario_no_registrado', datosgob('149.1_SOR_PRIADO_OCTU_0_28'))
    # sin dato entre nov-2015 y sep-2016: se supone que subieron lo mismo que el RIPTE
    c = v[(2015, 10)] * r[(2016, 12)] / r[(2015, 12)] / n[(2016, 12)]
    v = {**{k: z for k, z in v.items() if k <= (2015, 10)}, **{k: z * c for k, z in n.items()}}
    # el INDEC los publica con unos 5 meses de rezago: se comparan con los precios de 5 meses antes
    nor = {k: z / p[previo(k, 5)] for k, z in v.items() if previo(k, 5) in p}
    inf = anual('informalidad_asalariados')
    peso = lambda a: inf[min(max(a, 2003), max(inf))] / 100
    b1, b2 = reg[(2001, 12)], nor[(2001, 12)]
    x = {}
    for k in sorted(reg):
        a, m = k
        if a < DESDE:
            continue
        if k < (2001, 12):
            x[k] = reg[k] / b1 * 100
        elif k in nor:
            w = peso(a - 1) + (peso(a) - peso(a - 1)) * m / 12
            x[k] = ((1 - w) * reg[k] / b1 + w * nor[k] / b2) * 100
    f = 'Cálculo propio: RIPTE y salario no registrado (INDEC), ajustados por precios y ponderados por informalidad (ver FUENTES.md)'
    # 2007-2016: los precios son trimestrales, así que se publica el promedio de cada trimestre
    filas, tr = [], {}
    for (a, m), z in x.items():
        if 2007 <= a <= 2016:
            tr.setdefault(tri(a, m), []).append(z)
        else:
            filas.append((mes(a, m), z, f))
    return filas + [(k, sum(z) / 3, f) for k, z in tr.items() if len(z) == 3]


def pbi_per_capita():
    n = datosgob('3.2_OGP_D_2004_T_17', '2004-01-01')
    v = datosgob('1.2_OGP_D_1993_T_17')
    pob = datosgob('9.2_P_2004_T_9', '2004-01-01')
    q = (1, 4, 7, 10)
    crec = pob[(2005, 1)] / pob[(2004, 1)]  # antes de 2004 no hay población trimestral: mismo ritmo que 2004
    for a in range(2003, 1998, -1):
        for m in q:
            pob[(a, m)] = pob[(a + 1, m)] / crec
    e = sum(n[(2004, m)] for m in q) / sum(v[(2004, m)] for m in q)
    pc = {k: z * e / pob[k] for k, z in v.items() if (1999, 1) <= k < (2004, 1)}
    pc.update({k: z / pob[k] for k, z in n.items() if k in pob})
    b = sum(pc[(1999, m)] for m in q) / 4
    return [(tri(a, m), z / b * 100, 'INDEC, PBI sin estacionalidad (datos.gob.ar %s) ÷ población (9.2_P_2004_T_9)' %
             ('1.2_OGP_D_1993_T_17' if a < 2004 else '3.2_OGP_D_2004_T_17')) for (a, m), z in pc.items() if a >= DESDE]


sem = lambda a, s: '%d-S%d' % (a, s)


def odsa(ind):
    """2007-2015: un dato por año de la UCA, igual que en el gráfico anual."""
    return [(sem(a, 2), v, 'UCA-ODSA, dato anual') for a, v in anual(ind).items() if 2007 <= a <= 2015]


def pobreza():
    filas = [(sem(a, 1 if m < 7 else 2), v * 100, 'INDEC, EPH puntual (datos.gob.ar 64.1_T_0_0_5)')
             for (a, m), v in datosgob('64.1_T_0_0_5', '2001-01-01').items() if a < 2003]
    # en esta serie cada dato lleva la fecha en que termina el semestre
    for (a, m), v in datosgob('64.2_POBLACION_NUA_0_0_34_74', '2003-01-01').items():
        k = (a, 1) if m == 7 else (a - 1, 2)
        if not 2007 <= k[0] <= 2015:
            filas.append((sem(*k), v * 100, 'INDEC, EPH (datos.gob.ar 64.2_POBLACION_NUA_0_0_34_74)'))
    return filas + odsa('pobreza')


def indigencia():
    filas = [(sem(a, 1 if m < 7 else 2), v * 100, 'INDEC, EPH puntual (datos.gob.ar 62.1_T_0_0_5)')
             for (a, m), v in datosgob('62.1_T_0_0_5', '2001-01-01').items() if a < 2003]
    return sumar_manuales('indigencia', filas) + odsa('indigencia')


# indicador: (función, unidad, decimales, mínimo, máximo, meses de atraso tolerados,
#             indicador anual para contrastar, tipo de contraste, tolerancia relativa[, tolerancia absoluta])
SERIES = {
    'inflacion': (inflacion, '% interanual', 1, -5, 400, 4, 'inflacion', 'dic', .01),
    'desempleo': (desempleo, '% de la PEA', 1, 2, 30, 9, 'desempleo', 'T4', .02),
    'informalidad_asalariados': (informalidad, '% de asalariados', 1, 15, 60, 9, 'informalidad_asalariados', 'prom', .02),
    'terminos_de_intercambio': (terminos, 'índice, 2004=100', 1, 50, 250, 12, 'terminos_de_intercambio', 'prom', .04),
    'riesgo_pais': (riesgo_pais, 'puntos básicos, fin de mes', 0, 100, 8000, 2, 'riesgo_pais', 'dic', .05),
    'reservas_bcra': (reservas, 'miles de millones de US$, fin de mes', 1, 5, 200, 6, 'reservas_bcra', 'dic', .05),
    'precio_soja': (soja, 'US$ por tonelada', 0, 100, 1000, 4, 'precio_soja', 'prom', .02),
    'resultado_financiero': (fiscal, '% del PBI, últimos 12 meses', 1, -12, 6, 4, 'resultado_financiero', 'dic', .05, .45),
    'emision_al_tesoro': (emision, '% del PBI, últimos 12 meses', 1, -1, 12, 9, 'emision_al_tesoro', 'dic', .05),
    'brecha_cambiaria': (brecha, '% promedio del mes', 0, -10, 250, 2, 'brecha_cambiaria', 'prom', .06, 6),
    'salario_real_combinado': (salario_real, 'índice, dic-2001=100', 1, 50, 160, 6, 'salario_real_combinado', 'dic', .035),
    'salario_usd': (salario_usd, 'US$ por mes', 0, 100, 4000, 5, 'salario_usd', 'dic', .12),
    'pbi_per_capita': (pbi_per_capita, 'índice, 1999=100', 1, 60, 200, 9, 'pbi_per_capita', 'prom', .035),
    'pobreza': (pobreza, '% de personas', 1, 5, 80, 15, 'pobreza', 'S2', .01),
    'indigencia': (indigencia, '% de personas', 1, 1, 50, 15, 'indigencia', 'S2', .01),
}
# diferencias conocidas entre el dato anual y el detallado, por cambio de fuente
SIN_CONTRASTE = {'inflacion': set(range(2007, 2017)), 'desempleo': {2000, 2001, 2002, 2015}, 'terminos_de_intercambio': set(range(2000, 2004)),
                 # 2023: Economía sacó después los intereses pagados al propio sector público (ver FUENTES.md)
                 'resultado_financiero': {2023}, 'brecha_cambiaria': {2011}}


def orden(p):
    a = int(p[:4])
    n = {'T': 4, 'S': 2}.get(p[5])
    return a + ((int(p[6]) - .5) / n if n else (int(p[5:]) - .5) / 12)


def controlar(ind, filas, anteriores):
    _, _, _, lo, hi, atraso, ind_anual, modo, tol, *mas = SERIES[ind]
    piso = mas[0] if mas else .15
    err = []
    pv = {p: v for p, v, _ in filas}
    if len(pv) != len(filas):
        err.append('hay períodos repetidos')
    err += ['%s fuera de rango: %s' % (p, v) for p, v in pv.items() if not lo <= v <= hi]
    ult = max(map(orden, pv))
    hoy = date.today()
    if hoy.year + (hoy.month - .5) / 12 - ult > atraso / 12 + .1:
        err.append('último dato demasiado viejo: %s' % max(pv, key=orden))
    for p, v in anteriores.items():  # la historia no puede desaparecer ni cambiar de golpe
        if p not in pv:
            err.append('desapareció %s' % p)
        elif ult - orden(p) > 2 and abs(pv[p] - v) > max(.15 * abs(v), .5):
            err.append('%s cambió de %s a %s' % (p, v, pv[p]))
    with open(os.path.join(RAIZ, 'datos.csv'), encoding='utf-8') as f:
        an = {int(r['anio']): float(r['valor']) for r in csv.DictReader(f) if r['indicador'] == ind_anual}
    for a, v in an.items():
        if a >= hoy.year or a in SIN_CONTRASTE.get(ind, ()):
            continue
        if modo == 'prom':
            x = [w for p, w in pv.items() if int(p[:4]) == a]
            w = sum(x) / len(x) if x else None
        else:
            w = pv.get('%d-%s' % (a, {'dic': '12'}.get(modo, modo)))
            if w is None and modo == 'dic':
                w = pv.get('%d-T4' % a)
        if w is not None and abs(w - v) > max(tol * abs(v), piso):
            err.append('contraste %d: anual %s, detallado %.2f' % (a, v, w))
    return err


def main():
    previas = {}
    if os.path.exists(SALIDA):
        with open(SALIDA, encoding='utf-8') as f:
            for r in csv.DictReader(f):
                previas.setdefault(r['indicador'], []).append(r)
    todo, problemas = [], []
    for ind, (fn, unidad, dec, *_) in SERIES.items():
        viejas = previas.get(ind, [])
        try:
            filas = sorted(fn(), key=lambda f: orden(f[0]))
            err = controlar(ind, filas, {r['periodo']: float(r['valor']) for r in viejas})
        except Exception as e:
            filas, err = [], ['%s: %s' % (type(e).__name__, e)]
        if err:
            problemas.append('- **%s**: se mantiene la versión anterior. %s' % (ind, '; '.join(err[:8])))
            todo += viejas
        else:
            todo += [dict(zip(CAMPOS, (ind, p, ('%.*f' % (dec, v + 0.0)).replace('-0.0', '0.0') if abs(v) < .05 else '%.*f' % (dec, v), unidad, f))) for p, v, f in filas]
            print('ok %-26s %4d datos, %s a %s' % (ind, len(filas), filas[0][0], filas[-1][0]))
    with open(SALIDA, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, CAMPOS, lineterminator='\n')
        w.writeheader()
        w.writerows(todo)
    if problemas:
        txt = '\n'.join(problemas)
        print(txt)
        if os.environ.get('AVISO'):
            open(os.environ['AVISO'], 'w', encoding='utf-8').write('La actualización automática encontró problemas:\n\n' + txt + '\n')
        sys.exit(1)


if __name__ == '__main__':
    main()
