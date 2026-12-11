# PymeCopilot AI

Agente inteligente para la gestión financiera empresarial.

PymeCopilot AI es un prototipo de asistente financiero empresarial desarrollado como proyecto integrador de la Especialización en Desarrollo con IA Generativa de Accenture.

Utiliza Python, Google Gemini y herramientas financieras deterministas para interpretar consultas, calcular indicadores y entregar explicaciones que apoyen la toma de decisiones en PYMEs.

## Requisitos

Para ejecutar el proyecto mediante Docker Compose necesitas:

- Docker Desktop instalado y en ejecución.
- Docker Compose. Puedes comprobarlo con `docker compose version`.
- Git, para clonar el repositorio.
- Conexión a internet para descargar las imágenes base y construir los servicios.
- Los puertos `8000` y `8080` disponibles en tu equipo.

No es necesario instalar Python localmente para ejecutar los servicios mediante Docker.

Para ejecutar los verificadores del proyecto desde tu equipo, necesitas Python y las dependencias correspondientes.

## Configuración

### 1. Clonar el repositorio

```powershell
git clone https://github.com/valeriavasquezv/Proyecto_especializacion.git
cd Proyecto_especializacion
```

### 2. Crear el archivo de configuración

Copia el archivo de ejemplo:

```powershell
Copy-Item .env.example .env
```

El archivo `.env` contiene las variables de configuración utilizadas por Docker Compose.

Las variables son:

