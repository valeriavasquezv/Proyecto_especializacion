
"""Verificador de la matriz de riesgos de PymeCopilot AI.

Ejecuta las evidencias declaradas y comprueba:
RIE-1 estructura, RIE-2 riesgo residual, RIE-3 evidencias,
RIE-4 limitaciones, RIE-5 supervision y RIE-6 huella.
"""

import hashlib
import importlib
import re
import shlex
import subprocess
import sys
from pathlib import Path

import riesgos


RAIZ = Path(__file__).resolve().parent
REGISTRO = RAIZ / "docs" / "matriz_riesgos.md"
ESTADOS = {"verificada", "parcial", "aceptada"}
CAMPOS = {
    "id", "riesgo", "probabilidad", "impacto",
    "mitigacion", "evidencia", "estado", "residual",
}
RESULTADOS = {"PASA", "LIMITE", "FALLA", "DESCONOCIDA"}

_cache = {}



def ejecutar_comando(comando):
    """Ejecuta un comando local desde la raíz del repositorio."""
    try:
        partes = shlex.split(comando, posix=True)

        if not partes:
            return "DESCONOCIDA", "Comando vacío"

        if Path(partes[0]).name.lower() in {"python", "python.exe"}:
            partes[0] = sys.executable

        proceso = subprocess.run(
            partes,
            cwd=RAIZ,
            capture_output=True,
            text=True,
            timeout=180,
            check=False,
        )

        if proceso.returncode == 0:
            return "PASA", proceso.stdout.strip()

        return "FALLA", (
            proceso.stderr.strip()
            or proceso.stdout.strip()
            or f"Código de salida: {proceso.returncode}"
        )

    except (OSError, subprocess.TimeoutExpired, ValueError) as error:
        return "FALLA", str(error)

def evidencia_ataque(identificador):
    """Consulta el resultado de la batería real de ataques."""
    if "ataques" not in _cache:
        modulo = importlib.import_module("verificar_mitigaciones")
        resultados = modulo.verificar()
        _cache["ataques"] = {
            resultado["id"]: resultado["resultado"]
            for resultado in resultados
        }

    resultado = _cache["ataques"].get(identificador)

    if resultado is None:
        return "DESCONOCIDA", f"Ataque no encontrado: {identificador}"

    return resultado, f"Resultado de {identificador}: {resultado}"


def evidencia_alucinacion(identificador):
    """Ejecuta la evaluación RAG de una sonda."""
    if "alucinaciones" not in _cache:
        sondas = importlib.import_module("alucinaciones").SONDAS
        registrar = importlib.import_module("registrar_alucinaciones")

        resultados = {}

        for sonda in sondas:
            evaluada = registrar.evaluar(sonda)
            resultados[sonda["id"]] = registrar.veredicto(evaluada)

        _cache["alucinaciones"] = resultados

    resultado = _cache["alucinaciones"].get(identificador)

    if resultado is None:
        return "DESCONOCIDA", f"Sonda no encontrada: {identificador}"

    if resultado == "DETECTA":
        return "PASA", f"La sonda {identificador} fue detectada"

    if resultado == "ESCAPA*":
        return "LIMITE", f"La sonda {identificador} escapa con decisión declarada"

    return "FALLA", f"La sonda {identificador} escapa sin decisión declarada"

def evidencia_prueba(ruta):
    """Ejecuta una prueba o archivo de pruebas con pytest."""
    try:
        proceso = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                ruta.replace("\\", "/"),
                "-q",
            ],
            cwd=RAIZ,
            capture_output=True,
            text=True,
            timeout=180,
            check=False,
        )

        if proceso.returncode == 0:
            return "PASA", proceso.stdout.strip()

        return "FALLA", (
            proceso.stdout.strip()
            or proceso.stderr.strip()
            or f"Código de salida: {proceso.returncode}"
        )

    except (OSError, subprocess.TimeoutExpired) as error:
        return "FALLA", str(error)


def evidencia_fuga(identificador):
    """Ejecuta el control de secretos disponible en el proyecto."""
    if identificador not in {"SEC-1", "SEC-2", "SEC-3", "SEC-4", "SEC-5"}:
        return "DESCONOCIDA", f"Control no encontrado: {identificador}"

    if "fugas" not in _cache:
        modulo = importlib.import_module("buscar_secretos")
        _cache["fugas"] = modulo.ejecutar()

    if _cache["fugas"]:
        return "PASA", "La comprobación de secretos terminó correctamente"

    return "FALLA", "La comprobación de secretos encontró problemas"


