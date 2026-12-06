
from pydantic import BaseModel, Field, field_validator


class ConsultaFinanciera(BaseModel):
    session_id: str = Field(
        min_length=1,
        description="Identificador de la conversación del usuario."
    )

    pregunta: str = Field(
        min_length=1,
        max_length=500,
        description="Consulta financiera realizada por el usuario. Máximo 500 caracteres.",
        examples=[
            "¿Cuál fue mi margen de ganancia este mes?"
        ],
    )

    @field_validator("pregunta", mode="before")
    @classmethod
    def limpiar_pregunta(cls, valor):
        if isinstance(valor, str):
            return valor.strip()
        return valor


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


class CampoInvalido(BaseModel):
    campo: str = Field(
        description="Campo que no cumple la regla."
    )

    problema: str = Field(
        description="Qué regla incumple."
    )


class ErrorRespuesta(BaseModel):
    codigo: str = Field(
        description="Código estable del error."
    )

    mensaje: str = Field(
        description="Explicación legible del error."
    )

    campos: list[CampoInvalido] | None = Field(
        default=None,
        description="Detalle por campo, si aplica."
    )
