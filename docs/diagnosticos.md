
# Diagnóstico de integración – Bloque 39

## 1. Síntoma observado

Durante las pruebas de integración, la interfaz y la API respondieron correctamente a las solicitudes de salud.

Al probar consultas financieras, ambas rutas devolvieron un error HTTP 503.

El mensaje indicó que Gemini no estaba configurado porque la variable `GEMINI_API_KEY` se encontraba vacía.

También se detectaron inconsistencias en algunas pruebas simuladas al incorporar los contratos de ejecución.

## 2. Dónde estaba el problema

Se identificaron dos situaciones:

- **Configuración del modelo:** el servicio no tenía configurada una clave de Gemini.
- **Contratos entre componentes:** algunas pruebas de `tests/parciales/test_modelo.py` simulaban documentos mediante cadenas de texto, mientras que el recuperador real utiliza objetos `Document` de LangChain.

## 3. Causa identificada

El error HTTP 503 no correspondía a una falla de comunicación entre la interfaz y la API. Era el comportamiento esperado cuando Gemini no está configurado.

Por otra parte, las pruebas simuladas utilizaban una estructura diferente a la que realmente entrega Chroma:

- Estructura simulada anterior: `(str, float)`.
- Estructura real: `(Document, float)`.

Esta diferencia provocaba incumplimientos al validar los contratos.

## 4. Reparación realizada

Se implementaron las siguientes modificaciones:

- Creación de `servicio/contratos.py`.
- Implementación de `ContratoIncumplido` y la función `exigir()` utilizando Pydantic `TypeAdapter`.
- Validación de los resultados del recuperador RAG como `list[tuple[Document, float]]`.
- Validación de la respuesta del modelo como `str`.
- Adaptación de las pruebas simuladas para utilizar objetos `Document`.
- Creación de `tests/parciales/test_contratos.py` con cinco pruebas.
- Integración de un manejador específico para `ContratoIncumplido` en `servicio/errores.py`.

No se configuró Gemini, ya que las pruebas parciales no requieren conexión externa.

## 5. Qué previene que vuelva a ocurrir

Los contratos de ejecución permiten comprobar que los componentes intercambien datos con la estructura esperada.

Pydantic detecta datos incompatibles y genera un error específico.

El manejador de FastAPI registra el detalle técnico en los logs y entrega un mensaje genérico al usuario, evitando exponer información interna.

Las pruebas automatizadas permiten detectar cambios incompatibles entre componentes antes de realizar la integración completa.
