
import json
import os
import urllib.error
import urllib.request

from fastapi import FastAPI, Body
from fastapi.responses import HTMLResponse, JSONResponse


API_URL = os.environ.get("API_URL", "http://api:8000").rstrip("/")

app = FastAPI(title="Interfaz de PymeCopilot AI")


PAGINA = """<!doctype html>
<html lang="es">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>PymeCopilot AI</title>

    <style>
        * { box-sizing: border-box; }

        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #f3f5f9;
            color: #202b3c;
        }

        header {
            background: #172b4d;
            color: white;
            padding: 22px;
            text-align: center;
        }

        header h1 { margin: 0 0 8px; }
        header p { margin: 0; color: #d7e2f1; }

        main {
            max-width: 760px;
            margin: 35px auto;
            padding: 20px;
        }

        .panel {
            background: white;
            padding: 24px;
            border-radius: 14px;
            box-shadow: 0 4px 18px rgba(0,0,0,.06);
        }

        textarea {
            width: 100%;
            min-height: 115px;
            padding: 14px;
            border: 1px solid #ccd4df;
            border-radius: 9px;
            font: inherit;
            resize: vertical;
        }

        button {
            border: 0;
            border-radius: 8px;
            padding: 12px 20px;
            font-size: 15px;
            cursor: pointer;
            margin-top: 12px;
        }

        button:disabled {
            opacity: .55;
            cursor: not-allowed;
        }

        .primary {
            background: #2457a6;
            color: white;
        }

        .approve {
            background: #16834a;
            color: white;
        }

        .reject {
            background: #b83232;
            color: white;
            margin-left: 8px;
        }

        #resultado {
            margin-top: 22px;
            line-height: 1.6;
            white-space: pre-wrap;
            overflow-wrap: anywhere;
        }

        #aprobacion {
            display: none;
            margin-top: 20px;
            padding: 18px;
            border: 1px solid #e5b94c;
            background: #fff9e8;
            border-radius: 10px;
        }

        #estado {
            color: #526176;
            margin-top: 14px;
        }

        .muted { color: #68768a; font-size: 14px; }

        @media (max-width: 600px) {
            main { margin: 15px auto; padding: 12px; }
            .panel { padding: 18px; }
            button { width: 100%; margin-left: 0 !important; }
        }
    </style>
</head>

<body>
    <header>
        <h1>PymeCopilot AI</h1>
        <p>Tu asistente inteligente de análisis financiero para PYMEs</p>
    </header>

    <main>
        <section class="panel">
            <h2>Asistente financiero</h2>
            <p class="muted">
                Consulta sobre la rentabilidad y gestión financiera de tu negocio.
            </p>

            <textarea id="q" maxlength="500"
                placeholder="Ejemplo: Mis ingresos son $100.000, mis costos $40.000 y mis gastos $20.000. ¿Cuál es mi utilidad?"></textarea>

            <button id="consultar" class="primary" onclick="preguntar()">
                Consultar
            </button>

            <p id="estado" role="status"></p>

            <div id="aprobacion">
                <h3>Se requiere tu aprobación</h3>
                <p>
                    El asistente necesita autorización para ejecutar
                    el cálculo financiero solicitado.
                </p>
                <button id="aprobar" class="approve"
                    onclick="procesarDecision(true)">
                    Aprobar cálculo
                </button>
                <button id="rechazar" class="reject"
                    onclick="procesarDecision(false)">
                    Rechazar
                </button>
            </div>

            <div id="resultado" aria-live="polite"></div>
        </section>
    </main>

    <script>
    let sesionPendiente = null;

    function obtenerSesion() {
        let id = sessionStorage.getItem("pyme_session_id");

        if (!id) {
            id = crypto.randomUUID();
            sessionStorage.setItem("pyme_session_id", id);
        }

        return id;
    }

    function mostrarResultado(data) {
        const resultado = document.getElementById("resultado");
        const aprobacion = document.getElementById("aprobacion");

        resultado.textContent = "";
        aprobacion.style.display = "none";

        if (data.estado === "pendiente_aprobacion") {
            sesionPendiente = data.session_id || obtenerSesion();
            aprobacion.style.display = "block";
            resultado.textContent =
                data.mensaje || "Esperando tu autorización.";
            return;
        }

        if (data.estado === "completado") {
            sesionPendiente = null;
            resultado.textContent =
                data.respuesta || "La consulta fue completada.";
            return;
        }

        if (data.estado === "rechazado") {
            sesionPendiente = null;
            resultado.textContent =
                data.respuesta || "La operación fue rechazada.";
            return;
        }

        resultado.textContent =
            typeof data.mensaje === "string"
                ? data.mensaje
                : typeof data.detail === "string"
                    ? data.detail
                    : JSON.stringify(data, null, 2);
    }

    async function preguntar() {
        const texto = document.getElementById("q").value.trim();
        const estado = document.getElementById("estado");
        const boton = document.getElementById("consultar");

        if (!texto) {
            estado.textContent = "Escribe una consulta financiera.";
            return;
        }

        boton.disabled = true;
        estado.textContent = "PymeCopilot está analizando tu consulta...";

        document.getElementById("aprobacion").style.display = "none";
        document.getElementById("resultado").textContent = "";

        const parametros = new URLSearchParams({
            texto: texto,
            session_id: obtenerSesion()
        });

        try {
            const respuesta = await fetch(
                "/preguntar?" + parametros.toString()
            );

            const data = await respuesta.json();
            mostrarResultado(data);

            estado.textContent = respuesta.ok
                ? "Consulta procesada."
                : "No se pudo completar la consulta.";

        } catch (error) {
            estado.textContent = "No se pudo contactar con el servicio.";
        } finally {
            boton.disabled = false;
        }
    }

    async function procesarDecision(aprobar) {
        const estado = document.getElementById("estado");
        const botonAprobar = document.getElementById("aprobar");
        const botonRechazar = document.getElementById("rechazar");

        if (!sesionPendiente) {
            estado.textContent = "No hay una aprobación pendiente.";
            return;
        }

        botonAprobar.disabled = true;
        botonRechazar.disabled = true;

        estado.textContent = aprobar
            ? "Aprobando y ejecutando el cálculo..."
            : "Enviando rechazo...";

        try {
            const respuesta = await fetch(
                "/decision/" + encodeURIComponent(sesionPendiente),
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({ aprobar: aprobar })
                }
            );

            const data = await respuesta.json();
            mostrarResultado(data);

            estado.textContent = respuesta.ok
                ? "Decisión procesada."
                : "No se pudo procesar la decisión.";

        } catch (error) {
            estado.textContent = "No se pudo contactar con el servicio.";
        } finally {
            botonAprobar.disabled = false;
            botonRechazar.disabled = false;
        }
    }
    </script>
</body>
</html>"""


