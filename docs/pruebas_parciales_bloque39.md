# Bloque 39: Plan de pruebas parciales – PymeCopilot AI

## 1. Objetivo

Probar individualmente los componentes de la cadena RAG de PymeCopilot AI, verificando sus entradas, salidas y contratos antes de la integración completa.

## 2. Plan de pruebas parciales

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|---|---|---|---|---|---|---|
| recuperar_documentos_con_puntajes | Pregunta y cantidad k | Lista de pares (Document, puntaje) | Chroma y embeddings simulados | tests/parciales/test_recuperar.py | Alterar estructura de resultados | Pendiente |
| formatear_contexto | Lista de Document | Contexto y diccionario de citas | Documentos creados en pruebas | tests/parciales/test_prompt.py | Omitir numeración de documentos | Pendiente |
| construir_prompt | Pregunta y cantidad k | Prompt y diccionario de citas | Recuperador simulado | tests/parciales/test_prompt.py | Eliminar pregunta del prompt | Pendiente |
| filtrar_documentos_sospechosos | Lista de Document | Documentos limpios y descartados | Documentos creados en pruebas | tests/parciales/test_cadena.py | Permitir instrucciones sospechosas | Pendiente |
| generar_respuesta | Pregunta y cantidad k | Respuesta textual y fuentes utilizadas | Recuperador y modelo simulados | tests/parciales/test_modelo.py | Devolver respuesta de tipo incorrecto | Pendiente |
| contratos | Tipo esperado, valor y componente | Valor validado o excepción | Datos de prueba | tests/parciales/test_contratos.py | Aceptar un tipo incorrecto | Pendiente |

## 3. Tipos de pruebas

- Comportamiento: verifican entradas normales.
- Casos límite: verifican entradas vacías, ausencia de resultados y datos inválidos.
- Contrato: verifican estructura, tipos y formato de las salidas.

Cada archivo debe contener al menos tres pruebas, incluida una prueba cuyo nombre comience por test_contrato.

## 4. Aislamiento

Las pruebas utilizarán monkeypatch, documentos Document creados localmente y modelos y recuperadores simulados.

No dependerán de conexiones reales con Gemini, claves externas, servicios de red ni Docker.

## 5. Registro de defectos

Los defectos se introducirán sobre copias temporales del proyecto mediante verificar_defectos.py.

Las columnas de defecto y detección se actualizarán después de comprobar los resultados reales.

## 6. Verificación final

Se utilizará verificar_parciales.py para comprobar las cinco reglas:

- PAR-1: plan completo y archivos existentes.
- PAR-2: mínimo tres pruebas y una de contrato por archivo.
- PAR-3: aislamiento.
- PAR-4: pruebas aprobadas.
- PAR-5: defectos detectados.
