# Ficha de Diseño Funcional

## 1. Problema de negocio

Los propietarios de micro y pequeñas empresas, como peluquerías, minimarkets, fruterías y otros negocios de barrio, muchas veces no cuentan con conocimientos técnicos en administración y finanzas. Esto dificulta que calculen correctamente sus precios de venta, consideren todos sus costos y gastos y conozcan la rentabilidad real de sus negocios.

Como consecuencia, pueden mantener precios que no cubren adecuadamente sus costos y obtener ganancias inferiores a las esperadas, incluso cuando tienen un alto volumen de ventas.

PymeCopilot AI busca facilitar la comprensión y el análisis de información financiera mediante un asistente basado en inteligencia artificial, herramientas de cálculo financiero y mecanismos de supervisión humana.

## 2. Requerimientos y alcance (MVP)

### 2.1 Requerimientos funcionales

- **RF-01:** Recibir consultas financieras de los usuarios mediante un endpoint de la API REST, utilizando un identificador de sesión y una pregunta de hasta 500 caracteres.

- **RF-02:** Calcular indicadores financieros básicos mediante una herramienta especializada, utilizando ingresos, costos y gastos proporcionados por el usuario. Los indicadores incluyen utilidad, margen de utilidad, porcentaje de costos sobre ingresos y porcentaje de gastos sobre ingresos.

- **RF-03:** Consultar y proporcionar explicaciones de conceptos financieros disponibles en la base de conocimientos del sistema, incluyendo liquidez, EBITDA, capital de trabajo, punto de equilibrio y margen de utilidad.

- **RF-04:** Utilizar un agente de inteligencia artificial para interpretar consultas financieras, seleccionar las herramientas disponibles y entregar respuestas comprensibles. Los cálculos financieros deben pasar por un mecanismo de aprobación humana antes de ejecutarse.

- **RF-05:** Ejecutar la API y la interfaz de usuario mediante contenedores Docker, permitiendo la comunicación entre ambos servicios.

- **RF-06:** Mantener el contexto de las conversaciones mediante un identificador de sesión, permitiendo continuar una interacción financiera.

### 2.2 Requerimientos no funcionales

- **RNF-01:** El endpoint de consulta debe responder en menos de 5 segundos en al menos 9 de cada 10 solicitudes de prueba, utilizando respuestas simuladas del modelo para medir el rendimiento de la API sin depender de la latencia externa de Gemini.

- **RNF-02:** La clave de acceso a Gemini debe almacenarse mediante variables de entorno y no quedar expuesta en el código fuente ni en los registros de ejecución.

### 2.3 Alcance

**Imprescindible:**
- RF-01: recepción de consultas financieras.
- RF-02: cálculo de indicadores financieros.
- RF-03: consulta de conceptos financieros.
- RF-04: agente de IA y aprobación humana.
- RF-05: ejecución mediante Docker.
- RF-06: continuidad de conversaciones por sesión.

**Fuera del alcance del MVP actual:**
- Cálculo del punto de equilibrio como herramienta automatizada.
- Integración del módulo RAG con el agente supervisado.
- Generación de alertas automáticas de rentabilidad y gastos.
- Generación de informes financieros descargables.
- Integración con sistemas contables externos.

**Nota sobre RAG:** El proyecto cuenta con un módulo independiente de recuperación documental utilizando Chroma, embeddings y filtrado de información. Sin embargo, todavía no se encuentra integrado como herramienta del agente supervisado, por lo que no se considera una funcionalidad integrada del MVP.

## 3. Arquitectura de la solución

**Modelo de inteligencia artificial:** Se utiliza Gemini mediante API para interpretar consultas financieras y coordinar el uso de herramientas. También se dispone de un modelo simulado para ejecutar pruebas sin depender de servicios externos.

**Agente supervisado:** Se utiliza LangChain y LangGraph para construir un agente que puede utilizar herramientas financieras y gestionar aprobaciones humanas mediante Human-in-the-Loop (HITL).

**Herramientas financieras:** Se dispone de una herramienta para calcular utilidad, margen de utilidad y porcentajes de costos y gastos, además de una herramienta para consultar definiciones financieras mediante un diccionario de conceptos.

**Memoria:** Se utiliza un mecanismo de persistencia en memoria para mantener el contexto de las conversaciones asociadas a cada sesión.

**RAG:** Se dispone de un módulo independiente basado en Chroma y Google Generative AI Embeddings para recuperar información desde documentos financieros, evaluar relevancia, filtrar contenido sospechoso y generar respuestas con referencias a las fuentes.

