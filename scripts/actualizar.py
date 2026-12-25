#!/usr/bin/env python3
"""Descarga las series mensuales y trimestrales y arma datos_detalle.csv.

Solo usa la biblioteca estándar. Si una serie falla la descarga o algún control,
se conserva la versión anterior de esa serie y el script termina con código 1
(el workflow abre un aviso). Las demás series se actualizan igual.
"""
import csv, io, json, os, sys, time, urllib.request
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


# indicador: (función, unidad, decimales, mínimo, máximo, meses de atraso tolerados,
#             indicador anual para contrastar, tipo de contraste, tolerancia relativa)
SERIES = {
    'inflacion': (inflacion, '% interanual', 1, -5, 400, 4, 'inflacion', 'dic', .01),
    'desempleo': (desempleo, '% de la PEA', 1, 2, 30, 9, 'desempleo', 'T4', .02),
    'informalidad_asalariados': (informalidad, '% de asalariados', 1, 15, 60, 9, 'informalidad_asalariados', 'prom', .02),
    'terminos_de_intercambio': (terminos, 'índice, 2004=100', 1, 50, 250, 12, 'terminos_de_intercambio', 'prom', .04),
    'riesgo_pais': (riesgo_pais, 'puntos básicos, fin de mes', 0, 100, 8000, 2, 'riesgo_pais', 'dic', .05),
    'reservas_bcra': (reservas, 'miles de millones de US$, fin de mes', 1, 5, 200, 6, 'reservas_bcra', 'dic', .05),
    'precio_soja': (soja, 'US$ por tonelada', 0, 100, 1000, 4, 'precio_soja', 'prom', .02),
}
# diferencias conocidas entre el dato anual y el detallado, por cambio de fuente
SIN_CONTRASTE = {'inflacion': set(range(2007, 2017)), 'desempleo': {2000, 2001, 2002, 2015}, 'terminos_de_intercambio': set(range(2000, 2004)),
                 'informalidad_asalariados': set()}


def orden(p):
    a = int(p[:4])
    return a + ((int(p[6]) - .5) / 4 if 'T' in p else (int(p[5:]) - .5) / 12)


def controlar(ind, filas, anteriores):
    _, _, _, lo, hi, atraso, anual, modo, tol = SERIES[ind]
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
        an = {int(r['anio']): float(r['valor']) for r in csv.DictReader(f) if r['indicador'] == anual}
    for a, v in an.items():
        if a >= hoy.year or a in SIN_CONTRASTE.get(ind, ()):
            continue
        if modo == 'prom':
            x = [w for p, w in pv.items() if int(p[:4]) == a]
            w = sum(x) / len(x) if x else None
        else:
            w = pv.get('%d-12' % a if modo == 'dic' else '%d-T4' % a)
        if w is not None and abs(w - v) > max(tol * abs(v), .15):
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
