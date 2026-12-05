# Datos

```
data/
├── raw/                 # Datos originales, sin modificar
│   ├── eurostat/        # Descarga automática (+ .meta.json de procedencia)
│   ├── ine/             # Tablas del INE vía API (+ .meta.json)
│   ├── mitma/           # Ficheros originales del MIVAU/MITMA
│   └── manual/          # Ficheros convertidos al esquema del proyecto (ver abajo)
│       └── originales/  # Copias intactas de las descargas manuales (xlsx, csv, px)
└── processed/
    ├── panel_provincial.csv       # Panel principal (Padrón), generado por src/data_cleaning.py
    └── panel_provincial_ecp.csv   # Panel extendido (Estadística Continua de Población)
```

**Todos los datos de esta carpeta son oficiales.** Los convertidos del Padrón y del valor tasado del MIVAU están versionados en `raw/manual/`. Los descargados automáticamente (Eurostat, INE y MIVAU) no se versionan: se regeneran con `python -m src.data_collection`, y de cada uno queda un `.meta.json` con la URL, la fecha de descarga y el SHA-256. Los datos sintéticos de `src/synthetic.py` solo se usan para los tests y el modo demo, y nunca se guardan en esta carpeta.

## Paso 1: descarga automática

```bash
python -m src.data_collection
```

Descarga los controles de Eurostat (PIB, población, superficie, paro por CCAA, tipo de interés), las tablas del INE (EPA provincial 65349, ECP 79278, renta ADRH 53689) y las viviendas terminadas del MIVAU (VDP005_01). Después muestra qué ficheros manuales faltan.

## Paso 2: ficheros manuales (esquema obligatorio)

Hay plantillas con las cabeceras en `data/raw/manual/plantillas/`. `provincia_cod` es el código INE de provincia de dos dígitos (`01`…`52`).

| Fichero | Columnas | Unidad | Obligatorio |
|---|---|---|---|
| `poblacion_inmigrante.csv` | `provincia_cod, anio, nacidos_extranjero, extranjeros[, poblacion_total]` | personas a 1 de enero | Sí |
| `precio_vivienda.csv` | `provincia_cod, anio[, trimestre], precio_m2` | €/m², valor tasado vivienda libre | Sí |
| `extranjeros_nacionalidad.csv` | `provincia_cod, anio, nacionalidad, poblacion` | personas a 1 de enero | Solo para el IV |
| `viviendas_terminadas.csv` | `provincia_cod, anio, viviendas_terminadas` | viviendas | No (si falta, se usa la descarga automática del MIVAU) |

Dónde descargar cada uno: `docs/data_sources.md`.

El cargador comprueba las columnas, los tipos y los códigos de provincia, y detiene la ejecución con un mensaje claro si algo no cuadra.

## Paso 3: construir el panel

```bash
python -m src.run_pipeline --skip-download
```
