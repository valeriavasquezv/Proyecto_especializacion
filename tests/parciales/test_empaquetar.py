from langchain_core.documents import Document
from src import recuperacion_rag


def test_empaquetar_citas_validas_e_invalidas(monkeypatch):
    documento = Document(
        page_content="El margen mide la rentabilidad.",
        metadata={"fuente": "finanzas.pdf"}
    )

    monkeypatch.setattr(
        recuperacion_rag,
        "recuperar_documentos_con_puntajes",
        lambda pregunta, k=2: [(documento, 0.95)]
    )

    monkeypatch.setattr(
        recuperacion_rag,
        "consultar_modelo",
        lambda **kwargs: "El margen mide la rentabilidad [1]. Otra afirmación [9]."
    )

    respuesta, fuentes = recuperacion_rag.generar_respuesta(
        "¿Qué es el margen?"
    )

    assert "[1]" in respuesta
    assert fuentes[1] == "finanzas.pdf"
    assert fuentes[9] == "CITA INVÁLIDA"


def test_empaquetar_sin_citas(monkeypatch):
    documento = Document(
        page_content="Los costos afectan la utilidad.",
        metadata={"fuente": "costos.pdf"}
    )

    monkeypatch.setattr(
        recuperacion_rag,
        "recuperar_documentos_con_puntajes",
        lambda pregunta, k=2: [(documento, 0.95)]
    )

    monkeypatch.setattr(
        recuperacion_rag,
        "consultar_modelo",
        lambda **kwargs: "Los costos afectan la utilidad."
    )

    respuesta, fuentes = recuperacion_rag.generar_respuesta(
        "¿Cómo afectan los costos?"
    )

    assert respuesta == "Los costos afectan la utilidad."
    assert fuentes == {}
