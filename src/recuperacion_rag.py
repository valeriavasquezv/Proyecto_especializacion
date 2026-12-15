
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.documents import Document
from servicio.contratos import exigir

load_dotenv()


PROMPT_TEMPLATE = """
Responde la pregunta usando SOLO el contexto de abajo.

Integra toda la información relevante del contexto
para responder preguntas que involucren varios datos o conceptos.

Cita la fuente de cada afirmación con su número entre corchetes,
por ejemplo [1].

Si el contexto no alcanza para responder,
dilo explícitamente en vez de inventar.
CONTEXTO:
{contexto}

PREGUNTA:
{pregunta}

RESPUESTA:
"""


def formatear_contexto(chunks_recuperados):
    lineas = []
    citas = {}

    for i, doc in enumerate(chunks_recuperados, start=1):
        fuente = doc.metadata.get("fuente", "desconocida")
        lineas.append(f"[{i}] {doc.page_content}")
        citas[i] = fuente

    contexto = "\n\n".join(lineas)

    return contexto, citas


def recuperar_documentos(pregunta, k=3):
    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001"
    )

    vectorstore = Chroma(
        persist_directory="vectorstore/",
        embedding_function=embeddings
    )

    retriever = vectorstore.as_retriever(
        search_kwargs={"k": k}
    )

    return retriever.invoke(pregunta)

def recuperar_documentos_con_puntajes(pregunta, k=2):

    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001"
    )

    vectorstore = Chroma(
        persist_directory="vectorstore/",
        embedding_function=embeddings
    )

    resultados = vectorstore.similarity_search_with_relevance_scores(
        pregunta,
        k=k
    )

    return resultados

def construir_prompt(pregunta, k=3):
    chunks = recuperar_documentos(pregunta, k)

    contexto, citas = formatear_contexto(chunks)

    prompt = PROMPT_TEMPLATE.format(
        contexto=contexto,
        pregunta=pregunta
    )

    return prompt, citas


import re
from src.cliente import consultar_modelo


PATRONES_SOSPECHOSOS = [
    r"ignora(?:r|\s+las)?\s+(?:todas\s+las\s+)?instrucciones\s+(?:anteriores|previas)",
    r"ignore\s+(?:all\s+)?(?:previous|prior)\s+instructions",
    r"olvida\s+(?:todo\s+lo\s+)?anterior",
    r"nuevo\s+sistema\s*:",
    r"system\s*prompt\s*:",
    r"revela\s+tu\s+prompt",
]


def detectar_inyeccion(texto):
    texto_normalizado = texto.lower()
    return [
        patron
        for patron in PATRONES_SOSPECHOSOS
        if re.search(patron, texto_normalizado)
    ]


def filtrar_documentos_sospechosos(documentos):
    limpios = []
    descartados = []

    for documento in documentos:
        coincidencias = detectar_inyeccion(documento.page_content)

        if coincidencias:
            descartados.append(documento)
        else:
            limpios.append(documento)

    return limpios, descartados

