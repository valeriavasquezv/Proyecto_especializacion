
from fastapi.testclient import TestClient
from unittest.mock import Mock

from servicio.main import app


# Agente simulado para evitar llamadas reales a Gemini
agente_simulado = Mock()

# Asignamos el agente simulado a la aplicaciÃ³n
app.state.ejecutor = agente_simulado

# Cliente para realizar solicitudes HTTP de prueba
cliente = TestClient(app)

def test_salud_api():
    respuesta = cliente.get("/salud")

    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "ok"
    assert "entorno" in respuesta.json()
    assert "modelo" in respuesta.json()

def test_consulta_pendiente_aprobacion():
    agente_simulado.invoke.return_value = {
        "__interrupt__": ["AprobaciÃ³n requerida"]
    }

    respuesta = cliente.post(
        "/consultas",
        json={
            "session_id": "prueba-001",
            "pregunta": "Calcula mi utilidad"
        }
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "pendiente_aprobacion"
    assert respuesta.json()["session_id"] == "prueba-001"

def test_rechazar_operacion():
    agente_simulado.invoke.return_value = {}

    respuesta = cliente.post(
        "/consultas/prueba-001/decision",
        json={"aprobar": False}
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "rechazado"
    assert "rechazada" in respuesta.json()["respuesta"]

def test_consulta_con_pregunta_vacia():
    respuesta = cliente.post(
        "/consultas",
        json={
            "session_id": "prueba-002",
            "pregunta": ""
        }
    )

    assert respuesta.status_code == 422
    assert respuesta.json()["codigo"] == "entrada_invalida"

def test_consulta_con_solo_espacios():
    respuesta = cliente.post(
        "/consultas",
        json={
            "session_id": "prueba-003",
            "pregunta": "   "
        }
    )

    assert respuesta.status_code == 422
    assert respuesta.json()["codigo"] == "entrada_invalida"

def test_consulta_supera_longitud_maxima():
    respuesta = cliente.post(
        "/consultas",
        json={
            "session_id": "prueba-004",
            "pregunta": "A" * 501
        }
    )

    assert respuesta.status_code == 422
    assert respuesta.json()["codigo"] == "entrada_invalida"

def test_consulta_sin_session_id():
    respuesta = cliente.post(
        "/consultas",
        json={
            "pregunta": "Analiza mis ventas"
        }
    )

    assert respuesta.status_code == 422
    assert respuesta.json()["codigo"] == "entrada_invalida"

def test_ruta_inexistente():
    respuesta = cliente.get("/ruta-inexistente")

    assert respuesta.status_code == 404
    assert respuesta.json()["codigo"] == "no_encontrado"

def test_metodo_http_no_permitido():
    respuesta = cliente.get("/consultas")

    assert respuesta.status_code == 405
    assert respuesta.json()["codigo"] == "metodo_no_permitido"

def test_consulta_con_resultado_vacio():
    agente_simulado.invoke.return_value = {"messages": []}

    respuesta = cliente.post(
        "/consultas",
        json={
            "session_id": "prueba-vacia",
            "pregunta": "Consulta de prueba"
        }
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "completado"
    assert respuesta.json()["respuesta"] == "El agente no generó una respuesta."

