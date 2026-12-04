"""Exportación del DataFrame final a CSV y Excel."""


def quitar_zona_horaria(df):
    """Elimina la zona horaria de las columnas datetime (Excel no la soporta)."""
    df = df.copy()
    for columna in df.select_dtypes(include=["datetimetz"]).columns:
        df[columna] = df[columna].dt.tz_localize(None)
    return df


def exportar_resultados(df, ruta_csv, ruta_xlsx):
    """Guarda el CSV (UTF-8 con BOM, para que Excel lo abra bien) y el Excel."""
    df.to_csv(ruta_csv, index=False, encoding="utf-8-sig")
    quitar_zona_horaria(df).to_excel(ruta_xlsx, index=False, engine="openpyxl")