from langchain_core.documents import Document
from src import recuperacion_rag as rag


print("\n=== DIAGNOSTICO BLOQUE 39 ===")

# 1. Simular documentos recuperados
documentos = [
    Document(
        page_content="El margen de utilidad se calcula dividiendo la utilidad por las ventas y multiplicando por 100.",
        metadata={"fuente": "guia_financiera.pdf"}
    ),
    Document(
        page_content="La utilidad corresponde a la diferencia entre ingresos y costos.",
        metadata={"fuente": "conceptos_financieros.pdf"}
    )
]

print("\n1. DOCUMENTOS DE PRUEBA")
for documento in documentos:
    print("Tipo:", type(documento).__name__)
    print("Contenido:", documento.page_content)
    print("Metadatos:", documento.metadata)


# 2. Formatear contexto y citas
contexto, citas = rag.formatear_contexto(documentos)

print("\n2. FORMATEAR CONTEXTO")
print("Contexto:", contexto)
print("Citas:", citas)


# 3. Filtrar documentos sospechosos
limpios, descartados = rag.filtrar_documentos_sospechosos(documentos)

print("\n3. FILTRADO")
print("Documentos aceptados:", len(limpios))
print("Documentos descartados:", len(descartados))


# 4. Construir el prompt
prompt = rag.PROMPT_TEMPLATE.format(
    contexto=contexto,
    pregunta="¿Cómo se calcula el margen de utilidad?"
)

print("\n4. PROMPT")
print(prompt)


# 5. Simular recuperación y respuesta del modelo
rag.recuperar_documentos_con_puntajes = (
    lambda pregunta, k=2: [(documento, 0.90) for documento in documentos[:k]]
)

rag.consultar_modelo = (
    lambda pregunta, system_instruction="": (
        "El margen de utilidad se calcula dividiendo "
        "la utilidad por las ventas y multiplicando por 100. [1]"
    )
)

respuesta, fuentes = rag.generar_respuesta(
    "¿Cómo se calcula el margen de utilidad?"
)

print("\n5. GENERAR RESPUESTA")
print("Respuesta:", respuesta)
print("Fuentes utilizadas:", fuentes)

print("\n=== FIN DEL DIAGNOSTICO ===")
