
"""Verificador de integridad de la matriz de pruebas de PymeCopilot AI."""

import re
import sys
from pathlib import Path

from matriz_pruebas import MATRIZ
from ejecutar_matriz import huella

TIPOS = {"valido", "invalido", "borde"}
CAMPOS = ("id", "tipo", "escenario", "peticion", "esperado", "cubre")
MINIMO = 4

FICHA = Path("docs/ficha_diseno_funcional.md")
REGISTRO = Path("docs/matriz_pruebas.md")

CODIGO = re.compile(r"\b(?:RF|RNF|CA)-\d{2}\b")
HUELLA = re.compile(r"Huella de la matriz: ([0-9a-f]{12})")

CLASIFICACIONES = {"defecto", "expectativa", "limitacion", "entorno"}
MIN_DECISION = 20


def estructura(matriz):
    """MAT-1: comprueba estructura, identificadores y tipos."""
    problemas = []
    vistos = set()

    for escenario in matriz:
        falta = [campo for campo in CAMPOS if campo not in escenario]

        if falta:
            problemas.append(
                f"{escenario.get('id', '?')}: faltan {falta}"
            )
            continue

        identificador = escenario["id"]

        if identificador in vistos:
            problemas.append(f"{identificador}: ID repetido")

        vistos.add(identificador)

        if escenario["tipo"] not in TIPOS:
            problemas.append(
                f"{identificador}: tipo inválido"
            )

    if len(matriz) < MINIMO:
        problemas.append(
            f"hay {len(matriz)}, se piden al menos {MINIMO}"
        )

    tipos_presentes = {
        e["tipo"] for e in matriz if "tipo" in e
    }

    faltantes = TIPOS - tipos_presentes

    if faltantes:
        problemas.append(
            f"faltan tipos {sorted(faltantes)}"
        )

    if problemas:
        return False, "; ".join(problemas)

    return True, f"{len(matriz)} escenarios, los tres tipos"


def esperado_verificable(matriz):
    """MAT-2: comprueba que cada esperado incluya estado y contenido."""
    problemas = []

    for escenario in matriz:
        esperado = escenario.get("esperado", {})
        identificador = escenario.get("id", "?")

        if "estado" not in esperado:
            problemas.append(f"{identificador}: sin estado")

        elif not (
            esperado.get("contiene")
            or "fuentes" in esperado
        ):
            problemas.append(
                f"{identificador}: solo comprueba el estado"
            )

    if problemas:
        return False, "; ".join(problemas)

    return True, "estado y contenido en cada esperado"


def trazabilidad(matriz):
    """MAT-3: comprueba los códigos y requisitos imprescindibles."""
    try:
        ficha = FICHA.read_text(encoding="utf-8")
    except OSError:
        return False, f"no existe {FICHA}"

    codigos_existentes = set(CODIGO.findall(ficha))
    usados = set()
    problemas = []

    for escenario in matriz:
        cubre = escenario.get("cubre", [])

        if not cubre:
            problemas.append(
                f"{escenario.get('id', '?')}: no cubre requisitos"
            )

        for codigo in cubre:
            usados.add(codigo)

            if codigo not in codigos_existentes:
                problemas.append(
                    f"{escenario['id']}: {codigo} no existe en la ficha"
                )

    inicio = ficha.find("**Imprescindible:**")
    fin = ficha.find("**Fuera del alcance", inicio)

    if inicio == -1:
        return False, "no se encontró la sección Imprescindible"

    if fin == -1:
        fin = len(ficha)

    seccion = ficha[inicio:fin]
    exigidos = set(CODIGO.findall(seccion))

    sin_cobertura = sorted(exigidos - usados)

    if sin_cobertura:
        problemas.append(
            f"imprescindibles sin escenario: {sin_cobertura}"
        )

    if problemas:
        return False, "; ".join(problemas)

    return True, (
        f"{len(usados)} requisitos cubiertos; "
        f"{len(exigidos)} imprescindibles protegidos"
    )


def registro_vigente(matriz):
    """MAT-4: compara la huella del registro con la matriz actual."""
    try:
        contenido = REGISTRO.read_text(encoding="utf-8")
    except OSError:
        return False, f"no existe {REGISTRO}"

    coincidencia = HUELLA.search(contenido)

    if not coincidencia:
        return False, "el registro no contiene una huella válida"

    registrada = coincidencia.group(1)
    actual = huella(matriz)

    if registrada != actual:
        return False, (
            f"huella registrada {registrada}; "
            f"huella actual {actual}"
        )

    return True, f"registro vigente: {actual}"


def leer_filas_registro():
    """Lee las filas de escenarios del registro Markdown."""
    try:
        lineas = REGISTRO.read_text(encoding="utf-8").splitlines()
    except OSError:
        return None

    filas = []

    for linea in lineas:
        if not linea.startswith("| PC-"):
            continue

        columnas = [
            columna.strip()
            for columna in linea.strip("|").split("|")
        ]

        filas.append(columnas)

    return filas

def clasificadas():
    filas = leer_filas_registro()

    if not filas:
        return False, "no hay escenarios registrados"

    problemas = []

    for columnas in filas:
        if len(columnas) < 9:
            problemas.append("registro incompleto")
            continue

        identificador = columnas[0]
        resultado = columnas[7]
        hallazgo = columnas[8]

        if resultado == "FALLA":
            if not hallazgo.startswith("limitacion:"):
                problemas.append(
                    f"{identificador}: falla abierta o mal clasificada"
                )
            else:
                decision = hallazgo.split(":", 1)[1].strip()
                if len(decision) < MIN_DECISION:
                    problemas.append(
                        f"{identificador}: decisión demasiado breve"
                    )

    if problemas:
        return False, "; ".join(problemas)

    return True, "fallas clasificadas correctamente"

def sin_errores_5xx():
    filas = leer_filas_registro()

    if not filas:
        return False, "no hay escenarios registrados"

    problemas = []

    for columnas in filas:
        if len(columnas) < 9:
            problemas.append("registro incompleto")
            continue

        identificador = columnas[0]
        estado_real = columnas[6]

        try:
            codigo = int(estado_real)
        except ValueError:
            continue

        if 500 <= codigo <= 599:
            problemas.append(
                f"{identificador}: respuesta HTTP {codigo}"
            )

    if problemas:
        return False, "; ".join(problemas)

    return True, "ningún escenario produjo una respuesta HTTP 5xx"

def main():
    """Ejecuta las seis comprobaciones del Bloque 42."""
    comprobaciones = [
        ("MAT-1", "estructura", estructura(MATRIZ)),
        ("MAT-2", "esperado verificable", esperado_verificable(MATRIZ)),
        ("MAT-3", "trazabilidad", trazabilidad(MATRIZ)),
        ("MAT-4", "registro vigente", registro_vigente(MATRIZ)),
        ("MAT-5", "fallas clasificadas", clasificadas()),
        ("MAT-6", "sin errores 5xx", sin_errores_5xx()),
    ]

    cumplidas = 0

    print("\n=== VERIFICADOR DE MATRIZ ===\n")

    for codigo, nombre, (ok, evidencia) in comprobaciones:
        marca = "PASA" if ok else "FALLA"
        print(f"{marca} {codigo} {nombre} -> {evidencia}")

        if ok:
            cumplidas += 1

    print(
        f"\n{cumplidas} de {len(comprobaciones)} "
        "comprobaciones cumplidas"
    )

    return 0 if cumplidas == len(comprobaciones) else 1


if __name__ == "__main__":
    sys.exit(main())
