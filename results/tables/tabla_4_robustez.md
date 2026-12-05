| modelo                                         | variable          |    coef |     se |      p |   ci_low |   ci_high |   nobs |
|:-----------------------------------------------|:------------------|--------:|-------:|-------:|---------:|----------:|-------:|
| Principal                                      | flujo_nacidos_ext |  1.1164 | 0.3487 | 0.0014 |   0.4321 |    1.8007 |    966 |
| Def. alternativa: extranjeros                  | flujo_extranjeros |  1.017  | 0.331  | 0.0022 |   0.3674 |    1.6665 |    966 |
| Sin controles                                  | flujo_nacidos_ext |  1.2012 | 0.2588 | 0      |   0.6934 |    1.7091 |   1216 |
| Sin controles (misma muestra que el principal) | flujo_nacidos_ext |  1.0184 | 0.3572 | 0.0045 |   0.3175 |    1.7194 |    966 |
| Sin control de oferta (misma muestra, 2009+)   | flujo_nacidos_ext |  1.6092 | 0.5399 | 0.003  |   0.5488 |    2.6696 |    658 |
| + viviendas terminadas t-1 (2009+)             | flujo_nacidos_ext |  1.6061 | 0.5385 | 0.003  |   0.5485 |    2.6637 |    658 |
| Regresor: Δ proporción nacidos ext. (p.p.)     | d_pct_nacidos_ext |  1.4585 | 0.4298 | 0.0007 |   0.6149 |    2.3022 |    966 |
| Precio 4.º trimestre (alineado con Padrón)     | flujo_nacidos_ext |  1.108  | 0.389  | 0.0045 |   0.3446 |    1.8714 |    966 |
| Sin provincias atípicas                        | flujo_nacidos_ext |  1.0847 | 0.4231 | 0.0105 |   0.2541 |    1.9153 |    839 |
| Sin outliers (p1-p99)                          | flujo_nacidos_ext |  1.316  | 0.3198 | 0      |   0.6884 |    1.9436 |    949 |
| Subperiodo: expansión (hasta 2007)             | flujo_nacidos_ext | -0.242  | 0.6577 | 0.7133 |  -1.5391 |    1.0551 |    256 |
| Subperiodo: crisis (2008-2013)                 | flujo_nacidos_ext | -0.1989 | 0.5845 | 0.7339 |  -1.3505 |    0.9527 |    295 |
| Subperiodo: recuperación (2014 en adelante)    | flujo_nacidos_ext |  1.5055 | 0.4593 | 0.0012 |   0.6021 |    2.4088 |    415 |
| Niveles: ln precio ~ % nacidos ext.            | pct_nacidos_ext   |  0.0044 | 0.0079 | 0.5788 |  -0.0112 |    0.02   |   1026 |
| 2SLS shift-share (nacidos ext.)                | flujo_nacidos_ext | -0.1841 | 0.6373 | 0.7726 |  -1.4333 |    1.065  |    966 |