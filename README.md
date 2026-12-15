PymeCopilot AI

Asistente inteligente para el análisis y la gestión financiera de micro
y pequeñas empresas (PYMEs).

**Proyecto:** Especialización en Inteligencia Artificial -- Skillnest /
Accenture\
**Estado:** Prototipo funcional (MVP)\
**Lenguaje principal:** Python

------------------------------------------------------------------------

## 1. Descripción del proyecto

PymeCopilot AI es un asistente de inteligencia artificial orientado a
facilitar el análisis y la comprensión de información financiera de
micro y pequeñas empresas.

El sistema permite realizar consultas financieras mediante lenguaje
natural, calcular indicadores financieros básicos y consultar conceptos
financieros.

Su arquitectura combina un agente de inteligencia artificial,
herramientas especializadas de cálculo, mecanismos de supervisión humana
y una API REST.

El proyecto también cuenta con un módulo independiente de recuperación
de información documental (RAG), que todavía no está integrado al agente
supervisado.

### Objetivo

Facilitar el acceso a información financiera comprensible para apoyar la
toma de decisiones de pequeños negocios.

### Funcionalidades implementadas

-   Recepción de consultas financieras mediante una API REST.
-   Cálculo de utilidad, margen de utilidad y proporciones de costos y
    gastos.
-   Consulta de conceptos financieros.
-   Agente de IA que selecciona las herramientas disponibles.
-   Supervisión humana antes de ejecutar cálculos financieros.
-   Continuidad de conversaciones mediante identificadores de sesión.
-   Protección frente a instrucciones sospechosas.
-   Registro de trazabilidad de las interacciones.
-   Interfaz web para realizar consultas y gestionar aprobaciones.
-   Ejecución de API e interfaz mediante Docker Compose.

------------------------------------------------------------------------

## 2. Arquitectura del sistema

El proyecto está organizado en dos servicios principales:

### API (`api`)

-   Desarrollada con FastAPI.
-   Recibe las consultas financieras.
-   Coordina la ejecución del agente supervisado.
-   Se comunica con Gemini cuando existe una clave configurada.
-   Expone los endpoints de consulta y aprobación.

### Interfaz (`interfaz`)

-   Aplicación web desarrollada con FastAPI.
-   Presenta una interfaz HTML para ingresar consultas.
-   Permite visualizar solicitudes de aprobación.
-   Permite aprobar o rechazar operaciones desde la página web.
-   Se comunica con la API mediante la dirección interna
    `http://api:8000`.

### Agente supervisado

-   Construido utilizando LangChain y LangGraph.
-   Utiliza Gemini como modelo de lenguaje.
-   Puede emplear un modelo simulado para pruebas.
-   Dispone de herramientas de cálculo y consulta de conceptos.
-   Incorpora Human-in-the-Loop para solicitar aprobación antes de
    ejecutar cálculos financieros.

### Módulo RAG

-   Utiliza Chroma y embeddings de Google Generative AI.
-   Permite recuperar información desde documentos financieros.
-   Incluye mecanismos de filtrado y evaluación de relevancia.
-   Actualmente funciona como módulo independiente y no como herramienta
    integrada al agente supervisado.

### Infraestructura

Docker Compose administra los dos servicios mediante contenedores
independientes.

------------------------------------------------------------------------

## 3. Tecnologías utilizadas

  Tecnología       Uso
  ---------------- -----------------------------------------
  Python 3.13      API principal
  Python 3.11      Interfaz
  FastAPI          Desarrollo de servicios web
  Uvicorn          Servidor ASGI
  Gemini API       Modelo de inteligencia artificial
  LangChain        Integración del modelo y herramientas
  LangGraph        Orquestación y supervisión del agente
  ChromaDB         Almacenamiento vectorial del módulo RAG
  Pydantic         Validación de datos
  Docker           Contenedorización
  Docker Compose   Orquestación de servicios
  Pytest           Pruebas automatizadas
  NumPy            Operaciones numéricas
  ONNX Runtime     Ejecución de modelos compatibles

------------------------------------------------------------------------

## 4. Requisitos

Para ejecutar el proyecto mediante Docker se necesita:

