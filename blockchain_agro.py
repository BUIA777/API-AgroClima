import hashlib
import json
from datetime import datetime, timezone


class BloqueTelemetria:
    """Representa un bloque de telemetría enlazado mediante SHA-256."""

    def __init__(self, indice, datos_lectura, hash_anterior):
        self.indice = indice
        self.marca_tiempo = datetime.now(timezone.utc).isoformat()
        self.datos_lectura = datos_lectura
        self.hash_anterior = hash_anterior
        self.hash_actual = self.calcular_hash()

    def calcular_hash(self):
        contenido = json.dumps({
            "indice": self.indice,
            "marca_tiempo": self.marca_tiempo,
            "datos": self.datos_lectura,
            "hash_anterior": self.hash_anterior
        }, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        return hashlib.sha256(contenido.encode("utf-8")).hexdigest()


class CadenaTrazabilidad:
    """Gestiona la cadena de bloques y comprueba su integridad."""

    def __init__(self):
        self.cadena = [self._crear_bloque_genesis()]

    def _crear_bloque_genesis(self):
        return BloqueTelemetria(
            0,
            {"mensaje": "Bloque Genesis AgroClima Lambayeque"},
            "0" * 64
        )

    def registrar_bloque(self, datos_lectura):
        ultimo = self.cadena[-1]
        bloque = BloqueTelemetria(len(self.cadena), datos_lectura, ultimo.hash_actual)
        self.cadena.append(bloque)
        return bloque

    def verificar_integridad(self):
        if not self.cadena:
            return False, "La cadena no contiene bloque génesis."

        genesis = self.cadena[0]
        if genesis.indice != 0 or genesis.hash_anterior != "0" * 64:
            return False, "El bloque génesis no es válido."
        if genesis.hash_actual != genesis.calcular_hash():
            return False, "Alteración detectada en el bloque génesis."

        for i in range(1, len(self.cadena)):
            actual = self.cadena[i]
            anterior = self.cadena[i - 1]
            if actual.hash_actual != actual.calcular_hash():
                return False, f"Alteración detectada en el bloque #{actual.indice}."
            if actual.hash_anterior != anterior.hash_actual:
                return False, f"Cadena rota entre bloque #{anterior.indice} y #{actual.indice}."
            if actual.indice != i:
                return False, f"Índice incorrecto en el bloque #{actual.indice}."

        return True, "Cadena íntegra: ningún registro ha sido alterado."


if __name__ == "__main__":
    cadena = CadenaTrazabilidad()
    cadena.registrar_bloque({"sensor": "S1", "temperatura": 5.2, "humedad": 85})
    valida, mensaje = cadena.verificar_integridad()
    print(mensaje)