- **GEMINI_API_KEY** (secreto): clave de acceso a Google Gemini API. Se obtiene desde [Google AI Studio](https://aistudio.google.com/app/apikey). Es opcional para iniciar los servicios, pero necesaria para realizar consultas que utilizan el modelo Gemini.
- **ENTORNO** (configuración): identifica el entorno de ejecución. Su valor predeterminado es `desarrollo`.

Si no configuras `GEMINI_API_KEY`, la API puede iniciar normalmente, pero las consultas que requieren Gemini responderán con HTTP 503 indicando que el modelo no está configurado.

El archivo `.env` contiene información privada y no debe publicarse ni subirse al repositorio. El archivo `.env.example` sirve como referencia y no contiene credenciales reales.

### 3. Arquitectura de servicios

El proyecto utiliza dos servicios:

- **api:** ejecuta la API desarrollada con FastAPI y contiene la lógica del agente financiero.
- **interfaz:** proporciona una interfaz web básica y se comunica con la API mediante la dirección interna `http://api:8000`.

Docker Compose administra la red interna, las variables de entorno, los puertos y el orden de arranque de los servicios.

## Cómo arrancar

Desde la carpeta raíz del proyecto, ejecuta:

```powershell
docker compose up -d --build
```

Este comando construye las imágenes y levanta los dos servicios en segundo plano.

Para comprobar el estado de los contenedores:

```powershell
docker compose ps
```

Los servicios deben aparecer en ejecución. La API debe mostrar el estado `healthy`.

### Direcciones disponibles

- **Interfaz web:** http://localhost:8080
- **API:** http://localhost:8000
- **Documentación interactiva de la API:** http://localhost:8000/docs
- **Estado de salud de la API:** http://localhost:8000/salud
- **Estado de la interfaz:** http://localhost:8080/salud

## Cómo comprobar que funciona

Realiza las siguientes comprobaciones después de iniciar los servicios.

### 1. Verificar el estado de los contenedores

```powershell
docker compose ps
```

La salida debe mostrar los servicios `api` e `interfaz` activos. La API debe aparecer como `healthy`.

### 2. Comprobar la API

Abre en el navegador:

http://localhost:8000/salud

La respuesta debe mostrar el estado de la API, el entorno de ejecución y el estado de configuración del modelo.

Si Gemini no está configurado, aparecerá:

```json
{
  "estado": "ok",
  "entorno": "desarrollo",
  "modelo": "sin clave"
}
```

### 3. Comprobar la interfaz

Abre:

http://localhost:8080

Debe aparecer la página de PymeCopilot AI con el campo para escribir una consulta financiera.

También puedes comprobar el estado de la interfaz desde:

http://localhost:8080/salud

### 4. Comprobar la comunicación entre servicios

Cuando Gemini no está configurado, una consulta financiera puede responder con HTTP 503 y el mensaje que indica que falta `GEMINI_API_KEY`.

Esta respuesta es esperada: significa que la API recibió la solicitud, pero no puede ejecutar una consulta que requiere el modelo.

### 5. Ejecutar los verificadores

Desde la raíz del repositorio, con el entorno Python correspondiente y las dependencias instaladas, puedes ejecutar:

Verificar los Dockerfiles:

```powershell
python verificar_dockerfile.py
python verificar_dockerfile.py interfaz/Dockerfile
```

Comprobar que no existan secretos:

```powershell
python buscar_secretos.py pymecopilot-ai/api:0.3
```

Verificar la composición completa:

```powershell
python verificar_stack.py
```

El verificador de la composición ejecuta siete comprobaciones sobre la configuración, el arranque, el estado de los servicios, la comunicación entre la interfaz y la API, los casos de prueba y el apagado limpio.

El resultado esperado es:

`7 de 7 comprobaciones cumplidas`

Cuando Gemini no está configurado, los casos V-02 y V-03 se omiten porque requieren acceso al modelo.

## Cómo detener

Para detener y eliminar los contenedores y la red creados por Docker Compose, ejecuta desde la carpeta raíz:

```powershell
docker compose down
```

Este comando no elimina el código fuente, los archivos de configuración ni las imágenes construidas.

## Problemas frecuentes

- **Error `port is already allocated`:** significa que otro proceso o contenedor está utilizando el puerto `8000` o `8080`. Comprueba los puertos ocupados y detén el servicio que genera el conflicto, o modifica el puerto publicado en `compose.yaml` y actualiza las direcciones correspondientes de esta documentación.

- **La API muestra `modelo: sin clave`:** significa que no se configuró `GEMINI_API_KEY` en `.env`. Es normal si todavía no se desea conectar Gemini. Para habilitar las consultas que requieren el modelo, agrega una clave válida y recrea los servicios con `docker compose up -d`.

- **Error HTTP 503 al realizar una consulta:** si el mensaje indica que Gemini no está configurado, verifica que hayas definido `GEMINI_API_KEY` en `.env`. Sin esa clave, las consultas que requieren el modelo no pueden ejecutarse.

- **Error HTTP 502 en la interfaz:** significa que la interfaz no pudo comunicarse con la API. Comprueba que ambos servicios estén activos con `docker compose ps` y revisa los registros mediante `docker compose logs api` y `docker compose logs interfaz`.

- **Los servicios no inician:** revisa los registros con `docker compose logs` y comprueba que Docker Desktop esté funcionando y que los puertos publicados estén disponibles.

---

### Componentes principales del proyecto

- **Agente financiero:** interpreta consultas y utiliza herramientas según la solicitud.
- **Indicadores financieros:** calcula utilidad, margen de utilidad y porcentajes de costos y gastos.
- **Conceptos financieros:** permite consultar definiciones como EBITDA, liquidez y capital de trabajo.
- **Memoria conversacional:** mantiene contexto por sesión durante la ejecución.
- **Recuperación RAG:** recupera información documental mediante ChromaDB, evalúa la relevancia de los documentos e identifica fuentes.
- **Seguridad RAG:** incorpora un filtro basado en patrones para detectar documentos con instrucciones sospechosas.
- **Trazabilidad:** registra metadatos técnicos de las interacciones.
- **Supervisión humana:** incorpora mecanismos de interrupción y aprobación de operaciones mediante HumanInTheLoopMiddleware.

**Estado de integración:** el agente financiero incorpora supervisión humana en la ejecución de herramientas. El módulo RAG se encuentra implementado como componente separado del flujo principal del agente.

### Tecnologías

- Python 3.13.7
- FastAPI
- Docker y Docker Compose
- Google Gemini API
- LangChain y LangGraph
- ChromaDB
- Pydantic
- Python-dotenv
- NumPy
- ONNX Runtime
- Pytest

### Limitaciones actuales

- Memoria conversacional sin persistencia entre reinicios.
- Funcionalidades financieras acotadas a las herramientas implementadas.
- Recuperación RAG disponible como módulo separado del flujo principal del agente.
- Filtro de inyección de instrucciones basado en patrones conocidos; no constituye una protección exhaustiva.
- Supervisión humana implementada para controlar la ejecución de herramientas financieras.
- Sin conexión directa a sistemas contables empresariales.
- Requiere validación adicional en escenarios reales antes de utilizarse para decisiones financieras empresariales.

### Autoría

Proyecto desarrollado en el marco de la Especialización en Desarrollo con IA Generativa de Accenture, Skillnest.

**PymeCopilot AI: Inteligencia artificial aplicada a la gestión financiera empresarial.**