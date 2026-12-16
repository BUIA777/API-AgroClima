import os
from pathlib import Path
from threading import Lock

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

from blockchain_agro import CadenaTrazabilidad
from modelo_sensor import LecturaSensor
from servicio_ia import (
    estado_configuracion_gemini,
    generar_recomendacion_agronomica,
    probar_conexion_gemini,
)

load_dotenv()
BASE_DIR = Path(__file__).resolve().parent
servidor_web = Flask(__name__)
# Alias app para permitir también el comando gunicorn app:app.
app = servidor_web
CORS(servidor_web)

historial_lecturas = []
cadena_trazabilidad = CadenaTrazabilidad()
_bloqueo = Lock()


@servidor_web.get("/")
def ruta_principal():
    gemini_configurado = estado_configuracion_gemini()
    return jsonify({
        "servicio": os.environ.get("NOMBRE_EMPRESA", "AgroClima Lambayeque"),
        "estado": "LIVE",
        "modo": os.environ.get("MODO_SISTEMA", "PRODUCCION"),
        "gemini": {
            "configurado": gemini_configurado,
            "estado": "CONFIGURADO" if gemini_configurado else "FALTA GEMINI_API_KEY",
            "prueba": "/ia/prueba"
        },
        "rutas": ["GET /telemetria", "POST /telemetria", "GET /auditoria", "GET /panel", "GET /ia/prueba"]
    }), 200


@servidor_web.get("/health")
def health_check():
    return jsonify({"estado": "OK"}), 200


@servidor_web.get("/panel")
def mostrar_panel():
    return send_from_directory(BASE_DIR / "frontend", "index.html")


@servidor_web.route("/telemetria", methods=["GET", "POST"])
def telemetria():
    if request.method == "GET":
        with _bloqueo:
            return jsonify(historial_lecturas), 200

    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return jsonify({"error": "Envía un cuerpo JSON válido."}), 400
    if "temperatura" not in datos or "humedad" not in datos:
        return jsonify({"error": "Se requieren temperatura y humedad."}), 400

    try:
        lectura = LecturaSensor(
            identificador_lote=datos.get("lote") or datos.get("identificador_lote") or "LOTE-OLMOS-01",
            valor_temperatura=datos["temperatura"],
            valor_humedad=datos["humedad"]
        )
    except (ValueError, TypeError) as error:
        return jsonify({"error": str(error)}), 400

    resultado = lectura.convertir_a_diccionario()
    resultado["sensor_id"] = str(datos.get("sensor_id", "ESP32-WOKWI"))
    resultado["origen"] = str(datos.get("origen", "ESP32/Wokwi"))
    ia = generar_recomendacion_agronomica(
        lote=resultado["identificador_lote"],
        temperatura=resultado["temperatura"],
        humedad=resultado["humedad"],
        estado_alerta=resultado["estado"]
    )
    resultado["estado_ia"] = ia["estado"]
    resultado["recomendacion_ia"] = ia["mensaje"]

    with _bloqueo:
        bloque = cadena_trazabilidad.registrar_bloque(resultado.copy())
        resultado["hash_bloque"] = bloque.hash_actual
        historial_lecturas.append(resultado)

    return jsonify({
        "mensaje": "Lectura procesada; se consultó Gemini y se registró en Blockchain.",
        "datos_guardados": resultado
    }), 201


@servidor_web.get("/ia/prueba")
def prueba_gemini():
    try:
        mensaje = probar_conexion_gemini()
        return jsonify({"gemini": "CONECTADO", "mensaje": mensaje}), 200
    except Exception as error:
        return jsonify({"gemini": "ERROR", "mensaje": str(error)}), 503


@servidor_web.get("/auditoria")
def auditar_blockchain():
    with _bloqueo:
        valida, detalle = cadena_trazabilidad.verificar_integridad()
        bloques = [{
            "indice": bloque.indice,
            "timestamp": bloque.marca_tiempo,
            "hash_anterior": bloque.hash_anterior,
            "hash_actual": bloque.hash_actual,
            "datos": bloque.datos_lectura
        } for bloque in cadena_trazabilidad.cadena]

    return jsonify({
        "integridad_verificada": valida,
        "estado_auditoria": detalle,
        "total_bloques": len(bloques),
        "blockchain": bloques
    }), 200


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", os.environ.get("PUERTO_LOCAL", 5000)))
    servidor_web.run(host="0.0.0.0", port=puerto, debug=False)
