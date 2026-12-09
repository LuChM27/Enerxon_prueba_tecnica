# Prueba técnica ENERXON: avance y calidad de datos de juntas

Solución a las 4 tareas de `ENUNCIADO_takehome.md`. La explicación (tarea 4) está en
[`EXPLICACION.pdf`](EXPLICACION.pdf) (una página) y en [`EXPLICACION.md`](EXPLICACION.md).

## Contenido

| Archivo | Qué es |
|---|---|
| `avance.py` | Tarea 1. Lee el Excel, limpia los datos y genera `avance.csv` y `errores.csv`. |
| `validaciones.py` | Tarea 2. Las 6 reglas de calidad de datos (las usa `avance.py`). |
| `avance.csv` | Avance por línea: `linea,pct_juntas,pct_pulgadas`. |
| `errores.csv` | Una fila por junta con problema: `junta,regla`. |
| `app_bug/` | Tarea 3. Mini app Flask con el bug corregido. |
| `takehome_datos.xlsx` | Datos originales, sin modificar. |
| `extra/` | Lo que no pedía el enunciado: Excel con errores pintados, app conectada a `avance.py`, tests de avance. Ver [`extra/README.md`](extra/README.md). |

## Cómo ejecutar

Requiere Python 3.10 o superior.

```bash
pip install -r requirements.txt

python avance.py          # genera avance.csv y errores.csv
python -m pytest          # corre todos los tests (app y extra)

python app_bug/app.py     # app web en http://127.0.0.1:5000
```

## Reglas de calidad de datos

| Regla | Qué detecta | Juntas | Tratamiento en el avance |
|---|---|---|---|
| A | Estado fuera de la lista válida (`OK`, `soldado?`) | 3 | No cuenta como terminada (criterio conservador) |
| B | Código de junta duplicado | 4 | Se deja una sola fila |
| C | Diámetro cero o negativo | 2 | Se usa el valor absoluto |
| D | Fechas fuera del orden armado → soldadura → END | 5 | Solo se reporta |
| E | La columna Línea no coincide con el código de la junta | 2 | Se usa la línea del código |
| F | El estado da una etapa por cumplida pero falta su fecha | 5 | Solo se reporta |

Todas se reportan en `errores.csv` (21 juntas), se corrijan o no en el cálculo.

## El bug de la app

`line_progress` usaba `Estado.startswith("END")`, así que también contaba como terminadas
las juntas con **END rechazado**. Se cambió a `Estado == "END aprobado"`.
Además, la ruta del Excel ahora se calcula desde la ubicación de `app.py` y no desde la
carpeta donde se ejecuta. En `extra/app_conectada.py` hay una versión que reutiliza la
limpieza de `avance.py` para que la página muestre lo mismo que `avance.csv`.