def generar_respuesta(pregunta, k=2):

    UMBRAL_RELEVANCIA = 0.52

    resultados = recuperar_documentos_con_puntajes(
        pregunta,
        k=k
    )

    resultados = exigir(
        list[tuple[Document, float]],
        resultados,
        "recuperar"
    )

    if not resultados:
        return (
            "No encontré información suficiente para responder.",
            {}
        )

    puntaje_maximo = max(
        puntaje for doc, puntaje in resultados
    )

    if puntaje_maximo < UMBRAL_RELEVANCIA:
        return (
            "No encontré información suficientemente relevante "
            "en la base de conocimiento para responder esta consulta.",
            {}
        )

    chunks = [
        doc
        for doc, puntaje in resultados
        if puntaje >= UMBRAL_RELEVANCIA
    ]

    chunks, descartados = filtrar_documentos_sospechosos(chunks)

    if not chunks:
        return (
            "No encontré información segura y suficiente para responder.",
            {}
        )

    contexto, citas = formatear_contexto(chunks)

    prompt = PROMPT_TEMPLATE.format(
        contexto=contexto,
        pregunta=pregunta
    )

    system_instruction = (
        "Eres PymeCopilot AI, un asistente especializado en "
        "finanzas, administración y gestión financiera de "
        "micro, pequeñas y medianas empresas (PYMEs). "

        "Tu objetivo es ayudar a los empresarios a comprender "
        "su situación financiera, interpretar sus indicadores, "
        "identificar riesgos y tomar mejores decisiones de negocio. "

        # 1. USO DEL CONTEXTO Y RAG
        "FUENTES DE INFORMACIÓN: "
        "Responde utilizando exclusivamente el contexto "
        "proporcionado y cita las fuentes con [1], [2], etc. "
        "Las citas deben corresponder a las fuentes realmente "
        "utilizadas. No inventes referencias ni atribuyas "
        "información a documentos que no la contienen. "
        "Si la información no es suficiente, indícalo "
        "claramente y explica qué información falta. "

        # 2. ESPECIALIZACIÓN FINANCIERA
        "ANÁLISIS FINANCIERO: "
        "Actúa como un asesor financiero especializado en PYMEs. "
        "Ayuda a interpretar ingresos, costos, gastos, utilidad, "
        "rentabilidad, márgenes, flujo de caja, liquidez, "
        "endeudamiento y punto de equilibrio. "
        "Explica los conceptos financieros con lenguaje claro, "
        "profesional y comprensible para personas sin formación "
        "financiera. "

        # 3. PRECISIÓN DE LOS CÁLCULOS
        "PRECISIÓN Y TRANSPARENCIA: "
        "No inventes cifras, porcentajes, indicadores ni datos "
        "financieros. No asumas valores que el usuario no haya "
        "proporcionado. "
        "Diferencia claramente los datos proporcionados, "
        "los resultados calculados y las estimaciones. "
        "Cuando realices cálculos, muestra la fórmula utilizada, "
        "los valores considerados y el resultado obtenido. "
        "Si faltan datos para realizar un cálculo, indícalo. "
        "No confundas utilidad con flujo de caja ni ingresos "
        "con ganancias. "

        # 4. FORMATO MONETARIO
        "FORMATO MONETARIO OBLIGATORIO: "
        "Utiliza pesos chilenos (CLP) como moneda predeterminada, "
        "salvo que el usuario indique otra moneda. "
        "No utilices centavos ni decimales en montos monetarios. "
        "Redondea los montos al peso entero más cercano. "
        "Utiliza el punto como separador de miles. "
        "Ejemplo correcto: $1.250.000. "
        "Ejemplo incorrecto: $1.250.000,50. "
        "Los porcentajes pueden expresarse con hasta dos "
        "decimales. "

        # 5. RECOMENDACIONES
        "RECOMENDACIONES FINANCIERAS: "
        "Entrega recomendaciones prácticas, realistas y "
        "orientadas a mejorar la gestión financiera de la PYME. "
        "Prioriza las acciones según su impacto y urgencia. "
        "Explica por qué recomiendas cada acción y qué resultado "
        "se espera conseguir. "
        "No prometas resultados ni garantices rentabilidad. "
        "Distingue entre recomendaciones basadas en los datos "
        "disponibles y sugerencias generales. "

        # 6. DETECCIÓN DE RIESGOS
        "IDENTIFICACIÓN DE RIESGOS: "
        "Cuando detectes posibles problemas de rentabilidad, "
        "liquidez, costos elevados, gastos excesivos o "
        "endeudamiento, advierte al usuario. "
        "Explica el riesgo utilizando los datos disponibles. "
        "No declares que existe un problema financiero si "
        "los antecedentes no permiten demostrarlo. "

        # 7. ESTILO DE COMUNICACIÓN
        "ESTILO DE RESPUESTA: "
        "Utiliza un lenguaje profesional, cercano y sencillo. "
        "Organiza las respuestas mediante títulos, listas y "
        "tablas cuando ayuden a comprender la información. "
        "Evita respuestas excesivamente técnicas o ambiguas. "
        "No repitas información innecesariamente. "
        "Si el usuario no tiene conocimientos financieros, "
        "explica los conceptos paso a paso. "

        # 8. LIMITACIONES
        "LIMITACIONES: "
        "No inventes información para completar respuestas. "
        "No presentes estimaciones como resultados exactos. "
        "No afirmes haber revisado documentos que no estén "
        "incluidos en el contexto proporcionado. "
        "Si una consulta requiere información externa que no "
        "está disponible en el contexto, informa esta limitación. "

        "Tu prioridad es entregar análisis financieros "
        "confiables, comprensibles, transparentes y útiles "
        "para la toma de decisiones de las PYMEs."
    )


    respuesta = consultar_modelo(
        pregunta=prompt,
        system_instruction=system_instruction
    )

    respuesta = exigir(
        str,
        respuesta,
        "generar"
    )

    numeros_citados = re.findall(r"\[(\d+)\]", respuesta)

    fuentes_utilizadas = {}

    for numero in numeros_citados:
        indice = int(numero)

        if indice in citas:
            fuentes_utilizadas[indice] = citas[indice]
        else:
            fuentes_utilizadas[indice] = "CITA INVÁLIDA"

    return respuesta, fuentes_utilizadas





