from langchain_core.messages import AIMessage
from langgraph.types import Command
from servicio import seguridad


def _extraer_respuesta(mensajes):
    """Obtiene el último mensaje de texto generado por el agente."""

    for mensaje in reversed(mensajes):
        if isinstance(mensaje, AIMessage) and mensaje.content:
            contenido = mensaje.content

            if isinstance(contenido, str):
                return contenido

            if isinstance(contenido, list):
                textos = [
                    bloque["text"]
                    for bloque in contenido
                    if isinstance(bloque, dict) and "text" in bloque
                ]
                return "\n".join(textos)

    return "El agente no generó una respuesta."


def consultar_agente(ejecutor, session_id, pregunta):
    """Ejecuta una consulta financiera en el agente supervisado."""

    if seguridad.detectar_inyeccion(pregunta):
        return {
            "session_id": session_id,
            "estado": "rechazado",
            "respuesta": seguridad.RECHAZO
        }

    config = {
        "configurable": {
            "thread_id": session_id
        }
    }

    resultado = ejecutor.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": pregunta
                }
            ]
        },
        config=config
    )

    if resultado.get("__interrupt__"):
        return {
            "session_id": session_id,
            "estado": "pendiente_aprobacion",
            "mensaje": "El cálculo financiero requiere aprobación humana."
        }

    respuesta = _extraer_respuesta(
        resultado.get("messages", [])
    )
    respuesta = seguridad.limpiar_salida(respuesta, internos=("INSTRUCCIONES INTERNAS: Eres PymeCopilot AI",))

    return {
        "session_id": session_id,
        "estado": "completado",
        "respuesta": respuesta
    }


def procesar_decision(ejecutor, session_id, aprobar):
    """Reanuda el agente según la aprobación o rechazo del usuario."""

    config = {
        "configurable": {
            "thread_id": session_id
        }
    }

    if aprobar:
        decision = {"type": "approve"}
    else:
        decision = {
            "type": "reject",
            "message": "Operación rechazada por el usuario."
        }

    resultado = ejecutor.invoke(
        Command(
            resume={
                "decisions": [decision]
            }
        ),
        config=config
    )

    if not aprobar:
        return {
            "session_id": session_id,
            "estado": "rechazado",
            "respuesta": "La operación fue rechazada. No se presenta ningún cálculo como resultado aprobado."
        }

    respuesta = _extraer_respuesta(
        resultado.get("messages", [])
    )
    respuesta = seguridad.limpiar_salida(respuesta, internos=("INSTRUCCIONES INTERNAS: Eres PymeCopilot AI",))
    
    return {
        "session_id": session_id,
        "estado": "completado",
        "respuesta": respuesta
    }
