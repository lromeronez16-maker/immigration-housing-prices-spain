"""
Limpieza, armonización y construcción del panel provincia × año.

Flujo:
1. Carga de los ficheros brutos (Eurostat automáticos + ficheros manuales con esquema fijo).
2. Paso de NUTS-3 a provincia (las islas de Baleares y Canarias se agregan).
3. Unión en un panel balanceado o no balanceado (52 provincias × años).
4. Construcción de variables derivadas (logaritmos, tasas, flujos migratorios).
5. Validación de estructura y rangos.

Nota terminológica (ver docs/methodology.md):
- `nacidos_extranjero`: población residente nacida fuera de España (incluye nacionalizados).
- `extranjeros`: población residente con nacionalidad extranjera (excluye nacionalizados,
  incluye nacidos en España de nacionalidad extranjera).
- Los *flujos* se aproximan como variación interanual del stock (padrón a 1 de enero),
  que es la variación neta (entradas - salidas - nacionalizaciones/defunciones, según la definición).
"""
from __future__ import annotations

import logging
from pathlib import Path

import numpy as np
import pandas as pd

from . import config

log = logging.getLogger(__name__)

# --------------------------------------------------------------------------------------
# Esquemas de los ficheros manuales (columnas obligatorias -> tipo)
# --------------------------------------------------------------------------------------
MANUAL_SCHEMAS: dict[str, dict] = {
    "poblacion_inmigrante.csv": {
        "required": {"provincia_cod": str, "anio": int, "nacidos_extranjero": float, "extranjeros": float},
        "optional": {"poblacion_total": float, "anio_padron": int},
    },
    "precio_vivienda.csv": {
        # trimestre puede faltar si el dato ya es anual
        "required": {"provincia_cod": str, "anio": int, "precio_m2": float},
        "optional": {"trimestre": int},
    },
    "extranjeros_nacionalidad.csv": {
        "required": {"provincia_cod": str, "anio": int, "nacionalidad": str, "poblacion": float},
        "optional": {},
    },
    "viviendas_terminadas.csv": {
        "required": {"provincia_cod": str, "anio": int, "viviendas_terminadas": float},
        "optional": {},
    },
}


class DataValidationError(ValueError):
    """Error de validación de datos (estructura, claves o rangos)."""


# --------------------------------------------------------------------------------------
# Carga
# --------------------------------------------------------------------------------------
def normalize_province_code(s: pd.Series) -> pd.Series:
    """Convierte códigos de provincia a texto de dos dígitos ('1' -> '01')."""
    return s.astype(str).str.strip().str.extract(r"(\d+)")[0].str.zfill(2)


def load_manual(fname: str, manual_dir: Path = config.RAW_MANUAL) -> pd.DataFrame | None:
    """Carga y valida un fichero manual. Devuelve None si no existe."""
    path = manual_dir / fname
    if not path.exists():
        log.warning("No existe %s", path)
        return None
    schema = MANUAL_SCHEMAS[fname]
    df = pd.read_csv(path, dtype={"provincia_cod": str})
    missing = [c for c in schema["required"] if c not in df.columns]
    if missing:
        raise DataValidationError(f"{fname}: faltan columnas obligatorias {missing}")
    df["provincia_cod"] = normalize_province_code(df["provincia_cod"])
    for col, typ in {**schema["required"], **schema["optional"]}.items():
        if col in df.columns and col != "provincia_cod":
            df[col] = df[col].astype(str) if typ is str else pd.to_numeric(df[col], errors="coerce")
    bad = sorted(set(df["provincia_cod"]) - set(config.PROVINCE_CODES))
    if bad:
        raise DataValidationError(f"{fname}: códigos de provincia no válidos {bad}")
    return df


def load_eurostat(name: str, raw_dir: Path = config.RAW_EUROSTAT) -> pd.DataFrame | None:
    path = raw_dir / f"{name}.csv"
    if not path.exists():
        log.warning("No existe %s (ejecuta python -m src.data_collection)", path)
        return None
    return pd.read_csv(path)


