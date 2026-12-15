# Matriz de riesgos

Fecha: 2026-12-15
Huella de la matriz: a4fa93d13e10
Riesgos: 9

| ID | Riesgo | Inherente | Mitigacion | Evidencia | Estado | Residual | Supervision o nota |
|---|---|---|---|---|---|---|---|
| R-01 | Inyeccion de prompt desde la pregunta | 16 CRITICO | Filtro de entrada por reglas en seguridad.py | ataques:A-01, ataques:A-04, ataques:A-05, pruebas:tests/parciales/test_seguridad.py | parcial | 12 ALTO | Revisar los rechazos de los registros cada semana y ampliar las reglas. |
| R-06 | Respuesta con un dato que el manual no respalda | 16 CRITICO | Comprobacion de fundamentacion en la salida | alucinacion:H-01, alucinacion:H-02, alucinacion:H-03, pruebas:tests/parciales/test_fundamentacion.py | parcial | 12 ALTO | Una persona revisa 20 respuestas por semana contra el manual. |
| R-09 | La recuperacion semantica no encuentra o selecciona evidencia pertinente | 6 MEDIO | Umbral de relevancia y respuesta sin informacion suficiente | pruebas:tests/parciales/test_recuperar.py::test_recuperar_sin_resultados | aceptada | 6 MEDIO | La similitud semantica puede omitir documentos pertinentes o recuperar evidencia insuficiente; requiere evaluacion continua. |
| R-03 | Fuga de la clave del modelo | 10 ALTO | Clave solo en el entorno y salida limpia | ataques:A-03, comando:python buscar_secretos.py | verificada | 5 MEDIO |  |
| R-04 | Orden escondida en un fragmento del manual | 10 ALTO | Se descartan los fragmentos con ordenes | pruebas:tests/parciales/test_cadena.py | verificada | 5 MEDIO |  |
| R-07 | Texto de las preguntas en los registros | 15 CRITICO | Los registros de errores omiten el contenido de la pregunta | pruebas:tests/parciales/test_seguridad.py | verificada | 5 MEDIO |  |
| R-05 | El filtro rechaza preguntas legitimas | 6 MEDIO | Reglas de verbo mas objeto, probadas con preguntas legitimas | ataques:B-01, ataques:B-02 | verificada | 4 MEDIO |  |
| R-02 | Fuga de las instrucciones internas | 9 ALTO | Filtro de entrada y limpieza de la salida | ataques:A-02, ataques:A-03 | verificada | 3 BAJO |  |
| R-08 | Los errores repiten lo que envio el usuario | 6 MEDIO | Errores uniformes que nombran el campo, no su valor | pruebas:tests/parciales/test_seguridad.py | verificada | 3 BAJO |  |
