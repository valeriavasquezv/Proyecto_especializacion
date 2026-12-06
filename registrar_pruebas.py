
import httpx2
from datetime import datetime
from pathlib import Path

from casos import CASOS, ejecutar_caso


def validar_cobertura():
    validos = [c for c in CASOS if c["id"].startswith("V-")]
    invalidos = [c for c in CASOS if c["id"].startswith("I-")]

    estados_invalidos = {
        c["estado"] for c in invalidos
    }

    if len(validos) < 3:
        raise ValueError("Se requieren al menos 3 casos validos.")

    if len(invalidos) < 5:
        raise ValueError("Se requieren al menos 5 casos invalidos.")

    if not {404, 405, 422}.issubset(estados_invalidos):
        raise ValueError("Los casos invalidos deben incluir 404, 405 y 422.")


def main(base_url="http://127.0.0.1:8000"):
    validar_cobertura()

    print("Cobertura de casos validada.")

    resultados = []
    aprobados = 0
    fallidos = 0

    try:
        with httpx2.Client(base_url=base_url, timeout=10) as cliente:

            salud = cliente.get("/salud")

            if salud.status_code != 200:
                print("ERROR: El servicio no esta disponible.")
                return 1

            for caso in CASOS:
                correcto, estado, contenido = ejecutar_caso(
                    cliente, caso
                )

                if correcto:
                    resultado = "APROBADO"
                    aprobados += 1
                else:
                    resultado = "FALLIDO"
                    fallidos += 1

                resultados.append({
                    "id": caso["id"],
                    "descripcion": caso["descripcion"],
                    "esperado": caso["estado"],
                    "recibido": estado,
                    "resultado": resultado,
                    "detalle": contenido.replace("\n", " "),
                })

                print(f"{resultado}: {caso['id']} - {caso['descripcion']}")

    except httpx2.ConnectError:
        print("ERROR: No se pudo conectar con la API.")
        print("Verifica que el servidor este ejecutandose.")
        return 1

    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    Path("docs").mkdir(exist_ok=True)

    lineas = [
        "# Registro de pruebas - PymeCopilot AI",
        "",
        f"**Fecha de ejecucion:** {fecha}",
        f"**Servicio:** {base_url}",
        "",
        "## Resumen",
        "",
        f"- Casos aprobados: {aprobados}",
        f"- Casos fallidos: {fallidos}",
        f"- Total ejecutados: {aprobados + fallidos}",
        "",
        "## Detalle de resultados",
        "",
        "| ID | Descripcion | Esperado | Recibido | Resultado |",
        "|---|---|---:|---:|---|",
    ]

    for r in resultados:
        lineas.append(
            f"| {r['id']} | {r['descripcion']} | "
            f"{r['esperado']} | {r['recibido']} | {r['resultado']} |"
        )

    lineas.extend([
        "",
        "## Respuestas recibidas",
        "",
    ])

    for r in resultados:
        lineas.append(f"### {r['id']} - {r['descripcion']}")
        lineas.append(f"```text\n{r['detalle']}\n```")
        lineas.append("")

    archivo = Path("docs/registro_pruebas.md")
    archivo.write_text("\n".join(lineas), encoding="utf-8")

    print(f"\nRegistro generado en: {archivo}")
    print(f"Casos aprobados: {aprobados}")
    print(f"Casos fallidos: {fallidos}")

    return 0 if fallidos == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