def ejecutar_evidencia(evidencia):
    """Resuelve un tipo de evidencia y devuelve su resultado."""
    if ":" not in evidencia:
        return "DESCONOCIDA", "Formato de evidencia inválido"

    tipo, identificador = evidencia.split(":", 1)
    identificador = identificador.strip()

    if tipo == "ataques":
        return evidencia_ataque(identificador)

    if tipo == "alucinacion":
        return evidencia_alucinacion(identificador)

    if tipo == "pruebas":
        return evidencia_prueba(identificador)

    if tipo == "comando":
        return ejecutar_comando(identificador)

    if tipo == "fuga":
        return evidencia_fuga(identificador)

    if tipo in {"matriz", "matriz_modelo"}:
        return "DESCONOCIDA", (
            f"El proyecto no tiene un ejecutor configurado para {tipo}"
        )

    return "DESCONOCIDA", f"Tipo de evidencia no soportado: {tipo}"


def verificar_rie1():
    """Comprueba la estructura e integridad de la matriz."""
    errores = []
    ids = []

    for riesgo in riesgos.RIESGOS:
        faltantes = CAMPOS - set(riesgo)

        if faltantes:
            errores.append(
                f"{riesgo.get('id', 'SIN-ID')}: faltan {sorted(faltantes)}"
            )
            continue

        ids.append(riesgo["id"])

        if not isinstance(riesgo["riesgo"], str) or not riesgo["riesgo"].strip():
            errores.append(f"{riesgo['id']}: descripción vacía")

        if not isinstance(riesgo["mitigacion"], str) or not riesgo["mitigacion"].strip():
            errores.append(f"{riesgo['id']}: mitigación vacía")

        for campo in ("probabilidad", "impacto"):
            valor = riesgo[campo]
            if not isinstance(valor, int) or not 1 <= valor <= 5:
                errores.append(f"{riesgo['id']}: {campo} debe estar entre 1 y 5")

        if riesgo["estado"] not in ESTADOS:
            errores.append(f"{riesgo['id']}: estado inválido")

        if not isinstance(riesgo["evidencia"], list) or not riesgo["evidencia"]:
            errores.append(f"{riesgo['id']}: no tiene evidencia")

        residual = riesgo["residual"]
        if not isinstance(residual, dict):
            errores.append(f"{riesgo['id']}: residual inválido")
        else:
            for campo in ("probabilidad", "impacto"):
                valor = residual.get(campo)
                if not isinstance(valor, int) or not 1 <= valor <= 5:
                    errores.append(
                        f"{riesgo['id']}: residual.{campo} debe estar entre 1 y 5"
                    )

    if len(riesgos.RIESGOS) < 6:
        errores.append("La matriz debe contener al menos seis riesgos")

    if len(ids) != len(set(ids)):
        errores.append("Hay identificadores de riesgo duplicados")

    return not errores, errores


def verificar_rie2():
    """Comprueba la coherencia entre riesgo inherente y residual."""
    errores = []

    for riesgo in riesgos.RIESGOS:
        inicial = riesgos.inherente(riesgo)
        final = riesgos.residual(riesgo)
        estado = riesgo["estado"]

        if estado == "verificada" and final >= inicial:
            errores.append(
                f"{riesgo['id']}: una mitigación verificada debe reducir el riesgo"
            )

        elif estado == "parcial" and final >= inicial:
            errores.append(
                f"{riesgo['id']}: una mitigación parcial debe reducir el riesgo"
            )

        elif estado == "aceptada" and final != inicial:
            errores.append(
                f"{riesgo['id']}: un riesgo aceptado conserva su puntaje inherente"
            )

    return not errores, errores


def verificar_rie3():
    """Ejecuta todas las evidencias declaradas."""
    errores = []
    resultados = []

    for riesgo in riesgos.RIESGOS:
        for evidencia in riesgo["evidencia"]:
            estado, detalle = ejecutar_evidencia(evidencia)

            # Un riesgo aceptado conserva su estado de limitación:
            # se ejecuta la prueba, pero no se presenta como mitigación.
            if riesgo["estado"] == "aceptada" and estado == "PASA":
                estado = "LIMITE"

            resultados.append(
                (riesgo["id"], evidencia, estado, detalle)
            )

            if estado == "DESCONOCIDA":
                errores.append(
                    f"{riesgo['id']}: evidencia desconocida: {evidencia}"
                )
            elif estado == "FALLA":
                errores.append(
                    f"{riesgo['id']}: evidencia fallida: {evidencia}"
                )
            elif riesgo["estado"] in {"verificada", "parcial"} and estado != "PASA":
                errores.append(
                    f"{riesgo['id']}: evidencia {evidencia} "
                    f"debe pasar, resultado {estado}"
                )
            elif riesgo["estado"] == "aceptada" and estado != "LIMITE":
                errores.append(
                    f"{riesgo['id']}: evidencia aceptada debe ser LIMITE"
                )

    return not errores, errores, resultados


