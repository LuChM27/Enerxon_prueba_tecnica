"""Calcula el avance por línea y lista los errores de datos.


Tratamiento de cada error en el cálculo (ver validaciones.py para las reglas):
  A. Estado no válido ('OK', 'soldado?') -> NO cuenta como terminada (criterio conservador).
  B. Junta duplicada                     -> se deja una sola fila.
  C. Diámetro negativo                   -> se usa el valor absoluto (el resto del spool lo confirma).
  D. Fechas en orden imposible           -> solo se reporta; el avance depende del estado, no de las fechas.
  E. Línea distinta al código de junta   -> se usa la línea que indica el código de la junta.
  F. Falta fecha de una etapa cumplida   -> solo se reporta, igual que D.
Todos los errores se reportan en errores.csv, se corrijan o no en el cálculo.
"""
from pathlib import Path

import pandas as pd

from validaciones import REGLAS, detectar_errores, leer_datos

CARPETA = Path(__file__).parent


def es_terminada(estado):
    """Una junta está terminada solo si su END está aprobado."""
    return str(estado).strip() == "END aprobado"


def limpiar(df):
    """Aplica las correcciones B, C y E. No modifica el DataFrame original."""
    df = df.drop_duplicates(subset="junta", keep="first").copy()   # B
    df["diametro"] = df["diametro"].abs()                           # C
    df["linea"] = df["junta"].str.rsplit("-", n=2).str[0]           # E
    return df


def calcular_avance(df):
    """Devuelve un DataFrame con linea, pct_juntas y pct_pulgadas (0-100, 1 decimal)."""
    df = df.assign(terminada=df["estado"].map(es_terminada))
    df["pulg_terminadas"] = df["diametro"].where(df["terminada"], 0)
    g = df.groupby("linea").agg(
        juntas=("junta", "count"),
        juntas_terminadas=("terminada", "sum"),
        pulgadas=("diametro", "sum"),
        pulgadas_terminadas=("pulg_terminadas", "sum"),
    )
    return pd.DataFrame({
        "linea": g.index,
        "pct_juntas": (100 * g["juntas_terminadas"] / g["juntas"]).round(1).values,
        "pct_pulgadas": (100 * g["pulgadas_terminadas"] / g["pulgadas"]).round(1).values,
    })


def tabla_errores(errores):
    """Una fila por junta; si una junta falla varias reglas, se unen con ' ; '."""
    filas = {}
    for _, junta, regla, detalle in errores:
        texto = f"{regla}. {REGLAS[regla]}: {detalle}"
        filas.setdefault(junta, [])
        if texto not in filas[junta]:          # los duplicados repiten el mismo texto
            filas[junta].append(texto)
    return pd.DataFrame(
        [(j, " ; ".join(t)) for j, t in sorted(filas.items())],
        columns=["junta", "regla"],
    )


def main():
    datos = leer_datos()
    errores = detectar_errores(datos)

    avance = calcular_avance(limpiar(datos))
    avance.to_csv(CARPETA / "avance.csv", index=False)

    tabla = tabla_errores(errores)
    # utf-8-sig para que Excel muestre bien las tildes al abrir el CSV
    tabla.to_csv(CARPETA / "errores.csv", index=False, encoding="utf-8-sig")

    print(avance.to_string(index=False))
    print(f"\n{len(tabla)} juntas con errores -> errores.csv")


if __name__ == "__main__":
    main()
