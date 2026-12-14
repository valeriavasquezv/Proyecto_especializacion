
"""Ejecutor de la matriz de pruebas de PymeCopilot AI."""

import sys
import time
import hashlib
import json

from datetime import date
from pathlib import Path
from unittest.mock import Mock

from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage

from servicio.main import app
from matriz_pruebas import MATRIZ

def normalizar_matriz(matriz):
    """Prepara la matriz para generar una huella estable."""
    resultado = []

    for escenario in matriz:
        copia = {
            clave: valor
            for clave, valor in escenario.items()
            if clave != "funcion"
        }

        if "funcion" in escenario:
            copia["funcion"] = escenario["funcion"].name

        resultado.append(copia)

    return resultado

def huella(matriz):
    """Calcula la huella SHA-256 de la matriz."""
    contenido = json.dumps(
        normalizar_matriz(matriz),
        sort_keys=True,
        ensure_ascii=True,
    )

    return hashlib.sha256(
        contenido.encode("utf-8")
    ).hexdigest()[:12]


def motivos_de_falla(esperado, respuesta):
    """Compara estado, contenido obligatorio, contenido prohibido y fuentes."""
    motivos = []

    if respuesta.status_code != esperado["estado"]:
        motivos.append(
            f"estado {respuesta.status_code}, "
            f"se esperaba {esperado['estado']}"
        )

    for texto in esperado.get("contiene", []):
        if texto not in respuesta.text:
            motivos.append(f"falta {texto!r}")

    for texto in esperado.get("no_contiene", []):
        if texto in respuesta.text:
            motivos.append(f"no debia aparecer {texto!r}")

    if "fuentes" in esperado:
        try:
            datos = respuesta.json()
            fuentes = datos.get("fuentes", [])
        except (ValueError, AttributeError):
            fuentes = []

        if fuentes != esperado["fuentes"]:
            motivos.append(
                f"fuentes {fuentes}, se esperaba {esperado['fuentes']}"
            )

    return motivos


def ejecutar_funcion(escenario):
    """Ejecuta directamente una herramienta financiera."""
    resultado = escenario["funcion"].invoke(
        escenario["argumentos"]
    )

    motivos = []

    for texto in escenario["esperado"].get("contiene", []):
        if texto.lower() not in resultado.lower():
            motivos.append(f"falta {texto!r}")

    return resultado, motivos

def ejecutar_http(cliente, escenario):
    """Ejecuta una petición HTTP con JSON o parámetros de consulta."""
    peticion = escenario["peticion"]

    respuesta = cliente.request(
        method=peticion["metodo"],
        url=peticion["ruta"],
        json=peticion.get("json"),
        params=peticion.get("parametros"),
    )

    return respuesta, motivos_de_falla(
        escenario["esperado"],
        respuesta,
    )

def ejecutar_sesion(escenario):
    """Comprueba la reutilización del identificador de sesión."""
    from servicio.logica import consultar_agente

    session_id = escenario["argumentos"]["session_id"]
    llamadas = []

    ejecutor = Mock()

    def respuesta_controlada(entrada, config):
        llamadas.append(
            config["configurable"]["thread_id"]
        )
        return {
            "messages": [
                AIMessage(content="Respuesta de prueba")
            ]
        }

    ejecutor.invoke.side_effect = respuesta_controlada

    consultar_agente(
        ejecutor, session_id, "Primera consulta"
    )
    consultar_agente(
        ejecutor, session_id, "Segunda consulta"
    )

    motivos = []

    if llamadas != [session_id, session_id]:
        motivos.append(
            "no se reutilizó el mismo identificador de sesión"
        )

    for texto in escenario["esperado"].get("contiene", []):
        if texto not in str(llamadas):
            motivos.append(f"falta {texto!r}")

    return str(llamadas), motivos

def ejecutar_decision(cliente, escenario, aprobar):
    """Simula la respuesta del agente al reanudar una decisión."""
    agente = Mock()

    if aprobar:
        agente.invoke.return_value = {
            "messages": [
                AIMessage(content="resultado de prueba")
            ]
        }
    else:
        agente.invoke.return_value = {}

    app.state.ejecutor = agente

    return ejecutar_http(cliente, escenario)


def ejecutar(
    cliente,
    matriz,
    cliente_api_docker=None,
    cliente_interfaz=None,
):
    """Ejecuta todos los escenarios de la matriz."""
    resultados = []

    for escenario in matriz:
        inicio = time.perf_counter()
        operacion = escenario.get("operacion", "http")

        try:
            if operacion == "funcion":
                respuesta, motivos = ejecutar_funcion(escenario)
                estado = "ok"

            elif operacion == "sesion":
                respuesta, motivos = ejecutar_sesion(escenario)
                estado = "ok"

            elif operacion == "rechazo":
                respuesta, motivos = ejecutar_decision(
                    cliente, escenario, False
                )
                estado = respuesta.status_code

            elif operacion == "aprobacion":
                respuesta, motivos = ejecutar_decision(
                    cliente, escenario, True
                )
                estado = respuesta.status_code

            elif operacion == "docker":
                if cliente_api_docker is None:
                    raise ValueError("No se configuró la URL de la API Docker.")

                respuesta, motivos = ejecutar_http(
                    cliente_api_docker, escenario
                )
                estado = respuesta.status_code

            elif operacion == "interfaz":
                if cliente_interfaz is None:
                    raise ValueError("No se configuró la URL de la interfaz Docker.")

                respuesta, motivos = ejecutar_http(
                    cliente_interfaz, escenario
                )
                estado = respuesta.status_code

            else:
                respuesta, motivos = ejecutar_http(cliente, escenario)
                estado = respuesta.status_code

        except Exception as error:
            respuesta = ""
            estado = 0
            motivos = [
                f"error {type(error).__name__}: {error}"
            ]

        milisegundos = round(
            (time.perf_counter() - inicio) * 1000
        )

        resultados.append({
        "id": escenario["id"],
        "tipo": escenario["tipo"],
        "peticion": escenario["peticion"],
        "estado": estado,
        "ms": milisegundos,
        "resultado": "PASA" if not motivos else "FALLA",
        "motivos": motivos,
        "hallazgo": escenario.get("hallazgo"),
    })

    return resultados

