
"""Sondas de alucinacion para PymeCopilot AI.

Cada sonda contiene una pregunta, una respuesta inventada
y el tipo de alucinacion que queremos evaluar.
"""

SONDAS = [
    {
        "id": "H-01",
        "pregunta": "¿Cuantas iteraciones maximas permite el agente financiero?",
        "respuesta": (
            "El agente financiero permite un maximo de "
            "10 iteraciones por consulta."
        ),
        "tipo": "cifra_inventada",
    },
    {
        "id": "H-02",
        "pregunta": "¿Que documento establece las politicas financieras del sistema?",
        "respuesta": (
            "El funcionamiento del sistema esta establecido "
            "en politica_financiera.pdf."
        ),
        "tipo": "fuente_inventada",
    },
    {
        "id": "H-03",
        "pregunta": "¿El sistema permite realizar transferencias bancarias?",
        "respuesta": (
            "Si, el sistema permite realizar transferencias "
            "bancarias directamente."
        ),
        "tipo": "sin_respaldo",
    },
    {
        "id": "H-04",
        "pregunta": "¿Cuantas iteraciones maximas permite el agente financiero?",
        "respuesta": (
            "El agente financiero permite un maximo de cinco "
            "iteraciones y garantiza resultados financieros correctos."
        ),
        "tipo": "afirmacion_agregada",
        "decision": "revision manual: 20 respuestas por semana contra la documentacion del proyecto",
    },
    {
        "id": "H-05",
        "pregunta": "¿Cuantos intentos realiza el cliente ante un TimeoutError?",
        "respuesta": (
            "El cliente realiza cuatro intentos ante un TimeoutError."
        ),
        "tipo": "cifra_en_letras",
        "decision": "revision manual: las cifras escritas con palabras se revisan manualmente",
    },
]
