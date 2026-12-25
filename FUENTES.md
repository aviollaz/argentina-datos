# Argentina 2000–2026 por gobierno: datos y fuentes

Todos los valores de la página están en `datos.csv` (formato largo: `indicador, anio, valor, unidad, fuente`). Este archivo explica de dónde sale cada serie, cómo se calculó y qué limitaciones tiene.

Compilado el 30 de noviembre de 2026; datos de 2026 actualizados el 24 de diciembre de 2026. Los datos de 2026 son parciales. Los valores sin verificar están marcados como tales en la columna `fuente` de `datos.csv`.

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
- 2026: interanual a noviembre.
- Canasta: el IPC nacional usa desde 2017 las ponderaciones de la encuesta de gastos de 2004. Mantenerla fija hace comparable toda la serie, a costa de reflejar menos el consumo actual. El INDEC tiene una actualización basada en la encuesta 2017–18 que todavía no se aplica.
- 1999 (usado como "recibió" de De la Rúa): −1,8%, INDEC.

## Pobreza e indigencia (`pobreza`, `indigencia`)

Porcentaje de personas bajo la línea de pobreza / indigencia en aglomerados urbanos. **Son tres mediciones distintas y no se comparan 1 a 1:**

- 2001–2006: INDEC, metodología vieja (2001–2002: onda octubre; 2003–2006: 2º semestre). Da niveles más bajos que la metodología actual.
- 2007–2015: UCA-ODSA (encuesta propia, canastas no oficiales). 2007–2010 y 2011/2015 son dos versiones distintas de su serie. Sin datos 2012–2014.
- 2016–2025: INDEC, metodología nueva, 2º semestre. 2026: 1er semestre.

## Poder de compra del salario (`salario_real_combinado`)

Cálculo propio para cubrir registrados y no registrados:

1. **Registrados:** RIPTE de diciembre (`ripte_dic`) dividido por el nivel de precios de diciembre.
2. **No registrados:** índice de salarios del INDEC, sector privado no registrado (`salario_no_registrado_indice_dic`). El INDEC lo publica con ~5 meses de rezago, así que se deflacta con el nivel de precios de 5 meses antes (julio del mismo año; 2015: mayo; 2026: mayo).
3. **Empalme:** la serie vieja (hasta oct-2015) y la nueva (desde oct-2016) no se solapan. Se supuso que los no registrados subieron lo mismo que el RIPTE entre dic-2015 y dic-2016.
4. **Nivel de precios:** se encadena la serie `inflacion` (alternativa en 2007–2016) y, desde 2017, el IPC nacional del INDEC mensual (datos.gob.ar `148.3_INIVELNAL_DICI_M_26`).
5. **Combinación:** cada año se pondera por el peso de cada grupo entre los asalariados según la EPH (`informalidad_asalariados`, promedio anual): peso no registrados = informalidad de ese año, peso registrados = el resto. Va de 49,4% en negro en 2003 a ~36–38% en 2022–2026. 2001–2002 usan el peso de 2003 (la EPH continua empieza en 2003). Cada componente con 2001 = 100; 2000 solo incluye registrados. Antes se usaba un peso fijo 64/36; el cambio baja ~1 punto el índice de 2003–2007 y casi no mueve el resto. 2026: se ajustó con la diferencia entre grupos de 2025, porque registrados y no registrados están a meses distintos.
6. **2026:** registrados a octubre; no registrados a octubre (= salarios de mayo). El índice no registrado de octubre se calculó con el de agosto y las variaciones mensuales publicadas, redondeadas a un decimal. El RIPTE se toma de la Secretaría de Trabajo: la copia de datos.gob.ar repite en agosto de 2026 el valor de junio.

Corregido en diciembre de 2026: 2002 pasó de 75,6 a 72,3 al usar el IPC de julio de 2002 para los no registrados, como indica el punto 2.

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

**Ajustes y puntos discutidos desde 2015:**

