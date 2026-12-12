
import pytest
from langchain_core.documents import Document

from servicio.contratos import exigir, ContratoIncumplido

def test_contrato_acepta_documentos_validos():
    documento = Document(
        page_content="Información financiera.",
        metadata={"fuente": "manual.pdf"}
    )

    resultado = exigir(
        list[tuple[Document, float]],
        [(documento, 0.95)],
        "recuperar"
    )

    assert len(resultado) == 1
    assert resultado[0][0].page_content == "Información financiera."

def test_contrato_rechaza_documento_invalido():
    with pytest.raises(ContratoIncumplido):
        exigir(
            list[tuple[Document, float]],
            [("texto plano", 0.95)],
            "recuperar"
        )

def test_contrato_rechaza_puntaje_invalido():
    documento = Document(
        page_content="Información financiera.",
        metadata={"fuente": "manual.pdf"}
    )

    with pytest.raises(ContratoIncumplido):
        exigir(
            list[tuple[Document, float]],
            [(documento, "alto")],
            "recuperar"
        )

def test_contrato_acepta_respuesta_texto():
    resultado = exigir(
        str,
        "La rentabilidad mejoró.",
        "generar"
    )

    assert resultado == "La rentabilidad mejoró."

def test_contrato_rechaza_respuesta_no_textual():
    with pytest.raises(ContratoIncumplido):
        exigir(
            str,
            {"respuesta": "La rentabilidad mejoró."},
            "generar"
        )