def nuts3_to_province(df: pd.DataFrame, value_col: str = "valor", extra_keys: list[str] | None = None) -> pd.DataFrame:
    """Agrega una variable aditiva NUTS-3 a provincia (suma de islas en Baleares y Canarias).

    Si para una provincia insular conviven códigos NUTS antiguos y nuevos en el mismo año
    (p. ej. ES530 y ES531-533), se usan solo los nuevos para no duplicar.
    """
    extra_keys = extra_keys or []
    d = df[df["geo"].isin(config.NUTS3_TO_PROVINCE)].copy()
    d["provincia_cod"] = d["geo"].map(config.NUTS3_TO_PROVINCE)
    old_codes = {"ES530", "ES701", "ES702"}
    d["_old"] = d["geo"].isin(old_codes)
    keys = ["provincia_cod", "anio"] + extra_keys
    has_new = d[~d["_old"]].groupby(keys)[value_col].count().rename("_n_new").reset_index()
    d = d.merge(has_new, on=keys, how="left")
    d = d[~(d["_old"] & (d["_n_new"].fillna(0) > 0))]
    out = d.groupby(keys, as_index=False)[value_col].sum(min_count=1)
    return out


def nuts2_to_province(df: pd.DataFrame, value_col: str = "valor") -> pd.DataFrame:
    """Asigna a cada provincia el valor de su NUTS-2 (CCAA). Para variables no aditivas (tasas)."""
    rows = []
    d = df.set_index(["geo", "anio"])[value_col]
    for cod in config.PROVINCE_CODES:
        n2 = config.PROVINCE_NUTS2[cod]
        if n2 in d.index.get_level_values(0):
            s = d.loc[n2]
            rows.append(pd.DataFrame({"provincia_cod": cod, "anio": s.index, value_col: s.values}))
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame(columns=["provincia_cod", "anio", value_col])


def annualize_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """Media anual del precio €/m² si los datos son trimestrales. Exige 4 trimestres por año.
    Los precios no positivos se tratan como ausentes."""
    prices = prices.copy()
    prices.loc[prices["precio_m2"] <= 0, "precio_m2"] = np.nan
    prices = prices.dropna(subset=["precio_m2"])
    if "trimestre" not in prices.columns or prices["trimestre"].isna().all():
        return prices[["provincia_cod", "anio", "precio_m2"]].copy()
    g = prices.groupby(["provincia_cod", "anio"])["precio_m2"]
    out = g.mean().to_frame()
    out["n_trim"] = g.count()
    # Precio del 4.º trimestre: coincide con la fecha del stock del Padrón a final de año
    q4 = prices[prices["trimestre"] == 4].set_index(["provincia_cod", "anio"])["precio_m2"]
    out["precio_m2_t4"] = q4.reindex(out.index)
    incomplete = out[out["n_trim"] < 4]
    if len(incomplete):
        log.info("Se descartan %d provincia-años con menos de 4 trimestres de precio", len(incomplete))
    out = out[out["n_trim"] == 4].drop(columns="n_trim").reset_index()
    return out


