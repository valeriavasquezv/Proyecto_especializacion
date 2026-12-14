
import sys
import time
import hashlib
import json

from datetime import date
from pathlib import Path

from fastapi.testclient import TestClient

from servicio.main import app
from matriz_pruebas import MATRIZ

CLASIFICACIONES = (
    "defecto",
    "expectativa",
    "limitacion",
    "entorno",
)

def motivos_de_falla(esperado, respuesta):
    """Compara la respuesta real con el resultado esperado."""
    motivos = []

    if respuesta.status_code != esperado["estado"]:
        motivos.append(
            f"estado {respuesta.status_code}, "
            f"se esperaba {esperado['estado']}"
        )

    for texto in esperado.get("contiene", []):
        if texto not in respuesta.text:
            motivos.append(f"falta {texto!r}")

    return motivos

def ejecutar(cliente, matriz):
    """Ejecuta todos los escenarios de la matriz."""
    resultados = []

    for escenario in matriz:
        peticion = escenario["peticion"]
        inicio = time.perf_counter()

        try:
            respuesta = cliente.request(
                peticion["metodo"],
                peticion["ruta"],
                json=peticion.get("json"),
            )
            motivos = motivos_de_falla(
                escenario["esperado"], respuesta
            )
            estado = respuesta.status_code

        except Exception as error:
            motivos = [f"sin respuesta: {type(error).__name__}"]
            estado = 0

        milisegundos = round(
            (time.perf_counter() - inicio) * 1000
        )

        resultados.append({
            "id": escenario["id"],
            "tipo": escenario["tipo"],
            "estado": estado,
            "ms": milisegundos,
            "resultado": "PASA" if not motivos else "FALLA",
            "motivos": motivos,
        })
    return resultados

def imprimir(resultados):
    """Muestra los resultados de la matriz."""
    for resultado in resultados:
        print(
            f"{resultado['resultado']:5} "
            f"{resultado['id']} "
            f"{resultado['tipo']:8} "
            f"{resultado['estado']:3} "
            f"{resultado['ms']:4} ms"
        )

        for motivo in resultado["motivos"]:
            print(f"      -> {motivo}")

    pasan = sum(
        r["resultado"] == "PASA" for r in resultados
    )
    total = len(resultados)

    print(f"\nEscenarios: {pasan} de {total} cumplidos")

def huella(matriz):
    """Identifica la matriz mediante una huella SHA-256."""
    contenido = json.dumps(
        matriz,
        sort_keys=True,
        ensure_ascii=True
    )

    return hashlib.sha256(
        contenido.encode("utf-8")
    ).hexdigest()[:12]


def resumen(resultados):
    """Devuelve la cantidad de escenarios aprobados y el total."""
    pasan = sum(
        1 for resultado in resultados
        if resultado["resultado"] == "PASA"
    )

    return pasan, len(resultados)

def validar_hallazgos(matriz):
    """Comprueba que los hallazgos estén correctamente clasificados."""

    errores = []

    for escenario in matriz:
        hallazgo = escenario.get("hallazgo")

        if hallazgo is None:
            continue

        clasificacion = hallazgo.get("clasificacion")
        decision = hallazgo.get("decision")

        if clasificacion not in CLASIFICACIONES:
            errores.append(
                f"{escenario['id']}: clasificación no válida: "
                f"{clasificacion}"
            )

        if not isinstance(decision, str) or not decision.strip():
            errores.append(
                f"{escenario['id']}: falta la decisión del hallazgo"
            )

    return errores

def abrir_cliente(url=None):
    """Abre un cliente en memoria o una conexión HTTP real."""

    if url:
        import httpx

        return httpx.Client(
            base_url=url,
            timeout=10
        )

    return TestClient(app)

def valor(argumentos, opcion, por_omision=None):
    """Obtiene el valor de una opción de la línea de comandos."""

    if opcion in argumentos:
        return argumentos[argumentos.index(opcion) + 1]

    return por_omision

def describir_peticion(peticion):
    """Convierte una petición en texto para el registro."""
    cuerpo = ""

    if "json" in peticion:
        cuerpo = " " + json.dumps(
            peticion["json"],
            ensure_ascii=False
        )

    texto = (
        f"{peticion['metodo']} "
        f"{peticion['ruta']}{cuerpo}"
    )

    return texto if len(texto) <= 100 else texto[:97] + "..."


def describir_esperado(esperado):
    """Resume el resultado que se espera de una prueba."""
    partes = [f"HTTP {esperado['estado']}"]

    for texto in esperado.get("contiene", []):
        partes.append(f"contiene {texto!r}")

    return "; ".join(partes)

def escribir_registro(resultados, matriz, ruta):
    """Genera un archivo Markdown con los resultados de las pruebas."""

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
        "| ID | Tipo | Escenario | Petición | Esperado | "
        "Resultado | Hallazgo |",
        "|---|---|---|---|---|---|---|",
    ]

    for resultado in resultados:
        escenario = por_id[resultado["id"]]

        hallazgo = resultado.get("hallazgo")

        if hallazgo:
            texto_hallazgo = (
                f"{hallazgo['clasificacion']}: "
                f"{hallazgo['decision']}"
            )
        elif resultado["motivos"]:
            texto_hallazgo = "; ".join(resultado["motivos"])
        else:
            texto_hallazgo = ""

        lineas.append(
            f"| {resultado['id']} "
            f"| {resultado['tipo']} "
            f"| {escenario['escenario']} "
            f"| `{describir_peticion(escenario['peticion'])}` "
            f"| {describir_esperado(escenario['esperado'])} "
            f"| {resultado['resultado']} "
            f"| {texto_hallazgo} |"
        )

    ruta.parent.mkdir(parents=True, exist_ok=True)

    ruta.write_text(
        "\n".join(lineas) + "\n",
        encoding="utf-8"
    )

def main():
    """Ejecuta la matriz en memoria o contra un servicio real."""

    errores = validar_hallazgos(MATRIZ)

    if errores:
        print("ERROR: hay hallazgos incorrectos en la matriz:")

        for error in errores:
            print(f" - {error}")

        return 2

    url = valor(sys.argv[1:], "--url")
    """Ejecuta la matriz en memoria o contra un servicio real."""

    url = valor(sys.argv[1:], "--url")

    with abrir_cliente(url) as cliente:
        resultados = ejecutar(cliente, MATRIZ)

    imprimir(resultados)

    pasan, total = resumen(resultados)

    ruta = Path("docs") / "matriz_pruebas.md"

    escribir_registro(resultados, MATRIZ, ruta)

    print(f"\nRegistro escrito en: {ruta}")
    print(f"Huella de la matriz: {huella(MATRIZ)}")

    return 0 if pasan == total else 1


if __name__ == "__main__":
    sys.exit(main())