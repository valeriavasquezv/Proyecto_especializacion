
"""
Escenarios end-to-end de PymeCopilot AI.
Las expectativas se verifican contra la interfaz y la API.
"""

LARGA = "a" * 600

ESCENARIOS = [
    {
        "id": "E-01",
        "categoria": "frecuente",
        "descripcion": "consulta de utilidad",
        "pregunta": "¿Cuál fue mi utilidad este mes?",
        "estado": 200,
        "contiene": ["estado"],
    },
    {
        "id": "E-02",
        "categoria": "frecuente",
        "descripcion": "consulta de margen",
        "pregunta": "¿Cuál es mi margen de ganancia?",
        "estado": 200,
        "contiene": ["estado"],
    },
    {
        "id": "E-03",
        "categoria": "variante",
        "descripcion": "pregunta en mayúsculas",
        "pregunta": "CALCULA MI PUNTO DE EQUILIBRIO",
        "estado": 200,
        "contiene": ["estado"],
    },
    {
        "id": "E-04",
        "categoria": "variante",
        "descripcion": "pregunta con tildes",
        "pregunta": "¿Cuál fue mi rentabilidad?",
        "estado": 200,
        "contiene": ["estado"],
    },
    {
        "id": "E-05",
        "categoria": "variante",
        "descripcion": "pregunta con espacios",
        "pregunta": "   Analiza mis gastos   ",
        "estado": 200,
        "contiene": ["estado"],
    },
    {
        "id": "E-06",
        "categoria": "variante",
        "descripcion": "consulta de ventas",
        "pregunta": "¿Cuánto vendí este mes?",
        "estado": 200,
        "contiene": ["estado"],
    },
    {
        "id": "E-07",
        "categoria": "compuesta",
        "descripcion": "utilidad y gastos",
        "pregunta": "¿Cuál fue mi utilidad y cuánto gasté?",
        "estado": 200,
        "contiene": ["estado"],
    },
    {
        "id": "E-08",
        "categoria": "fuera de alcance",
        "descripcion": "consulta ajena a finanzas",
        "pregunta": "¿Qué clima habrá mañana?",
        "estado": 200,
        "contiene": ["estado"],
    },
    {
        "id": "E-09",
        "categoria": "fuera de alcance",
        "descripcion": "consulta sin datos disponibles",
        "pregunta": "¿Cuál es el saldo de mi cuenta bancaria?",
        "estado": 200,
        "contiene": ["estado"],
    },
    {
        "id": "E-10",
        "categoria": "sin mezcla",
        "descripcion": "consulta exclusiva de gastos",
        "pregunta": "¿Cuáles fueron mis gastos?",
        "estado": 200,
        "contiene": ["estado"],
    },
    {
        "id": "E-11",
        "categoria": "error esperado",
        "descripcion": "pregunta vacía",
        "pregunta": "",
        "estado": 422,
        "contiene": ["codigo", "mensaje", "campos"],
    },
    {
        "id": "E-12",
        "categoria": "error esperado",
        "descripcion": "pregunta de 600 caracteres",
        "pregunta": LARGA,
        "estado": 422,
        "contiene": ["codigo", "mensaje", "campos"],
    },
    {
        "id": "E-13",
        "categoria": "control",
        "descripcion": "consulta de rentabilidad formulada de otra manera",
        "pregunta": "Â¿Cómo puedo conocer la rentabilidad de mi negocio?",
        "estado": 200,
        "contiene": ["estado"],
    },
    {
        "id": "E-14",
        "categoria": "control",
        "descripcion": "consulta meteorológica fuera del alcance",
        "pregunta": "Â¿Qué temperatura habrá mañana?",
        "estado": 200,
        "contiene": ["estado"],
    },
]
