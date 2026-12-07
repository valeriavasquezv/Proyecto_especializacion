from pathlib import Path

def verificar_dockerfile():
    ruta = Path("Dockerfile")

    if not ruta.exists():
        print("ERROR: No se encontró el Dockerfile.")
        return

    contenido = ruta.read_text(encoding="utf-8")

    verificaciones = {
        "Usa una imagen base ligera": "python:3.13-slim" in contenido,
        "Define un directorio de trabajo": "WORKDIR /app" in contenido,
        "Copia e instala las dependencias": (
            "COPY requirements.txt ." in contenido
            and "pip install --no-cache-dir -r requirements.txt" in contenido
        ),
        "Copia el código de la aplicación": (
            "COPY servicio/ ./servicio/" in contenido
            and "COPY src/ ./src/" in contenido
        ),
        "Crea y utiliza un usuario no privilegiado": (
            "useradd --create-home appuser" in contenido
            and "USER appuser" in contenido
        ),
        "Expone el puerto de la API": "EXPOSE 8000" in contenido,
        "Define HEALTHCHECK y comando de inicio": (
            "HEALTHCHECK" in contenido
            and "CMD [\"uvicorn\"" in contenido
        ),
    }

    print("\nVERIFICACIÓN DEL DOCKERFILE")
    print("-" * 45)

    aprobadas = 0

    for regla, resultado in verificaciones.items():
        estado = "OK" if resultado else "FALLO"
        print(f"[{estado}] {regla}")

        if resultado:
            aprobadas += 1

    print("-" * 45)
    print(f"Resultado: {aprobadas}/{len(verificaciones)} verificaciones aprobadas.")


if __name__ == "__main__":
    verificar_dockerfile()