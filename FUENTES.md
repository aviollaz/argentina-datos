# Argentina 2000–2026 por gobierno: datos y fuentes

Todos los valores de la página están en `datos.csv` (formato largo: `indicador, anio, valor, unidad, fuente`). Este archivo explica de dónde sale cada serie, cómo se calculó y qué limitaciones tiene.

Compilado el 30 de noviembre de 2026. Los datos de 2026 son parciales.

## Asignación de años a gobiernos

| Gobierno | Años asignados | Mandato real |
|---|---|---|
| De la Rúa | 2000–2001 | dic-1999 a dic-2001 |
| Duhalde | 2002 | ene-2002 a may-2003 |
| Néstor Kirchner | 2003–2007 | may-2003 a dic-2007 |
| CFK (dos mandatos) | 2008–2015 | dic-2007 a dic-2015 (reelecta en 2011; en los gráficos, línea punteada en 2012) |
| Macri | 2016–2019 | dic-2015 a dic-2019 |
| Alberto Fernández | 2020–2023 | dic-2019 a dic-2023 |
| Milei | 2024–2026 | dic-2023 a la fecha |

Cada año se asigna al gobierno que estuvo la mayor parte de ese año. "Recibió" = dato del año anterior a su primer año; "Dejó" = dato de su último año.

## La intervención del INDEC (2007–2015)

En enero de 2007 el gobierno intervino el INDEC. Desde entonces el IPC oficial pasó a mostrar alrededor de un tercio de la inflación que medían las provincias y las consultoras (2008: 7,2% oficial vs. ~23% real). Como las líneas de pobreza se actualizan con ese IPC, la pobreza oficial también quedó subestimada; en 2013 se dejó de publicar. En 2016 se declaró la emergencia estadística y el IPC nacional se reanudó en 2017.

Por eso, para 2007–2016 se usan fuentes alternativas. La serie `inflacion_indec_intervenido` muestra lo que decía el INDEC en esos años, solo como referencia.

## Inflación (`inflacion`)

Variación del IPC de diciembre a diciembre.

- 2000–2006: INDEC (IPC-GBA).
- 2007–2010: IPC "corregido" de Graciela Bevacqua, técnica desplazada del INDEC en 2007.
- 2011–2012: IPC-Congreso.
- 2013–2016: IPC de la Ciudad de Buenos Aires.
- 2017–2025: INDEC, IPC nacional.
- 2026: interanual a octubre.
- 1999 (usado como "recibió" de De la Rúa): −1,8%, INDEC.

## Pobreza e indigencia (`pobreza`, `indigencia`)

Porcentaje de personas bajo la línea de pobreza / indigencia en aglomerados urbanos. **Son tres mediciones distintas y no se comparan 1 a 1:**

- 2001–2006: INDEC, metodología vieja (2001–2002: onda octubre; 2003–2006: 2º semestre). Da niveles más bajos que la metodología actual.
- 2007–2015: UCA-ODSA (encuesta propia, canastas no oficiales). 2007–2010 y 2011/2015 son dos versiones distintas de su serie. Sin datos 2012–2014.
- 2016–2025: INDEC, metodología nueva, 2º semestre. 2026: 1er semestre.

## Inseguridad (`victimizacion`)

Índice de Victimización del LICIP (Universidad Torcuato Di Tella): % de hogares con al menos un miembro víctima de un delito en los últimos 12 meses. El índice nacional arranca en 2008.

- 2008–2018: medición de julio de cada año.
- 2019–2026: valores del gráfico que circuló en redes (promedios anuales; 2026 a octubre).
- Hay un corte de serie entre 2018 y 2019. Sin dato 2020 ni 2024.

## Poder de compra del salario (`salario_real_combinado`)

Cálculo propio para cubrir registrados y no registrados:

