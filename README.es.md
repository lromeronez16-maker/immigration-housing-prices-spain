# El impacto de la inmigración en los precios de la vivienda en España
### Un análisis econométrico territorial y temporal

🌐 [English](README.md) · **Español**

![tests](https://github.com/lromeronez16-maker/immigration-housing-prices-spain/actions/workflows/tests.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![Licencia](https://img.shields.io/badge/licencia-MIT-green)

> **Estado del proyecto:** estimado con datos oficiales del INE, el MIVAU y Eurostat para las 52 provincias. El modelo principal usa el Padrón (2003-2021, con controles económicos) y la extensión, la Estadística Continua de Población (2003-2023).

---

## Introducción

Entre comienzos de los años 2000 y la actualidad, España ha vivido dos grandes oleadas de inmigración y dos ciclos de fuerte subida del precio de la vivienda. La coincidencia temporal no demuestra una relación causal. Los inmigrantes eligen dónde instalarse, y suelen hacerlo donde hay empleo, que es también donde sube la demanda de vivienda por otros motivos.

Este proyecto construye un **panel de las 52 provincias españolas** con datos oficiales (INE, MIVAU y Eurostat) y estima la relación entre el crecimiento de la población nacida en el extranjero y el crecimiento del precio de la vivienda. Avanza en varios pasos:

1. **Análisis descriptivo** de la evolución y la distribución territorial de ambas variables.
2. **MCO agrupado** con controles económicos.
3. **Panel con efectos fijos** de provincia y año, errores agrupados por provincia, retardos distribuidos y contrastes de significatividad conjunta.
4. **Variables instrumentales** *shift-share* (Card, 2001; González y Ortega, 2013) basadas en la distribución histórica de cada nacionalidad entre provincias, con una discusión explícita de sus supuestos y riesgos.
5. **Robustez**: definiciones alternativas, exclusión de provincias atípicas y de valores extremos, subperiodos del ciclo, *leave-one-province-out*, multicolinealidad y autocorrelación.

El objetivo es medir la magnitud de la relación y hasta dónde puede interpretarse como causal, sin partir de una conclusión predeterminada.

## Pregunta de investigación

> ¿En qué medida el crecimiento de la población nacida en el extranjero en una provincia se asocia con el crecimiento del precio de la vivienda, y puede esa relación interpretarse como un efecto causal?

## Hipótesis

| | Hipótesis |
|---|---|
| **H1** | Un flujo neto de población nacida en el extranjero equivalente al 1 % de la población provincial está asociado con el crecimiento anual del precio, condicionado a efectos fijos y controles. Se contrasta H0: β = 0 de forma bilateral, sin fijar el signo de antemano. |
| **H2** | El efecto acumulado a dos años supera al contemporáneo (ajuste lento de la oferta). |
| **H3** | El efecto se atenúa con más construcción y puede compensarse por salidas de población nativa. |
| **H4** | MCO/EF no identifican el efecto causal por la elección endógena del destino. El signo del sesgo es ambiguo. |

Detalle teórico, mecanismos y efectos contrapuestos: [`docs/methodology.md`](docs/methodology.md).

## Datos

| Concepto | Variable | Fuente | Escala |
|---|---|---|---|
| Precio de la vivienda | Valor tasado de la vivienda libre (€/m²) | MIVAU (VDP006_01) | Provincia, trimestral |
| Población nacida en el extranjero | Stock a 1 de enero | INE, Padrón continuo | Provincia |
| Población extranjera (por nacionalidad) | Stock a 1 de enero | INE, Padrón continuo | Provincia |
| Población por país de nacimiento y nacionalidad (extensión) | Stock a 1 de enero, serie homogénea 2002-2026 | INE, Estadística Continua de Población (tabla 79278) | Provincia |
| PIB, población y superficie | PIB per cápita (en tasa de crecimiento) y densidad (hab./km², solo en el modelo en niveles) | Eurostat | NUTS-3 → provincia |
| Tasa de paro | % de la población activa de 16 y más años (media de los 4 trimestres) | INE, EPA (tabla 65349) | Provincia |
| Renta de los hogares | Renta neta media por persona (€), desde 2015 | INE, Atlas de Distribución de Renta de los Hogares (tabla 53689) | Provincia |
| Viviendas terminadas | Viviendas libres terminadas por 1.000 hab., desde 2008 | MIVAU (VDP005_01) | Provincia |
| Estructura por edades | % de población de 25 a 34 años (solo descriptiva: empieza en 2014) | Eurostat | NUTS-3 → provincia |
| Tipo de interés a 10 años | Rendimiento de la deuda pública a 10 años (%) | Eurostat | España |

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

Sin efectos fijos, el coeficiente es 5,49. Al añadir efectos fijos de provincia y año baja a 1,20. La mayor parte de la correlación bruta se debe a que la inmigración y los precios siguieron el mismo ciclo nacional (auge hasta 2007, crisis y recuperación), y solo una parte refleja diferencias entre provincias.

Los controles económicos apenas cambian el resultado. La EPA provincial empieza en 2002, así que el modelo con controles se estima para 2003-2021. En esos mismos años el coeficiente es 1,02 sin controles y 1,12 con ellos; la bajada respecto al 1,20 de la muestra completa se debe por tanto al cambio de periodo. El crecimiento del PIB per cápita (+0,13) y la variación del paro (−0,11) tienen el signo esperado y son conjuntamente significativos (Wald, p = 0,005).

Las viviendas terminadas solo están disponibles desde 2008. En 2009-2021 el coeficiente es 1,61 tanto con este control como sin él, y el de las viviendas terminadas (−0,03) no es significativo. Que β sea más alto en esa muestra tiene que ver con el periodo: la asociación es mayor a partir de 2014.

El resultado se mantiene con otras definiciones y muestras: 1,02 con la población de nacionalidad extranjera, 1,11 con el precio del cuarto trimestre, 1,08 sin las provincias atípicas, 1,32 sin valores extremos y entre 1,02 y 1,36 al excluir las provincias de una en una. Saiz (2007) obtiene una magnitud parecida, en torno a 1, para las ciudades de Estados Unidos.

Por subperiodos, el coeficiente no es significativo en la expansión (−0,24 en 2003-2007; p = 0,71) ni en la crisis de 2008-2013 (−0,20; p = 0,73), y sí lo es en la recuperación desde 2014 (1,51; p = 0,001). En el modelo sin controles, que incluye 1998-2002, la expansión daba 0,60 (p = 0,06), de modo que el resultado de ese subperiodo depende mucho de los años disponibles.

La estimación por variables instrumentales no permite hablar de causalidad. El instrumento es relevante (estadístico de primera etapa de 35,8), pero el coeficiente es −0,18, con un intervalo de −1,43 a 1,07. Sin controles y para 1998-2021 era 0,47 (p = 0,35). Que cambie tanto con la muestra indica que es una estimación muy imprecisa: con estos datos no puede afirmarse que la inmigración haga subir el precio de la vivienda a escala provincial, aunque tampoco puede descartarse un efecto moderado.

El efecto acumulado a dos años (1,16) es parecido al del año en curso (0,98 en el modelo con retardos) y el segundo retardo no es significativo (−0,31), así que no hay indicios de que la relación se refuerce con el tiempo. El test de Wooldridge detecta autocorrelación (p < 0,001), por lo que los errores se agrupan por provincia. No hay problemas de multicolinealidad (VIF máximo de 1,30).

### Extensión hasta 2023 y renta de los hogares

El Padrón continuo termina el 1/1/2022. Para ampliar el periodo se usa la Estadística Continua de Población (ECP), que ofrece una serie homogénea por provincia, nacionalidad y país de nacimiento desde 2002. También se añade la renta neta por persona del Atlas de Distribución de Renta de los Hogares, disponible desde 2015. Los resultados completos están en `results/tables/tabla_5_extension_ecp_renta.*` y en el notebook 06.

| Especificación (EF provincia + año) | Fuente de población | Muestra | β | IC 95 % | p |
|---|---|---|---|---|---|
| Principal con controles | Padrón | 2003-2021 | 1,12 | 0,43 a 1,80 | 0,001 |
| Principal con controles, **mismos años** | ECP | 2003-2021 | 1,50 | 0,84 a 2,16 | <0,001 |
| **Con controles, periodo extendido** | ECP | 2003-2023 | **1,55** | 0,96 a 2,15 | <0,001 |
| Con controles, 2020 en adelante | ECP | 2020-2023 | 1,41 | 0,58 a 2,23 | 0,001 |
| Sin renta (misma muestra que con renta) | ECP | 2016-2023 | 1,45 | 0,72 a 2,17 | <0,001 |
| Con el crecimiento de la renta neta por persona | ECP | 2016-2023 | 1,52 | 0,81 a 2,24 | <0,001 |

Con los mismos años y la misma especificación, el coeficiente es 1,12 con el Padrón y 1,50 con la ECP. Las dos fuentes no cuentan igual a la población nacida en el extranjero: en 2001 el Padrón registraba un 8 % más que la ECP y en 2021 un 0,6 % más, porque muchas personas que se marchan no se dan de baja y se eliminan del registro más tarde, en bloque. Ese ruido en los flujos sesga el coeficiente hacia cero (error de medida clásico), lo que podría explicar parte de la diferencia, aunque no se ha comprobado de forma directa.

Con la ECP hasta 2023 el coeficiente es 1,55, y en 2020-2023, los años con más llegadas de toda la serie, 1,41 (p = 0,001). Añadir el crecimiento de la renta neta por persona no lo reduce (1,45 sin la renta y 1,52 con ella, en la misma muestra de 2016-2023), y el coeficiente de la renta (0,11) no es significativo (p = 0,14).

Esta extensión tiene tres limitaciones. El PIB provincial de Eurostat llega solo hasta 2023, por lo que los modelos con controles terminan ese año. El instrumento *shift-share* no puede extenderse, porque la ECP no publica nacionalidades individuales por provincia. Y en la renta faltan años de Araba/Álava (hasta 2019), Navarra (hasta 2020) y Gipuzkoa (2015) por las particularidades de las haciendas forales.

![Coeficientes por especificación](results/figures/09_coeficientes_especificaciones.png)

| Salida | Contenido |
|---|---|
| `results/tables/tabla_1_mco.*` | MCO agrupado |
| `results/tables/tabla_2_panel.*` | Efectos fijos, retardos, proporción, niveles |
| `results/tables/tabla_3_iv.*` | 2SLS, primera etapa, forma reducida |
| `results/tables/tabla_4_robustez.*` | Comparación de especificaciones |
| `results/tables/tabla_5_extension_ecp_renta.*` | Extensión con la ECP y renta de los hogares |
| `results/tables/comparacion_padron_ecp.csv` | Diferencia de nivel entre el Padrón y la ECP por año |
| `results/reports/resumen_resultados.md` | Informe generado solo a partir de las estimaciones |

## Conclusiones principales

1. Las provincias y los años con más llegadas de población nacida en el extranjero registran un mayor crecimiento del precio de la vivienda: en torno a 1,1 puntos porcentuales por cada entrada neta equivalente al 1 % de la población, una vez descontados el ciclo nacional, el crecimiento del PIB per cápita y el paro provincial. Con la Estadística Continua de Población la cifra sube a 1,5.
2. El resultado se mantiene al tener en cuenta las viviendas terminadas y la renta de los hogares, con las dos definiciones de inmigración y al excluir provincias.
3. La correlación sin efectos fijos (5,49) es mucho mayor porque recoge sobre todo el ciclo económico común a todas las provincias.
4. La relación cambia con el ciclo: no aparece en la crisis de 2008-2013 y es más fuerte desde 2014, también en 2020-2023.
5. Los datos no permiten concluir que se trate de un efecto causal. La estimación con el instrumento *shift-share* no es significativa y varía mucho según la muestra.
6. Quedan pendientes la réplica del modelo en R, el dashboard de Power BI y el informe final.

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
