
"""Ejemplos de peticiones para documentar la API de PymeCopilot AI.

Cada ejemplo contiene una solicitud que se ejecutará contra la aplicación.
Las respuestas no se escriben aquí: las genera el servicio.
"""

EJEMPLOS = [
    {
        "id": "E-01",
        "titulo": "Consultar el estado del servicio",
        "descripcion": "Comprueba que la API está disponible.",
        "metodo": "GET",
        "ruta": "/salud",
    },
    {
        "id": "E-02",
        "titulo": "Realizar una consulta financiera",
        "descripcion": "Envía una pregunta financiera al asistente.",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {
            "session_id": "demo-api-001",
            "pregunta": "¿Qué significa el margen de ganancia?"
        },
    },
    {
        "id": "E-03",
        "titulo": "Enviar una consulta sin pregunta",
        "descripcion": "Comprueba la validación de un campo obligatorio.",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {
            "session_id": "demo-api-002",
            "pregunta": ""
        },
    },
    {
        "id": "E-04",
        "titulo": "Enviar una consulta sin identificador",
        "descripcion": "Comprueba la validación del identificador.",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {
            "session_id": "",
            "pregunta": "¿Qué es el punto de equilibrio?"
        },
    },
    {
        "id": "E-05",
        "titulo": "Enviar una pregunta demasiado extensa",
        "descripcion": "Comprueba el límite máximo de caracteres.",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {
            "session_id": "demo-api-003",
            "pregunta": "A" * 501
        },
    },
    {
        "id": "E-06",
        "titulo": "Aprobar una operación",
        "descripcion": "Envía una decisión de aprobación.",
        "metodo": "POST",
        "ruta": "/consultas/demo-api-004/decision",
        "json": {
            "aprobar": True
        },
    },
    {
        "id": "E-07",
        "titulo": "Rechazar una operación",
        "descripcion": "Envía una decisión de rechazo.",
        "metodo": "POST",
        "ruta": "/consultas/demo-api-005/decision",
        "json": {
            "aprobar": False
        },
    },
]