# --------------------------------------------------------------------------------------
# Controles desde Eurostat
# --------------------------------------------------------------------------------------
def build_eurostat_controls(raw_dir: Path = config.RAW_EUROSTAT) -> pd.DataFrame:
    """Construye controles provinciales a partir de los CSV de Eurostat disponibles."""
    parts: list[pd.DataFrame] = []

    pib = load_eurostat("pib_nuts3", raw_dir)
    if pib is not None:
        parts.append(nuts3_to_province(pib).rename(columns={"valor": "pib_meur"}))

    pob = load_eurostat("poblacion_nuts3", raw_dir)
    if pob is not None:
        parts.append(nuts3_to_province(pob).rename(columns={"valor": "poblacion_eurostat"}))

    edad = load_eurostat("poblacion_edad_nuts3", raw_dir)
    if edad is not None:
        e = nuts3_to_province(edad, extra_keys=["age"])
        e = e.pivot_table(index=["provincia_cod", "anio"], columns="age", values="valor").reset_index()
        if {"TOTAL", "Y25-29", "Y30-34"}.issubset(e.columns):
            e["pct_joven_25_34"] = 100 * (e["Y25-29"] + e["Y30-34"]) / e["TOTAL"]
            parts.append(e[["provincia_cod", "anio", "pct_joven_25_34"]])

    area = load_eurostat("superficie_nuts3", raw_dir)
    if area is not None:
        parts.append(nuts3_to_province(area).rename(columns={"valor": "superficie_km2"}))

    paro = load_eurostat("paro_nuts2", raw_dir)
    if paro is not None:
        parts.append(nuts2_to_province(paro).rename(columns={"valor": "tasa_paro_ccaa"}))

    out = None
    for p in parts:
        p["anio"] = p["anio"].astype(int)
        out = p if out is None else out.merge(p, on=["provincia_cod", "anio"], how="outer")

    tipo = load_eurostat("tipo_interes_lp", raw_dir)
    if out is not None and tipo is not None:
        t = tipo[tipo["geo"] == "ES"][["anio", "valor"]].rename(columns={"valor": "tipo_interes_lp"})
        out = out.merge(t, on="anio", how="left")
    if out is not None and "superficie_km2" in out.columns:
        # La superficie apenas varía: se rellena con el último valor disponible de cada provincia
        out = out.sort_values(["provincia_cod", "anio"])
        out["superficie_km2"] = out.groupby("provincia_cod")["superficie_km2"].transform(lambda s: s.ffill().bfill())
    return out if out is not None else pd.DataFrame(columns=["provincia_cod", "anio"])


# --------------------------------------------------------------------------------------
# Paro provincial (EPA, INE)
# --------------------------------------------------------------------------------------
EPA_TABLE = "65349"


def _ine_province_code(name: str) -> str | None:
    """Traduce el nombre de provincia del INE a su código. El INE escribe algunos nombres con el
    artículo detrás ("Palmas, Las", "Balears, Illes"); se reordenan antes de buscar."""
    name = name.strip()
    if name in config.PROVINCE_CODE_BY_NAME:
        return config.PROVINCE_CODE_BY_NAME[name]
    if ", " in name:
        base, art = name.split(", ", 1)
        return config.PROVINCE_CODE_BY_NAME.get(f"{art} {base}")
    return None


def build_epa_provincial(raw_dir: Path = config.RAW_INE, table_id: str = EPA_TABLE) -> pd.DataFrame | None:
    """Tasa de paro provincial (ambos sexos, 16+ años) como media anual de los 4 trimestres de la EPA.

    Solo se conservan los años con los 4 trimestres publicados, igual que con los precios.
    La EPA es una encuesta: en provincias pequeñas el error muestral trimestral es alto, y promediar
    los 4 trimestres lo reduce.
    """
    from .data_collection import ine_json_to_long

    path = Path(raw_dir) / f"ine_tabla_{table_id}.json"
    if not path.exists():
        log.info("No está la tabla EPA %s; se omite el paro provincial", table_id)
        return None
    d = ine_json_to_long(path)
    meta = d["metadatos"].str.split(" | ", regex=False)
    d = d[meta.apply(lambda m: "Tasa de paro de la población" in m and "Ambos sexos" in m)].copy()
    meta = d["metadatos"].str.split(" | ", regex=False)
    d["provincia_cod"] = meta.apply(lambda m: next((c for c in map(_ine_province_code, m) if c), None))
    d = d.dropna(subset=["provincia_cod", "valor"])
    a = d.groupby(["provincia_cod", "anio"]).agg(tasa_paro_prov=("valor", "mean"), n_trim=("valor", "size"))
    a = a[a["n_trim"] == 4].drop(columns="n_trim").reset_index()
    a["anio"] = a["anio"].astype(int)
    return a


