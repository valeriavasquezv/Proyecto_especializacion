# Registro de pruebas - PymeCopilot AI

**Fecha de ejecucion:** 2026-12-06 17:22:54
**Servicio:** http://127.0.0.1:8000

## Resumen

- Casos aprobados: 10
- Casos fallidos: 0
- Total ejecutados: 10

## Detalle de resultados

| ID | Descripcion | Esperado | Recibido | Resultado |
|---|---|---:|---:|---|
| V-01 | Comprobacion de salud | 200 | 200 | APROBADO |
| I-01 | Pregunta vacia | 422 | 422 | APROBADO |
| I-02 | Pregunta solo con espacios | 422 | 422 | APROBADO |
| I-03 | Pregunta de 501 caracteres | 422 | 422 | APROBADO |
| I-04 | Falta session_id | 422 | 422 | APROBADO |
| I-05 | Cuerpo que no es JSON valido | 422 | 422 | APROBADO |
| I-06 | Ruta inexistente | 404 | 404 | APROBADO |
| I-07 | Metodo HTTP no permitido | 405 | 405 | APROBADO |
| V-02 | Consulta financiera que requiere aprobacion | 200 | 200 | APROBADO |
| V-03 | Aprobar operacion financiera pendiente | 200 | 200 | APROBADO |

## Respuestas recibidas

### V-01 - Comprobacion de salud
```text
{"estado":"ok"}
```

### I-01 - Pregunta vacia
```text
{"codigo":"entrada_invalida","mensaje":"La peticion no cumple el formato esperado.","campos":[{"campo":"pregunta","problema":"String should have at least 1 character"}]}
```

### I-02 - Pregunta solo con espacios
```text
{"codigo":"entrada_invalida","mensaje":"La peticion no cumple el formato esperado.","campos":[{"campo":"pregunta","problema":"String should have at least 1 character"}]}
```

### I-03 - Pregunta de 501 caracteres
```text
{"codigo":"entrada_invalida","mensaje":"La peticion no cumple el formato esperado.","campos":[{"campo":"pregunta","problema":"String should have at most 500 characters"}]}
```

### I-04 - Falta session_id
```text
{"codigo":"entrada_invalida","mensaje":"La peticion no cumple el formato esperado.","campos":[{"campo":"session_id","problema":"Field required"}]}
```

### I-05 - Cuerpo que no es JSON valido
```text
{"codigo":"entrada_invalida","mensaje":"La peticion no cumple el formato esperado.","campos":[{"campo":"cuerpo","problema":"JSON decode error"}]}
```

### I-06 - Ruta inexistente
```text
{"codigo":"no_encontrado","mensaje":"Not Found"}
```

### I-07 - Metodo HTTP no permitido
```text
{"codigo":"metodo_no_permitido","mensaje":"Method Not Allowed"}
```

### V-02 - Consulta financiera que requiere aprobacion
```text
{"session_id":"prueba-36","estado":"pendiente_aprobacion","respuesta":null,"mensaje":"El cálculo financiero requiere aprobación humana."}
```

### V-03 - Aprobar operacion financiera pendiente
```text
{"session_id":"prueba-36","estado":"completado","respuesta":"Basado en las cifras que proporcionaste, aquí tienes el análisis de tu rentabilidad:\n\n*   **Utilidad:** $40,000\n*   **Margen de utilidad:** 40%\n\nEsto significa que, por cada peso que ingresa a tu empresa, te queda una ganancia neta de 40 centavos después de cubrir todos tus costos y gastos. Además, tus costos representan el 40% de tus ingresos y tus gastos operativos el 20%.\n\n¿Te gustaría analizar algún otro escenario o profundizar en alguno de estos indicadores?","mensaje":null}
```
