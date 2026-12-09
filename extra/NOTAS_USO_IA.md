# Notas: cómo usé la IA y cómo verifiqué lo que hizo

Insumo para la sección "cómo usaste la IA / qué validarías" de la explicación.

## Cómo usé la IA (Claude Code)
- Antes de usarla revisé el Excel por mi cuenta y encontré algunos errores: fechas faltantes,
  fechas en orden imposible y el estado `OK`.
- Le pedí que leyera el enunciado, el código de `app_bug/` y el Excel, y que propusiera un plan.
- Le pedí que me explicara el contexto (línea, spool, junta, END), cada tarea y cada falla
  en los datos antes de escribir código, para poder defender cada decisión.
- Generó `validaciones.py`, que detecta los errores, y `extra/excel_revision.py`, que crea
  `takehome_datos_revision.xlsx` con las filas pintadas por regla, para revisarlas a mano.

## El error que cometió la IA (y cómo se detectó)
En su primer análisis rápido, la IA reportó **~69 juntas "con estado END pero sin fecha de END"**.
Era **falso**. El filtro buscaba el texto "end" **sin distinguir mayúsculas**
(`str.contains('END', case=False)`), y la palabra "p**end**iente" contiene "end".
Por eso marcó como error todas las juntas *pendientes*, que por definición no tienen fecha de END.

**Cómo se detectó:** al pedirle que explicara cada falla en detalle, volvió a revisar los datos
con una tabla cruzada de estado contra qué fechas están llenas. Ahí se vio que ninguna
"END aprobado/rechazado" carecía de fecha de END. El error real era otro: 5 juntas con END
pero **sin fecha de soldadura** (regla F).

**Lección:** un número sospechosamente redondo o grande (69 ≈ casi todas las pendientes)
es una alerta. Las cifras de la IA no se aceptan sin contrastarlas con los datos.

## Cómo verifico que lo que hace la IA es correcto
1. **Comparar contra los datos crudos:** cada regla se revisa abriendo
   `takehome_datos_revision.xlsx` y mirando las filas pintadas (y algunas no pintadas).
2. **Tablas cruzadas / conteos independientes:** p. ej. estado × fechas llenas, para confirmar
   que cada estado tiene las fechas que debería.
3. **Revisar casos límite a mano:** comprobar a mano algunas juntas marcadas
   (diámetro -12 frente al resto del spool en 12", etc.).
4. **Calcular a mano el avance de una línea pequeña** (P-100-SS, 18 juntas) y compararlo
   con el resultado del script.
5. **Tests automáticos** para la lógica clave (qué cuenta como "terminada").
6. **Entender cada línea del código** antes de entregarlo. Si no puedo explicarla, no va.
