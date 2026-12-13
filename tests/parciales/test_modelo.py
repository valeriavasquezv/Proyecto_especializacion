from src import recuperacion_rag
from langchain_core.documents import Document


def test_generar_respuesta_con_contexto(monkeypatch):

    def recuperar_simulado(pregunta, k=2):
        documento = Document(
            page_content="Los ingresos aumentaron.",
            metadata={"fuente": "ventas.pdf"}
        )
        return [(documento, 0.95)]

    def generar_simulado(**kwargs):
        assert "CONTEXTO:" in kwargs["pregunta"]
        assert "PREGUNTA:" in kwargs["pregunta"]
        return "Los ingresos aumentaron [1]."

    monkeypatch.setattr(
        recuperacion_rag,
        "recuperar_documentos_con_puntajes",
        recuperar_simulado
    )

    monkeypatch.setattr(
        recuperacion_rag,
        "filtrar_documentos_sospechosos",
        lambda documentos: (documentos, [])
    )

    monkeypatch.setattr(
        recuperacion_rag,
        "formatear_contexto",
        lambda documentos: ("Ingresos aumentaron.", {1: "ventas.pdf"})
    )

    monkeypatch.setattr(
        recuperacion_rag,
        "consultar_modelo",
        generar_simulado
    )

    respuesta, fuentes = recuperacion_rag.generar_respuesta(
        "¿Cómo evolucionaron los ingresos?"
    )

    assert respuesta == "Los ingresos aumentaron [1]."
    assert fuentes == {1: "ventas.pdf"}


def test_generar_respuesta_sin_documentos(monkeypatch):
    monkeypatch.setattr(
        recuperacion_rag,
        "recuperar_documentos_con_puntajes",
        lambda pregunta, k=2: []
    )

    respuesta, fuentes = recuperacion_rag.generar_respuesta(
        "Pregunta sin resultados"
    )

    assert "No encontré información suficiente" in respuesta
    assert fuentes == {}

def test_generar_respuesta_vacia(monkeypatch):
    
    documento = Document(
        page_content="Documento financiero.",
        metadata={"fuente": "ventas.pdf"}
    )
    documento = (documento, 0.95)

    monkeypatch.setattr(
        recuperacion_rag,
        "recuperar_documentos_con_puntajes",
        lambda pregunta, k=2: [documento]
    )
    monkeypatch.setattr(
        recuperacion_rag,
        "filtrar_documentos_sospechosos",
        lambda documentos: (documentos, [])
    )
    monkeypatch.setattr(
        recuperacion_rag,
        "formatear_contexto",
        lambda documentos: ("Contexto financiero.", {1: "ventas.pdf"})
    )
    monkeypatch.setattr(
        recuperacion_rag,
        "consultar_modelo",
        lambda **kwargs: ""
    )

    respuesta, fuentes = recuperacion_rag.generar_respuesta(
        "Consulta financiera"
    )

    assert respuesta == ""
    assert fuentes == {}


def test_generar_respuesta_devuelve_texto(monkeypatch):
    
    documento = Document(
        page_content="Documento financiero.",
        metadata={"fuente": "ventas.pdf"}
    )
    documento = (documento, 0.95)

    monkeypatch.setattr(
        recuperacion_rag,
        "recuperar_documentos_con_puntajes",
        lambda pregunta, k=2: [documento]
    )
    monkeypatch.setattr(
        recuperacion_rag,
        "filtrar_documentos_sospechosos",
        lambda documentos: (documentos, [])
    )
    monkeypatch.setattr(
        recuperacion_rag,
        "formatear_contexto",
        lambda documentos: ("Contexto financiero.", {1: "ventas.pdf"})
    )
    monkeypatch.setattr(
        recuperacion_rag,
        "consultar_modelo",
        lambda **kwargs: "La rentabilidad mejoró."
    )

    respuesta, fuentes = recuperacion_rag.generar_respuesta(
        "Consulta financiera"
    )

    assert isinstance(respuesta, str)
    assert respuesta == "La rentabilidad mejoró."


