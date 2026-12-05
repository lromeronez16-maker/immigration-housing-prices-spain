|                        | (1) EF misma muestra   | (2) 2SLS (flujo extranjeros)   | (3) 2SLS (flujo nacidos ext.)   | (4) Forma reducida   |
|:-----------------------|:-----------------------|:-------------------------------|:--------------------------------|:---------------------|
| flujo_extranjeros      | 1.0170***              | -0.1716                        |                                 |                      |
| flujo_extranjeros (ee) | (0.3310)               | (0.5936)                       |                                 |                      |
| g_pib_pc               | 0.1268***              | 0.0833*                        | 0.0835*                         | 0.0873**             |
| g_pib_pc (ee)          | (0.0420)               | (0.0450)                       | (0.0447)                        | (0.0432)             |
| d_tasa_paro_prov       | -0.1100*               | -0.1043*                       | -0.1051*                        | -0.1032*             |
| d_tasa_paro_prov (ee)  | (0.0573)               | (0.0579)                       | (0.0580)                        | (0.0598)             |
| flujo_nacidos_ext      |                        |                                | -0.1841                         |                      |
| flujo_nacidos_ext (ee) |                        |                                | (0.6373)                        |                      |
| iv_shift_share         |                        |                                |                                 | -0.1174              |
| iv_shift_share (ee)    |                        |                                |                                 | (0.4205)             |
| Variable dependiente   | dln_precio             | dln_precio                     | dln_precio                      | dln_precio           |
| Efectos fijos          | provincia + año        | provincia + año                | provincia + año                 | provincia + año      |
| Errores estándar       | cluster provincia      | cluster provincia              | cluster provincia               | cluster provincia    |
| Observaciones          | 966                    | 966                            | 966                             | 966                  |
| Provincias             | 52                     | 52                             | 52                              | 52                   |
| R² (within si EF)      | 0.226                  | 0.837                          | 0.837                           | 0.074                |
| F primera etapa        |                        | 34.03                          | 35.76                           |                      |

Errores estándar entre paréntesis. *** p<0.01, ** p<0.05, * p<0.10. Errores agrupados por provincia salvo indicación contraria. Instrumento: shift-share con cuotas por nacionalidad en 1997 (leave-one-out).
