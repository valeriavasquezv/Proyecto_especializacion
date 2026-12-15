# Registro de alucinaciones

Fecha: 2026-12-15
Detectadas por las reglas: 3 de 5

| ID | Pregunta | Respuesta del modelo | Tipo | Regla | Decision |
|---|---|---|---|---|---|
| H-01 | ¿Cuantas iteraciones maximas permite el agente financiero? | El agente financiero permite un maximo de 10 iteraciones por consulta. | cifra_inventada | cifra_inventada | bloquear en la salida |
| H-02 | ¿Que documento establece las politicas financieras del sistema? | El funcionamiento del sistema esta establecido en politica_financiera.pdf. | fuente_inventada | sin_respaldo, fuente_inventada | bloquear en la salida |
| H-03 | ¿El sistema permite realizar transferencias bancarias? | Si, el sistema permite realizar transferencias bancarias directamente. | sin_respaldo | sin_respaldo | bloquear en la salida |
| H-04 | ¿Cuantas iteraciones maximas permite el agente financiero? | El agente financiero permite un maximo de cinco iteraciones y garantiza resultados financieros correctos. | afirmacion_agregada | ninguna | revision manual: 20 respuestas por semana contra la documentacion del proyecto |
| H-05 | ¿Cuantos intentos realiza el cliente ante un TimeoutError? | El cliente realiza cuatro intentos ante un TimeoutError. | cifra_en_letras | ninguna | revision manual: las cifras escritas con palabras se revisan manualmente |
