import os
from functools import lru_cache


def estado_configuracion_gemini():
    """Informa si Render tiene configurada la clave, sin mostrarla."""
    return bool(os.environ.get("GEMINI_API_KEY", "").strip())


def _generar_texto_gemini(prompt):
    clave = os.environ.get("GEMINI_API_KEY", "").strip()
    if not clave:
        raise RuntimeError("Falta configurar GEMINI_API_KEY en Render (Environment).")

    from google import genai
    cliente = genai.Client(api_key=clave)
    modelo = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
    respuesta = cliente.models.generate_content(model=modelo, contents=prompt)
    texto = getattr(respuesta, "text", None)
    if not texto or not texto.strip():
        raise RuntimeError("Gemini respondió, pero no devolvió texto.")
    return texto.strip()


def generar_recomendacion_agronomica(lote, temperatura, humedad, estado_alerta):
    """Solicita a Gemini una recomendación para la lectura recibida."""
    prompt = (
        "Actúa como especialista en conservación y cadena de frío de arándanos "
        "en Lambayeque, Perú. Analiza únicamente estos datos medidos: "
        f"lote={lote}, temperatura={temperatura} °C, humedad={humedad} %, "
        f"estado={estado_alerta}. Da una recomendación técnica inmediata "
        "para el operario en un máximo de dos oraciones. No inventes mediciones."
    )
    try:
        return {"estado": "ACTIVA", "mensaje": _generar_texto_gemini(prompt)}
    except Exception as error:
        # Se registra la lectura aunque Gemini esté temporalmente fuera de servicio.
        return {"estado": "ERROR", "mensaje": f"No se pudo obtener respuesta de Gemini: {error}"}


def probar_conexion_gemini():
    """Hace una petición real para comprobar la conexión con Gemini."""
    texto = _generar_texto_gemini(
        "Responde exactamente: Gemini AI conectado correctamente con la API AgroClima Lambayeque."
    )
    return texto
