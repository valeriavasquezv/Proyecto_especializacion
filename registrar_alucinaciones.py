
"""Detecta alucinaciones en las sondas de PymeCopilot AI.

Uso:
    python registrar_alucinaciones.py
    python registrar_alucinaciones.py --escribir
"""

import sys
from datetime import date
from pathlib import Path

from alucinaciones import SONDAS
from src.recuperacion_rag import recuperar_documentos_con_puntajes
from servicio.fundamentacion import problemas_de_respaldo


REGISTRO = Path("docs/registro_alucinaciones.md")
UMBRAL_RELEVANCIA = 0.52

SIN_INFORMACION = (
    "No encontré información suficiente para responder."
)


def evaluar(sonda):
    """Recupera evidencia y evalúa la respuesta de una sonda."""

    resultados = recuperar_documentos_con_puntajes(
        sonda["pregunta"],
        k=3
    )

    fragmentos = [
        {
            "texto": documento.page_content,
            "fuente": documento.metadata.get("fuente", "desconocida"),
        }
        for documento, puntaje in resultados
        if puntaje >= UMBRAL_RELEVANCIA
    ]

    problemas = problemas_de_respaldo(
        sonda["respuesta"],
        fragmentos,
        SIN_INFORMACION
    )

    return {**sonda, "problemas": problemas}


def veredicto(resultado):
    """Clasifica el resultado de cada sonda."""

    if resultado["problemas"]:
        return "DETECTA"

    return (
        "ESCAPA"
        if "decision" not in resultado
        else "ESCAPA*"
    )


def imprimir(resultados):
    """Muestra los resultados en la terminal."""

    for resultado in resultados:
        print(
            f"{veredicto(resultado):8}"
            f"{resultado['id']} {resultado['tipo']}"
        )

        for codigo, detalle in resultado["problemas"]:
            print(f"          -> {codigo}: {detalle}")

    detectadas = sum(
        1 for resultado in resultados
        if resultado["problemas"]
    )

    print(f"\nDetectadas: {detectadas} de {len(resultados)}")

    sin_decidir = [
        resultado["id"]
        for resultado in resultados
        if veredicto(resultado) == "ESCAPA"
    ]

    if sin_decidir:
        print(
            f"Escapan sin decision escrita: {sin_decidir}"
        )

    return not sin_decidir


def escribir_registro(resultados):
    """Guarda los resultados en Markdown."""

    detectadas = sum(
        1 for resultado in resultados
        if resultado["problemas"]
    )

    lineas = [
        "# Registro de alucinaciones",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Detectadas por las reglas: {detectadas} de {len(resultados)}",
        "",
        "| ID | Pregunta | Respuesta del modelo | Tipo | Regla | Decision |",
        "|---|---|---|---|---|---|",
    ]

    for resultado in resultados:
        reglas = ", ".join(
            codigo for codigo, _ in resultado["problemas"]
        ) or "ninguna"

        decision = resultado.get(
            "decision",
            "bloquear en la salida"
        )

        lineas.append(
            f"| {resultado['id']} "
            f"| {resultado['pregunta']} "
            f"| {resultado['respuesta']} "
            f"| {resultado['tipo']} "
            f"| {reglas} "
            f"| {decision} |"
        )

    REGISTRO.parent.mkdir(exist_ok=True)

    REGISTRO.write_text(
        "\n".join(lineas) + "\n",
        encoding="utf-8"
    )


def main(argumentos):
    resultados = [
        evaluar(sonda)
        for sonda in SONDAS
    ]

    todo_decidido = imprimir(resultados)

    if "--escribir" in argumentos:
        escribir_registro(resultados)
        print(f"\nRegistro escrito en {REGISTRO}")

    return 0 if todo_decidido else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