-   Git.
-   Docker Desktop.
-   Docker Compose.
-   Conexión a Internet.
-   Puerto 8000 disponible.
-   Puerto 8080 disponible.

No es necesario instalar Python localmente ni crear un entorno virtual
para ejecutar los servicios mediante Docker. Las dependencias de
ejecución se instalan dentro de las imágenes de los contenedores.

Para instalar Docker Desktop en Windows, utiliza la [página oficial de
Docker](https://www.docker.com/products/docker-desktop/). Una vez
instalado, abre Docker Desktop y espera a que Docker Engine esté
iniciado.

Puedes comprobar la instalación desde PowerShell:

``` powershell
docker --version
docker compose version
```

Para ejecutar las pruebas y herramientas de validación desde el entorno
local se necesita Python compatible con las dependencias del proyecto.

------------------------------------------------------------------------

## 5. Instalación

### 5.1 Clonar el repositorio

``` powershell
git clone https://github.com/valeriavasquezv/Proyecto_especializacion.git
```

Ingresar al directorio:

``` powershell
cd Proyecto_especializacion
```

### 5.2 Crear el archivo de configuración

Copiar el archivo de ejemplo:

``` powershell
Copy-Item .env.example .env
```

Editar `.env` y completar las variables necesarias. En Windows, puedes
abrirlo con:

``` powershell
notepad .env
```

**Importante:** el archivo `.env` contiene configuración local y no debe
subirse al repositorio. El archivo `.env.example` debe mantenerse como
plantilla y no debe incluir claves reales.

------------------------------------------------------------------------

## 6. Configuración

El proyecto utiliza variables de entorno para configurar el
comportamiento de los servicios.

  Variable            Descripción                            Valor predeterminado
  ------------------- -------------------------------------- ----------------------
  `GEMINI_API_KEY`    Clave de acceso a Gemini API.          Vacío
  `ENTORNO`           Entorno de ejecución.                  `desarrollo`
  `MODELO_SIMULADO`   Permite utilizar el modelo simulado.   `false`

### Ejemplo de configuración

``` env
GEMINI_API_KEY=
ENTORNO=desarrollo
MODELO_SIMULADO=false
```

### Configuración del modelo

-   Si `MODELO_SIMULADO=true`, se utiliza el modelo simulado.
-   Si existe una clave Gemini válida y el modelo simulado está
    desactivado, se utiliza Gemini.
-   Si no existe una clave configurada y el modelo simulado está
    desactivado, el servicio inicia sin un ejecutor disponible y las
    consultas responden con HTTP 503.

Para utilizar las consultas con Gemini es necesario configurar
`GEMINI_API_KEY` con una clave válida.

Para realizar pruebas sin utilizar Gemini, configura
`MODELO_SIMULADO=true`. El modelo simulado permite probar el flujo de la
aplicación, pero sus respuestas no representan el comportamiento del
modelo Gemini.

Después de modificar `.env`, reinicia los servicios para que tomen la
nueva configuración:

``` powershell
docker compose down
docker compose up -d
```

------------------------------------------------------------------------

## 7. Ejecución del proyecto

Desde el directorio principal del repositorio, ejecutar:

### 7.1 Construir e iniciar los servicios

``` powershell
docker compose up -d --build
```

Este comando construye las imágenes e inicia los contenedores en segundo
plano. La primera ejecución puede tardar mientras Docker descarga
imágenes e instala dependencias.

### 7.2 Comprobar el estado

``` powershell
docker compose ps
```

Comprueba que los servicios `api` e `interfaz` estén en ejecución.

### 7.3 Acceder a la aplicación

  Servicio                              Dirección
  ------------------------------------- -----------------------------
  Interfaz web                          http://localhost:8080
  API                                   http://localhost:8000
  Documentación interactiva de la API   http://localhost:8000/docs
  Estado de la API                      http://localhost:8000/salud

También puedes abrir la interfaz desde PowerShell:

``` powershell
Start-Process "http://localhost:8080"
```

### 7.4 Detener los servicios

``` powershell
docker compose down
```

### 7.5 Consultar los registros

Para revisar los registros de los servicios:

``` powershell
docker compose logs -f
```

Para consultar un servicio específico:

``` powershell
docker compose logs -f api
docker compose logs -f interfaz
```

Para salir de la visualización de registros, presiona `Ctrl + C`. Esto
no detiene necesariamente los contenedores.

------------------------------------------------------------------------

## 8. Endpoints disponibles

### 8.1 API principal

  ------------------------------------------------------------------------------------
  Método                  Endpoint                             Descripción
  ----------------------- ------------------------------------ -----------------------
  GET                     `/salud`                             Comprueba el estado del
                                                               servicio.

  POST                    `/consultas`                         Recibe una consulta
                                                               financiera.

  POST                    `/consultas/{session_id}/decision`   Procesa la aprobación o
                                                               el rechazo de una
                                                               operación.
  ------------------------------------------------------------------------------------

### Ejemplo: realizar una consulta financiera

**POST `/consultas`**

Cuerpo de la solicitud:

``` json
{
  "session_id": "sesion-001",
  "pregunta": "¿Cuál es mi utilidad si tengo ingresos de 800000, costos de 300000 y gastos de 200000?"
}
```

La pregunta debe tener entre 1 y 500 caracteres.

Si el agente requiere ejecutar la herramienta de cálculo financiero, la
respuesta tendrá el estado:

``` json
{
  "session_id": "sesion-001",
  "estado": "pendiente_aprobacion",
  "mensaje": "El cálculo financiero requiere aprobación humana."
}
```

### Ejemplo: aprobar una operación

**POST `/consultas/sesion-001/decision`**

``` json
{
  "aprobar": true
}
```

Para rechazar la operación:

``` json
{
  "aprobar": false
}
```

Estados posibles:

-   `completado`
-   `pendiente_aprobacion`
-   `rechazado`

### 8.2 Interfaz web

La interfaz expone los siguientes endpoints:

  --------------------------------------------------------------------------
  Método                  Endpoint                   Descripción
  ----------------------- -------------------------- -----------------------
  GET                     `/`                        Muestra la página
                                                     principal de
                                                     PymeCopilot AI.

  GET                     `/salud`                   Comprueba la conexión
                                                     configurada con la API.

  GET                     `/preguntar`               Envía una consulta
                                                     financiera a la API
                                                     principal.

  POST                    `/decision/{session_id}`   Envía la aprobación o
                                                     el rechazo de una
                                                     operación a la API
                                                     principal.
  --------------------------------------------------------------------------

### Flujo de aprobación desde la interfaz web

Cuando el agente necesita ejecutar un cálculo financiero, la interfaz
muestra una solicitud de aprobación.

El usuario puede:

1.  Seleccionar **Aprobar cálculo** para autorizar la ejecución de la
    herramienta financiera.
2.  Seleccionar **Rechazar** para cancelar la operación.

La interfaz envía la decisión mediante `POST /decision/{session_id}` y
muestra el resultado devuelto por la API principal.

------------------------------------------------------------------------

## 9. Verificación del funcionamiento

### 9.1 Comprobar el estado de la API

Abrir:

``` text
http://localhost:8000/salud
```

La respuesta debe indicar:

-   `estado`: `ok`.
-   `entorno`: entorno configurado.
-   `modelo`: modelo simulado, configurado o sin clave.

### 9.2 Comprobar la interfaz

Abrir:

``` text
http://localhost:8080
```

Debe mostrarse la página de PymeCopilot AI y permitir ingresar una
consulta financiera.

### 9.3 Comprobar la documentación de FastAPI

Abrir:

``` text
http://localhost:8000/docs
```

Esta dirección permite revisar e interactuar con los endpoints
disponibles.

### 9.4 Probar una consulta financiera con aprobación

Para verificar el flujo principal del MVP:

1.  Configurar una clave válida de Gemini en el archivo `.env`.

2.  Mantener `MODELO_SIMULADO=false`.

3.  Iniciar los servicios mediante Docker Compose.

4.  Abrir la interfaz web en `http://localhost:8080`.

5.  Ingresar una consulta financiera, por ejemplo:

    "Mis ingresos son \$2.000.000, mis costos son \$1.000.000 y mis
    gastos son \$500.000. ¿Cuál es mi utilidad y margen?"

6.  Presionar **Consultar**.

7.  Si el agente solicita autorización para ejecutar el cálculo,
    aparecerá el panel de aprobación.

8.  Presionar **Aprobar cálculo**.

9.  Verificar que la interfaz muestre la respuesta generada por el
    agente.

### 9.5 Probar el rechazo de una operación

1.  Ingresar una nueva consulta que requiera un cálculo financiero.
2.  Esperar a que aparezca la solicitud de aprobación.
3.  Presionar **Rechazar**.
4.  Verificar que la interfaz muestre el resultado del rechazo.

### 9.6 Comportamiento sin clave Gemini

Si no existe una clave Gemini y el modelo simulado está desactivado, las
consultas financieras responden con HTTP 503.

Esto no significa necesariamente que la API esté caída: puede indicar
que el modelo no está configurado.

------------------------------------------------------------------------

## 10. Pruebas automatizadas

El proyecto utiliza Pytest para verificar el funcionamiento de sus
componentes.

### Instalar dependencias de desarrollo

Para ejecutar las pruebas localmente se necesita Python compatible con
las dependencias del proyecto. Se recomienda utilizar un entorno virtual
para aislarlas.

Desde la carpeta raíz del repositorio:

``` powershell
python -m venv .venv
```

Activar el entorno virtual:

``` powershell
.venv\Scripts\Activate.ps1
```

Si PowerShell bloquea la activación por la política de ejecución, puedes
permitirla solo para la sesión actual:

``` powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

Instalar las dependencias de desarrollo:

``` powershell
python -m pip install -r requirements-dev.txt
```

### Ejecutar todas las pruebas

``` powershell
python -m pytest -q
```

### Ejecutar las pruebas parciales

``` powershell
python -m pytest tests/parciales -v
```

### Ejecutar las pruebas de API

``` powershell
python -m pytest tests/test_api.py -v
```

### Resultado de validación

En una validación realizada durante el desarrollo del proyecto se
registró:

``` text
88 passed in 7.43s
```

Este resultado corresponde a una ejecución registrada durante la
preparación de esta documentación. No representa una garantía de que
futuras versiones mantengan el mismo resultado. Para comprobar el estado
de una versión, vuelve a ejecutar las pruebas.

------------------------------------------------------------------------

## 11. Herramientas adicionales de verificación

El repositorio incluye scripts complementarios para revisar aspectos
específicos del proyecto.

### Verificar el Dockerfile

``` powershell
python verificar_dockerfile.py
```

Comprueba aspectos como la imagen base, instalación de dependencias,
usuario no privilegiado, puerto, HEALTHCHECK y comando de inicio.

### Buscar posibles secretos

``` powershell
python buscar_secretos.py pymecopilot-ai/api:0.3
```

Revisa posibles credenciales expuestas en archivos, configuración Git y
la imagen Docker indicada.

### Verificar el stack Docker

``` powershell
python verificar_stack.py
```

Ejecuta siete comprobaciones sobre la configuración, inicio,
disponibilidad, comunicación y detención de los servicios.

Este último script necesita Docker disponible y sus dependencias de
Python instaladas. Cuando no hay clave Gemini, algunos casos que
requieren ese servicio se omiten.

------------------------------------------------------------------------

## 12. Decisiones técnicas

### Selección del modelo

Se seleccionó provisionalmente `gemini-3.1-flash-lite`, priorizando el
costo promedio por solicitud en la evaluación inicial.

La decisión se basó en una comparación preliminar entre dos modelos de
Gemini. Se requiere ampliar las pruebas con preguntas representativas
antes de considerar definitiva esta elección.

### Agente supervisado

Se utiliza LangChain y LangGraph para construir un agente que puede
seleccionar herramientas financieras.

Se incorpora `HumanInTheLoopMiddleware` para solicitar aprobación antes
de ejecutar la herramienta `calcular_indicadores_financieros`.

La consulta de conceptos financieros no requiere aprobación previa.

### Separación de servicios

La API y la interfaz se ejecutan en contenedores independientes.

Esta separación permite mantener diferenciadas la lógica de negocio y la
presentación al usuario.

### Modelo simulado

Se incorpora un modelo simulado para facilitar pruebas controladas sin
depender de solicitudes externas a Gemini.

### Recuperación documental

El módulo RAG se mantiene independiente del agente supervisado. Esta
separación permite desarrollar y validar la recuperación documental sin
presentarla como una funcionalidad ya integrada al flujo principal.

------------------------------------------------------------------------

## 13. Limitaciones conocidas

El MVP presenta las siguientes limitaciones:

-   No reemplaza la revisión de un profesional financiero.
-   No ejecuta transferencias, pagos ni transacciones económicas.
-   No modifica registros en sistemas contables externos.
-   Las herramientas financieras disponibles tienen un alcance limitado.
-   El módulo RAG todavía no está integrado al agente supervisado.
-   No se encuentran implementadas las alertas automáticas de
    rentabilidad y gastos previstas para futuras versiones.
-   No se generan informes financieros descargables.
-   La memoria de conversación utiliza almacenamiento en memoria y no
    garantiza persistencia después de reiniciar el servicio.
-   Los mecanismos de detección de instrucciones sospechosas tienen un
    alcance limitado.
-   El comportamiento y la calidad de las respuestas requieren
    validación con casos reales y preguntas representativas.

------------------------------------------------------------------------

## 14. Estructura del repositorio

``` text
Proyecto_especializacion/
│
├── servicio/
│   ├── main.py
│   ├── modelo_simulado.py
│   └── seguridad.py
│
├── src/
│   ├── agente_financiero.py
│   ├── agente_supervisado.py
│   ├── cadena_tres_pasos.py
│   ├── cliente.py
│   ├── enrutamiento.py
│   ├── recuperacion_rag.py
│   ├── supervision_humana.py
│   └── trazabilidad.py
│
├── interfaz/
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
│
├── tests/
│   ├── parciales/
│   ├── test_api.py
│   ├── test_cliente.py
│   ├── test_enrutamiento.py
│   └── ...
│
├── docs/
│   ├── Decision_arquitectura.md
│   ├── ficha_diseno_funcional.md
│   ├── limites_autonomia_agente.md
│   ├── matriz_pruebas.md
│   └── ...
│
├── prompts/
│
├── corpus/
│
├── Dockerfile
├── compose.yaml
├── requirements.txt
├── requirements-dev.txt
├── .env.example
├── .gitignore
├── .dockerignore
├── buscar_secretos.py
├── verificar_dockerfile.py
├── verificar_stack.py
└── README.md
```

La estructura muestra los principales directorios y archivos del
proyecto. Se omiten entornos virtuales, cachés, archivos temporales y
bases vectoriales generadas localmente.

------------------------------------------------------------------------

## 15. Seguridad

Se consideran las siguientes medidas:

-   Uso de variables de entorno para gestionar la clave Gemini.
-   Exclusión del archivo `.env` mediante `.gitignore`.
-   Disponibilidad de `.env.example` como plantilla de configuración.
-   Exclusión de secretos y archivos locales del contexto Docker.
-   Uso de un usuario no privilegiado en el contenedor de la API.
-   Validación de las consultas mediante Pydantic.
-   Filtrado de instrucciones sospechosas.
-   Registro de trazabilidad de las interacciones.

Antes de publicar cambios en GitHub, comprobar que `.env` no esté
incluido entre los archivos que se van a subir:

``` powershell
git status
```

También puedes comprobar si Git ignora el archivo:

``` powershell
git check-ignore .env
```

Si `.env` aparece como archivo nuevo o modificado que se va a publicar,
corrige el `.gitignore` antes de realizar el commit. Nunca publiques
claves API, contraseñas ni tokens.

------------------------------------------------------------------------

## 16. Estado del proyecto

PymeCopilot AI corresponde a un prototipo funcional desarrollado como
proyecto de especialización en Inteligencia Artificial.

El MVP integra una API financiera, un agente supervisado, herramientas
de cálculo y consulta, una interfaz web con aprobación humana y
ejecución mediante Docker.

El proyecto cuenta además con un módulo independiente de recuperación
documental y una batería de pruebas automatizadas.

**Próxima evolución:** integrar progresivamente el módulo RAG con el
agente supervisado, ampliar las herramientas financieras y validar el
sistema con escenarios reales de pequeñas empresas.

------------------------------------------------------------------------

**Proyecto desarrollado en el marco de la Especialización en
Inteligencia Artificial -- Skillnest / Accenture.**
