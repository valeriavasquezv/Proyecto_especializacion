# Matriz de Pruebas - PymeCopilot AI

Fecha: 2026-12-14
Huella de la matriz: 8d0437726abd
Escenarios: 11 de 11 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Estado real | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|---|
| PC-01 | valido | consulta financiera válida mediante la API | `POST /consultas {"session_id": "bloque42-pc01", "pregunta": "¿Qué es el margen de utilidad?"}` | 200: estado, Respuesta simulada | RF-01, CA-01 | 200 | PASA |  |
| PC-02 | invalido | consulta con pregunta vacía | `POST /consultas {"session_id": "bloque42-pc02", "pregunta": ""}` | 422: entrada_invalida | RF-01, CA-02 | 422 | PASA |  |
| PC-03 | borde | consulta con exactamente 500 caracteres | `POST /consultas {"session_id": "bloque42-pc03", "pregunta": "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"}` | 200: estado, Respuesta simulada | RF-01, CA-03 | 200 | PASA |  |
| PC-04 | valido | cálculo de utilidad y margen financiero | `FUNCION calcular_indicadores_financieros {}` | ok: 300,000.00, 37.50% | RF-02, CA-04, CA-05 | ok | PASA |  |
| PC-05 | valido | consulta de definición de margen de utilidad | `FUNCION consultar_conceptos_financieros {}` | ok: porcentaje, utilidad | RF-03, CA-06 | ok | PASA |  |
| PC-06 | valido | rechazo de una operación financiera por el usuario | `POST /consultas/bloque42-pc06/decision {"aprobar": false}` | 200: rechazado, rechazada | RF-04, CA-09 | 200 | PASA |  |
| PC-07 | borde | dos consultas consecutivas con la misma sesión | `SESION consultar_agente {}` | ok: bloque42-pc07 | RF-06, CA-12 | ok | PASA |  |
| PC-08 | valido | comprobación de salud de la API desplegada en Docker | `GET /salud {}` | 200: "estado":"ok" | RF-05, CA-10 | 200 | PASA |  |
| PC-09 | valido | aprobación de una operación financiera por el usuario | `POST /consultas/bloque42-pc09/decision {"aprobar": true}` | 200: completado, resultado de prueba | RF-04, CA-08 | 200 | PASA |  |
| PC-10 | valido | consulta financiera enviada desde la interfaz hacia la API | `GET /preguntar {"texto": "¿Qué es el margen de utilidad?", "session_id": "bloque42-pc10"}` | 200: estado, Respuesta simulada | RF-05, CA-11 | 200 | PASA |  |
| PC-11 | invalido | consulta que supera el límite de 500 caracteres | `POST /consultas {"session_id": "bloque42-pc11", "pregunta": "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB"}` | 422: entrada_invalida | RF-01, CA-02 | 422 | PASA |  |
