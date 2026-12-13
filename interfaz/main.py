
import json
import os
import urllib.error
import urllib.request

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse


API_URL = os.environ.get("API_URL", "http://api:8000").rstrip("/")

app = FastAPI(title="Interfaz de PymeCopilot AI")


PAGINA = """<!doctype html>
<html lang="es">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>PymeCopilot AI</title>
</head>
<body>
    <h1>PymeCopilot AI</h1>
    <p>Tu asistente de análisis financiero para PYMEs.</p>

    <input id="q" maxlength="500"
           placeholder="Escribe tu consulta financiera">
    <button onclick="preguntar()">Consultar</button>

    <pre id="r"></pre>

    <script>
    function obtenerSesion() {
        let id = sessionStorage.getItem("pyme_session_id");

        if (!id) {
            id = crypto.randomUUID();
            sessionStorage.setItem("pyme_session_id", id);
        }

        return id;
    }

    async function preguntar() {
        const texto = document.getElementById("q").value.trim();
        const resultado = document.getElementById("r");

        if (!texto) {
            resultado.textContent = "Escribe una consulta.";
            return;
        }

        const parametros = new URLSearchParams({
            texto: texto,
            session_id: obtenerSesion()
        });

        try {
            const respuesta = await fetch(
                "/preguntar?" + parametros.toString()
            );

            resultado.textContent = JSON.stringify(
                await respuesta.json(), null, 2
            );
        } catch (error) {
            resultado.textContent = "No se pudo contactar a la interfaz.";
        }
    }
    </script>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
def inicio():
    return PAGINA


@app.get("/salud")
def salud():
    return {"estado": "ok", "api": API_URL}


@app.get("/preguntar")
def preguntar(texto: str, session_id: str):
    datos = json.dumps({
        "session_id": session_id,
        "pregunta": texto
    }).encode()

    peticion = urllib.request.Request(
        API_URL + "/consultas",
        data=datos,
        headers={"Content-Type": "application/json"}
    )

    try:
        with urllib.request.urlopen(peticion, timeout=30) as respuesta:
            return json.loads(respuesta.read())

    except urllib.error.HTTPError as error:
        return JSONResponse(
            json.loads(error.read()),
            status_code=error.code
        )

    except OSError:
        return JSONResponse(
            {
                "codigo": "api_no_disponible",
                "mensaje": "No se pudo contactar a la API."
            },
            status_code=502
        )