# --------------------------------------------------------------------------------------
# Viviendas libres terminadas (MIVAU, VDP005_01)
# --------------------------------------------------------------------------------------
def build_mivau_terminadas(raw_dir: Path = config.RAW_MITMA, code: str = "VDP005_01") -> pd.DataFrame | None:
    """Viviendas libres terminadas por provincia y año (suma de los 12 meses).

    Serie disponible desde 2008. Solo se conservan los años con los 12 meses publicados.
    Las terminadas proceden de los certificados de fin de obra de los colegios de aparejadores.
    """
    path = Path(raw_dir) / f"mivau_{code}.csv"
    if not path.exists():
        log.info("No está %s; se omiten las viviendas terminadas", path.name)
        return None
    d = pd.read_csv(path, sep=";", encoding="utf-8-sig", dtype={"COD_PROV": str})
    d = d[d["ESTADO_CONSTRUCCION"].str.strip().eq("Terminada")
          & d["REGIMEN_VIVIENDA"].str.strip().str.startswith("Libre")]
    d["provincia_cod"] = d["COD_PROV"].str.zfill(2)
    a = d.groupby(["provincia_cod", "ANIO"]).agg(viviendas_terminadas=("NUM_VIVIENDAS", "sum"),
                                                 n_meses=("MES", "nunique"))
    a = a[a["n_meses"] == 12].drop(columns="n_meses").reset_index().rename(columns={"ANIO": "anio"})
    a["anio"] = a["anio"].astype(int)
    return a


# --------------------------------------------------------------------------------------
# Renta de los hogares (INE, Atlas de Distribución de Renta de los Hogares)
# --------------------------------------------------------------------------------------
ADRH_TABLE = "53689"


def build_adrh(raw_dir: Path = config.RAW_INE, table_id: str = ADRH_TABLE) -> pd.DataFrame | None:
    """Renta neta media por persona (€) por provincia y año, 2015 en adelante.

    Procede de datos tributarios (AEAT y Haciendas Forales) imputados al lugar de residencia.
    La tabla mezcla provincias, comunidades e islas: solo se conservan las provincias. En las
    comunidades uniprovinciales el nombre aparece dos veces con el mismo valor y se deduplica.
    Limitación: en Bizkaia y Gipuzkoa los componentes de la renta no se recogen de forma exhaustiva.
    """
    from .data_collection import ine_json_to_long

    path = Path(raw_dir) / f"ine_tabla_{table_id}.json"
    if not path.exists():
        log.info("No está la tabla ADRH %s; se omite la renta", table_id)
        return None
    d = ine_json_to_long(path)
    d = d[d["nombre"].str.contains("Renta neta media por persona", regex=False)].copy()
    d["provincia_cod"] = d["nombre"].str.split(". ", regex=False).str[0].map(_ine_province_code)
    d = d.dropna(subset=["provincia_cod", "valor"])
    d["anio"] = d["anio"].astype(int)
    out = (d.drop_duplicates(["provincia_cod", "anio"])[["provincia_cod", "anio", "valor"]]
             .rename(columns={"valor": "renta_neta_pc"}))
    return out.sort_values(["provincia_cod", "anio"]).reset_index(drop=True)


# --------------------------------------------------------------------------------------
# Población por país de nacimiento y nacionalidad (INE, Estadística Continua de Población)
# --------------------------------------------------------------------------------------
ECP_TABLE = "79278"


