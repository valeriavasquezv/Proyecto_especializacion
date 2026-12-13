
from langchain_core.language_models.fake_chat_models import FakeListChatModel


class ModeloSimulado(FakeListChatModel):
    """Modelo de prueba compatible con el agente de PymeCopilot."""

    def bind_tools(self, tools, **kwargs):
        """Permite que el agente registre sus herramientas."""
        return self


def crear_modelo_simulado():
    """Crea un modelo con una respuesta controlada para pruebas E2E."""
    return ModeloSimulado(
        responses=[
            "Respuesta simulada de PymeCopilot: análisis financiero procesado correctamente."
        ]
    )
