import requests
import subprocess


URL = "http://localhost:8000"
IMAGEN = "pymecopilot-ai"
CONTENEDOR = "pymecopilot-container"


def ejecutar_comando(comando):
    resultado = subprocess.run(
        comando,
        capture_output=True,
        text=True
    )

    return resultado.stdout.strip() if resultado.returncode == 0 else None


def verificar_imagen():
    verificaciones = []

    # 1. Comprobar que la imagen existe
    imagen = ejecutar_comando([
        "docker", "image", "inspect", IMAGEN
    ])
    verificaciones.append(("Imagen Docker disponible", imagen is not None))

    # 2. Comprobar que el contenedor está ejecutándose
    estado = ejecutar_comando([
        "docker", "inspect",
        CONTENEDOR,
        "--format", "{{.State.Running}}"
    ])
    verificaciones.append(("Contenedor en ejecución", estado == "true"))

    # 3. Comprobar usuario no privilegiado
    usuario = ejecutar_comando([
        "docker", "inspect",
        CONTENEDOR,
        "--format", "{{.Config.User}}"
    ])
    verificaciones.append(("Usuario appuser", usuario == "appuser"))

    # 4. Comprobar estado de salud
    salud = ejecutar_comando([
        "docker", "inspect",
        CONTENEDOR,
        "--format", "{{.State.Health.Status}}"
    ])
    verificaciones.append(("Contenedor saludable", salud == "healthy"))

    # 5. Comprobar endpoint de salud
    try:
        respuesta = requests.get(f"{URL}/salud", timeout=5)
        salud_api = (
            respuesta.status_code == 200
            and respuesta.json().get("estado") == "ok"
        )
    except requests.RequestException:
        salud_api = False

    verificaciones.append(("Endpoint /salud", salud_api))

    # 6. Comprobar que los endpoints estén registrados en FastAPI

    endpoints_ok = False

    try:
        respuesta = requests.get(f"{URL}/openapi.json", timeout=5)

        if respuesta.status_code == 200:
            rutas = respuesta.json().get("paths", {})

            consulta_registrada = (
                "/consultas" in rutas
                and "post" in rutas["/consultas"]
            )

            decision_registrada = (
                "/consultas/{session_id}/decision" in rutas
                and "post" in rutas["/consultas/{session_id}/decision"]
            )

            endpoints_ok = consulta_registrada and decision_registrada

    except requests.RequestException:
        endpoints_ok = False

    verificaciones.append(
        ("Endpoints /consultas y /decision registrados", endpoints_ok)
    )

    # Mostrar resultados
    print("\nVERIFICACIÓN DE IMAGEN Y CONTENEDOR")
    print("-" * 50)

    aprobadas = 0

    for nombre, resultado in verificaciones:
        estado = "OK" if resultado else "FALLO"
        print(f"[{estado}] {nombre}")

        if resultado:
            aprobadas += 1

    print("-" * 50)
    print(
        f"Resultado: {aprobadas}/{len(verificaciones)} "
        "verificaciones aprobadas."
    )


if __name__ == "__main__":
    verificar_imagen()