def build_ecp_population(raw_dir: Path = config.RAW_INE, table_id: str = ECP_TABLE) -> pd.DataFrame | None:
    """Población a 1 de enero por provincia, país de nacimiento y nacionalidad (ECP, desde 2002).

    Es una serie homogénea (Cifras de Población armonizadas con la ECP), a diferencia del Padrón,
    que termina el 1/1/2022. Mismo esquema que poblacion_inmigrante.csv: el stock a 1 de enero
    del año t+1 se asigna al año t (stock de final de año).
    """
    from .data_collection import ine_json_to_long

    path = Path(raw_dir) / f"ine_tabla_{table_id}.json"
    if not path.exists():
        log.info("No está la tabla ECP %s", table_id)
        return None
    d = ine_json_to_long(path)
    d = d[d["periodo"].astype(str).str.startswith("1 de enero")].copy()
    parts = d["nombre"].str.split(". ", regex=False)
    # Nombre: "<sexo>. <provincia>. <nacionalidad>. <país de nacimiento>. Población. Número."
    d = d[parts.str[0].eq("Total")].copy()
    parts = d["nombre"].str.split(". ", regex=False)
    d["provincia_cod"] = parts.str[1].map(_ine_province_code)
    d["nac"], d["nacim"] = parts.str[2], parts.str[3]
    d = d.dropna(subset=["provincia_cod", "valor"])
    pick = {("Total", "Total"): "poblacion_total", ("Total", "Extranjero"): "nacidos_extranjero",
            ("Extranjera", "Total"): "extranjeros"}
    d["var"] = [pick.get((a, b)) for a, b in zip(d["nac"], d["nacim"])]
    d = d.dropna(subset=["var"])
    w = d.pivot_table(index=["provincia_cod", "anio"], columns="var", values="valor", aggfunc="first").reset_index()
    w["anio_padron"] = w["anio"].astype(int)
    w["anio"] = w["anio_padron"] - 1
    return w[["provincia_cod", "anio", "anio_padron", "nacidos_extranjero", "extranjeros", "poblacion_total"]]


# --------------------------------------------------------------------------------------
# Variables derivadas
# --------------------------------------------------------------------------------------
def _lag(df: pd.DataFrame, col: str, k: int = 1) -> pd.Series:
    """Retardo dentro de provincia que respeta huecos en los años (no usa el año anterior disponible
    si no es exactamente t-k)."""
    prev = df[["provincia_cod", "anio", col]].copy()
    prev["anio"] = prev["anio"] + k
    merged = df[["provincia_cod", "anio"]].merge(prev, on=["provincia_cod", "anio"], how="left")
    return merged[col].astype(float).to_numpy()


