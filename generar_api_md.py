
"""Genera docs/api.md ejecutando ejemplos contra PymeCopilot AI."""

import json
import sys
from pathlib import Path

from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage

from ejemplos_api import EJEMPLOS
from servicio.main import app

SALIDA = Path("docs/api.md")
BASE = "http://127.0.0.1:8000"

class EjecutorDocumentacion:
    """Ejecutor controlado para documentar respuestas reproducibles."""

    def invoke(self, entrada, config=None):
        return {
            "messages": [
                AIMessage(
                    content=(
                        "Respuesta de prueba de PymeCopilot AI: "
                        "consulta procesada correctamente."
                    )
                )
            ]
        }

def regla(esquema):
    """Resume las restricciones de un campo."""

    partes = []

    if "minLength" in esquema and "maxLength" in esquema:
        partes.append(
            f"{esquema['minLength']} a "
            f"{esquema['maxLength']} caracteres"
        )
    elif "minLength" in esquema:
        partes.append(f"mínimo {esquema['minLength']} caracteres")

    if "pattern" in esquema:
        partes.append(f"formato `{esquema['pattern']}`")

    if "type" in esquema:
        partes.append(f"tipo `{esquema['type']}`")

    return ", ".join(partes) or "sin restricción adicional"

def esquema_de(spec, referencia):
    """Obtiene un esquema desde components.schemas."""

    nombre = referencia.rsplit("/", 1)[1]
    return spec["components"]["schemas"][nombre]

def curl(ejemplo):
    """Construye el comando curl correspondiente al ejemplo."""

    orden = f"curl -s {BASE}{ejemplo['ruta']}"

    if "json" in ejemplo:
        cuerpo = json.dumps(
            ejemplo["json"],
            ensure_ascii=False
        )

        orden = (
            f"curl -s -X {ejemplo['metodo']} "
            f"{BASE}{ejemplo['ruta']} "
            '-H "Content-Type: application/json" '
            f"-d '{cuerpo}'"
        )

    return orden

def ruta_de(ruta):
    """Asocia una ruta concreta con su plantilla OpenAPI."""

    if ruta.startswith("/consultas/") and ruta.endswith("/decision"):
        return "/consultas/{session_id}/decision"

    return ruta

def sin_ejemplos(spec):
    """Identifica operaciones que no tienen ejemplos."""

    cubiertas = {
        (ejemplo["metodo"].upper(), ruta_de(ejemplo["ruta"]))
        for ejemplo in EJEMPLOS
    }

    return [
        f"{metodo.upper()} {ruta}"
        for ruta, metodos in spec["paths"].items()
        for metodo in metodos
        if (metodo.upper(), ruta) not in cubiertas
    ]

def descripcion_esquema(spec, operacion):
    """Describe los campos del cuerpo JSON de una operación."""

    referencia = (
        operacion.get("requestBody", {})
        .get("content", {})
        .get("application/json", {})
        .get("schema", {})
        .get("$ref")
    )

    if not referencia:
        return []

    esquema = esquema_de(spec, referencia)
    propiedades = esquema.get("properties", {})
    obligatorios = esquema.get("required", [])

    lineas = [
        "",
        "**Campos del cuerpo JSON**",
        "",
        "| Campo | Regla | Obligatorio |",
        "|---|---|---|",
    ]

    for nombre, detalle in propiedades.items():
        requerido = "Sí" if nombre in obligatorios else "No"
        lineas.append(
            f"| `{nombre}` | {regla(detalle)} | {requerido} |"
        )

    return lineas

def seccion_operacion(cliente, spec, ruta, metodo, operacion):
    """Genera la sección de una operación OpenAPI."""

    lineas = [
        f"## {metodo.upper()} {ruta}",
        "",
        operacion.get("summary", "Sin resumen"),
        "",
    ]

    lineas += descripcion_esquema(spec, operacion)

    lineas += [
        "",
        "**Respuestas declaradas por el servicio**",
        "",
        "| Estado | Significado |",
        "|---|---|",
    ]

    for estado, detalle in operacion.get("responses", {}).items():
        lineas.append(
            f"| {estado} | {detalle.get('description', '')} |"
        )

    ejemplos = [
        ejemplo for ejemplo in EJEMPLOS
        if ejemplo["metodo"].upper() == metodo.upper()
        and ruta_de(ejemplo["ruta"]) == ruta
    ]

    lineas += ["", "**Ejemplos ejecutados**", ""]

    for ejemplo in ejemplos:
        respuesta = cliente.request(
            ejemplo["metodo"],
            ejemplo["ruta"],
            json=ejemplo.get("json")
        )

        lineas += [
            f"### {ejemplo['id']}. {ejemplo['titulo']}",
            "",
            ejemplo["descripcion"],
            "",
            "Petición:",
            "",
            "```bash",
            curl(ejemplo),
            "```",
            "",
            f"Respuesta HTTP: **{respuesta.status_code}**",
            "",
            "```json",
            json.dumps(
                respuesta.json(),
                ensure_ascii=False,
                indent=2
            ),
            "```",
            "",
        ]

    return lineas

def documento():
    """Genera la documentación desde OpenAPI y respuestas reales."""

    spec = app.openapi()

    lineas = [
        "# Referencia de la API",
        "",
        "Documentación generada automáticamente por "
        "`generar_api_md.py`.",
        "",
        "Las respuestas mostradas corresponden a solicitudes "
        "ejecutadas contra la aplicación FastAPI en memoria.",
        "",
        f"Dirección base: `{BASE}`",
        "",
    ]

    ejecutor_original = getattr(app.state, "ejecutor", None)

    cliente = TestClient(
        app,
        raise_server_exceptions=False
    )

    try:
        app.state.ejecutor = EjecutorDocumentacion()

        for ruta, metodos in spec["paths"].items():
            for metodo, operacion in metodos.items():
                lineas += seccion_operacion(
                    cliente,
                    spec,
                    ruta,
                    metodo,
                    operacion
                )
    finally:
        app.state.ejecutor = ejecutor_original
        cliente.close()

    return "\n".join(lineas)

    with TestClient(app, raise_server_exceptions=False) as cliente:
        ejecutor_original = app.state.ejecutor

        try:
            app.state.ejecutor = EjecutorDocumentacion()

            for ruta, metodos in spec["paths"].items():
                for metodo, operacion in metodos.items():
                    lineas += seccion_operacion(
                        cliente,
                        spec,
                        ruta,
                        metodo,
                        operacion
                    )
        finally:
            app.state.ejecutor = ejecutor_original

    return "\n".join(lineas)

def main(argumentos):
    """Escribe el documento o comprueba si está actualizado."""

    faltan = sin_ejemplos(app.openapi())

    if faltan:
        print("sin ejemplos: " + ", ".join(faltan))
        return 1

    texto = documento()

    if "--comprobar" in argumentos:
        if not SALIDA.exists():
            print(f"{SALIDA} no existe: ejecuta python generar_api_md.py")
            return 1

        actual = SALIDA.read_text(encoding="utf-8")

        if actual != texto:
            print(
                f"{SALIDA} esta desactualizado: "
                "ejecuta python generar_api_md.py"
            )
            return 1

        print(f"{SALIDA} esta al dia con el servicio")
        return 0

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(texto, encoding="utf-8")

    print(
        f"escrito {SALIDA}: "
        f"{len(EJEMPLOS)} ejemplos ejecutados"
    )
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))