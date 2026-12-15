# PymeCopilot AI

Asistente inteligente para el análisis y la gestión financiera de micro y pequeñas empresas (PYMEs).

**Proyecto:** Especialización en Inteligencia Artificial – Skillnest / Accenture
**Estado:** Prototipo funcional (MVP)
**Lenguaje principal:** Python

---

## 1. Descripción del proyecto

PymeCopilot AI es un asistente de inteligencia artificial orientado a facilitar el análisis y la comprensión de información financiera de micro y pequeñas empresas.

El sistema permite realizar consultas financieras mediante lenguaje natural, calcular indicadores financieros básicos y consultar conceptos financieros.

Su arquitectura combina un agente de inteligencia artificial, herramientas especializadas de cálculo, mecanismos de supervisión humana y una API REST.

El proyecto también cuenta con un módulo independiente de recuperación de información documental (RAG), que todavía no está integrado al agente supervisado.

### Objetivo

Facilitar el acceso a información financiera comprensible para apoyar la toma de decisiones de pequeños negocios.

### Funcionalidades implementadas

- Recepción de consultas financieras mediante una API REST.
- Cálculo de utilidad, margen de utilidad y proporciones de costos y gastos.
- Consulta de conceptos financieros.
- Agente de IA que selecciona las herramientas disponibles.
- Supervisión humana antes de ejecutar cálculos financieros.
- Continuidad de conversaciones mediante identificadores de sesión.
- Protección frente a instrucciones sospechosas.
- Registro de trazabilidad de las interacciones.
- Interfaz web para realizar consultas y gestionar aprobaciones.
- Ejecución de API e interfaz mediante Docker Compose.

---

## 2. Arquitectura del sistema

El proyecto está organizado en dos servicios principales:

### API (`api`)

- Desarrollada con FastAPI.
- Recibe las consultas financieras.
- Coordina la ejecución del agente supervisado.
- Se comunica con Gemini cuando existe una clave configurada.
- Expone los endpoints de consulta y aprobación.

### Interfaz (`interfaz`)

- Aplicación web desarrollada con FastAPI.
- Presenta una interfaz HTML para ingresar consultas.
- Permite visualizar solicitudes de aprobación.
- Permite aprobar o rechazar operaciones desde la página web.
- Se comunica con la API mediante la dirección interna `http://api:8000`.

### Agente supervisado

- Construido utilizando LangChain y LangGraph.
- Utiliza Gemini como modelo de lenguaje.
- Puede emplear un modelo simulado para pruebas.
- Dispone de herramientas de cálculo y consulta de conceptos.
- Incorpora Human-in-the-Loop para solicitar aprobación antes de ejecutar cálculos financieros.

### Módulo RAG

- Utiliza Chroma y embeddings de Google Generative AI.
- Permite recuperar información desde documentos financieros.
- Incluye mecanismos de filtrado y evaluación de relevancia.
- Actualmente funciona como módulo independiente y no como herramienta integrada al agente supervisado.

### Infraestructura

Docker Compose administra los dos servicios mediante contenedores independientes.

---

## 3. Tecnologías utilizadas

| Tecnología | Uso |
|---|---|
| Python 3.13 | API principal |
| Python 3.11 | Interfaz |
| FastAPI | Desarrollo de servicios web |
| Uvicorn | Servidor ASGI |
| Gemini API | Modelo de inteligencia artificial |
| LangChain | Integración del modelo y herramientas |
| LangGraph | Orquestación y supervisión del agente |
| ChromaDB | Almacenamiento vectorial del módulo RAG |
| Pydantic | Validación de datos |
| Docker | Contenedorización |
| Docker Compose | Orquestación de servicios |
| Pytest | Pruebas automatizadas |
| NumPy | Operaciones numéricas |
| ONNX Runtime | Ejecución de modelos compatibles |

---

## 4. Requisitos

Para ejecutar el proyecto mediante Docker se necesita:

- Git.
- Docker Desktop.
- Docker Compose.
- Conexión a Internet.
- Puerto 8000 disponible.
- Puerto 8080 disponible.

No es necesario instalar Python localmente para ejecutar los servicios mediante Docker.

Para ejecutar las pruebas y herramientas de validación desde el entorno local se necesita Python compatible con las dependencias del proyecto.

---

## 5. Instalación

### 5.1 Clonar el repositorio

```powershell
git clone https://github.com/valeriavasquezv/Proyecto_especializacion.git
```

Ingresar al directorio:

```powershell
cd Proyecto_especializacion
```

### 5.2 Crear el archivo de configuración

Copiar el archivo de ejemplo:

```powershell
Copy-Item .env.example .env
```

Editar `.env` y completar las variables necesarias.

**Importante:** el archivo `.env` contiene configuración local y no debe subirse al repositorio.

---

## 6. Configuración

El proyecto utiliza variables de entorno para configurar el comportamiento de los servicios.

| Variable | Descripción | Valor predeterminado |
|---|---|---|
| `GEMINI_API_KEY` | Clave de acceso a Gemini API. | Vacío |
| `ENTORNO` | Entorno de ejecución. | `desarrollo` |
| `MODELO_SIMULADO` | Permite utilizar el modelo simulado. | `false` |

### Ejemplo de configuración

```env
GEMINI_API_KEY=
ENTORNO=desarrollo
MODELO_SIMULADO=false
```

### Configuración del modelo

- Si `MODELO_SIMULADO=true`, se utiliza el modelo simulado.
- Si existe una clave Gemini válida y el modelo simulado está desactivado, se utiliza Gemini.
- Si no existe una clave configurada y el modelo simulado está desactivado, el servicio inicia sin un ejecutor disponible y las consultas responden con HTTP 503.

Para utilizar las consultas con Gemini es necesario configurar `GEMINI_API_KEY`.

---

## 7. Ejecución del proyecto

Desde el directorio principal del repositorio, ejecutar:

### 7.1 Construir e iniciar los servicios

```powershell
docker compose up -d --build
```

Este comando construye las imágenes e inicia los contenedores en segundo plano.

### 7.2 Comprobar el estado

```powershell
docker compose ps
```

### 7.3 Acceder a la aplicación

| Servicio | Dirección |
|---|---|
| Interfaz web | http://localhost:8080 |
| API | http://localhost:8000 |
| Documentación interactiva de la API | http://localhost:8000/docs |
| Estado de la API | http://localhost:8000/salud |

### 7.4 Detener los servicios

```powershell
docker compose down
```

---

## 8. Endpoints disponibles

### 8.1 API principal

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/salud` | Comprueba el estado del servicio. |
| POST | `/consultas` | Recibe una consulta financiera. |
| POST | `/consultas/{session_id}/decision` | Procesa la aprobación o el rechazo de una operación. |

### Ejemplo: realizar una consulta