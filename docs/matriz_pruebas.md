# Matriz de Pruebas - PymeCopilot AI

Fecha: 2026-12-13
Huella de la matriz: 3faaafb8e181
Escenarios: 4 de 4 cumplidos

| ID | Tipo | Escenario | Petición | Esperado | Resultado | Hallazgo |
|---|---|---|---|---|---|---|
| PC-01 | valido | consulta del estado del servicio | `GET /salud` | HTTP 200; contiene '"estado":"ok"' | PASA |  |
| PC-02 | valido | envio de una consulta financiera | `POST /consultas {"session_id": "bloque42-pc02", "pregunta": "¿Qué es el margen de utilidad?"}` | HTTP 200; contiene 'estado' | PASA |  |
| PC-03 | invalido | consulta con pregunta vacia | `POST /consultas {"session_id": "bloque42-pc03", "pregunta": ""}` | HTTP 422; contiene 'entrada_invalida' | PASA |  |
| PC-04 | borde | pregunta de exactamente 500 caracteres | `POST /consultas {"session_id": "bloque42-pc04", "pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa...` | HTTP 200; contiene 'estado' | PASA |  |