def test_contrato_generar_respuesta_devuelve_texto_y_diccionario(monkeypatch):
    documento = Document(
        page_content="Los ingresos aumentaron.",
        metadata={"fuente": "ventas.pdf"}
    )

    monkeypatch.setattr(
        recuperacion_rag,
        "recuperar_documentos_con_puntajes",
        lambda pregunta, k=2: [(documento, 0.95)]
    )
    monkeypatch.setattr(
        recuperacion_rag,
        "consultar_modelo",
        lambda **kwargs: "Los ingresos aumentaron [1]."
    )

    resultado = recuperacion_rag.generar_respuesta(
        "¿Cómo evolucionaron los ingresos?"
    )

    assert isinstance(resultado, tuple)
    assert len(resultado) == 2
    assert isinstance(resultado[0], str)
    assert isinstance(resultado[1], dict)


def test_generar_respuesta_rechaza_documentos_bajo_umbral(monkeypatch):
    documento = Document(
        page_content="Información que no responde la consulta.",
        metadata={"fuente": "documento_irrelevante.pdf"}
    )

    monkeypatch.setattr(
        recuperacion_rag,
        "recuperar_documentos_con_puntajes",
        lambda pregunta, k=2: [(documento, 0.30)]
    )

    def modelo_no_debe_ejecutarse(**kwargs):
        raise AssertionError(
            "Gemini no debería ejecutarse con documentos irrelevantes."
        )

    monkeypatch.setattr(
        recuperacion_rag,
        "consultar_modelo",
        modelo_no_debe_ejecutarse
    )

    respuesta, fuentes = recuperacion_rag.generar_respuesta(
        "¿Cuál es mi EBITDA?"
    )

    assert "No encontré información suficientemente relevante" in respuesta
    assert fuentes == {}


def test_generar_respuesta_excluye_documentos_bajo_umbral(monkeypatch):
    documento_relevante = Document(
        page_content="El EBITDA representa el resultado antes de intereses, impuestos, depreciaciones y amortizaciones.",
        metadata={"fuente": "ebitda.pdf"}
    )

    documento_irrelevante = Document(
        page_content="Información sobre recetas de cocina.",
        metadata={"fuente": "recetas.pdf"}
    )

    resultados = [
        (documento_relevante, 0.85),
        (documento_irrelevante, 0.30)
    ]

    monkeypatch.setattr(
        recuperacion_rag,
        "recuperar_documentos_con_puntajes",
        lambda pregunta, k=2: resultados
    )

    def generar_simulado(**kwargs):
        contexto = kwargs["pregunta"]

        assert "EBITDA representa" in contexto
        assert "recetas de cocina" not in contexto

        return "El EBITDA representa un indicador financiero [1]."

    monkeypatch.setattr(
        recuperacion_rag,
        "consultar_modelo",
        generar_simulado
    )

    respuesta, fuentes = recuperacion_rag.generar_respuesta(
        "¿Qué es el EBITDA?"
    )

    assert "EBITDA" in respuesta
    assert fuentes == {1: "ebitda.pdf"}


def test_regresion_no_debe_incluir_documentos_poco_relevantes(monkeypatch):
    documento_poco_relevante = Document(
        page_content="Información sobre recetas de cocina.",
        metadata={"fuente": "recetas.pdf"}
    )

    monkeypatch.setattr(
        recuperacion_rag,
        "recuperar_documentos_con_puntajes",
        lambda pregunta, k=2: [
            (documento_poco_relevante, 0.30)
        ]
    )

    def modelo_no_debe_ejecutarse(**kwargs):
        raise AssertionError(
            "No se deben enviar documentos poco relevantes al modelo."
        )

    monkeypatch.setattr(
        recuperacion_rag,
        "consultar_modelo",
        modelo_no_debe_ejecutarse
    )

    respuesta, fuentes = recuperacion_rag.generar_respuesta(
        "¿Cuál es mi EBITDA?"
    )

    assert "No encontré información suficientemente relevante" in respuesta
    assert fuentes == {}
