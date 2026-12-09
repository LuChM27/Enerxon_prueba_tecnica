"""EXTRA: versión de la app que reutiliza la limpieza y el cálculo de avance.py.

La app de app_bug/ (con el bug corregido) lee los datos tal cual, sin limpiar
duplicados, diámetros negativos ni líneas mal asignadas, y por eso difiere de
avance.csv en P-140-CS, P-160-DX, P-170-DX y P-190-SS. Esta versión muestra
exactamente lo mismo que avance.csv y agrega el % de pulgadas.
Costo: depende de pandas y de avance.py, que está en la carpeta de arriba.

Uso:  python extra/app_conectada.py  ->  http://127.0.0.1:5000
"""
import sys
from pathlib import Path

from flask import Flask

sys.path.insert(0, str(Path(__file__).parent.parent))  # carpeta donde está avance.py
from avance import calcular_avance, leer_datos, limpiar

app = Flask(__name__)


@app.route("/")
def index():
    avance = calcular_avance(limpiar(leer_datos()))
    items = "".join(
        f"<tr><td>{r.linea}</td><td>{r.pct_juntas}%</td><td>{r.pct_pulgadas}%</td></tr>"
        for r in avance.itertuples()
    )
    return ("<h1>Avance por línea</h1><table border=1><tr><th>Línea</th>"
            f"<th>% juntas</th><th>% pulgadas</th></tr>{items}</table>")


if __name__ == "__main__":
    app.run(debug=True)
