# Explicación

## Qué hice

Lo primero fue entender bien el proceso: una junta solo cuenta como terminada cuando su END
sale aprobado. Con eso armé `avance.py`, que calcula para cada línea el % de juntas terminadas y el % de pulgadas-diámetro terminadas. Las dos métricas no siempre coinciden, porque no es lo mismo terminar una junta de 2" que una de 12".

Para la calidad de datos escribí `validaciones.py` con seis reglas, y encontré 21 juntas con
problemas: estados que no existen (`OK`, `soldado?`), juntas repetidas, diámetros negativos,
fechas en un orden imposible (soldadas antes de armarlas), juntas cargadas en una línea que
no es la suya y juntas con END pero sin fecha de soldadura. Todas quedaron en `errores.csv`.
Para revisarlas con calma también generé una copia del Excel con cada fila pintada según el
error (está en `extra/`, junto con otras cosas que no pedía el enunciado).

En el cálculo traté de corregir solo cuando estaba claro qué había pasado. Los duplicados eran
idénticos, así que dejé uno. Los diámetros negativos tenían el mismo valor en positivo que el
resto de su spool, así que tomé el valor absoluto. Y cuando la línea no calzaba con el código
de la junta, confié en el código. Cuando no estaba claro, fui conservador: `OK` y `soldado?`
no los cuento como terminadas. Los errores de fechas solo los reporto, porque el avance
depende del estado y no de las fechas.

El bug de la app estaba en `startswith("END")`, que también sumaba los END rechazados como
terminados. Lo cambié por `== "END aprobado"` y revisé que el test fallara antes del cambio
y pasara después. De paso arreglé la ruta del Excel, que solo funcionaba si se corría la app
desde su propia carpeta.

## Supuestos

El más importante es no asumir que `OK` significa aprobado. Parece que sí, pero no lo sé,
y la decisión pesa: P-110-DX queda en 0% y subiría a 2,9% si lo contara. También asumí que
el código de la junta es más confiable que la columna Línea, porque es su identificador.

## Qué no alcancé a hacer

Corregí el bug de la app, pero la app sigue leyendo el Excel tal cual, con las juntas
duplicadas y las que están en la línea equivocada. Por eso en cuatro líneas muestra un
porcentaje distinto al de `avance.csv`. Hice una versión que usa los datos ya corregidos
(está en `extra/`), pero no reemplacé la app original porque el enunciado solo pedía
arreglar el bug.

Tampoco hice tests para las reglas de error. Los tests que hay revisan el cálculo del
avance, pero no comprueban que cada regla marque lo que debe marcar. Eso lo revisé mirando
el Excel pintado, no con tests automáticos.

Y se podrían agregar más reglas. Por ejemplo, revisar que ninguna fecha sea posterior al día
del reporte, porque una junta no puede soldarse en el futuro.

## Cómo usé la IA

Antes de usar la IA revisé el Excel por mi cuenta y ya había encontrado algunos errores: juntas
con fechas faltantes, fechas en un orden que no tenía sentido y el estado `OK`, que no
correspondía a ninguna etapa del proceso. Después usé Claude Code para revisar los datos
completos y encontrar el resto, para que me explicara el contexto y cada error antes de
escribir código, y para generar los scripts, que después revisé línea por línea.

Me sirvió, pero también se equivocó. En su primer análisis me dijo que había unas 69 juntas
"con END pero sin fecha de END". Cuando le pedí que me explicara cada error, cruzó los estados
con las fechas y resultó que no era así: estaba buscando "end" sin distinguir mayúsculas, y
eso atrapaba todas las juntas "p**end**iente". El problema real eran 5 juntas sin fecha de
soldadura. Desde ahí no tomé ningún número sin verificarlo contra los datos.

## Qué validaría antes de confiar en el resultado

Lo primero sería preguntarle a planta qué significan `OK` y `soldado?`, y cuál es el dato
correcto en cada error. También calculé a mano una línea (P-100-SS: 4 de 18 juntas y 20 de
80 pulgadas) y coincide con el script, pero haría lo mismo con alguna más. Revisaría una
muestra del Excel pintado, tanto filas marcadas como no marcadas, y confirmaría con el equipo
si el avance oficial se mide por juntas o por pulgadas.
