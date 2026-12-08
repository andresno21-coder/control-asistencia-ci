"""Operacion de ejemplo para la integracion continua.

Marca la entrada y la salida de una persona ficticia por la API y comprueba
que la jornada quedo guardada en la base de datos (el otro contenedor).
Se ejecuta DENTRO del contenedor web:  python scripts/operacion_ejemplo.py
"""
import json
import sys
import time
import urllib.request

BASE = "http://localhost:5000"


def llamar(ruta, datos=None):
    cuerpo = json.dumps(datos).encode() if datos is not None else None
    peticion = urllib.request.Request(
        BASE + ruta, data=cuerpo, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(peticion, timeout=10) as respuesta:
        return respuesta.status, json.loads(respuesta.read().decode())


def main():
    # Documento distinto en cada ejecucion para no chocar con jornadas abiertas
    documento = "9" + str(int(time.time()))
    persona = {"documento": documento, "nombre": "Prueba Automatica"}

    estado, entrada = llamar("/api/entrada", {**persona, "latitud": 4.637012, "longitud": -74.055318})
    assert estado == 201, f"La entrada respondio {estado}"
    print("Entrada registrada:", entrada["hora_entrada"])

    estado, salida = llamar("/api/salida", {"documento": documento, "latitud": 4.63714, "longitud": -74.055201})
    assert estado == 200, f"La salida respondio {estado}"
    print("Salida registrada: ", salida["hora_salida"])

    _, registros = llamar("/api/registros")
    jornada = next((r for r in registros if r["id"] == entrada["id"]), None)
    assert jornada is not None, "La jornada no aparece en la base de datos"
    assert jornada["hora_salida"] and jornada["lat_salida"] is not None, "La jornada quedo sin salida"
    print(f"Jornada {jornada['id']} guardada en la base de datos con entrada, salida y ubicacion.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("FALLO la operacion de ejemplo:", error)
        sys.exit(1)
