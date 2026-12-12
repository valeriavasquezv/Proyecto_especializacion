
from pydantic import TypeAdapter, ValidationError

class ContratoIncumplido(Exception):
    """Se lanza cuando un componente entrega datos con formato incorrecto."""

def exigir(tipo, valor, componente):
    """
    Valida que un valor cumpla el tipo esperado.

    Si no cumple, informa qué componente entregó datos incorrectos.
    """
    try:
        return TypeAdapter(tipo).validate_python(valor)
    except ValidationError as exc:
        raise ContratoIncumplido(
            f"El componente '{componente}' entregó datos "
            f"que no cumplen el contrato esperado: {exc}"
        ) from exc