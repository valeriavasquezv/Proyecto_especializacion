"""Genera docs/registro_ejecucion.md con evidencia de ejecución."""

import datetime
import json
import platform
import re
import subprocess
import sys
from pathlib import Path

import httpx2
import ejecutar_escenarios as ee

from buscar_secretos import ASIGNACION, CLAVE_GOOGLE
from escenarios import ESCENARIOS


REGISTRO = Path("docs/registro_ejecucion.md")
BITACORA = Path("docs/bitacora_ajustes.md")

INICIO = "<!-- AUTO:INICIO -->"
FIN = "<!-- AUTO:FIN -->"


# Declaración de los componentes de PymeCopilot AI.
COMPONENTES = [
    ("Interfaz web", "real", "Contenedor Docker de la interfaz"),
    ("API", "real", "FastAPI ejecutada en Docker"),
    ("Recuperación RAG", "real", "Recuperación documental con Chroma"),
    ("Modelo IA", "simulado", "MODELO_SIMULADO=true; no utiliza Gemini real"),
    ("Contenedores", "real", "Docker Compose"),
]


PARTE_MANUAL = """## Qué se observó

[COMPLETAR] Describe lo que observaste durante la ejecución.

## Qué no se probó

[COMPLETAR] Indica qué aspectos no demuestra esta ejecución.

## Siguiente paso

[COMPLETAR] Escribe una acción concreta para la próxima iteración.
"""


def comando(*args):
    """Ejecuta un comando y devuelve su código y salida."""
    try:
        resultado = subprocess.run(
            args,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=180,
        )
        return (
            resultado.returncode,
            (resultado.stdout + resultado.stderr).strip(),
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return 1, str(error)


def commit_del_codigo():
    """Obtiene el commit y el estado de los cambios."""
    codigo, hash_corto = comando(
        "git", "rev-parse", "--short", "HEAD"
    )

    if codigo != 0:
        return "sin repositorio git"

    _, cambios = comando(
        "git",
        "status",
        "--porcelain",
        "--",
        ".",
        f":!{REGISTRO.as_posix()}",
    )

    estado = (
        "con cambios sin confirmar"
        if cambios
        else "sin cambios"
    )

    return f"{hash_corto} ({estado})"


def imagenes():
    """Obtiene las imágenes y estados de Docker Compose."""
    codigo, texto = comando(
        "docker", "compose", "ps", "--format", "json"
    )

    if codigo != 0 or not texto:
        return "No se pudo consultar Docker Compose"

    try:
        try:
            filas = json.loads(texto)
            if isinstance(filas, dict):
                filas = [filas]
        except json.JSONDecodeError:
            filas = [
                json.loads(linea)
                for linea in texto.splitlines()
                if linea.strip()
            ]

        return ", ".join(
            f"{fila.get('Service', fila.get('Name', 'servicio'))}: "
            f"{fila.get('Image', 'sin imagen')} "
            f"({fila.get('Health') or fila.get('State', 'sin estado')})"
            for fila in filas
        )

    except (ValueError, TypeError):
        return "No se pudo interpretar la salida de Docker Compose"


def pruebas():
    """Ejecuta pytest y obtiene sus resultados."""
    _, texto = comando(
        sys.executable, "-m", "pytest", "-q"
    )

    pasan = re.search(r"(\d+)\s+passed", texto)
    fallan = re.search(r"(\d+)\s+failed", texto)
    errores = re.search(r"(\d+)\s+error", texto)

    return (
        int(pasan.group(1)) if pasan else 0,
        int(fallan.group(1)) if fallan else 0,
        int(errores.group(1)) if errores else 0,
    )


def iteraciones():
    """Cuenta las iteraciones y las decisiones conservadas."""
    if not BITACORA.exists():
        return 0, 0

    filas = [
        linea
        for linea in BITACORA.read_text(
            encoding="utf-8"
        ).splitlines()
        if re.match(r"^\|\s*\d+\s*\|", linea)
    ]

    conservadas = sum(
        1
        for linea in filas
        if re.search(r"\|\s*conservar\s*\|", linea, re.I)
    )

    return len(filas), conservadas


def zona_automatica():
    """Construye la zona automática del registro."""
    resultados = ee.correr("interfaz")

    cumplidos = sum(
        1 for resultado in resultados
        if not resultado["motivos"]
    )

    pasan, fallan, errores = pruebas()
    hechas, conservadas = iteraciones()

    ahora = datetime.datetime.now(
        datetime.timezone.utc
    )

    lineas = [
        "## Ejecución",
        "",
        "| Campo | Valor |",
        "|---|---|",
        f"| Fecha (UTC) | {ahora:%Y-%m-%d %H:%M:%S} |",
        f"| Commit del código | {commit_del_codigo()} |",
        f"| Python | {platform.python_version()} |",
        f"| Imágenes Docker | {imagenes()} |",
        "",
        "## Componentes",
        "",
        "| Componente | Modo | Detalle |",
        "|---|---|---|",
    ]

    lineas += [
        f"| {nombre} | {modo} | {detalle} |"
        for nombre, modo, detalle in COMPONENTES
    ]

    lineas += [
        "",
        "## Resultados",
        "",
        f"- Escenarios: {cumplidos} de {len(resultados)} "
        "(por la interfaz).",
        f"- Pruebas automáticas: {pasan} pasan, "
        f"{fallan} fallan, {errores} errores.",
        f"- Ajustes: {hechas} iteraciones, "
        f"{conservadas} conservadas "
        "(ver docs/bitacora_ajustes.md).",
        "",
        "| Escenario | Categoría | Resultado |",
        "|---|---|---|",
    ]

    for resultado in resultados:
        veredicto = (
            "pasa"
            if not resultado["motivos"]
            else "; ".join(resultado["motivos"])
        )

        lineas.append(
            f"| {resultado['id']} | "
            f"{resultado['categoria']} | {veredicto} |"
        )

    return "\n".join(lineas)


def con_forma_de_secreto(texto):
    """Comprueba si el registro contiene posibles secretos."""
    return bool(
        CLAVE_GOOGLE.search(texto)
        or ASIGNACION.search(texto)
    )


def armar(zona, previo):
    """Reemplaza únicamente la zona automática."""
    if INICIO in previo and FIN in previo:
        antes, _, resto = previo.partition(INICIO)
        _, _, despues = resto.partition(FIN)

        return (
            f"{antes}{INICIO}\n"
            f"{zona}\n"
            f"{FIN}{despues}"
        )

    return (
        "# Registro de ejecución\n\n"
        f"{INICIO}\n"
        f"{zona}\n"
        f"{FIN}\n\n"
        f"{PARTE_MANUAL}"
    )


def main():
    """Valida la solución y genera el registro."""
    try:
        respuesta = httpx2.get(
            ee.DESTINOS["interfaz"] + "/salud",
            timeout=5,
        )

        if respuesta.status_code != 200:
            print(
                "La solución no responde correctamente en /salud."
            )
            return 1

    except httpx2.HTTPError:
        print(
            "La solución no responde: ejecuta "
            "docker compose up -d"
        )
        return 1

    zona = zona_automatica()

    previo = (
        REGISTRO.read_text(encoding="utf-8")
        if REGISTRO.exists()
        else ""
    )

    texto = armar(zona, previo)

    if con_forma_de_secreto(texto):
        print(
            "El registro tiene forma de secreto: "
            "no se escribió."
        )
        return 1

    REGISTRO.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    REGISTRO.write_text(
        texto,
        encoding="utf-8",
    )

    print(f"Registro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main())