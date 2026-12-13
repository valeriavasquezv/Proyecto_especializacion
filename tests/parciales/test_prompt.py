from langchain_core.documents import Document

from src import recuperacion_rag
from src.recuperacion_rag import formatear_contexto


def test_formatear_contexto_numera_documentos_y_registra_fuentes():
    documentos = [
        Document(
            page_content="Los ingresos corresponden a las ventas.",
            metadata={"fuente": "ventas.pdf"}
        ),
        Document(
            page_content="Los costos reducen la utilidad.",
            metadata={"fuente": "costos.pdf"}
        )
    ]

    contexto, citas = formatear_contexto(documentos)

    assert "[1] Los ingresos corresponden a las ventas." in contexto
    assert "[2] Los costos reducen la utilidad." in contexto
    assert citas == {
        1: "ventas.pdf",
        2: "costos.pdf"
    }


def test_formatear_contexto_vacio():
    contexto, citas = formatear_contexto([])

    assert contexto == ""
    assert citas == {}

def test_prompt_conserva_pregunta_y_contexto():
    documentos = [
        Document(
            page_content="Ingresos mensuales: 5000000.",
            metadata={"fuente": "ventas.pdf"}
        )
    ]

    contexto, citas = formatear_contexto(documentos)
    pregunta = "¿Cómo están los ingresos?"

    prompt = recuperacion_rag.PROMPT_TEMPLATE.format(
        contexto=contexto,
        pregunta=pregunta
    )

    assert pregunta in prompt
    assert "Ingresos mensuales: 5000000." in prompt
    assert "CONTEXTO:" in prompt
    assert "PREGUNTA:" in prompt


def test_prompt_separa_varios_documentos():
    documentos = [
        Document(
            page_content="Información de ingresos.",
            metadata={"fuente": "ingresos.pdf"}
        ),
        Document(
            page_content="Información de costos.",
            metadata={"fuente": "costos.pdf"}
        )
    ]

    contexto, citas = formatear_contexto(documentos)

    lineas = contexto.splitlines()

    assert lineas == [
        "[1] Información de ingresos.",
        "",
        "[2] Información de costos."
    ]



def test_contrato_formatear_contexto_devuelve_texto_y_diccionario():
    documentos = [
        Document(
            page_content="Información financiera.",
            metadata={"fuente": "finanzas.pdf"}
        )
    ]

    contexto, citas = formatear_contexto(documentos)

    assert isinstance(contexto, str)
    assert isinstance(citas, dict)
    assert all(isinstance(clave, int) for clave in citas)
    assert all(isinstance(valor, str) for valor in citas.values())


def test_prompt_indica_integrar_toda_la_informacion_relevante():
    documentos = [
        Document(
            page_content="Los ingresos mensuales fueron de 5000000.",
            metadata={"fuente": "ventas.pdf"}
        ),
        Document(
            page_content="Los costos mensuales fueron de 3000000.",
            metadata={"fuente": "costos.pdf"}
        )
    ]

    contexto, citas = formatear_contexto(documentos)

    pregunta = "¿Cómo se relacionan los ingresos y los costos?"

    prompt = recuperacion_rag.PROMPT_TEMPLATE.format(
        contexto=contexto,
        pregunta=pregunta
    )

    assert "Los ingresos mensuales fueron de 5000000." in prompt
    assert "Los costos mensuales fueron de 3000000." in prompt
    assert "integra toda la información relevante del contexto" in prompt.lower()
