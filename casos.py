
LARGA = "A" * 501

CASOS = [
    {
        "id": "V-01",
        "descripcion": "Comprobacion de salud",
        "metodo": "GET",
        "ruta": "/salud",
        "estado": 200,
        "contiene": "ok",
    },
    {
        "id": "I-01",
        "descripcion": "Pregunta vacia",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"session_id": "prueba-36", "pregunta": ""},
        "estado": 422,
        "contiene": "entrada_invalida",
    },
    {
        "id": "I-02",
        "descripcion": "Pregunta solo con espacios",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"session_id": "prueba-36", "pregunta": "   "},
        "estado": 422,
        "contiene": "pregunta",
    },
    {
        "id": "I-03",
        "descripcion": "Pregunta de 501 caracteres",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"session_id": "prueba-36", "pregunta": LARGA},
        "estado": 422,
        "contiene": "at most 500 characters",
    },
    {
        "id": "I-04",
        "descripcion": "Falta session_id",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "Analizar mis ventas"},
        "estado": 422,
        "contiene": "session_id",
    },
    {
        "id": "I-05",
        "descripcion": "Cuerpo que no es JSON valido",
        "metodo": "POST",
        "ruta": "/consultas",
        "contenido": '{"pregunta": ',
        "estado": 422,
        "contiene": "JSON decode error",
    },
    {
        "id": "I-06",
        "descripcion": "Ruta inexistente",
        "metodo": "GET",
        "ruta": "/ruta-inexistente",
        "estado": 404,
        "contiene": "no_encontrado",
    },
    {
        "id": "I-07",
        "descripcion": "Metodo HTTP no permitido",
        "metodo": "GET",
        "ruta": "/consultas",
        "estado": 405,
        "contiene": "metodo_no_permitido",
    },
        {
        "id": "V-02",
        "descripcion": "Consulta financiera que requiere aprobacion",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {
            "session_id": "prueba-36",
            "pregunta": "Calcula mi utilidad si tengo ingresos de 100000, costos de 40000 y gastos de 20000."
        },
        "estado": 200,
        "contiene": "pendiente_aprobacion",
    },
    {
        "id": "V-03",
        "descripcion": "Aprobar operacion financiera pendiente",
        "metodo": "POST",
        "ruta": "/consultas/prueba-36/decision",
        "json": {"aprobar": True},
        "estado": 200,
        "contiene": "completado",
    },
]


def ejecutar_caso(cliente, caso):
    """Envia un caso y comprueba su estado y contenido esperado."""

    if "contenido" in caso:
        respuesta = cliente.request(
            caso["metodo"],
            caso["ruta"],
            content=caso["contenido"],
            headers={"Content-Type": "application/json"},
        )
    else:
        respuesta = cliente.request(
            caso["metodo"],
            caso["ruta"],
            json=caso.get("json"),
        )

    correcto = (
        respuesta.status_code == caso["estado"]
        and caso["contiene"] in respuesta.text
    )

    return correcto, respuesta.status_code, respuesta.text
