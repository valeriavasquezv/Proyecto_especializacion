
import sys
import httpx2

from casos import CASOS, ejecutar_caso


def main(base_url):
    print(f"\nProbando API: {base_url}")

    try:
        with httpx2.Client(base_url=base_url, timeout=10) as cliente:

            # Comprobar que el servicio esté disponible
            salud = cliente.get("/salud")

            if salud.status_code != 200:
                print("ERROR: El servicio no está disponible.")
                return 1

            print("Servicio disponible.\n")

            aprobados = 0
            fallidos = 0

            # Ejecutar los casos definidos en casos.py
            for caso in CASOS:
                correcto, estado, contenido = ejecutar_caso(
                    cliente, caso
                )

                if correcto:
                    print(f"PASA {caso['id']} - {caso['descripcion']}")
                    aprobados += 1
                else:
                    print(f"FALLA {caso['id']} - {caso['descripcion']}")
                    print(f"  Estado esperado: {caso['estado']}")
                    print(f"  Estado recibido: {estado}")
                    print(f"  Respuesta: {contenido}")
                    fallidos += 1

            print("\n--- RESUMEN ---")
            print(f"Casos aprobados: {aprobados}")
            print(f"Casos fallidos: {fallidos}")
            print(f"Total ejecutados: {aprobados + fallidos}")

            return 0 if fallidos == 0 else 1

    except httpx2.ConnectError:
        print("ERROR: No se pudo conectar con la API.")
        print("Verifica que el servidor esté ejecutándose.")
        return 1


if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    sys.exit(main(url))
