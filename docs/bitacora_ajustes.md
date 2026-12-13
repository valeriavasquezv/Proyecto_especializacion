# Bitácora de ajustes

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | Se incorporaban documentos con baja relevancia cuando otro documento superaba el umbral. | Recuperación RAG | Se agregó filtrado individual de documentos con umbral 0.52. La prueba unitaria de filtrado individual pasó después del cambio. | 12 de 12 | 12 de 12 | conservar |
| 2 | El prompt no indicaba explícitamente integrar información de varios documentos. | Prompt | Se agregó una instrucción para integrar toda la información relevante del contexto. La prueba unitaria de la instrucción pasó después del cambio. | 12 de 12 | 12 de 12 | conservar |
| 3 | Un umbral demasiado bajo (0.10) permitió aceptar documentos poco relevantes. | Umbral de relevancia RAG | Se redujo temporalmente de 0.52 a 0.10. La prueba de regresión detectó el problema y se restauró 0.52. | 12 de 12 | 12 de 12 | descartar |
| 4 | No se habían probado consultas financieras formuladas con otras palabras ni consultas adicionales fuera de alcance. | Escenarios de control E2E | Se agregaron E-13 y E-14, ampliando la cobertura de 12 a 14 escenarios. | 12 de 12 | 14 de 14 | conservar |


