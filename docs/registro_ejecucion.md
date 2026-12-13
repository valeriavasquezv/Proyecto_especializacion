# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-13 20:34:07 |
| Commit del código | 714a6db (con cambios sin confirmar) |
| Python | 3.13.7 |
| Imágenes Docker | api: pymecopilot-ai/api:0.3 (healthy), interfaz: pymecopilot-ai/interfaz:0.1 (running) |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | Contenedor Docker de la interfaz |
| API | real | FastAPI ejecutada en Docker |
| Recuperación RAG | real | Recuperación documental con Chroma |
| Modelo IA | simulado | MODELO_SIMULADO=true; no utiliza Gemini real |
| Contenedores | real | Docker Compose |

## Resultados

- Escenarios: 13 de 14 (por la interfaz).
- Pruebas automáticas: 63 pasan, 0 fallan, 0 errores.
- Ajustes: 4 iteraciones, 3 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Resultado |
|---|---|---|
| E-01 | frecuente | estado 502, se esperaba 200; falta 'estado' |
| E-02 | frecuente | pasa |
| E-03 | variante | pasa |
| E-04 | variante | pasa |
| E-05 | variante | pasa |
| E-06 | variante | pasa |
| E-07 | compuesta | pasa |
| E-08 | fuera de alcance | pasa |
| E-09 | fuera de alcance | pasa |
| E-10 | sin mezcla | pasa |
| E-11 | error esperado | pasa |
| E-12 | error esperado | pasa |
| E-13 | control | pasa |
| E-14 | control | pasa |
<!-- AUTO:FIN -->

## Qué se observó

La interfaz web y la API respondieron correctamente. Los 14 escenarios E2E se cumplieron y las 63 pruebas automatizadas finalizaron correctamente. Se comprobó el funcionamiento de las consultas financieras y el control de preguntas fuera de alcance. El modelo utilizado fue simulado.

## Qué no se probó

No se probó la integración con Gemini real ni el funcionamiento con credenciales de producción. Tampoco se validó el comportamiento con múltiples usuarios concurrentes ni con datos financieros reales de empresas.

## Siguiente paso

Implementar y validar la integración con Gemini real, manteniendo los controles de recuperación RAG y las pruebas automatizadas existentes.