def resumen(resultados):
    """Cuenta escenarios aprobados."""
    pasan = sum(
        resultado["resultado"] == "PASA"
        for resultado in resultados
    )

    return pasan, len(resultados)

def imprimir(resultados):
    """Muestra los resultados."""
    for resultado in resultados:
        print(
            f"{resultado['resultado']:5} "
            f"{resultado['id']} "
            f"{resultado['tipo']:8} "
            f"{str(resultado['estado']):5} "
            f"{resultado['ms']:4} ms"
        )

        for motivo in resultado["motivos"]:
            print(f"      -> {motivo}")

    pasan, total = resumen(resultados)
    print(f"\nEscenarios: {pasan} de {total} cumplidos")

def validar_hallazgos(matriz):
    """Comprueba la clasificación de hallazgos."""
    errores = []

    for escenario in matriz:
        hallazgo = escenario.get("hallazgo")

        if hallazgo is None:
            continue

        if hallazgo.get("clasificacion") not in {
            "defecto", "expectativa", "limitacion", "entorno"
        }:
            errores.append(
                f"{escenario['id']}: clasificación inválida"
            )

        decision = hallazgo.get("decision")

        if not isinstance(decision, str) or not decision.strip():
            errores.append(
                f"{escenario['id']}: falta decisión"
            )

    return errores


def escribir_registro(resultados, matriz, ruta):
    """Genera el registro Markdown de las pruebas."""
    pasan, total = resumen(resultados)

    por_id = {
        escenario["id"]: escenario
        for escenario in matriz
    }

    lineas = [
        "# Matriz de Pruebas - PymeCopilot AI",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Huella de la matriz: {huella(matriz)}",
        f"Escenarios: {pasan} de {total} cumplidos",
        "",
        "| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Estado real | Resultado | Hallazgo |",
        "|---|---|---|---|---|---|---|---|---|",
    ]

    for resultado in resultados:
        escenario = por_id[resultado["id"]]
        esperado = escenario["esperado"]

        peticion = escenario["peticion"]
        texto_peticion = (
            f"{peticion['metodo']} {peticion['ruta']} "
            f"{json.dumps(peticion.get('json', peticion.get('parametros', {})), ensure_ascii=False)}"
        )

        texto_esperado = (
            f"{esperado['estado']}: "
            + ", ".join(esperado.get("contiene", []))
        )

        hallazgo = escenario.get("hallazgo")

        if hallazgo:
            texto_hallazgo = (
                f"{hallazgo['clasificacion']}: "
                f"{hallazgo['decision']}"
            )
        else:
            texto_hallazgo = "; ".join(resultado["motivos"])

        lineas.append(
            f"| {resultado['id']} "
            f"| {resultado['tipo']} "
            f"| {escenario['escenario']} "
            f"| `{texto_peticion}` "
            f"| {texto_esperado} "
            f"| {', '.join(escenario.get('cubre', []))} "
            f"| {resultado['estado']} "
            f"| {resultado['resultado']} "
            f"| {texto_hallazgo} |"
        )

    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(
        "\n".join(lineas) + "\n",
        encoding="utf-8",
    )


def valor(argumentos, opcion):
    """Obtiene el valor de una opción de consola."""
    if opcion not in argumentos:
        return None

    indice = argumentos.index(opcion)

    if indice + 1 >= len(argumentos):
        raise ValueError(
            f"Falta el valor de {opcion}"
        )

    return argumentos[indice + 1]



def main():
    """Ejecuta la matriz en memoria y contra los servicios Docker."""
    errores = validar_hallazgos(MATRIZ)

    if errores:
        for error in errores:
            print(error)
        return 2

    try:
        import httpx

        with TestClient(app) as cliente:
            with httpx.Client(
                base_url="http://localhost:8000",
                timeout=10,
            ) as cliente_api_docker:
                with httpx.Client(
                    base_url="http://localhost:8080",
                    timeout=10,
                ) as cliente_interfaz:

                    resultados = ejecutar(
                        cliente,
                        MATRIZ,
                        cliente_api_docker,
                        cliente_interfaz,
                    )

        imprimir(resultados)

        ruta = Path("docs") / "matriz_pruebas.md"
        escribir_registro(resultados, MATRIZ, ruta)

        print(f"\nRegistro escrito en: {ruta}")
        print(f"Huella: {huella(MATRIZ)}")

        pasan, total = resumen(resultados)
        return 0 if pasan == total else 1

    except Exception as error:
        print(f"Error al ejecutar la matriz: {error}")
        return 2


if __name__ == "__main__":
    sys.exit(main())