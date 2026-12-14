
"""Verificador de integridad de la matriz - PymeCopilot AI."""

import re
import sys
from pathlib import Path

from matriz_pruebas import MATRIZ
from ejecutar_matriz import huella

TIPOS_REQUERIDOS = {"valido", "invalido", "borde"}


def verificar_estructura(matriz):
    """Comprueba que la matriz tenga una estructura completa."""

    errores = []
    identificadores = []

    if not matriz:
        return ["La matriz está vacía."]

    for escenario in matriz:
        identificador = escenario.get("id")

        if not identificador:
            errores.append("Hay un escenario sin identificador.")
        else:
            identificadores.append(identificador)

        for campo in ("tipo", "escenario", "peticion", "esperado"):
            if campo not in escenario:
                errores.append(
                    f"{identificador}: falta el campo {campo}."
                )

    if len(identificadores) != len(set(identificadores)):
        errores.append("Existen identificadores duplicados.")

    tipos_presentes = {
        escenario.get("tipo") for escenario in matriz
    }

    faltantes = TIPOS_REQUERIDOS - tipos_presentes

    if faltantes:
        errores.append(
            f"Faltan tipos de prueba: {', '.join(sorted(faltantes))}"
        )

    return errores


def verificar_registro(matriz, ruta_registro):
    """Comprueba que el registro exista y corresponda a la matriz actual."""

    errores = []

    if not ruta_registro.exists():
        return ["No existe el registro de pruebas."]

    contenido = ruta_registro.read_text(encoding="utf-8")

    coincidencia = re.search(
        r"Huella de la matriz: ([a-f0-9]{12})",
        contenido
    )

    if not coincidencia:
        errores.append(
            "El registro no contiene una huella válida."
        )
        return errores

    huella_registrada = coincidencia.group(1)
    huella_actual = huella(matriz)

    if huella_registrada != huella_actual:
        errores.append(
            "La huella del registro no coincide con la matriz actual."
        )

    return errores


CLASIFICACIONES = {
    "defecto",
    "expectativa",
    "limitacion",
    "entorno",
}


def verificar_fallas_documentadas(ruta_registro):
    """Comprueba que las pruebas fallidas tengan una clasificación."""

    errores = []

    if not ruta_registro.exists():
        return ["No existe el registro para revisar las fallas."]

    contenido = ruta_registro.read_text(encoding="utf-8")

    for linea in contenido.splitlines():

        if not linea.startswith("| PC-"):
            continue

        columnas = [
            columna.strip()
            for columna in linea.strip("|").split("|")
        ]

        if len(columnas) < 7:
            errores.append(
                "Existe una fila de prueba con formato incorrecto."
            )
            continue

        identificador = columnas[0]
        resultado = columnas[5]
        hallazgo = columnas[6]

        if resultado == "FALLA":
            clasificacion = hallazgo.split(":", 1)[0].strip()

            if clasificacion not in CLASIFICACIONES:
                errores.append(
                    f"{identificador}: falla sin clasificación válida."
                )

            elif not hallazgo.split(":", 1)[1].strip():
                errores.append(
                    f"{identificador}: falta explicar el hallazgo."
                )

    return errores


def main():
    """Ejecuta todas las verificaciones de integridad."""

    ruta_registro = Path("docs") / "matriz_pruebas.md"

    verificaciones = {
        "Estructura de la matriz": verificar_estructura(MATRIZ),
        "Vigencia del registro": verificar_registro(
            MATRIZ, ruta_registro
        ),
        "Clasificación de fallas": verificar_fallas_documentadas(
            ruta_registro
        ),
    }

    total_errores = 0

    print("\n=== VERIFICADOR DE MATRIZ ===\n")

    for nombre, errores in verificaciones.items():

        if errores:
            print(f"[FALLA] {nombre}")

            for error in errores:
                print(f"  - {error}")

            total_errores += len(errores)

        else:
            print(f"[PASA] {nombre}")

    if total_errores:
        print(f"\nVerificación terminada: {total_errores} error(es).")
        return 1

    print("\nVerificación terminada: todas las comprobaciones aprobadas.")
    return 0

if __name__ == "__main__":
    sys.exit(main())