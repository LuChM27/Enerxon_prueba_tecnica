# Extra

Cosas que el enunciado no pidió pero que hice para revisar o mejorar la solución.
La entrega principal funciona sin esta carpeta.

| Archivo | Qué es | Por qué lo hice |
|---|---|---|
| `excel_revision.py` | Genera `takehome_datos_revision.xlsx`. | Para revisar los errores a mano, viendo cada fila con error en su contexto. |
| `takehome_datos_revision.xlsx` | Copia del Excel con las filas con error pintadas por regla, una columna con la descripción y una hoja `Leyenda`. | Es el resultado del script anterior. |
| `app_conectada.py` | Versión de la app que usa la misma limpieza y cálculo que `avance.py`. | La app corregida lee los datos sin limpiar y difiere de `avance.csv` en 4 líneas. Esta versión coincide con `avance.csv` y agrega el % de pulgadas. |
| `test_avance.py` | Tests de la lógica de avance: qué cuenta como terminada, la diferencia entre % juntas y % pulgadas, y la limpieza. | Para comprobar la lógica central con casos pequeños calculables a mano. |
| `NOTAS_USO_IA.md` | Notas sobre cómo usé la IA y cómo verifiqué su trabajo. | Material de apoyo para la explicación. |

## Cómo ejecutar (desde la carpeta raíz de la entrega)

```bash
python extra/excel_revision.py    # regenera el Excel pintado
python extra/app_conectada.py     # app en http://127.0.0.1:5000
python -m pytest extra            # tests de avance
```
