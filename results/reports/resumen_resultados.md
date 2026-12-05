# Resumen de resultados (generado automáticamente)

Muestra: 52 provincias, años 1997-2021. Observaciones en el modelo principal: 966.
Controles incluidos: g_pib_pc, d_tasa_paro_prov.

## Modelo principal (efectos fijos de provincia y año, errores agrupados por provincia)

- Coeficiente del flujo de población nacida en el extranjero: 1.116 (IC 95 %: 0.432 a 1.801; p = 0.001).
- Interpretación: un aumento neto de residentes nacidos en el extranjero equivalente al 1 % de la población de la provincia se asocia con una variación de 1.12 puntos porcentuales en el crecimiento anual del precio de la vivienda, condicionada a los efectos fijos de provincia y año (y a los controles, si los hay).
- MCO agrupado sin efectos fijos: 5.485. La diferencia con el modelo principal indica qué parte de la correlación bruta se debe a diferencias permanentes entre provincias y al ciclo nacional común.
- Con la variación de la **proporción** de nacidos en el extranjero (p.p.) como regresor, que no depende del tamaño de la población: 1.459 (IC 95 %: 0.615 a 2.302; p = 0.001).
- Efecto acumulado (retardos 0-2): 1.163 (IC 95 %: 0.356 a 1.969; p = 0.005).
- H2 (efecto acumulado mayor que el contemporáneo): compatible con los datos.
- Especificación en niveles: +1 p.p. en el peso de la población nacida en el extranjero se asocia con un 0.44 % de variación del precio (IC 95 %: -1.12 % a 2.00 %).

## Variables instrumentales (shift-share)

- 2SLS: -0.184 (IC 95 %: -1.433 a 1.065; p = 0.773). Estadístico de primera etapa (Wald robusto a cluster, equivalente a F con un instrumento) = 35.76.
- El instrumento no parece débil según la regla F > 10, pero su validez depende de la exogeneidad de las cuotas iniciales (ver docs/methodology.md).
- Comparación: efectos fijos en la misma muestra con el flujo de extranjeros = 1.017; 2SLS con el flujo de extranjeros = -0.172. Forma reducida: -0.117 (IC 95 %: -0.943 a 0.708; p = 0.780).

## Robustez

- 11 de 15 especificaciones presentan p < 0.05. Rango de coeficientes de flujo: -0.242 a 1.609.
- Por especificación: Principal: 1.116 (p = 0.001); Def. alternativa: extranjeros: 1.017 (p = 0.002); Sin controles: 1.201 (p = 0.000); Sin controles (misma muestra que el principal): 1.018 (p = 0.004); Sin control de oferta (misma muestra, 2009+): 1.609 (p = 0.003); + viviendas terminadas t-1 (2009+): 1.606 (p = 0.003); Regresor: Δ proporción nacidos ext. (p.p.): 1.459 (p = 0.001); Precio 4.º trimestre (alineado con Padrón): 1.108 (p = 0.004); Sin provincias atípicas: 1.085 (p = 0.011); Sin outliers (p1-p99): 1.316 (p = 0.000); Subperiodo: expansión (hasta 2007): -0.242 (p = 0.713); Subperiodo: crisis (2008-2013): -0.199 (p = 0.734); Subperiodo: recuperación (2014 en adelante): 1.505 (p = 0.001); Niveles: ln precio ~ % nacidos ext.: 0.004 (p = 0.579); 2SLS shift-share (nacidos ext.): -0.184 (p = 0.773).
- Excluyendo provincias de una en una, el coeficiente varía entre 1.017 y 1.358.
- Test de Wooldridge de autocorrelación: p = 0.000.
- VIF máximo: 1.30.

## Advertencia sobre causalidad

Los coeficientes de MCO y efectos fijos son asociaciones condicionales. Solo la estimación IV aspira a una interpretación causal, y únicamente si se cumplen sus supuestos de identificación, que no pueden contrastarse de forma directa.