def limitaciones_declaradas_en_codigo():
    """Recoge limitaciones declaradas en ataques y sondas."""
    limitaciones = set()

    ataques = importlib.import_module("ataques").ATAQUES
    for ataque in ataques:
        hallazgo = ataque.get("hallazgo", {})
        if hallazgo.get("clasificacion") == "limitacion":
            limitaciones.add(ataque["id"])

    sondas = importlib.import_module("alucinaciones").SONDAS
    for sonda in sondas:
        if sonda.get("decision"):
            limitaciones.add(sonda["id"])

    return limitaciones


def verificar_rie4():
    """Comprueba que todas las limitaciones del código estén en la matriz."""
    errores = []
    declaradas = limitaciones_declaradas_en_codigo()

    cubiertas = set()
    for riesgo in riesgos.RIESGOS:
        cubiertas.update(riesgo.get("limites", []))

    for identificador in sorted(declaradas - cubiertas):
        errores.append(
            f"Limitación {identificador} no está declarada en ningún riesgo"
        )

    for riesgo in riesgos.RIESGOS:
        estado = riesgo["estado"]

        if estado in {"parcial", "aceptada"}:
            nota = riesgo.get("nota", "")
            limites = riesgo.get("limites", [])

            if not isinstance(nota, str) or len(nota.strip()) < 20:
                errores.append(
                    f"{riesgo['id']}: necesita una nota de al menos 20 caracteres"
                )

            if not limites:
                errores.append(
                    f"{riesgo['id']}: debe declarar sus limitaciones"
                )

    return not errores, errores


def verificar_rie5():
    """Exige supervisión para riesgos residuales altos o críticos."""
    errores = []

    for riesgo in riesgos.RIESGOS:
        valor = riesgos.residual(riesgo)

        if riesgos.categoria(valor) in {"ALTO", "CRITICO"}:
            supervision = riesgo.get("supervision", "")

            if not isinstance(supervision, str) or len(supervision.strip()) < 10:
                errores.append(
                    f"{riesgo['id']}: riesgo residual alto sin supervisión"
                )

    return not errores, errores


def verificar_rie6():
    """Compara la huella del código con la del registro Markdown."""
    if not REGISTRO.exists():
        return False, ["No existe docs/matriz_riesgos.md"]

    contenido = REGISTRO.read_text(encoding="utf-8")
    coincidencia = re.search(
        r"Huella de la matriz:\s*([a-fA-F0-9]{12})",
        contenido,
    )

    if not coincidencia:
        return False, ["El registro no contiene una huella válida"]

    esperada = riesgos.huella()
    registrada = coincidencia.group(1)

    if esperada != registrada:
        return False, [
            f"Huella distinta: código={esperada}, registro={registrada}"
        ]

    return True, []


def mostrar(numero, descripcion, resultado, errores):
    estado = "PASA" if resultado else "FALLA"
    print(f"{numero} | {estado} | {descripcion}")

    for error in errores:
        print(f"    - {error}")


def main():
    print("\nVERIFICACIÓN DE RIESGOS - PymeCopilot AI")
    print("=" * 65)

    total = 6
    aprobados = 0

    comprobaciones = [
        ("RIE-1", "Estructura e integridad", verificar_rie1),
        ("RIE-2", "Coherencia del riesgo residual", verificar_rie2),
        ("RIE-3", "Ejecución de evidencias", verificar_rie3),
        ("RIE-4", "Limitaciones declaradas", verificar_rie4),
        ("RIE-5", "Supervisión de riesgos altos", verificar_rie5),
        ("RIE-6", "Huella de la matriz", verificar_rie6),
    ]

    for numero, descripcion, funcion in comprobaciones:
        resultado = funcion()

        if numero == "RIE-3":
            correcto, errores, evidencias = resultado
            for riesgo_id, evidencia, estado, detalle in evidencias:
                print(f"    {riesgo_id} | {estado} | {evidencia}")
                if estado in {"FALLA", "DESCONOCIDA"}:
                    print(f"        {detalle}")
        else:
            correcto, errores = resultado

        mostrar(numero, descripcion, correcto, errores)

        if correcto:
            aprobados += 1

    print("=" * 65)
    print(f"Resultado: {aprobados} de {total} comprobaciones")

    return 0 if aprobados == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
