# Argentina 2000–2026, gobierno por gobierno

Página interactiva con indicadores de inflación, pobreza e indigencia, homicidios, salarios, actividad, empleo, balanza fiscal y deuda desde De la Rúa hasta Milei. Se elige el período con un deslizador y los gráficos se ajustan solos.

**Ver la página:** https://aviollaz.github.io/argentina-datos/

## Archivos

- `index.html`: la página (un solo archivo, sin dependencias salvo la tipografía de Google Fonts).
- `datos.csv`: todos los valores, uno por fila, con su fuente año por año.
- `datos_detalle.csv`: series mensuales y trimestrales del modo detallado (se actualiza solo, a diario).
- `datos_manuales.csv`: datos recientes cargados a mano hasta que la fuente automática los publica.
- `scripts/actualizar.py`: descarga y controla esas series.
- `FUENTES.md`: metodología, cortes de serie y limitaciones.

## Advertencias

- 2007–2015: el INDEC estuvo intervenido. Esos años usan fuentes alternativas (ver `FUENTES.md`).
- Hasta 2014 la serie fiscal oficial incluía ganancias del BCRA y rentas de la ANSES como ingresos.
- 2026 es dato parcial.

Las correcciones con fuente son bienvenidas: abrí un issue.
