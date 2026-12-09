"""EXTRA: genera una copia del Excel con las filas con error pintadas por regla.

Uso:  python extra/excel_revision.py
Genera extra/takehome_datos_revision.xlsx con:
  - cada fila con error pintada según la regla que falla,
  - una columna "Errores detectados" con la descripción,
  - una hoja "Leyenda" con los colores y el conteo por regla.
El Excel original no se modifica.
"""
import sys
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill

sys.path.insert(0, str(Path(__file__).parent.parent))  # carpeta donde está validaciones.py
from validaciones import ENTRADA, REGLAS, detectar_errores, leer_datos

SALIDA = Path(__file__).parent / "takehome_datos_revision.xlsx"

COLORES = {
    "A": "FFC7CE",  # rojo claro
    "B": "FFEB9C",  # amarillo
    "C": "F4B183",  # naranja
    "D": "BDD7EE",  # azul claro
    "E": "D9C3E9",  # morado claro
    "F": "C6EFCE",  # verde claro
}
COLOR_VARIAS = "BFBFBF"  # gris: la fila incumple más de una regla


def generar_excel_revision(errores):
    wb = load_workbook(ENTRADA)
    ws = wb.active
    col_err = ws.max_column + 1
    ws.cell(row=1, column=col_err, value="Errores detectados").font = Font(bold=True)

    por_fila = {}
    for i, _, regla, detalle in errores:
        por_fila.setdefault(i, []).append((regla, detalle))

    for i, lista in por_fila.items():
        fila_excel = i + 2  # +1 por el encabezado, +1 porque Excel cuenta desde 1
        reglas = sorted({r for r, _ in lista})
        color = COLORES[reglas[0]] if len(reglas) == 1 else COLOR_VARIAS
        relleno = PatternFill("solid", start_color=color)
        for c in range(1, col_err + 1):
            ws.cell(row=fila_excel, column=c).fill = relleno
        texto = " | ".join(f"{r}: {REGLAS[r]} ({d})" for r, d in lista)
        ws.cell(row=fila_excel, column=col_err, value=texto)

    ws.column_dimensions[ws.cell(row=1, column=col_err).column_letter].width = 90
    ws.auto_filter.ref = ws.dimensions  # filtros para revisar por color o texto
    ws.freeze_panes = "A2"

    # Hoja de leyenda con conteo por regla
    ley = wb.create_sheet("Leyenda")
    ley.append(["Regla", "Descripción", "Filas afectadas"])
    for c in ley[1]:
        c.font = Font(bold=True)
    for cod, desc in REGLAS.items():
        n = sum(1 for _, _, r, _ in errores if r == cod)
        ley.append([cod, desc, n])
        for c in ley[ley.max_row]:
            c.fill = PatternFill("solid", start_color=COLORES[cod])
    ley.append(["Varias", "La fila incumple más de una regla", ""])
    for c in ley[ley.max_row]:
        c.fill = PatternFill("solid", start_color=COLOR_VARIAS)
    ley.column_dimensions["B"].width = 50
    ley.column_dimensions["C"].width = 16

    wb.save(SALIDA)
    return len(por_fila)


if __name__ == "__main__":
    errores = detectar_errores(leer_datos())
    n_filas = generar_excel_revision(errores)
    print(f"{len(errores)} errores en {n_filas} filas -> {SALIDA}")