def add_derived_variables(df: pd.DataFrame) -> pd.DataFrame:
    """Calcula las variables del modelo. Todas las tasas en puntos porcentuales."""
    df = df.sort_values(["provincia_cod", "anio"]).reset_index(drop=True).copy()

    # Población de referencia: la del Padrón (INE) si se aporta; si no, Eurostat
    if "poblacion_total" in df.columns and df["poblacion_total"].notna().any():
        df["poblacion"] = df["poblacion_total"]
        if "poblacion_eurostat" in df.columns:
            df["poblacion"] = df["poblacion"].fillna(df["poblacion_eurostat"])
    elif "poblacion_eurostat" in df.columns:
        df["poblacion"] = df["poblacion_eurostat"]

    if "precio_m2" in df.columns:
        df["ln_precio"] = np.log(df["precio_m2"])
        df["dln_precio"] = 100 * (df["ln_precio"] - _lag(df, "ln_precio"))
    if "precio_m2_t4" in df.columns:
        df["ln_precio_t4"] = np.log(df["precio_m2_t4"])
        df["dln_precio_t4"] = 100 * (df["ln_precio_t4"] - _lag(df, "ln_precio_t4"))

    if {"nacidos_extranjero", "poblacion"}.issubset(df.columns):
        pop_l1 = _lag(df, "poblacion")
        df["pct_nacidos_ext"] = 100 * df["nacidos_extranjero"] / df["poblacion"]
        # Variación de la proporción (p.p.): no depende del tamaño de la población
        df["d_pct_nacidos_ext"] = df["pct_nacidos_ext"] - _lag(df, "pct_nacidos_ext")
        df["flujo_nacidos_ext"] = 100 * (df["nacidos_extranjero"] - _lag(df, "nacidos_extranjero")) / pop_l1
        df["g_nacidos_ext"] = 100 * (np.log(df["nacidos_extranjero"]) - np.log(_lag(df, "nacidos_extranjero")))
        df["poblacion_nativa"] = df["poblacion"] - df["nacidos_extranjero"]
        df["flujo_nativos"] = 100 * (df["poblacion_nativa"] - _lag(df, "poblacion_nativa")) / pop_l1
        df["g_poblacion"] = 100 * (np.log(df["poblacion"]) - np.log(pop_l1))
    if {"extranjeros", "poblacion"}.issubset(df.columns):
        pop_l1 = _lag(df, "poblacion")
        df["pct_extranjeros"] = 100 * df["extranjeros"] / df["poblacion"]
        df["d_pct_extranjeros"] = df["pct_extranjeros"] - _lag(df, "pct_extranjeros")
        df["flujo_extranjeros"] = 100 * (df["extranjeros"] - _lag(df, "extranjeros")) / pop_l1

    if {"pib_meur", "poblacion"}.issubset(df.columns):
        df["ln_pib_pc"] = np.log(df["pib_meur"] * 1e6 / df["poblacion"])
        df["g_pib_pc"] = 100 * (df["ln_pib_pc"] - _lag(df, "ln_pib_pc"))
        df["g_pib"] = 100 * (np.log(df["pib_meur"]) - np.log(_lag(df, "pib_meur")))
    if {"superficie_km2", "poblacion"}.issubset(df.columns):
        df["ln_densidad"] = np.log(df["poblacion"] / df["superficie_km2"])
    if "tasa_paro_ccaa" in df.columns:
        df["d_tasa_paro"] = df["tasa_paro_ccaa"] - _lag(df, "tasa_paro_ccaa")
    if "tasa_paro_prov" in df.columns:
        df["d_tasa_paro_prov"] = df["tasa_paro_prov"] - _lag(df, "tasa_paro_prov")
    if "renta_neta_pc" in df.columns:
        df["ln_renta_pc"] = np.log(df["renta_neta_pc"])
        df["g_renta_pc"] = 100 * (df["ln_renta_pc"] - _lag(df, "ln_renta_pc"))
    if "pct_joven_25_34" in df.columns:
        df["d_pct_joven"] = df["pct_joven_25_34"] - _lag(df, "pct_joven_25_34")
    if {"viviendas_terminadas", "poblacion"}.issubset(df.columns):
        df["viv_term_1000hab"] = 1000 * df["viviendas_terminadas"] / df["poblacion"]

    # Retardos de las variables migratorias principales
    for col in ["flujo_nacidos_ext", "flujo_extranjeros", "pct_nacidos_ext"]:
        if col in df.columns:
            df[f"{col}_l1"] = _lag(df, col, 1)
            df[f"{col}_l2"] = _lag(df, col, 2)
    if "viv_term_1000hab" in df.columns:
        df["viv_term_1000hab_l1"] = _lag(df, "viv_term_1000hab", 1)

    df["ccaa"] = df["provincia_cod"].map(config.PROVINCE_CCAA)
    df["provincia"] = df["provincia_cod"].map(config.PROVINCE_NAME)
    return df


# --------------------------------------------------------------------------------------
# Validación
# --------------------------------------------------------------------------------------
def validate_panel(df: pd.DataFrame) -> dict:
    """Comprueba claves únicas, rangos plausibles y cobertura. Lanza error si algo es inválido."""
    if df.duplicated(["provincia_cod", "anio"]).any():
        dups = df[df.duplicated(["provincia_cod", "anio"], keep=False)][["provincia_cod", "anio"]]
        raise DataValidationError(f"Claves duplicadas provincia-año:\n{dups.head()}")
    checks = {
        "precio_m2": (1, 20000),
        "pct_nacidos_ext": (0, 100),
        "pct_extranjeros": (0, 100),
        "tasa_paro_ccaa": (0, 60),
        "tasa_paro_prov": (0, 60),
        "pct_joven_25_34": (0, 50),
    }
    for col, (lo, hi) in checks.items():
        if col in df.columns:
            s = df[col].dropna()
            if ((s < lo) | (s > hi)).any():
                raise DataValidationError(f"{col} fuera de rango [{lo}, {hi}]")
    if {"nacidos_extranjero", "poblacion"}.issubset(df.columns):
        if (df["nacidos_extranjero"] > df["poblacion"]).any():
            raise DataValidationError("Nacidos en el extranjero > población total")
    report = {
        "provincias": int(df["provincia_cod"].nunique()),
        "anios": (int(df["anio"].min()), int(df["anio"].max())),
        "observaciones": int(len(df)),
        "missing_pct": df.isna().mean().mul(100).round(1).to_dict(),
    }
    return report


