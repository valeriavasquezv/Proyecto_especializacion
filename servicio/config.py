
import os


class ConfiguracionIncompleta(Exception):
    """Falta una variable de entorno obligatoria."""


def entorno():
    """Devuelve el entorno de ejecucion."""
    return os.environ.get("ENTORNO", "desarrollo")


def modelo_configurado():
    """Indica si existe una clave de Gemini sin revelarla."""
    return bool(os.environ.get("GEMINI_API_KEY"))


def clave_modelo():
    """Devuelve la clave solo cuando se necesita."""
    clave = os.environ.get("GEMINI_API_KEY")

    if not clave:
        raise ConfiguracionIncompleta(
            "Falta la variable de entorno GEMINI_API_KEY."
        )

    return clave
