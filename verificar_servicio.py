from fastapi.testclient import TestClient

from servicio.main import app

cliente = TestClient(app)

def esquema():
    return cliente.get("/openapi.json").json()


def docs_navegables():
    r = cliente.get("/docs")

    if r.status_code != 200:
        return False, f"/docs responde {r.status_code}"

    return True, f"rutas documentadas: {sorted(esquema()['paths'])}"

def campos_documentados():
    esquemas = esquema()["components"]["schemas"]

    sin = [
        f"{nombre}.{campo}"
        for nombre in (
            "ConsultaFinanciera",
            "DecisionAprobacion",
            "RespuestaFinanciera"
        )
        for campo, datos in esquemas[nombre]["properties"].items()
        if "description" not in datos
    ]

    if sin:
        return False, f"Sin descripción: {sin}"

    return True, "Todos los campos tienen descripción."

def rutas_registradas():
    rutas = esquema()["paths"]

    esperadas = [
        "/salud",
        "/consultas",
        "/consultas/{session_id}/decision"
    ]

    faltantes = [
        ruta for ruta in esperadas
        if ruta not in rutas
    ]

    if faltantes:
        return False, f"Rutas faltantes: {faltantes}"

    return True, f"Rutas registradas: {esperadas}"

def respuesta_documentada():
    esquemas = esquema()["components"]["schemas"]

    campos = esquemas["RespuestaFinanciera"]["properties"]

    esperados = [
        "session_id",
        "estado",
        "respuesta",
        "mensaje"
    ]

    faltantes = [
        campo for campo in esperados
        if campo not in campos
    ]

    if faltantes:
        return False, f"Campos faltantes: {faltantes}"

    return True, f"Campos documentados: {esperados}"

COMPROBACIONES = [
    ("DOC-1", "Documentación navegable", docs_navegables),
    ("DOC-2", "Campos documentados", campos_documentados),
    ("DOC-3", "Rutas registradas", rutas_registradas),
    ("CA-01", "Estructura de respuesta financiera", respuesta_documentada),
]

def ejecutar(comprobaciones):
    cumplidas = 0

    for id_, descripcion, prueba in comprobaciones:
        try:
            ok, evidencia = prueba()
        except Exception as error:
            ok = False
            evidencia = f"error: {type(error).__name__}({error})"

        estado = "PASA" if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")

        cumplidas += 1 if ok else 0

    print(
        f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas"
    )

    return cumplidas == len(comprobaciones)

if __name__ == "__main__":
    raise SystemExit(0 if ejecutar(COMPROBACIONES) else 1)