- **2021, DEG del FMI:** la serie oficial cruda cuenta como ingreso $427.401 millones que el FMI repartió por la pandemia. No es recaudación ni se repite, y Economía informó el resultado sin ellos. Acá se excluyen: el déficit es 4,5% y no 3,6%.
- **2023, intereses al propio sector público:** el cierre informado en enero de 2024 (6,1%) incluye unos $2,9 billones de diciembre por cancelación anticipada de deuda intra sector público. La serie oficial actual ya no los cuenta y da 4,3%. El modo anual muestra 6,1% y el detallado 4,3%.
- **2022:** la serie actual da 3,8% y el cierre informado en su momento, 4,2%. El detallado usa la primera.
- **2024–2026, intereses capitalizados:** el resultado es base caja y no registra los intereses de Lecap y otras letras que se suman al capital. El FMI los estima en torno al 1,5% del PBI; otros cálculos, que suman más instrumentos, dan bastante más. No se ajusta la serie porque no hay una estimación oficial comparable para todos los años.

Fuentes: IARAF (financiero 2000–2014), Ministerio de Economía y Chequeado (desde 2015), BCRA (primario 2004–2006). Algunos primarios (2000–2003, 2010, 2013–2014) son de la serie oficial de la época y no fueron verificados en esta compilación. 2026: enero–noviembre.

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


## Series agregadas (dic-2026)

En la página, los gráficos se agrupan en bloques. Por defecto se muestran: balanza fiscal, deuda (¿se pagaba?), inflación, poder de compra del salario, PBI per cápita, desempleo, pobreza e indigencia, y homicidios. El resto se activa desde el panel "Gráficos".

- **PBI per cápita (`pbi_per_capita`, `pbi_crecimiento`):** crecimiento real del PBI menos crecimiento de la población, encadenado. 2023–2025 de INDEC; 2000–2022 vía FMI; 2026 es proyección del FMI (diciembre de 2026: +1,0%). En la página se rebasa al primer año del período elegido.
- **Desempleo (`desempleo`):** INDEC, EPH. 2000–2002 corresponde a la onda de octubre (EPH puntual) y desde 2003 al 4º trimestre (EPH continua): hay corte de serie. En 2002–2003 los beneficiarios del plan Jefes de Hogar cuentan como ocupados. Varios años sin verificar (ver la columna fuente).
- **Homicidios (`homicidios`):** víctimas de homicidio doloso cada 100.000 habitantes, SNIC. Es un registro administrativo y existe para todo el período (salvo 2001 en esta compilación).
- **Emisión para financiar al Tesoro (`emision_al_tesoro`):** adelantos transitorios más transferencia de utilidades del BCRA al Tesoro, % del PBI. 2013–2026: BCRA, factores de explicación de la base monetaria, sobre el PBI del INDEC. 2008–2012: Cohen/IAE; 2008–2011 es un promedio del período, no un dato por año. Sin dato 2002–2007.
  - Corregido en diciembre de 2026: antes 2025 y 2026 figuraban en 0, pero el BCRA giró utilidades por $12 billones (abril de 2025) y $24,4 billones (mayo de 2026). 2013–2024 se pasó a la misma fuente; el cambio más grande es 2021 (de 4,6% a 3,7%).
  - El BCRA considera neutros esos dos giros: el de 2025 quedó depositado en la cuenta del Tesoro y el de 2026 se usó sobre todo para recomprar letras intransferibles. Otros economistas los cuentan como financiamiento. Se incluyen porque el gráfico cuenta las utilidades de todos los gobiernos por igual, sin mirar en qué se usaron.
