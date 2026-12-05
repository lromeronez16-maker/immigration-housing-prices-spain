# El impacto de la inmigración en los precios de la vivienda en España
### Un análisis econométrico territorial y temporal

🌐 [English](README.md) · **Español**

![tests](https://github.com/lromeronez16-maker/immigration-housing-prices-spain/actions/workflows/tests.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![Licencia](https://img.shields.io/badge/licencia-MIT-green)

> **Estado del proyecto:** estimado con datos oficiales del INE (Padrón, tablas 03005 y 03006; EPA, tabla 65349; Estadística Continua de Población, tabla 79278; Atlas de Distribución de Renta de los Hogares, tabla 53689), del MIVAU (valor tasado, VDP006_01; viviendas terminadas, VDP005_01) y de Eurostat (PIB provincial) para **52 provincias**. Modelo principal: Padrón, 2003-2021, con controles económicos. Extensión con la ECP: 2003-2023.

---

## Introducción

Entre comienzos de los años 2000 y la actualidad, España ha vivido dos grandes oleadas de inmigración y dos ciclos de fuerte subida del precio de la vivienda. La coincidencia temporal no demuestra una relación causal. Los inmigrantes eligen dónde instalarse, y suelen hacerlo donde hay empleo, que es también donde sube la demanda de vivienda por otros motivos.

Este proyecto construye un **panel de las 52 provincias españolas** con datos oficiales (INE, MIVAU y Eurostat) y estima la relación entre el crecimiento de la población nacida en el extranjero y el crecimiento del precio de la vivienda. Avanza en varios pasos:

1. **Análisis descriptivo** de la evolución y la distribución territorial de ambas variables.
2. **MCO agrupado** con controles económicos y demográficos.
3. **Panel con efectos fijos** de provincia y año, errores agrupados por provincia, retardos distribuidos y contrastes de significatividad conjunta.
4. **Variables instrumentales** *shift-share* (Card, 2001; González y Ortega, 2013) basadas en la distribución histórica de cada nacionalidad entre provincias, con una discusión explícita de sus supuestos y riesgos.
5. **Robustez**: definiciones alternativas, exclusión de provincias atípicas y de valores extremos, subperiodos del ciclo, *leave-one-province-out*, multicolinealidad y autocorrelación.

El objetivo es medir la magnitud de la relación y hasta dónde puede interpretarse como causal, sin partir de una conclusión predeterminada.

## Pregunta de investigación

> ¿En qué medida el crecimiento de la población nacida en el extranjero en una provincia se asocia con el crecimiento del precio de la vivienda, y puede esa relación interpretarse como un efecto causal?

## Hipótesis

| | Hipótesis |
|---|---|
| **H1** | Un flujo neto de población nacida en el extranjero equivalente al 1 % de la población provincial está asociado con el crecimiento anual del precio, condicionado a efectos fijos y controles. H0: β = 0, contraste bilateral: no se fija el signo de antemano. |
| **H2** | El efecto acumulado a dos años supera al contemporáneo (ajuste lento de la oferta). |
| **H3** | El efecto se atenúa con más construcción y puede compensarse por salidas de población nativa. |
| **H4** | MCO/EF no identifican el efecto causal por la elección endógena del destino. El signo del sesgo es ambiguo. |

Detalle teórico, mecanismos y efectos contrapuestos: [`docs/methodology.md`](docs/methodology.md).

## Datos

| Concepto | Variable | Fuente | Escala |
|---|---|---|---|
| Precio de la vivienda | Valor tasado vivienda libre (€/m²) | MIVAU | Provincia, trimestral |
| Población nacida en el extranjero | Stock a 1 de enero | INE, Padrón Continuo | Provincia |
| Población extranjera (por nacionalidad) | Stock a 1 de enero | INE, Padrón Continuo | Provincia |
| Población por país de nacimiento y nacionalidad (extensión) | Stock a 1 de enero, serie homogénea 2002-2026 | INE, Estadística Continua de Población (tabla 79278) | Provincia |
| Renta de los hogares | Renta neta media por persona (€), desde 2015 | INE, Atlas de Distribución de Renta de los Hogares (tabla 53689) | Provincia |
| PIB, población, superficie | PIB per cápita (en crecimiento), densidad (hab./km², solo en el modelo en niveles) | Eurostat | NUTS-3 → provincia |
| Estructura por edades | % población 25-34 años (descriptivo; no es control porque solo existe desde 2014) | Eurostat | NUTS-3 → provincia |
| Tasa de paro | % población activa de 16 y más años (media de los 4 trimestres) | INE, EPA (tabla 65349) | Provincia |
| Tipo de interés a 10 años | Rendimiento de la deuda pública a 10 años (%) | Eurostat | España |
| Viviendas terminadas | Viviendas libres terminadas por 1.000 hab. (desde 2008) | MIVAU (VDP005_01) | Provincia |

Se distingue explícitamente entre **población nacida en el extranjero**, **población extranjera** (nacionalidad) y **flujos netos**: ver [`docs/methodology.md` §4](docs/methodology.md#4-definiciones-no-son-categorías-equivalentes). Las fuentes, las rutas de descarga y los datos no disponibles están en [`docs/data_sources.md`](docs/data_sources.md).

## Metodología

**Modelo principal (panel con efectos fijos):**

$$100\,\Delta\ln P_{pt} = \beta \cdot \underbrace{100\,\frac{FB_{pt}-FB_{p,t-1}}{Pob_{p,t-1}}}_{\text{flujo neto de nacidos en el extranjero}} + X_{pt}'\gamma + \mu_p + \tau_t + \varepsilon_{pt}$$

- β: puntos porcentuales de crecimiento anual del precio asociados a un flujo neto igual al 1 % de la población.
- μ<sub>p</sub>, τ<sub>t</sub>: efectos fijos de provincia y de año. τ<sub>t</sub> absorbe tipos de interés, crédito y ciclo nacional.
- Errores estándar agrupados por provincia.

**Identificación causal (2SLS):** el instrumento es el flujo predicho

$$Z_{pt} = 100 \sum_n s_{n,p,t_0}\,\frac{\Delta N^{(-p)}_{n,t}}{Pob_{p,t-1}}$$

que combina el peso inicial de cada nacionalidad en la provincia con su crecimiento nacional sin contar esa provincia (*leave-one-out*). Su validez exige que la geografía inicial de los enclaves no prediga *shocks* posteriores de precios por otras vías. Ese supuesto no puede contrastarse directamente y se discute en detalle en la metodología.

## Resultados

> Todas las cifras proceden de `results/` y se generan automáticamente con `python -m src.run_pipeline`. Muestra completa: 52 provincias, 1997-2021. **Modelo principal con controles económicos**: crecimiento del PIB per cápita (Eurostat) y variación de la tasa de paro provincial (EPA), 2003-2021, 966 observaciones provincia-año. Errores agrupados por provincia.

![Evolución nacional](results/figures/01_evolucion_nacional.png)

### Resultados principales

| Especificación | Muestra | β | IC 95 % | p |
|---|---|---|---|---|
| MCO agrupado (sin efectos fijos ni controles) | 1998-2021 | 5,49 | — | <0,001 |
| EF provincia + año, sin controles | 1998-2021 | 1,20 | 0,69 a 1,71 | <0,001 |
| EF provincia + año, sin controles, **misma muestra que el principal** | 2003-2021 | 1,02 | 0,32 a 1,72 | 0,004 |
| **EF provincia + año + controles económicos (principal)** | 2003-2021 | **1,12** | 0,43 a 1,80 | 0,001 |
| Principal + viviendas terminadas (t−1) | 2009-2021 | 1,61 | 0,55 a 2,66 | 0,003 |
| Variación de la proporción de nacidos en el extranjero (p.p.) | 2003-2021 | 1,46 | 0,61 a 2,30 | <0,001 |
| Efecto acumulado, retardos 0-2 | 2003-2021 | 1,16 | 0,36 a 1,97 | 0,005 |
| Niveles: ln precio sobre % nacidos en el extranjero | 2002-2021 | 0,004 | −0,011 a 0,020 | 0,58 |
| **2SLS shift-share** (1.ª etapa: 35,8) | 2003-2021 | **−0,18** | −1,43 a 1,07 | 0,77 |

β = puntos porcentuales de crecimiento anual del precio asociados a un aumento neto de residentes nacidos en el extranjero igual al 1 % de la población provincial.

### Interpretación

1. **La correlación bruta es engañosa.** Sin efectos fijos, β ≈ 5,5 (4,6 con controles). Con efectos fijos de provincia y año cae a 1,0-1,2. Buena parte de la asociación refleja que la inmigración y los precios se movieron juntos por el ciclo nacional, no diferencias entre provincias.
2. **Los controles económicos no explican la asociación.** En la misma muestra (2003-2021), β pasa de 1,02 sin controles a 1,12 con controles. Los controles tienen el signo esperado (crecimiento del PIB per cápita: +0,13; variación del paro: −0,11) y son conjuntamente significativos (Wald, p = 0,005). La diferencia con el 1,20 de la muestra completa se debe al cambio de muestra (la EPA provincial empieza en 2002), no a los controles.
3. **La oferta tampoco la explica.** Las viviendas libres terminadas (MIVAU, desde 2008) no alteran β: 1,61 con y sin ese control en la misma muestra 2009-2021; su coeficiente es −0,03 (no significativo). Que β sea mayor en 2009-2021 refleja el periodo, no el control (ver punto 5).
4. **Asociación condicional positiva y robusta.** Se mantiene con la definición por nacionalidad (1,02), con el precio del 4.º trimestre (1,11), sin provincias atípicas (1,08), sin *outliers* (1,32) y excluyendo provincias de una en una (1,02-1,36). La magnitud es comparable a la de Saiz (2007) para EE. UU. (en torno a 1).
5. **Heterogeneidad temporal.** β = −0,24 (p = 0,71) en la expansión (2003-2007 en esta muestra), −0,20 (p = 0,73) en la crisis de 2008-2013 y 1,51 (p = 0,001) en la recuperación desde 2014. La estimación sin controles para 1998-2007 era 0,60 (p = 0,06); con la muestra recortada la expansión queda poco representada.
6. **Causalidad: no demostrada.** El instrumento *shift-share* es relevante (1.ª etapa: 35,8), pero el 2SLS da −0,18 con un intervalo que incluye el cero (p = 0,77); sin controles y en 1998-2021 daba 0,47 (p = 0,35). Que la estimación IV cambie tanto con la muestra indica que es muy imprecisa. **Con estos datos no puede afirmarse que la inmigración cause un aumento de los precios de la vivienda a escala provincial.** Tampoco puede descartarse un efecto moderado.
7. **Corto frente a medio plazo.** El efecto acumulado a dos años (1,16) es similar al contemporáneo (0,98 en el modelo con retardos): no hay evidencia de que el efecto se amplifique. El segundo retardo es negativo y no significativo (−0,31).
8. **Diagnósticos.** El test de Wooldridge detecta autocorrelación (p < 0,001), lo que justifica los errores agrupados por provincia. No hay multicolinealidad relevante (VIF máximo: 1,30).

### Extensión hasta 2023 y renta de los hogares

El Padrón continuo termina el 1/1/2022. Para ampliar el periodo se usa la **Estadística Continua de Población** (ECP), que da una serie homogénea por provincia, nacionalidad y país de nacimiento desde 2002, y se añade la **renta neta por persona** del Atlas de Distribución de Renta de los Hogares (desde 2015). Resultados en `results/tables/tabla_5_extension_ecp_renta.*` y en el notebook 06.

| Especificación (EF provincia + año) | Fuente de población | Muestra | β | IC 95 % | p |
|---|---|---|---|---|---|
| Principal con controles | Padrón | 2003-2021 | 1,12 | 0,43 a 1,80 | 0,001 |
| Principal con controles, **mismos años** | ECP | 2003-2021 | 1,50 | 0,84 a 2,16 | <0,001 |
| **Con controles, periodo extendido** | ECP | 2003-2023 | **1,55** | 0,96 a 2,15 | <0,001 |
| Con controles, 2020 en adelante | ECP | 2020-2023 | 1,41 | 0,58 a 2,23 | 0,001 |
| Sin renta (misma muestra que con renta) | ECP | 2016-2023 | 1,45 | 0,72 a 2,17 | <0,001 |
| + crecimiento de la renta neta por persona | ECP | 2016-2023 | 1,52 | 0,81 a 2,24 | <0,001 |

1. **La fuente de población importa.** Con los mismos años y la misma especificación, β es 1,12 con el Padrón y 1,50 con la ECP. El Padrón cuenta más nacidos en el extranjero que la ECP (un 8 % más en 2001, un 0,6 % en 2021), porque muchas bajas no se comunican y se corrigen después de golpe. Ese ruido en los flujos tiende a sesgar el coeficiente hacia cero (error de medida clásico); es una explicación plausible de la diferencia, no una conclusión demostrada.
2. **La asociación se mantiene en los años recientes.** Con la ECP hasta 2023, β = 1,55, y desde 2020, con la mayor llegada de inmigrantes de la serie, 1,41 (p = 0,001).
3. **La renta tampoco la explica.** Añadir el crecimiento de la renta neta por persona no reduce β (1,45 → 1,52, misma muestra); su propio coeficiente es +0,11 y no significativo (p = 0,14).
4. **Limitaciones.** El PIB provincial de Eurostat solo llega a 2023, por lo que los modelos con controles terminan ese año. El instrumento *shift-share* no puede extenderse con la ECP, que no publica nacionalidades individuales por provincia. En la renta faltan años de Araba/Álava (hasta 2019), Navarra (hasta 2020) y Gipuzkoa (2015), por los datos forales.

![Coeficientes por especificación](results/figures/09_coeficientes_especificaciones.png)

| Salida | Contenido |
|---|---|
| `results/tables/tabla_1_mco.*` | MCO agrupado |
| `results/tables/tabla_2_panel.*` | Efectos fijos, retardos, proporción, niveles |
| `results/tables/tabla_3_iv.*` | 2SLS, primera etapa, forma reducida |
| `results/tables/tabla_4_robustez.*` | Comparación de especificaciones |
| `results/reports/resumen_resultados.md` | Informe generado solo a partir de las estimaciones |

## Conclusiones principales

1. **Existe una asociación positiva y estable.** En las provincias y años en que llega más población nacida en el extranjero, el precio de la vivienda crece más: unos 1,1 puntos porcentuales por cada flujo equivalente al 1 % de la población, con controles económicos.
2. **No la explican ni el ciclo económico provincial ni la oferta.** Controlar por el crecimiento del PIB per cápita, el paro provincial y las viviendas terminadas no reduce el coeficiente.
3. **La relación bruta exagera el vínculo.** Sin efectos fijos el coeficiente es 5,49; la mayor parte de la coincidencia entre inmigración y precios se explica por el ciclo nacional común a todas las provincias.
4. **Depende de la fase del ciclo.** La asociación desaparece en la crisis de 2008-2013 y es más intensa en la recuperación desde 2014; se mantiene en 2020-2023.
5. **Se confirma con una fuente de población distinta y con la renta de los hogares.** Con la Estadística Continua de Población el coeficiente es mayor (1,5) y no lo reduce controlar por el crecimiento de la renta.
6. **No se puede afirmar que sea causal.** Al instrumentar con la red histórica de compatriotas, el efecto deja de ser significativo y la estimación es muy sensible a la muestra.
7. **Siguientes pasos.** Réplica del modelo de efectos fijos en R, dashboard en Power BI e informe final en PDF.

## Estructura del repositorio

```
├── data/              raw/ (originales + .meta.json) · processed/ · README.md
├── docs/              methodology.md · data_sources.md · literature_review.md
├── notebooks/         01 exploración → 05 robustez y causalidad → 06 extensión ECP y renta
├── results/           tables/ · figures/ · reports/
├── scripts/           build_notebooks.py
├── src/
│   ├── config.py               rutas, provincias, NUTS
│   ├── data_collection.py      descarga Eurostat / INE + trazabilidad
│   ├── data_cleaning.py        armonización, panel, validación
│   ├── descriptive_analysis.py
│   ├── econometric_models.py   MCO, EF, 2SLS shift-share, diagnósticos, tablas
│   ├── visualizations.py
│   ├── analysis.py             etapas del análisis e informe automático
│   ├── run_pipeline.py         ejecución completa
│   └── synthetic.py            datos SINTÉTICOS solo para tests/demo
└── tests/             pytest
```

## Reproducción

```bash
git clone https://github.com/lromeronez16-maker/immigration-housing-prices-spain.git
cd immigration-housing-prices-spain
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

pytest -q                                   # tests

python -m src.data_collection               # 1. descarga controles y extensión (Eurostat; INE: EPA, ECP, ADRH; MIVAU)
#   2. guarda en data/raw/manual/originales/ las tablas INE 03006 y 03005 (CSV ';')
#      y el fichero MIVAU VDP006_01, y conviértelas al esquema del proyecto:
python -m src.official_sources
python -m src.run_pipeline --skip-download  # 3. panel + modelos + tablas + figuras + informe
```

Para comprobar que todo el código funciona sin datos reales: `python -m src.run_pipeline --demo`. Usa **datos sintéticos**, escribe en `results/_demo/` (no versionado) y marca todas las salidas como no reales.

## Referencias principales

- Card, D. (2001). Immigrant inflows, native outflows, and the local labor market impacts of higher immigration. *Journal of Labor Economics*, 19(1), 22–64.
- Goldsmith-Pinkham, P., Sorkin, I. y Swift, H. (2020). Bartik instruments: What, when, why, and how. *American Economic Review*, 110(8), 2586–2624.
- González, L. y Ortega, F. (2013). Immigration and housing booms: Evidence from Spain. *Journal of Regional Science*, 53(1), 37–59.
- Sá, F. (2015). Immigration and house prices in the UK. *Economic Journal*, 125(587), 1393–1424.
- Saiz, A. (2007). Immigration and housing rents in American cities. *Journal of Urban Economics*, 61(2), 345–371.

Lista completa: [`docs/literature_review.md`](docs/literature_review.md).

## Sobre el autor

**Lorenzo** · Estudiante de cuarto curso de Administración y Dirección de Empresas (ADE) en la Universidad de Castilla-La Mancha (Ciudad Real).

Me estoy especializando en análisis de datos y métodos cuantitativos, dentro de la intensificación en Economía y Métodos Cuantitativos, y quiero continuar con un máster en modelización y análisis de datos económicos. Este proyecto forma parte de mi portfolio: construir un panel con datos oficiales, armonizar fuentes distintas y estimar modelos econométricos de forma reproducible en Python.

## Licencia

Código bajo licencia MIT. Los datos pertenecen a sus organismos productores y se rigen por sus condiciones de reutilización.
