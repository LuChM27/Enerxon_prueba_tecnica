import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent.parent))  # carpeta donde está avance.py
from avance import calcular_avance, es_terminada, limpiar


def fila(junta, estado, diametro=2, linea=None):
    return {"linea": linea or junta.rsplit("-", 2)[0], "junta": junta,
            "estado": estado, "diametro": diametro}


def test_solo_end_aprobado_es_terminada():
    assert es_terminada("END aprobado")
    for e in ["END rechazado", "soldado", "armado", "pendiente", "OK", "soldado?"]:
        assert not es_terminada(e)


def test_pct_juntas_y_pulgadas_ponderan_distinto():
    df = pd.DataFrame([fila("L-1-S1-W1", "END aprobado", 2),
                       fila("L-1-S1-W2", "soldado", 12),
                       fila("L-1-S1-W3", "END aprobado", 2)])
    r = calcular_avance(df).iloc[0]
    assert r.pct_juntas == 66.7      # 2 de 3 juntas
    assert r.pct_pulgadas == 25.0    # 4 de 16 pulgadas


def test_limpiar_quita_duplicados_signo_y_corrige_linea():
    df = pd.DataFrame([fila("L-1-S1-W1", "END aprobado", 2),
                       fila("L-1-S1-W1", "END aprobado", 2),         # duplicada
                       fila("L-1-S1-W2", "soldado", -2),              # signo
                       fila("L-1-S1-W3", "armado", 2, linea="L-9")])  # línea mal
    limpio = limpiar(df)
    assert len(limpio) == 3
    assert (limpio["diametro"] > 0).all()
    assert set(limpio["linea"]) == {"L-1"}
