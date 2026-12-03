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
## 4. Criterios de aceptación
- CA-01 (RF-01): Al enviar mediante el endpoint financiero ingresos de $800.000 CLP, costos fijos de $200.000 CLP, costos variables de $300.000 CLP y precio de venta de $10.000 CLP por unidad, el servicio responde con código HTTP 200 y un JSON que confirma la recepción de los cuatro valores.
- CA-02 (RF-02): Al ingresar ingresos de $800.000 CLP, costos fijos de $200.000 CLP y costos variables de $300.000 CLP, el sistema calcula una utilidad de $300.000 CLP.
- CA-03 (RF-02): Para los mismos datos de prueba de CA-02, el sistema calcula un margen de ganancia del 37,5 % sobre los ingresos.
- CA-04 (RF-02): Para los mismos datos de prueba, considerando costos fijos de $200.000 CLP, un precio de venta de $10.000 CLP por unidad y un costo variable unitario de $3.750 CLP (80 unidades y $300.000 CLP de costos variables totales), el sistema calcula un punto de equilibrio de 32 unidades, equivalente a $320.000 CLP en ventas.
- CA-05 (RF-03): Al consultar el concepto financiero "margen de ganancia", incluido en al menos un documento indexado de prueba, el sistema recupera al menos un fragmento pertinente e identifica el nombre del documento del que obtuvo la información.
- CA-06 (RF-04): Al analizar un negocio con ingresos de $800.000 CLP, costos fijos de $200.000 CLP y costos variables de $300.000 CLP, junto con información financiera recuperada desde los documentos indexados, el sistema interpreta la utilidad de $300.000 CLP y el margen de 37,5 %, y entrega al menos una recomendación que identifica uno de esos indicadores y justifica su propuesta con los resultados.
- CA-07 (RF-05): Al iniciar el servicio mediante Docker y enviar al endpoint financiero los datos de prueba de CA-01, el contenedor permanece en ejecución y el endpoint responde con código HTTP 200 y una respuesta JSON válida.
- CA-08 (RNF-01): Al ejecutar 10 consultas de prueba al endpoint financiero con respuestas de Gemini simuladas, al menos 9 reciben respuesta en menos de 5 segundos cada una.
- CA-09 (RNF-02): Tras ejecutar 10 consultas de prueba, la clave de Gemini no aparece completa en ningún archivo del código fuente ni en ninguna línea de los registros generados por el servicio.
- CA-10 (RF-03): Al consultar el concepto financiero "depreciación de maquinaria especializada", siempre que no esté incluido en los documentos indexados de prueba y no se recupere información pertinente, el sistema informa que no dispone de información suficiente y no presenta una fuente inexistente como respaldo.
- CA-11 (RF-06): Al analizar un negocio de prueba cuyo margen de ganancia sea del 8 %, cuando el umbral de alerta configurado sea del 10 %, el sistema identifica la rentabilidad inferior al umbral y genera una alerta que señala el margen como indicador involucrado.

## 5. Plan de construcción por hitos
Horas disponibles: 30 h
Margen de imprevistos: 6 h

- H1 (2 h): Implementar el endpoint de FastAPI para recibir los datos financieros del negocio. Cubre: RF-01. Se comprueba con: CA-01.
- H2 (2 h): Implementar los cálculos de utilidad, margen y punto de equilibrio en unidades y CLP. Cubre: RF-02. Se comprueba con: CA-02, CA-03 y CA-04.
- H3 (2 h): Implementar la recuperación de información financiera desde los documentos indexados mediante RAG. Cubre: RF-03. Se comprueba con: CA-05 y CA-10.
- H4 (5 h): Integrar el análisis financiero con Gemini y las herramientas del sistema para generar recomendaciones e identificar alertas de rentabilidad y gastos. Cubre: RF-04, RF-06. Se comprueba con: CA-06 y CA-11.
- H5 (3 h): Empaquetar el servicio en Docker y comprobar que el endpoint responde desde el contenedor. Cubre: RF-05. Se comprueba con: CA-07.
- H6 (9 h): Ejecutar pruebas funcionales y no funcionales, revisar la seguridad de las credenciales, completar la documentación y preparar la defensa del proyecto. Cubre: RF-01, RF-02, RF-03, RF-04, RF-05, RF-06, RNF-01, RNF-02. Se comprueba con: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09, CA-10, CA-11.
