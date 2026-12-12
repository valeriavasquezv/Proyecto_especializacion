from langchain_core.documents import Document

from src import recuperacion_rag


def test_recuperar_documentos_con_puntajes(monkeypatch):
    documento = Document(
        page_content="Los ingresos representan las ventas de la empresa.",
        metadata={"fuente": "manual_financiero.pdf"}
    )

    class EmbeddingsSimulados:
        def __init__(self, **kwargs):
            pass

    class VectorStoreSimulado:
        def __init__(self, **kwargs):
            pass

        def similarity_search_with_relevance_scores(self, pregunta, k):
            return [(documento, 0.95)]

    monkeypatch.setattr(
        recuperacion_rag,
        "GoogleGenerativeAIEmbeddings",
        EmbeddingsSimulados
    )

    monkeypatch.setattr(
        recuperacion_rag,
        "Chroma",
        VectorStoreSimulado
    )

    resultados = recuperacion_rag.recuperar_documentos_con_puntajes(
        "¿Qué son los ingresos?",
        k=2
    )

    assert len(resultados) == 1
    assert resultados[0][0].page_content == documento.page_content
    assert resultados[0][1] == 0.95


def test_recuperar_sin_resultados(monkeypatch):
    class EmbeddingsSimulados:
        def __init__(self, **kwargs):
            pass

    class VectorStoreSimulado:
        def __init__(self, **kwargs):
            pass

        def similarity_search_with_relevance_scores(self, pregunta, k):
            return []

    monkeypatch.setattr(
        recuperacion_rag,
        "GoogleGenerativeAIEmbeddings",
        EmbeddingsSimulados
    )

    monkeypatch.setattr(
        recuperacion_rag,
        "Chroma",
        VectorStoreSimulado
    )

    resultados = recuperacion_rag.recuperar_documentos_con_puntajes(
        "Pregunta sin coincidencias",
        k=2
    )

    assert resultados == []

def test_recuperar_respeta_cantidad_k(monkeypatch):
    documento = Document(
        page_content="Documento financiero.",
        metadata={"fuente": "finanzas.pdf"}
    )

    class EmbeddingsSimulados:
        def __init__(self, **kwargs):
            pass

    class VectorStoreSimulado:
        def __init__(self, **kwargs):
            pass

        def similarity_search_with_relevance_scores(self, pregunta, k):
            assert k == 5
            return [(documento, 0.90)]

    monkeypatch.setattr(
        recuperacion_rag,
        "GoogleGenerativeAIEmbeddings",
        EmbeddingsSimulados
    )
    monkeypatch.setattr(
        recuperacion_rag,
        "Chroma",
        VectorStoreSimulado
    )

    resultados = recuperacion_rag.recuperar_documentos_con_puntajes(
        "Consulta financiera",
        k=5
    )

    assert len(resultados) == 1


def test_recuperar_conserva_metadatos(monkeypatch):
    documento = Document(
        page_content="Información de ventas.",
        metadata={"fuente": "ventas_2026.pdf", "pagina": 3}
    )

    class EmbeddingsSimulados:
        def __init__(self, **kwargs):
            pass

    class VectorStoreSimulado:
        def __init__(self, **kwargs):
            pass

        def similarity_search_with_relevance_scores(self, pregunta, k):
            return [(documento, 0.88)]

    monkeypatch.setattr(
        recuperacion_rag,
        "GoogleGenerativeAIEmbeddings",
        EmbeddingsSimulados
    )
    monkeypatch.setattr(
        recuperacion_rag,
        "Chroma",
        VectorStoreSimulado
    )

    resultados = recuperacion_rag.recuperar_documentos_con_puntajes(
        "ventas",
        k=2
    )

    recuperado, puntaje = resultados[0]

    assert recuperado.metadata["fuente"] == "ventas_2026.pdf"
    assert recuperado.metadata["pagina"] == 3
    assert puntaje == 0.88


def test_recuperar_devuelve_pares_documento_y_puntaje(monkeypatch):
    documento = Document(
        page_content="Información financiera.",
        metadata={"fuente": "informe.pdf"}
    )

    class EmbeddingsSimulados:
        def __init__(self, **kwargs):
            pass

    class VectorStoreSimulado:
        def __init__(self, **kwargs):
            pass

        def similarity_search_with_relevance_scores(self, pregunta, k):
            return [(documento, 0.91)]

    monkeypatch.setattr(
        recuperacion_rag,
        "GoogleGenerativeAIEmbeddings",
        EmbeddingsSimulados
    )
    monkeypatch.setattr(
        recuperacion_rag,
        "Chroma",
        VectorStoreSimulado
    )

    resultados = recuperacion_rag.recuperar_documentos_con_puntajes(
        "información",
        k=2
    )

    assert isinstance(resultados, list)
    assert isinstance(resultados[0], tuple)
    assert isinstance(resultados[0][0], Document)
    assert isinstance(resultados[0][1], float)


def test_contrato_resultados_son_pares_document_y_puntaje(monkeypatch):
    documento = Document(
        page_content="Información financiera.",
        metadata={"fuente": "finanzas.pdf"}
    )

    class EmbeddingsSimulados:
        def __init__(self, **kwargs):
            pass

    class VectorStoreSimulado:
        def __init__(self, **kwargs):
            pass

        def similarity_search_with_relevance_scores(self, pregunta, k):
            return [(documento, 0.95)]

    monkeypatch.setattr(
        recuperacion_rag,
        "GoogleGenerativeAIEmbeddings",
        EmbeddingsSimulados
    )
    monkeypatch.setattr(
        recuperacion_rag,
        "Chroma",
        VectorStoreSimulado
    )

    resultados = recuperacion_rag.recuperar_documentos_con_puntajes(
        "Consulta financiera"
    )

    assert isinstance(resultados, list)
    for documento, puntaje in resultados:
        assert isinstance(documento, Document)
        assert isinstance(puntaje, float)
