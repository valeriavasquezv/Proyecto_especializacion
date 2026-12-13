
"""
Ejecuta los escenarios end-to-end de PymeCopilot AI.

Uso:
    python ejecutar_escenarios.py
    python ejecutar_escenarios.py --destino api
    python ejecutar_escenarios.py --dos-veces
"""

import sys
import time

import httpx2

from escenarios import ESCENARIOS


DESTINOS = {
    "interfaz": "http://127.0.0.1:8080",
    "api": "http://127.0.0.1:8000",
}


def enviar(base, escenario, destino):
    """Envía la pregunta por la interfaz o directamente a la API."""

    pregunta = escenario["pregunta"]
    session_id = f"e2e-{escenario['id']}"

    if destino == "interfaz":
        return httpx2.get(
            base + "/preguntar",
            params={
                "texto": pregunta,
                "session_id": session_id,
            },
            timeout=10,
        )

    return httpx2.post(
        base + "/consultas",
        json={
            "session_id": session_id,
            "pregunta": pregunta,
        },
        timeout=10,
    )


def evaluar(escenario, respuesta):
    """Devuelve los motivos por los que un escenario no se cumple."""

    motivos = []

    if respuesta.status_code != escenario["estado"]:
        motivos.append(
            f"estado {respuesta.status_code}, "
            f"se esperaba {escenario['estado']}"
        )

    texto = respuesta.text

    for esperado in escenario["contiene"]:
        if esperado not in texto:
            motivos.append(f"falta {esperado!r}")

    for prohibido in escenario.get("no_contiene", []):
        if prohibido in texto:
            motivos.append(f"no debía aparecer {prohibido!r}")

    if "fuentes" in escenario:
        try:
            fuentes = respuesta.json().get("fuentes")
        except ValueError:
            fuentes = None

        if fuentes != escenario["fuentes"]:
            motivos.append(
                f"fuentes {fuentes}, "
                f"se esperaba {escenario['fuentes']}"
            )

    return motivos


def correr(destino="interfaz"):
    """Ejecuta todos los escenarios y registra sus resultados."""

    base = DESTINOS[destino]
    resultados = []

    for escenario in ESCENARIOS:
        inicio = time.perf_counter()

        try:
            respuesta = enviar(base, escenario, destino)
            motivos = evaluar(escenario, respuesta)
            estado = respuesta.status_code
            cuerpo = respuesta.text

        except httpx2.HTTPError as error:
            motivos = [
                f"sin respuesta: {type(error).__name__}"
            ]
            estado = 0
            cuerpo = ""

        ms = round((time.perf_counter() - inicio) * 1000)

        resultados.append({
            "id": escenario["id"],
            "categoria": escenario["categoria"],
            "estado": estado,
            "ms": ms,
            "motivos": motivos,
            "cuerpo": cuerpo,
            "descripcion": escenario["descripcion"],
        })

    return resultados


def imprimir(resultados):
    """Imprime el resultado de cada escenario y el resumen."""

    for resultado in resultados:
        marca = "PASA " if not resultado["motivos"] else "FALLA"

        print(
            f"{marca} {resultado['id']} "
            f"{resultado['categoria']:<16} "
            f"{resultado['estado']:>3} "
            f"{resultado['ms']:>4} ms "
            f"{resultado['descripcion']}"
        )

        for motivo in resultado["motivos"]:
            print(f"      -> {motivo}")

    cumplidos = sum(
        1 for resultado in resultados
        if not resultado["motivos"]
    )

    print(
        f"\n{cumplidos} de {len(resultados)} "
        "escenarios cumplidos"
    )

    return cumplidos == len(resultados)


def firma(resultados):
    """Extrae los resultados que deben repetirse entre ejecuciones."""

    return [
        (
            resultado["id"],
            resultado["estado"],
            tuple(resultado["motivos"]),
        )
        for resultado in resultados
    ]


if __name__ == "__main__":

    destino = "interfaz"

    if "--destino" in sys.argv:
        indice = sys.argv.index("--destino")

        if indice + 1 >= len(sys.argv):
            print("Error: debes indicar interfaz o api.")
            sys.exit(1)

        destino = sys.argv[indice + 1]

    if destino not in DESTINOS:
        print("Destino inválido. Usa interfaz o api.")
        sys.exit(1)

    primera = correr(destino)
    todo_bien = imprimir(primera)

    if "--dos-veces" in sys.argv:
        segunda = correr(destino)
        igual = firma(primera) == firma(segunda)

        print(
            "\nSegunda corrida: "
            + (
                "mismos resultados"
                if igual
                else "RESULTADOS DISTINTOS"
            )
        )

        todo_bien = todo_bien and igual

    sys.exit(0 if todo_bien else 1)
