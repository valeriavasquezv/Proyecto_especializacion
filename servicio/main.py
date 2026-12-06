
from contextlib import asynccontextmanager
import os

from dotenv import load_dotenv
from fastapi import FastAPI

from langchain_google_genai import ChatGoogleGenerativeAI

from src.agente_supervisado import construir_agente_supervisado
from servicio import logica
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

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "No se encontró GEMINI_API_KEY. Revisa tu archivo .env."
        )

    modelo = ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite",
        google_api_key=api_key,
        temperature=0
    )

    app.state.ejecutor = construir_agente_supervisado(modelo)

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
    return {"estado": "ok"}

@app.post(
    "/consultas",
    response_model=RespuestaFinanciera,
    tags=["consultas"],
    summary="Realizar una consulta financiera",
    responses=ERRORES
)

def consultar(consulta: ConsultaFinanciera):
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
    return logica.procesar_decision(
        app.state.ejecutor,
        session_id,
        decision.aprobar
    )