1. **Registrados:** RIPTE de diciembre (`ripte_dic`) dividido por el nivel de precios de diciembre.
2. **No registrados:** índice de salarios del INDEC, sector privado no registrado (`salario_no_registrado_indice_dic`). El INDEC lo publica con ~5 meses de rezago, así que se deflacta con el nivel de precios de 5 meses antes (julio del mismo año; 2015: mayo; 2026: marzo).
3. **Empalme:** la serie vieja (hasta oct-2015) y la nueva (desde oct-2016) no se solapan. Se supuso que los no registrados subieron lo mismo que el RIPTE entre dic-2015 y dic-2016.
4. **Nivel de precios:** se encadena la serie `inflacion` (alternativa en 2007–2016) y, desde 2017, el IPC nacional del INDEC mensual (datos.gob.ar `148.3_INIVELNAL_DICI_M_26`).
5. **Combinación:** 64% registrados + 36% no registrados (peso aproximado de cada grupo entre los asalariados), cada uno con 2001 = 100. 2000 solo incluye registrados.
6. **2026:** registrados a julio; no registrados a agosto (= salarios de marzo).

Limitación: los niveles de 2007–2016 dependen de qué inflación alternativa se use. La recuperación de los no registrados en 2025–2026 fue cuestionada por un cambio en el cuestionario de la EPH a fines de 2023.

## Salario en dólares (`salario_usd`)

RIPTE de diciembre ÷ dólar libre de diciembre (`dolar_libre_dic`): oficial hasta 2010 (no había brecha), blue desde 2011. Hoy el blue y el oficial cotizan casi igual. Mide el salario frente al tipo de cambio, no lo que se puede comprar en pesos.

## Balanza fiscal (`resultado_financiero`, `resultado_primario`, `intereses`)

Sector Público Nacional, % del PBI. Primario = antes de pagar intereses; financiero = después.

**Hasta 2014 la serie oficial contaba como ingresos tres cosas que no eran ahorro genuino:**

1. **Ganancias del BCRA.** Cuando el peso se devalúa, las reservas en dólares del Banco Central valen más pesos y el BCRA registra una ganancia contable. Esa ganancia se transfería al Tesoro y se contaba como ingreso, pero para pagarla el BCRA emitía pesos. En la práctica: gasto financiado con emisión, registrado como ingreso.
2. **Rentas del FGS-ANSES.** El fondo heredado de las AFJP (2008) tenía en buena parte bonos del propio Estado. Los intereses que cobraba se contaban como ingreso público: el Estado pagándose a sí mismo.
3. **Fondos de las AFJP.** En 2007 los afiliados que pasaron al sistema estatal trajeron sus ahorros, contados como ingreso (sin ellos, el superávit primario de 2007 baja de ~3% a ~2,4% del PBI). Desde 2009 los aportes van a la ANSES: es ingreso real de un sistema de reparto, pero con una obligación futura que no figura como deuda.

Desde 2015 la serie excluye (1) y (2). Ejemplo: el déficit primario de 2015 es 1,8% del PBI con esas rentas y 3,8% sin ellas. No se dispone de una serie anual verificada 2007–2014 sin esas rentas, por eso en la página esos años van rayados.

Fuentes: IARAF (financiero 2000–2014), Ministerio de Economía y Chequeado (desde 2015), BCRA (primario 2004–2006). Algunos primarios (2000–2003, 2010, 2013–2014) son de la serie oficial de la época y no fueron verificados en esta compilación. 2026: enero–octubre.

## Deuda (`estado_deuda`)

- dic-2001: default.
- 2005 y 2010: canjes de deuda; ~7% de los bonistas (holdouts) no entró y no cobró.
- 2006: pago total al FMI.
- jul-2014: default selectivo tras el fallo del juez Griesa.
- abr-2016: acuerdo con holdouts y regreso a los mercados.
- 2018: préstamo del FMI.
- ago-2019: "reperfilamiento" de deuda en pesos, considerado default selectivo.
- may-2020: default y reestructuración (ago-sep 2020).
- 2022 y 2025: nuevos acuerdos con el FMI.

## Datos tomados de memoria (a verificar)

- Pobreza 2005 e indigencia 2001, 2002 y 2005.
- Primarios 2000–2003, 2010, 2013–2014.
- Tipo de cambio oficial 2002–2010.
- Inflación del INDEC intervenido 2009, 2011–2014.
- IPC-Congreso 2011–2012.
