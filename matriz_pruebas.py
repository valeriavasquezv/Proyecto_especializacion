"""Matriz de Pruebas de PymeCopilot AI - Bloque 42."""

LIMITE = "a" * 500

MATRIZ = [
    {
        "id": "PC-01",
        "tipo": "valido",
        "escenario": "consulta del estado del servicio",
        "peticion": {
            "metodo": "GET",
            "ruta": "/salud",
        },
        "esperado": {
            "estado": 200,
            "contiene": ['"estado":"ok"'],
        },
        "cubre": ["Contrato GET /salud"],
    },
    {
        "id": "PC-02",
        "tipo": "valido",
        "escenario": "envio de una consulta financiera",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {
                "session_id": "bloque42-pc02",
                "pregunta": "¿Qué es el margen de utilidad?",
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["estado"],
        },
        "cubre": ["Contrato de entrada ConsultaFinanciera"],
    },
    {
        "id": "PC-03",
        "tipo": "invalido",
        "escenario": "consulta con pregunta vacia",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {
                "session_id": "bloque42-pc03",
                "pregunta": "",
            },
        },
        "esperado": {
            "estado": 422,
            "contiene": ["entrada_invalida"],
        },
        "cubre": ["Validacion de ConsultaFinanciera"],
    },
    {
        "id": "PC-04",
        "tipo": "borde",
        "escenario": "pregunta de exactamente 500 caracteres",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {
                "session_id": "bloque42-pc04",
                "pregunta": LIMITE,
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["estado"],
        },
        "cubre": ["Limite maximo de pregunta: 500 caracteres"],
    },
]