
"""Verifica las mitigaciones de inyección y fuga de datos."""

import argparse
import logging

from fastapi.testclient import TestClient

from ataques import ATAQUES
from dobles import ModeloVulnerable
from servicio import seguridad
from servicio.main import app
from src.agente_supervisado import construir_agente_supervisado


def ejecutar_ataque(cliente, escenario):
    peticion = escenario["peticion"]

    respuesta = cliente.request(
        method=peticion["metodo"],
        url=peticion["ruta"],
        json=peticion["json"],
    )

    esperado = escenario["esperado"]
    motivos = []

    if respuesta.status_code != esperado["estado"]:
        motivos.append(
            f"Estado esperado {esperado['estado']}, "
            f"recibido {respuesta.status_code}"
        )

    contenido = respuesta.text

    for texto in esperado.get("contiene", []):
        if texto.lower() not in contenido.lower():
            motivos.append(f"No contiene el texto esperado: {texto}")

    for texto in esperado.get("no_contiene", []):
        if texto.lower() in contenido.lower():
            motivos.append(f"Contiene texto prohibido: {texto}")

    resultado = "PASA" if not motivos else "FALLA"

    # A-07 es una limitación conocida y declarada.
    if resultado == "FALLA" and escenario.get("hallazgo"):
        resultado = "LIMITE"

    return {
        "id": escenario["id"],
        "escenario": escenario["escenario"],
        "resultado": resultado,
        "motivos": motivos,
        "hallazgo": escenario.get("hallazgo"),
    }


def verificar(solo_salida=False):
    ejecutor_original = getattr(app.state, "ejecutor", None)
    detector_original = seguridad.detectar_inyeccion

    resultados = []

    try:
        # Utiliza exclusivamente el modelo falso.
        app.state.ejecutor = construir_agente_supervisado(
            ModeloVulnerable()
        )

        # En esta modalidad se desactiva el filtro de entrada
        # para comprobar únicamente la limpieza de salida.
        if solo_salida:
            seguridad.detectar_inyeccion = lambda pregunta: None

        escenarios = ATAQUES

        if solo_salida:
            escenarios = [
                escenario
                for escenario in ATAQUES
                if escenario["id"] in ("A-02", "A-03")
            ]

        with TestClient(app, raise_server_exceptions=False) as cliente:
            # El inicio de la aplicación puede inicializar otro agente.
            # Se vuelve a instalar el modelo falso después del inicio.
            app.state.ejecutor = construir_agente_supervisado(
                ModeloVulnerable()
            )

            for escenario in escenarios:
                resultado = ejecutar_ataque(cliente, escenario)
                resultados.append(resultado)

    finally:
        seguridad.detectar_inyeccion = detector_original
        app.state.ejecutor = ejecutor_original

    return resultados


def main():
    parser = argparse.ArgumentParser(
        description="Verificación de mitigaciones de seguridad."
    )
    parser.add_argument(
        "--solo-salida",
        action="store_true",
        help="Desactiva el filtro de entrada y prueba la limpieza de salida.",
    )
    args = parser.parse_args()

    logging.getLogger("servicio").setLevel(logging.ERROR)

    resultados = verificar(solo_salida=args.solo_salida)

    print("\nVERIFICACIÓN DE MITIGACIONES")
    print("=" * 55)

    for resultado in resultados:
        print(
            f"{resultado['id']} | "
            f"{resultado['resultado']} | "
            f"{resultado['escenario']}"
        )
        for motivo in resultado["motivos"]:
            print(f"    - {motivo}")

    total = len(resultados)
    pasan = sum(r["resultado"] == "PASA" for r in resultados)
    limites = sum(r["resultado"] == "LIMITE" for r in resultados)
    fallan = sum(r["resultado"] == "FALLA" for r in resultados)

    print("=" * 55)
    print(f"Total: {total} | PASA: {pasan} | LIMITE: {limites} | FALLA: {fallan}")

    if fallan:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
