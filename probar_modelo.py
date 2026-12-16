from modelo_sensor import LecturaSensor
from blockchain_agro import CadenaTrazabilidad


def ejecutar_pruebas_unitarias():
    assert LecturaSensor("LOTE-01", 5.2, 85).estado_conservacion == "OPTIMO"
    assert LecturaSensor("LOTE-02", 9.1, 78).estado_conservacion == "ALERTA: RIESGO DE DESCOMPOSICION"
    assert LecturaSensor("LOTE-03", 2.0, 70).estado_conservacion == "ALERTA: RIESGO DE CONGELAMIENTO"

    for temperatura, humedad in [(5, -1), (5, 101), (101, 50), (float("nan"), 50)]:
        try:
            LecturaSensor("LOTE-ERR", temperatura, humedad)
        except ValueError:
            pass
        else:
            raise AssertionError("Se aceptó una lectura inválida.")

    cadena = CadenaTrazabilidad()
    cadena.registrar_bloque({"temperatura": 5.2, "humedad": 85})
    assert cadena.verificar_integridad()[0] is True
    print("Todas las pruebas del modelo y Blockchain pasaron correctamente.")


if __name__ == "__main__":
    ejecutar_pruebas_unitarias()
