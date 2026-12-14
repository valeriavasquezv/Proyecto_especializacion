
"""Matriz de Pruebas de PymeCopilot AI - Bloque 42."""

from src.agente_financiero import (
    calcular_indicadores_financieros,
    consultar_conceptos_financieros,
)

LIMITE = "A" * 500

MATRIZ = [
    {
        "id": "PC-01",
        "tipo": "valido",
        "escenario": "consulta financiera válida mediante la API",
        "operacion": "http",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {
                "session_id": "bloque42-pc01",
                "pregunta": "¿Qué es el margen de utilidad?",
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["estado", "Respuesta simulada"],
        },
        "cubre": ["RF-01", "CA-01"],
    },
    {
        "id": "PC-02",
        "tipo": "invalido",
        "escenario": "consulta con pregunta vacía",
        "operacion": "http",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {
                "session_id": "bloque42-pc02",
                "pregunta": "",
            },
        },
        "esperado": {
            "estado": 422,
            "contiene": ["entrada_invalida"],
        },
        "cubre": ["RF-01", "CA-02"],
    },
    {
        "id": "PC-03",
        "tipo": "borde",
        "escenario": "consulta con exactamente 500 caracteres",
        "operacion": "http",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {
                "session_id": "bloque42-pc03",
                "pregunta": LIMITE,
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["estado", "Respuesta simulada"],
        },
        "cubre": ["RF-01", "CA-03"],
    },
    {
        "id": "PC-04",
        "tipo": "valido",
        "escenario": "cálculo de utilidad y margen financiero",
        "operacion": "funcion",
        "funcion": calcular_indicadores_financieros,
        "argumentos": {
            "ingresos": 800000,
            "costos": 300000,
            "gastos": 200000,
        },
        "peticion": {
            "metodo": "FUNCION",
            "ruta": "calcular_indicadores_financieros",
        },
        "esperado": {
            "estado": "ok",
            "contiene": ["300,000.00", "37.50%"],
        },
        "cubre": ["RF-02", "CA-04", "CA-05"],
    },
    {
        "id": "PC-05",
        "tipo": "valido",
        "escenario": "consulta de definición de margen de utilidad",
        "operacion": "funcion",
        "funcion": consultar_conceptos_financieros,
        "argumentos": {
            "concepto": "margen de utilidad",
        },
        "peticion": {
            "metodo": "FUNCION",
            "ruta": "consultar_conceptos_financieros",
        },
        "esperado": {
            "estado": "ok",
            "contiene": ["porcentaje", "utilidad"],
        },
        "cubre": ["RF-03", "CA-06"],
    },


    {
        "id": "PC-06",
        "tipo": "valido",
        "escenario": "rechazo de una operación financiera por el usuario",
        "operacion": "rechazo",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas/bloque42-pc06/decision",
            "json": {"aprobar": False},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["rechazado", "rechazada"],
        },
        "cubre": ["RF-04", "CA-09"],
    },

    {
        "id": "PC-07",
        "tipo": "borde",
        "escenario": "dos consultas consecutivas con la misma sesión",
        "operacion": "sesion",
        "argumentos": {
            "session_id": "bloque42-pc07",
        },
        "peticion": {
            "metodo": "SESION",
            "ruta": "consultar_agente",
        },
        "esperado": {
            "estado": "ok",
            "contiene": ["bloque42-pc07"],
        },
        "cubre": ["RF-06", "CA-12"],
    },

    {
        "id": "PC-08",
        "tipo": "valido",
        "escenario": "comprobación de salud de la API desplegada en Docker",
        "operacion": "docker",
        "peticion": {
            "metodo": "GET",
            "ruta": "/salud",
        },
        "esperado": {
            "estado": 200,
            "contiene": ['"estado":"ok"'],
        },
        "cubre": ["RF-05", "CA-10"],
    },

    {
        "id": "PC-09",
        "tipo": "valido",
        "escenario": "aprobación de una operación financiera por el usuario",
        "operacion": "aprobacion",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas/bloque42-pc09/decision",
            "json": {"aprobar": True},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["completado", "resultado de prueba"],
        },
        "cubre": ["RF-04", "CA-08"],
    },

    {
        "id": "PC-10",
        "tipo": "valido",
        "escenario": "consulta financiera enviada desde la interfaz hacia la API",
        "operacion": "interfaz",
        "peticion": {
            "metodo": "GET",
            "ruta": "/preguntar",
            "parametros": {
                "texto": "¿Qué es el margen de utilidad?",
                "session_id": "bloque42-pc10",
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["estado", "Respuesta simulada"],
        },
        "cubre": ["RF-05", "CA-11"],
    },
        {
        "id": "PC-11",
        "tipo": "invalido",
        "escenario": "consulta que supera el límite de 500 caracteres",
        "operacion": "http",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {
                "session_id": "bloque42-pc11",
                "pregunta": LIMITE + "B"
            }
        },
        "esperado": {
            "estado": 422,
            "contiene": ["entrada_invalida"]
        },
        "cubre": ["RF-01", "CA-02"]
    }

]
