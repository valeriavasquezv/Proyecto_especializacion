# Referencia de la API

Documentación generada automáticamente por `generar_api_md.py`.

Las respuestas mostradas corresponden a solicitudes ejecutadas contra la aplicación FastAPI en memoria.

Dirección base: `http://127.0.0.1:8000`

## GET /salud

Comprobar el estado del servicio


**Respuestas declaradas por el servicio**

| Estado | Significado |
|---|---|
| 200 | Successful Response |

**Ejemplos ejecutados**

### E-01. Consultar el estado del servicio

Comprueba que la API está disponible.

Petición:

```bash
curl -s http://127.0.0.1:8000/salud
```

Respuesta HTTP: **200**

```json
{
  "estado": "ok",
  "entorno": "desarrollo",
  "modelo": "configurado"
}
```

## POST /consultas

Realizar una consulta financiera


**Campos del cuerpo JSON**

| Campo | Regla | Obligatorio |
|---|---|---|
| `session_id` | mínimo 1 caracteres, tipo `string` | Sí |
| `pregunta` | 1 a 500 caracteres, tipo `string` | Sí |

**Respuestas declaradas por el servicio**

| Estado | Significado |
|---|---|
| 200 | Successful Response |
| 422 | La solicitud contiene datos inválidos. |
| 500 | Error interno inesperado del servidor. |

**Ejemplos ejecutados**

### E-02. Realizar una consulta financiera

Envía una pregunta financiera al asistente.

Petición:

```bash
curl -s -X POST http://127.0.0.1:8000/consultas -H "Content-Type: application/json" -d '{"session_id": "demo-api-001", "pregunta": "¿Qué significa el margen de ganancia?"}'
```

Respuesta HTTP: **200**

```json
{
  "session_id": "demo-api-001",
  "estado": "completado",
  "respuesta": "Respuesta de prueba de PymeCopilot AI: consulta procesada correctamente.",
  "mensaje": null
}
```

### E-03. Enviar una consulta sin pregunta

Comprueba la validación de un campo obligatorio.

Petición:

```bash
curl -s -X POST http://127.0.0.1:8000/consultas -H "Content-Type: application/json" -d '{"session_id": "demo-api-002", "pregunta": ""}'
```

Respuesta HTTP: **422**

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "pregunta",
      "problema": "String should have at least 1 character"
    }
  ]
}
```

### E-04. Enviar una consulta sin identificador

Comprueba la validación del identificador.

Petición:

```bash
curl -s -X POST http://127.0.0.1:8000/consultas -H "Content-Type: application/json" -d '{"session_id": "", "pregunta": "¿Qué es el punto de equilibrio?"}'
```

Respuesta HTTP: **422**

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "session_id",
      "problema": "String should have at least 1 character"
    }
  ]
}
```

### E-05. Enviar una pregunta demasiado extensa

Comprueba el límite máximo de caracteres.

Petición:

```bash
curl -s -X POST http://127.0.0.1:8000/consultas -H "Content-Type: application/json" -d '{"session_id": "demo-api-003", "pregunta": "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"}'
```

Respuesta HTTP: **422**

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "pregunta",
      "problema": "String should have at most 500 characters"
    }
  ]
}
```

## POST /consultas/{session_id}/decision

Aprobar o rechazar una operación


**Campos del cuerpo JSON**

| Campo | Regla | Obligatorio |
|---|---|---|
| `aprobar` | tipo `boolean` | Sí |

**Respuestas declaradas por el servicio**

| Estado | Significado |
|---|---|
| 200 | Successful Response |
| 422 | La solicitud contiene datos inválidos. |
| 500 | Error interno inesperado del servidor. |

**Ejemplos ejecutados**

### E-06. Aprobar una operación

Envía una decisión de aprobación.

Petición:

```bash
curl -s -X POST http://127.0.0.1:8000/consultas/demo-api-004/decision -H "Content-Type: application/json" -d '{"aprobar": true}'
```

Respuesta HTTP: **200**

```json
{
  "session_id": "demo-api-004",
  "estado": "completado",
  "respuesta": "Respuesta de prueba de PymeCopilot AI: consulta procesada correctamente.",
  "mensaje": null
}
```

### E-07. Rechazar una operación

Envía una decisión de rechazo.

Petición:

```bash
curl -s -X POST http://127.0.0.1:8000/consultas/demo-api-005/decision -H "Content-Type: application/json" -d '{"aprobar": false}'
```

Respuesta HTTP: **200**

```json
{
  "session_id": "demo-api-005",
  "estado": "rechazado",
  "respuesta": "La operación fue rechazada. No se presenta ningún cálculo como resultado aprobado.",
  "mensaje": null
}
```