def enviar_a_api(ruta: str, datos: dict):
    contenido = json.dumps(datos).encode("utf-8")

    peticion = urllib.request.Request(
        API_URL + ruta,
        data=contenido,
        headers={"Content-Type": "application/json"}
    )

    try:
        with urllib.request.urlopen(peticion, timeout=90) as respuesta:
            return JSONResponse(
                json.loads(respuesta.read().decode("utf-8"))
            )

    except urllib.error.HTTPError as error:
        try:
            detalle = json.loads(error.read().decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            detalle = {"mensaje": "Error al procesar la solicitud."}

        return JSONResponse(detalle, status_code=error.code)

    except OSError:
        return JSONResponse(
            {
                "codigo": "api_no_disponible",
                "mensaje": "No se pudo contactar a la API."
            },
            status_code=502
        )


@app.get("/", response_class=HTMLResponse)
def inicio():
    return PAGINA


@app.get("/salud")
def salud():
    return {"estado": "ok", "api": API_URL}


@app.get("/preguntar")
def preguntar(texto: str, session_id: str):
    return enviar_a_api(
        "/consultas",
        {
            "session_id": session_id,
            "pregunta": texto
        }
    )


@app.post("/decision/{session_id}")
def decision(session_id: str, aprobar: bool = Body(..., embed=True)):
    return enviar_a_api(
        f"/consultas/{session_id}/decision",
        {"aprobar": aprobar}
    )