- **Deuda pública (`deuda_publica`):** deuda bruta de la Administración Central, % del PBI. Muchos años sin verificar en esta compilación. Los saltos de 2002 y 2023 reflejan sobre todo devaluaciones.
- **Deuda del Estado en conjunto (`deuda_neta_consolidada_sep`):** deuda del Tesoro y del BCRA con privados y organismos internacionales, sin la que el Estado se debe a sí mismo (BCRA, ANSES), menos reservas brutas. Cálculo de DatoPuro con datos de Finanzas y BCRA. Se toma septiembre de cada año porque la devaluación del 13/12/2023 achica en dólares la deuda en pesos y distorsiona diciembre de 2023. Sin dato publicado para septiembre de 2009, 2012, 2014 ni 2026: se usan diciembre de 2009, el promedio de junio y diciembre en 2012 y 2014, y marzo de 2026 (último dato), y el gráfico los muestra con barras claras. DatoPuro no tiene la serie antes de diciembre de 2009. Septiembre de 2015 incluye el BODEN 15 (US$ 5.700 millones, pagado el 5/10/2015).
- **Deuda del Estado en conjunto, sin restar reservas (`deuda_consolidada_sin_restar_reservas_sep`):** la serie anterior más las reservas brutas del BCRA del mismo mes (datos.gob.ar `174.1_RRVAS_IDOS_0_0_36`). En el gráfico es la barra.
- **Deuda menos reservas propias (`deuda_neta_reservas_propias_sep`):** la línea del gráfico. Es la deuda neta de DatoPuro (que resta reservas brutas) a la que se le vuelven a sumar las partes de las reservas que no son del Estado: los encajes de los depósitos en dólares (`encajes_moneda_extranjera_sep`, BCRA, archivo diario de pasivos financieros `diar_bas.xls`) y el swap con China (`swap_china_reservas_sep`, aproximado con el monto de la línea y el tipo de cambio del yuan; sin verificar). No se restan Bopreal, repos ni deuda con organismos porque ya están en la deuda de la barra; restarlos de las reservas los contaría dos veces. En 2023 y 2024 la línea queda por encima de la barra porque las reservas propias eran negativas.
- **Reservas del BCRA (`reservas_bcra`):** reservas brutas al cierre del año. Incluyen swaps, préstamos y encajes; las reservas netas son mucho menores.
- **Riesgo país (`riesgo_pais`):** EMBI de JP Morgan, cierre anual.
- **Brecha cambiaria (`brecha_cambiaria`):** promedio anual del blue sobre el oficial. Usar promedios esconde picos dentro de cada año.
- **Tamaño del Estado (`gasto_publico_consolidado`, `presion_tributaria`):** solo años con dato publicado. El gasto es consolidado (Nación + provincias + municipios) y la presión tributaria es la recaudación de los tres niveles (IARAF). Para 2020–2024 de presión tributaria las fuentes solo dicen "en torno al 29%", así que no se grafican esos años. Gasto 2001 y 2021: serie GPC del Ministerio de Economía citada por Chequeado.
- **Informalidad (`informalidad_asalariados`):** asalariados sin descuento jubilatorio, INDEC EPH continua (datos.gob.ar `52.2_ASDJ_0_0_37`), promedio de los trimestres disponibles de cada año. 2020 baja por la pandemia.
- **Inversión privada (`inversion_privada`):** formación bruta de capital fijo (FBCF) del INDEC, % del PBI a precios corrientes. Es la categoría "resto de sectores": la inversión total menos la del gobierno general (Nación, provincias y municipios). El INDEC la obtiene por diferencia e incluye hogares, empresas e instituciones sin fines de lucro, pero también empresas y bancos públicos, así que sobrestima algo la inversión privada en sentido estricto.
  - 2004–2025: una sola edición ([año 2025](https://www.indec.gob.ar/uploads/informesdeprensa/formacion_capital_fijo_12_261D9C3D30CE.pdf), publicada el 3/12/2026), sin empalmes. 2024 es provisorio y 2025 preliminar. El INDEC no publica esta apertura antes de 2004 ni por trimestre; 2026 queda sin dato.
  - Desde 2019 el INDEC cuenta como gobierno a las obras sociales de empleados públicos.
  - Es un porcentaje del PBI a precios de cada año: no mide el volumen invertido.
- **Términos de intercambio (`terminos_de_intercambio`):** precios de exportación sobre precios de importación (INDEC, 2004=100). Se eligió en lugar del precio de la soja porque incluye todo lo que exporta Argentina (granos, petróleo, minería), así que sigue siendo relevante si cambia la canasta exportadora. Es un índice Paasche: cada producto pesa según cuánto se exporta de él en cada período, así que el peso de la energía crece solo si crecen sus exportaciones.
- **Precio de la soja (`precio_soja`):** precio internacional en US$ por tonelada, promedio anual (FMI, Global price of Soybeans, serie PSOYBUSDA de FRED). Se muestra junto a términos de intercambio para ver cuánto del viento a favor o en contra venía de la soja. 2026: promedio enero–noviembre.

## Modo detallado (`datos_detalle.csv`)

Series mensuales y trimestrales, con la fuente de cada dato. Las descarga todos los días `scripts/actualizar.py`. Si una serie falla algún control (valores fuera de rango, historia que cambia, atraso, diferencia con el dato anual), se conserva la versión anterior y se abre un aviso en el repositorio.

- **Franjas:** cambian en la fecha real de cada traspaso. En el modo anual, cada año se asigna completo a un gobierno.
- **Inflación:** variación contra el mismo período del año anterior. 2000–2006: IPC-GBA. 2007–2017: deflactor del PBI, trimestral. Desde diciembre de 2017: IPC nacional.
  - Se eligió el deflactor porque es la única serie nacional y al menos trimestral encontrada para ese tramo; las alternativas son de una provincia, de Buenos Aires o un promedio de algunas provincias. Pertenece a la serie del PBI revisada en junio de 2016.
  - No es un índice de precios al consumidor: incluye exportaciones, inversión y gasto público. Frente a la serie anual (diciembre a diciembre), el 4º trimestre difiere hasta 3,2 puntos, salvo en 2007 (6,3) y 2012 (4,5).
- **Desempleo e informalidad:** EPH continua, trimestral desde 2003, sin desestacionalizar. 2000–2002: solo onda de octubre.
- **Riesgo país:** último dato de cada mes (ArgentinaDatos).
- **Reservas:** último dato de cada mes (BCRA).
- **Soja:** promedio mensual (FMI vía FRED).
- **Términos de intercambio:** trimestral. Se omite 2018, porque los niveles publicados en datos.gob.ar contradicen las variaciones del mismo archivo y el dato anual.
- **Balanza fiscal:** resultado financiero de los últimos 12 meses sobre el PBI de esos 12 meses. Trimestral hasta septiembre de 2007 y mensual después. Tres metodologías (1993–2006, 2007–2014 y 2017); sin dato de enero a noviembre de 2015 para no mezclar las dos últimas. Antes de 2004 el PBI es el de base 1993 empalmado con el de 2004. Los trimestres sin PBI publicado se proyectan con la última variación interanual.
- **Emisión al Tesoro:** mismo cálculo de 12 meses. Empieza en diciembre de 2013 porque la serie de utilidades está vacía antes de 2013.
- **Brecha:** promedio mensual, desde noviembre de 2011. La fuente redondea el blue a pesos enteros hasta 2022, lo que pesa sobre todo hasta 2015.
- **Poder de compra del salario:** método del gráfico anual. En 2007–2016 la inflación de cada año es la de `inflacion` y el deflactor del PBI la reparte dentro del año; se publica por trimestre. El peso de la informalidad se interpola entre años.
- **Salario en dólares:** RIPTE ÷ dólar promedio del mes (el anual usa el cierre de diciembre).
- **PBI per cápita:** PBI sin estacionalidad ÷ población, INDEC. Antes de 2004: base 1993 empalmada y población proyectada hacia atrás. Desde 2020 queda hasta 3% por debajo del anual, que usa la población del FMI.
- **Pobreza e indigencia:** INDEC por semestre; 2007–2015, el dato anual de la UCA. La indigencia desde 2003 se carga a mano de los informes del INDEC.
- **`datos_manuales.csv`:** datos ya publicados que todavía no llegaron a la fuente automática. Se dejan de usar cuando la fuente los incorpora.

## Datos tomados de memoria (a verificar)

- Pobreza 2005 e indigencia 2001, 2002 y 2005.
- Primarios 2000–2003, 2010, 2013–2014.
- Tipo de cambio oficial 2002–2010.
- Inflación del INDEC intervenido 2009, 2011–2014.
- IPC-Congreso 2011–2012.
