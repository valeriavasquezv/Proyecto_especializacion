import json
import subprocess
import sys

import httpx2

from casos import CASOS, ejecutar_caso


API = "http://127.0.0.1:8000"
INTERFAZ = "http://127.0.0.1:8080"
PREGUNTA = "Calcula la utilidad de una PYME con ingresos de 100000, costos de 40000 y gastos de 20000."


def compose(*args):
    resultado = subprocess.run(
        ["docker", "compose", *args],
        capture_output=True,
        text=True
    )
    return resultado.returncode, (
        resultado.stdout + resultado.stderr
    ).strip()


def ultima_linea(texto):
    lineas = [linea for linea in texto.splitlines() if linea.strip()]
    return lineas[-1][:150] if lineas else "sin mensaje"


def configuracion_valida():
    codigo, texto = compose("config", "--quiet")

    if codigo != 0:
        return False, ultima_linea(texto)

    return True, "compose.yaml es válido"

def arranca():
    codigo, texto = compose(
        "up", "-d", "--build", "--wait", "--wait-timeout", "120"
    )

    if codigo != 0:
        return False, ultima_linea(texto)

    return True, "docker compose up --wait terminó sin errores"

def servicios_sanos():
    codigo, texto = compose("ps", "--format", "json")

    if codigo != 0:
        return False, ultima_linea(texto)

    try:
        filas = [json.loads(linea) for linea in texto.splitlines() if linea]
        estados = {
            fila["Service"]: fila["Health"] or fila["State"]
            for fila in filas
        }

        ok = (
            estados.get("api") == "healthy"
            and estados.get("interfaz") == "running"
        )

        return ok, f"servicios: {estados}"

    except (json.JSONDecodeError, KeyError):
        return False, "No se pudieron interpretar los estados de Compose"

def api_responde():
    respuesta = httpx2.get(API + "/salud", timeout=5)

    return (
        respuesta.status_code == 200,
        f"GET {API}/salud -> {respuesta.text[:150]}"
    )

def interfaz_llega_a_api():
    respuesta = httpx2.get(
        INTERFAZ + "/preguntar",
        params={
            "texto": PREGUNTA,
            "session_id": "verificacion-stack"
        },
        timeout=10
    )

    ok = (
    respuesta.status_code == 503
    and "Gemini no está configurado" in respuesta.text
)

    return ok, (
        f"estado {respuesta.status_code}: "
        f"{respuesta.text[:150]}"
    )

def casos_pasan():
    salud = httpx2.get(API + "/salud", timeout=5)
    salud.raise_for_status()

    modelo = salud.json().get("modelo")

    if modelo == "sin clave":
        casos_ejecutables = [
            caso for caso in CASOS
            if caso["id"] not in ("V-02", "V-03")
        ]
        omitidos = "V-02 y V-03 requieren Gemini"
    elif modelo == "configurado":
        casos_ejecutables = CASOS
        omitidos = "ninguno"
    else:
        return False, f"estado del modelo inesperado: {modelo}"

    with httpx2.Client(base_url=API, timeout=10) as cliente:
        resultados = [
            ejecutar_caso(cliente, caso)
            for caso in casos_ejecutables
        ]

    bien = sum(1 for correcto, _, _ in resultados if correcto)
    total = len(casos_ejecutables)

    return (
        bien == total,
        f"{bien} de {total} casos ejecutados correctamente; omitidos: {omitidos}"
    )

def baja_limpia():
    codigo, texto = compose("down")

    if codigo != 0:
        return False, ultima_linea(texto)

    codigo, restantes = compose("ps", "-q")

    if codigo != 0:
        return False, ultima_linea(restantes)

    return (
        restantes == "",
        "no queda ningún contenedor del proyecto"
    )

COMPROBACIONES = [
    ("STK-1", "compose.yaml válido", configuracion_valida),
    ("STK-2", "los servicios arrancan", arranca),
    ("STK-3", "estado de los servicios", servicios_sanos),
    ("STK-4", "la API responde", api_responde),
    ("STK-5", "la interfaz llega a la API", interfaz_llega_a_api),
    ("STK-6", "los casos de prueba pasan", casos_pasan),
    ("STK-7", "se apaga sin dejar restos", baja_limpia),
]

def ejecutar():
    cumplidas = 0

    try:
        for i, (id_, descripcion, prueba) in enumerate(COMPROBACIONES):
            try:
                ok, evidencia = prueba()
            except Exception as error:
                ok, evidencia = False, f"error: {error!r}"

            estado = "PASA" if ok else "FALLA"

            print(
                f"{estado} {id_} {descripcion} -> {evidencia}"
            )

            cumplidas += 1 if ok else 0

            if i <= 1 and not ok:
                break

    finally:
        compose("down")

    total = len(COMPROBACIONES)

    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")

    return cumplidas == total

if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)