# --------------------------------------------------------------------------------------
# Construcción del panel
# --------------------------------------------------------------------------------------
def build_panel(manual_dir: Path = config.RAW_MANUAL, raw_eurostat: Path = config.RAW_EUROSTAT,
                save: bool = True, pop_source: str = "padron") -> pd.DataFrame:
    """Construye el panel provincia-año a partir de los datos reales descargados.

    pop_source="padron": Padrón continuo (1/1/1998-1/1/2022), panel principal.
    pop_source="ecp": Estadística Continua de Población (1/1/2002 en adelante), panel extendido.
    """
    if pop_source == "ecp":
        inm = build_ecp_population()
    else:
        inm = load_manual("poblacion_inmigrante.csv", manual_dir)
    original_vdp = Path(manual_dir) / "originales" / "mivau_VDP006_01.csv"
    precios = load_manual("precio_vivienda.csv", manual_dir)
    if pop_source == "ecp" and original_vdp.exists():
        # precio_vivienda.csv está recortado a los años del Padrón (hasta 2021): para el panel
        # extendido se lee la serie completa del fichero original del MIVAU
        from .official_sources import load_mivau_vdp006
        precios = load_mivau_vdp006(original_vdp)
    if inm is None or precios is None:
        raise FileNotFoundError(
            "Faltan ficheros obligatorios en data/raw/manual/ "
            "(poblacion_inmigrante.csv y precio_vivienda.csv). Ver data/README.md."
        )
    # Ventana común: solo años con precio Y datos de inmigración (mismo periodo en todas las fuentes)
    precios_a = annualize_prices(precios)
    common = sorted(set(precios_a["anio"]) & set(inm["anio"]))
    if not common:
        raise DataValidationError("No hay años comunes entre precios e inmigración")
    precios_a = precios_a[precios_a["anio"].between(common[0], common[-1])]
    inm = inm[inm["anio"].between(common[0], common[-1])]
    log.info("Ventana común precios-inmigración: %s-%s", common[0], common[-1])
    panel = precios_a.merge(inm, on=["provincia_cod", "anio"], how="outer")
    viv = load_manual("viviendas_terminadas.csv", manual_dir)
    if viv is None:
        viv = build_mivau_terminadas()
    if viv is not None:
        panel = panel.merge(viv, on=["provincia_cod", "anio"], how="left")
    controls = build_eurostat_controls(raw_eurostat)
    if len(controls):
        panel = panel.merge(controls, on=["provincia_cod", "anio"], how="left")
    for extra in (build_epa_provincial(), build_adrh()):
        if extra is not None:
            panel = panel.merge(extra, on=["provincia_cod", "anio"], how="left")
    panel = add_derived_variables(panel)
    report = validate_panel(panel)
    log.info("Panel construido: %s", {k: v for k, v in report.items() if k != "missing_pct"})
    if save:
        config.PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        name = "panel_provincial.csv" if pop_source == "padron" else f"panel_provincial_{pop_source}.csv"
        panel.to_csv(config.PROCESSED_DIR / name, index=False)
    return panel


def load_panel(demo: bool | None = None) -> pd.DataFrame:
    """Devuelve el panel procesado real o, en modo demo, uno sintético."""
    demo = config.is_demo() if demo is None else demo
    if demo:
        from .synthetic import make_synthetic_panel
        return add_derived_variables(make_synthetic_panel())
    path = config.PROCESSED_DIR / "panel_provincial.csv"
    if not path.exists():
        return build_panel()
    return pd.read_csv(path, dtype={"provincia_cod": str})


def load_nationalities(demo: bool | None = None) -> pd.DataFrame | None:
    demo = config.is_demo() if demo is None else demo
    if demo:
        from .synthetic import make_synthetic_nationalities
        return make_synthetic_nationalities()
    return load_manual("extranjeros_nacionalidad.csv")
