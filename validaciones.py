"""Reglas de calidad de datos para takehome_datos.xlsx.

detectar_errores() devuelve todos los problemas encontrados; avance.py los usa
para escribir errores.csv.
"""
from pathlib import Path

import pandas as pd

CARPETA = Path(__file__).parent
ENTRADA = CARPETA / "takehome_datos.xlsx"

ESTADOS_VALIDOS = {"pendiente", "armado", "soldado", "END aprobado", "END rechazado"}

# código de regla -> descripción
REGLAS = {
    "A": "Estado fuera de la lista válida",
    "B": "Junta duplicada",
    "C": "Diámetro no positivo",
    "D": "Fechas en orden imposible",
    "E": "Línea no coincide con el código de la junta",
    "F": "Falta fecha de una etapa ya cumplida",
}

# Nombres cortos para las columnas del Excel (el original tiene tildes y espacios)
COLUMNAS = ["linea", "spool", "junta", "diametro", "estado",
            "f_armado", "f_soldadura", "f_end"]


def leer_datos(ruta=ENTRADA):
    df = pd.read_excel(ruta)
    df.columns = COLUMNAS
    df["estado"] = df["estado"].astype(str).str.strip()
    return df


def detectar_errores(df):
    """Devuelve una lista de (indice_fila, junta, codigo_regla, detalle)."""
    errores = []

    def marcar(mascara, regla, detalle):
        for i in df.index[mascara]:
            errores.append((i, df.at[i, "junta"], regla, detalle(df.loc[i])))

    # A. Estado que no está en la lista de estados válidos
    marcar(~df["estado"].isin(ESTADOS_VALIDOS), "A",
           lambda r: f"estado '{r.estado}' no es válido")

    # B. Mismo código de junta en más de una fila
    marcar(df["junta"].duplicated(keep=False), "B",
           lambda r: "la junta aparece más de una vez")

    # C. Diámetro cero o negativo (físicamente imposible)
    marcar(df["diametro"] <= 0, "C",
           lambda r: f"diámetro {r.diametro}")

    # D. Fechas fuera del orden armado -> soldadura -> END
    #    (las comparaciones con fechas vacías dan False, no marcan error)
    desorden = (df["f_soldadura"] < df["f_armado"]) | (df["f_end"] < df["f_soldadura"])
    marcar(desorden, "D", lambda r: "soldadura antes de armado o END antes de soldadura")

    # E. La columna Línea no coincide con el prefijo del código de la junta
    #    (P-160-DX-S02-W02 -> pertenece a la línea P-160-DX)
    linea_codigo = df["junta"].str.rsplit("-", n=2).str[0]
    marcar(df["linea"] != linea_codigo, "E",
           lambda r: f"dice {r.linea}, el código indica {r.junta.rsplit('-', 2)[0]}")

    # F. El estado implica una etapa cumplida pero falta su fecha
    llego_a = {"armado": 1, "soldado": 2, "END aprobado": 3, "END rechazado": 3}
    etapa = df["estado"].map(llego_a)  # NaN para pendiente o estados inválidos
    falta = ((etapa >= 1) & df["f_armado"].isna()) | \
            ((etapa >= 2) & df["f_soldadura"].isna()) | \
            ((etapa >= 3) & df["f_end"].isna())

    def que_falta(r):
        nombres = {"f_armado": "armado", "f_soldadura": "soldadura", "f_end": "END"}
        vacias = [n for col, n in nombres.items() if pd.isna(r[col])]
        return f"estado '{r.estado}' pero sin fecha de {', '.join(vacias)}"
    marcar(falta, "F", que_falta)

    return errores
