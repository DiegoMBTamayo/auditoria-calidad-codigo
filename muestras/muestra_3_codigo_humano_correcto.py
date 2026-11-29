import csv
import logging
from pathlib import Path

log = logging.getLogger(__name__)
IGV = 0.18


def leer_ventas(ruta):
    """Lee un CSV de ventas y devuelve una lista de diccionarios."""
    with Path(ruta).open(newline="", encoding="utf-8") as archivo:
        return list(csv.DictReader(archivo))


def total_con_igv(ventas):
    # el CSV trae montos como texto, hay que convertirlos
    total = 0.0
    for venta in ventas:
        try:
            total += float(venta["monto"])
        except (KeyError, ValueError):
            log.warning("fila inválida: %s", venta)
    return total * (1 + IGV)


def main():
    ventas = leer_ventas("ventas.csv")
    print(f"Total: S/ {total_con_igv(ventas):.2f}")


if __name__ == "__main__":
    main()
