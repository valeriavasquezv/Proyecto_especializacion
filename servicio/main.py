import os

from servicio.modelo_simulado import crear_modelo_simulado
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI

from langchain_google_genai import ChatGoogleGenerativeAI

from src.agente_supervisado import construir_agente_supervisado
from servicio import config, logica
from servicio.errores import registrar
from servicio.esquemas import (
     ConsultaFinanciera,
     DecisionAprobacion,
     RespuestaFinanciera,
     ErrorRespuesta,
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    load_dotenv()

    if os.getenv("MODELO_SIMULADO", "false").lower() == "true":
        modelo = crear_modelo_simulado()
        app.state.ejecutor = construir_agente_supervisado(modelo)

    elif config.modelo_configurado():
        modelo = ChatGoogleGenerativeAI(
            model="gemini-3.1-flash-lite",
            google_api_key=config.clave_modelo(),
            temperature=0
        )
        app.state.ejecutor = construir_agente_supervisado(modelo)

    else:
        app.state.ejecutor = None

    yield


app = FastAPI(
    title="PymeCopilot AI",
    version="0.2.0",
    description="API para consultas y análisis financieros de PYMEs.",
    lifespan=lifespan
)

registrar(app)

ERRORES = {
    422: {
        "model": ErrorRespuesta,
        "description": "La solicitud contiene datos inválidos."
    },
    500: {
        "model": ErrorRespuesta,
        "description": "Error interno inesperado del servidor."
    },
}

@app.get(
    "/salud",
    tags=["sistema"],
    summary="Comprobar el estado del servicio"
)


def salud():
    return {
        "estado": "ok",
        "entorno": config.entorno(),
        "modelo": (
            "simulado"
            if os.getenv("MODELO_SIMULADO", "false").lower() == "true"
            else "configurado"
            if config.modelo_configurado()
            else "sin clave"
        )
    }

@app.post(
    "/consultas",
    response_model=RespuestaFinanciera,
    tags=["consultas"],
    summary="Realizar una consulta financiera",
    responses=ERRORES,
)

def consultar(consulta: ConsultaFinanciera):
    if app.state.ejecutor is None:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=503,
            detail="El modelo Gemini no está configurado. Define GEMINI_API_KEY para utilizar las consultas."
        )

    return logica.consultar_agente(
        app.state.ejecutor,
        consulta.session_id,
        consulta.pregunta
    )

@app.post(
    "/consultas/{session_id}/decision",
    response_model=RespuestaFinanciera,
    tags=["consultas"],
    summary="Aprobar o rechazar una operación",
    responses=ERRORES
)

def decidir_consulta(
    session_id: str,
    decision: DecisionAprobacion
):
    if app.state.ejecutor is None:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=503,
            detail="El modelo Gemini no está configurado. Define GEMINI_API_KEY para utilizar las consultas."
        )

    return logica.procesar_decision(
        app.state.ejecutor,
        session_id,
        decision.aprobar
    )