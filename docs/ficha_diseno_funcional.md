# Ficha de Diseño Funcional

## 1. Problema de negocio
Los propietarios de micro y pequeñas empresas, como peluquerías, minimarkets,fruterías y otros negocios de barrio, muchas veces no cuentan con conocimientos técnicos en administración y finanzas. Esto dificulta que calculen correctamente sus precios de venta, consideren todos sus costos y gastos y conozcan la rentabilidad real de sus negocios. Como consecuencia, pueden mantener precios que no cubren adecuadamente sus costos y obtener ganancias inferiores a las esperadas, incluso cuando tienen un alto volumen de ventas. Se espera que los propietarios puedan utilizar sus propios datos para tomar decisiones informadas, gestionar mejor sus recursos y generar ganancias sostenibles.

## 2. Requerimientos y alcance (MVP)
### Requerimientos funcionales
- RF-01: Recibir datos financieros de una empresa mediante un endpoint de la API.
- RF-02: Calcular utilidad, margen de ganancia y punto de equilibrio en unidades y pesos chilenos (CLP), utilizando los ingresos, costos fijos, costos variables y precio de venta proporcionados.
- RF-03: Recuperar información financiera relevante desde documentos mediante un sistema RAG.
- RF-04: Analizar los indicadores financieros calculados y generar recomendaciones utilizando inteligencia artificial, considerando la información recuperada.
- RF-05: Ejecutar el servicio dentro de un contenedor Docker.
- RF-06: Identificar alertas relacionadas con problemas de rentabilidad y gastos.
- RF-07: Generar informes financieros descargables.
- RF-08: Conectar con sistemas contables externos para obtener información financiera.

### Requerimientos no funcionales
- RNF-01: El endpoint de consulta debe responder en menos de 5 segundos en al menos 9 de cada 10 solicitudes de prueba, utilizando respuestas simuladas del modelo para medir el rendimiento de la API sin depender de la latencia externa de Gemini. Se comprobará ejecutando 10 solicitudes y registrando sus tiempos de respuesta.

- RNF-02: La clave de acceso a Gemini debe almacenarse mediante variables de entorno y no quedar expuesta en el código fuente ni en los registros de ejecución. Se comprobará revisando el repositorio y los registros generados durante 10 consultas de prueba, verificando que ninguno contenga la clave completa.

### Alcance

Imprescindible: RF-01, RF-02, RF-03, RF-04, RF-05.

Deseable: RF-06.

Fuera de alcance: RF-07 (no cabe en el presupuesto disponible para el MVP), RF-08 (requiere conexión con sistemas y datos reales).

## 3. Arquitectura de la solución
Modelo: Se utilizará Gemini mediante API para interpretar las consultas y generar respuestas financieras, utilizando una clave almacenada en el archivo .env.

Vector store: Se utilizará Chroma persistido en la carpeta vectorstore/ para almacenar y recuperar fragmentos de documentos financieros previamente indexados.

Orquestación: Se utilizará LangChain mediante un agente basado en llamadas a herramientas (tool calling), que coordinará el modelo Gemini con las herramientas de cálculo de indicadores financieros y recuperación de información mediante RAG.

Exposición: Se utilizará FastAPI mediante un endpoint de consulta para recibir las solicitudes financieras de los usuarios y entregar las respuestas generadas por el agente.

Empaquetado: Se utilizará Docker para ejecutar el servicio dentro de un contenedor, manteniendo la carpeta vectorstore/ como volumen persistente y suministrando las claves mediante variables de entorno.

Diagrama: docs/diagrama_arquitectura.png

## 4. Criterios de aceptación
[PENDIENTE: se completa en el Bloque 34]

## 5. Plan de construcción por hitos
[PENDIENTE: se completa en el Bloque 34]
