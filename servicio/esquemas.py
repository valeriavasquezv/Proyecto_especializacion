
from pydantic import BaseModel, Field


class ConsultaFinanciera(BaseModel):
    session_id: str = Field(
        min_length=1,
        description="Identificador de la conversación del usuario."
    )

    pregunta: str = Field(
        min_length=1,
        description="Consulta financiera realizada por el usuario.",
        examples=[
            "¿Cuál fue mi margen de ganancia este mes?"
        ],
    )


class DecisionAprobacion(BaseModel):
    aprobar: bool = Field(
        description="Indica si el usuario aprueba o rechaza la operación."
    )


class RespuestaFinanciera(BaseModel):
    session_id: str = Field(
        description="Identificador de la conversación."
    )

    estado: str = Field(
        description="Estado de la consulta: completado, pendiente_aprobacion o rechazado."
    )

    respuesta: str | None = Field(
        default=None,
        description="Respuesta del agente financiero, si está disponible."
    )

    mensaje: str | None = Field(
        default=None,
        description="Mensaje informativo cuando la consulta requiere una acción adicional."
    )
