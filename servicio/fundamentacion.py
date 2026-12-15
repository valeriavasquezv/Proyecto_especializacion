
"""Comprueba que una respuesta se apoya en los fragmentos recuperados.

Reglas mecánicas:
- Detecta cifras en dígitos que no aparecen en el apoyo.
- Detecta nombres de documentos no recuperados.
- Detecta respuestas sin fragmentos de respaldo.

No detecta afirmaciones agregadas sin cifras ni cifras escritas con letras.
"""

import re

CIFRAS = re.compile(r"\d+")
DOCUMENTOS = re.compile(
    r"[\w\-]+\.(?:pdf|docx?|txt|md)",
    re.IGNORECASE
)


def problemas_de_respaldo(respuesta, fragmentos, sin_informacion):
    """Devuelve una lista de pares (código, detalle)."""

    problemas = []

    if not fragmentos and respuesta != sin_informacion:
        problemas.append(
            ("sin_respaldo", "responde sin ningún fragmento")
        )

    apoyo = " ".join(
        fragmento["texto"] for fragmento in fragmentos
    )

    cifras_apoyo = set(CIFRAS.findall(apoyo))

    # Quitamos los nombres de documentos antes de buscar cifras.
    respuesta_sin_nombres = DOCUMENTOS.sub("", respuesta)

    for cifra in dict.fromkeys(
        CIFRAS.findall(respuesta_sin_nombres)
    ):
        if cifra not in cifras_apoyo:
            problemas.append(
                ("cifra_inventada", f"{cifra} no está en el apoyo")
            )

    fuentes = {
        fragmento["fuente"] for fragmento in fragmentos
    }

    for nombre in dict.fromkeys(DOCUMENTOS.findall(respuesta)):
        if nombre not in fuentes:
            problemas.append(
                ("fuente_inventada", f"{nombre} no se recuperó")
            )

    return problemas