**Exposición:** Se utiliza FastAPI para recibir consultas financieras, procesarlas mediante el agente supervisado y entregar respuestas estructuradas.

**Interfaz:** Se dispone de una interfaz independiente que se comunica con la API mediante la dirección interna `http://api:8000`.

**Empaquetado:** Se utiliza Docker Compose para ejecutar los servicios de API e interfaz en contenedores separados, con configuración mediante variables de entorno.

**Diagrama:** `docs/diagrama_arquitectura.png`

## 4. Criterios de aceptación

- **CA-01 (RF-01):** Al enviar una consulta financiera válida mediante `POST /consultas`, incluyendo un `session_id` y una pregunta no vacía de hasta 500 caracteres, la API procesa la solicitud y devuelve una respuesta JSON con el identificador de sesión y un estado de procesamiento.

- **CA-02 (RF-01):** Al enviar una solicitud sin el campo `pregunta` o con una pregunta vacía, la API rechaza la solicitud con código HTTP 422.

- **CA-03 (RF-01):** Al enviar una pregunta de exactamente 500 caracteres, la API acepta la longitud máxima establecida en el contrato de entrada.

- **CA-04 (RF-02):** Al utilizar ingresos de $800.000 CLP, costos de $300.000 CLP y gastos de $200.000 CLP, la herramienta calcula una utilidad de $300.000 CLP.

- **CA-05 (RF-02):** Para los mismos datos de CA-04, la herramienta calcula un margen de utilidad de 37,5 %, un porcentaje de costos de 37,5 % y un porcentaje de gastos de 25 %.

- **CA-06 (RF-03):** Al consultar el concepto financiero "margen de utilidad", el agente puede utilizar la herramienta de consulta de conceptos y entregar su definición disponible en la base de conocimientos.

- **CA-07 (RF-04):** Cuando el agente solicita ejecutar la herramienta de cálculo financiero, la API devuelve el estado `pendiente_aprobacion` antes de presentar el cálculo como resultado aprobado.

- **CA-08 (RF-04):** Al aprobar una operación mediante `POST /consultas/{session_id}/decision`, el agente reanuda el procesamiento y entrega la respuesta correspondiente.

- **CA-09 (RF-04):** Al rechazar una operación mediante el endpoint de decisión, el sistema devuelve el estado `rechazado` y no presenta el cálculo como un resultado aprobado.

- **CA-10 (RF-05):** Al iniciar los servicios mediante Docker Compose, la API debe permanecer disponible y responder correctamente a una solicitud `GET /salud` con código HTTP 200.

- **CA-11 (RF-05):** La interfaz debe poder comunicarse con la API utilizando la dirección interna `http://api:8000`.

- **CA-12 (RF-06):** Al realizar dos consultas con el mismo identificador de sesión, el sistema debe utilizar el mismo contexto de conversación durante la interacción.

- **CA-13 (RNF-01):** Al ejecutar 10 consultas de prueba al endpoint utilizando respuestas simuladas, al menos 9 deben responder en menos de 5 segundos cada una.

- **CA-14 (RNF-02):** La clave de Gemini no debe aparecer completa en el código fuente ni en los registros generados durante las pruebas.

## 5. Plan de construcción por hitos

Horas disponibles: 30 h.

Margen de imprevistos: 6 h.

- **H1 (2 h):** Implementar y validar el endpoint de FastAPI para recibir consultas financieras. Cubre RF-01. Se comprueba con CA-01, CA-02 y CA-03.

- **H2 (2 h):** Implementar y validar los cálculos de utilidad, margen y porcentajes de costos y gastos. Cubre RF-02. Se comprueba con CA-04 y CA-05.

- **H3 (2 h):** Implementar la consulta de conceptos financieros disponibles. Cubre RF-03. Se comprueba con CA-06.

- **H4 (5 h):** Construir el agente supervisado, integrar las herramientas financieras y gestionar las aprobaciones humanas. Cubre RF-04. Se comprueba con CA-07, CA-08 y CA-09.

- **H5 (3 h):** Empaquetar la API y la interfaz mediante Docker Compose. Cubre RF-05. Se comprueba con CA-10 y CA-11.

- **H6 (9 h):** Validar la continuidad de las conversaciones, ejecutar pruebas funcionales y no funcionales, revisar la seguridad de las credenciales, completar la documentación y preparar la defensa. Cubre RF-06, RNF-01 y RNF-02. Se comprueba con CA-12, CA-13 y CA-14.