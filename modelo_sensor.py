import math


class LecturaSensor:
    """Valida y clasifica lecturas de temperatura y humedad de arándanos."""

    def __init__(self, identificador_lote, valor_temperatura, valor_humedad):
        self.identificador_lote = str(identificador_lote).strip()
        if not self.identificador_lote:
            raise ValueError("El identificador del lote no puede estar vacío.")

        self.valor_temperatura = self._validar_numero(valor_temperatura, "temperatura")
        self.valor_humedad = self._validar_numero(valor_humedad, "humedad")

        if not -50 <= self.valor_temperatura <= 100:
            raise ValueError("La temperatura debe estar entre -50 y 100 °C.")
        if not 0 <= self.valor_humedad <= 100:
            raise ValueError("La humedad debe estar entre 0 y 100 %.")

        self.estado_conservacion = self.evaluar_cadena_frio()

    @staticmethod
    def _validar_numero(valor, campo):
        try:
            numero = float(valor)
        except (TypeError, ValueError):
            raise ValueError(f"El valor de {campo} debe ser numérico.")
        if not math.isfinite(numero):
            raise ValueError(f"El valor de {campo} debe ser un número finito.")
        return numero

    def evaluar_cadena_frio(self):
        # Umbrales originales indicados en el proyecto: 4 °C a 6 °C.
        if self.valor_temperatura > 6.0:
            return "ALERTA: RIESGO DE DESCOMPOSICION"
        if self.valor_temperatura < 4.0:
            return "ALERTA: RIESGO DE CONGELAMIENTO"
        return "OPTIMO"

    def convertir_a_diccionario(self):
        return {
            "identificador_lote": self.identificador_lote,
            "temperatura": self.valor_temperatura,
            "humedad": self.valor_humedad,
            "estado": self.estado_conservacion
        }
