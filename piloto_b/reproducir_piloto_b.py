"""Reproduce el piloto B del artículo: audita código humano real de la biblioteca
estándar de Python (archivos de primer nivel con 80 a 600 líneas) y resume resultados.

Uso:  python piloto_b/reproducir_piloto_b.py
Salida: piloto_b/resultados/corpus_res.json y un resumen en consola.
Nota: los números del artículo corresponden a Python 3.13; otra versión de Python
tiene otros archivos y los resultados pueden variar.
"""
import collections, json, os, shutil, subprocess, sys, sysconfig, tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDITOR = os.path.join(RAIZ, "herramienta", "auditor_codigo.py")
SALIDA = os.path.join(RAIZ, "piloto_b", "resultados")
MIN_L, MAX_L = 80, 600


def lineas(ruta):
    with open(ruta, encoding="utf8", errors="ignore") as f:
        return sum(1 for _ in f)


def main():
    lib = sysconfig.get_paths()["stdlib"]
    elegidos = [os.path.join(lib, f) for f in sorted(os.listdir(lib))
                if f.endswith(".py") and os.path.isfile(os.path.join(lib, f))
                and MIN_L <= lineas(os.path.join(lib, f)) <= MAX_L]
    os.makedirs(SALIDA, exist_ok=True)
    destino = tempfile.mkdtemp(prefix="corpus_")
    for p in elegidos:
        shutil.copy(p, destino)
    salida_json = os.path.join(SALIDA, "corpus_res.json")
    subprocess.run([sys.executable, AUDITOR, destino, "--json", salida_json],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    datos = json.load(open(salida_json, encoding="utf8"))
    total_lineas = sum(r["lineas"] for r in datos)
    niveles = collections.Counter(r["ia"]["nivel"] for r in datos)
    puntajes = sorted(r["ia"]["puntaje"] for r in datos)
    alta = collections.Counter(h["regla"].split("-")[0] for r in datos for h in r["hallazgos"]
                               if h["pilar"] == "ERRORES" and h["severidad"] == "ALTA")
    arch_alta = sum(1 for r in datos if any(h["pilar"] == "ERRORES" and h["severidad"] == "ALTA"
                                            for h in r["hallazgos"]))
    practicas = collections.Counter(h["regla"].split("-")[0] for r in datos for h in r["hallazgos"]
                                    if h["pilar"] == "MALAS_PRACTICAS")
    print(f"Python {sys.version.split()[0]} | archivos: {len(datos)} | líneas: {total_lineas}")
    print("Pilar 1 - niveles de IA:", dict(niveles),
          f"| media {sum(puntajes)/len(puntajes):.1f} | mediana {puntajes[len(puntajes)//2]} | máx {puntajes[-1]}")
    print("Pilar 2 - alertas ALTA por regla:", dict(alta), f"| total {sum(alta.values())} en {arch_alta} archivos")
    print("Pilar 3 - avisos:", sum(practicas.values()), "| más frecuentes:", practicas.most_common(6))
    print("\nSiguiente paso: abrir cada alerta ALTA y clasificarla a mano (falso positivo, patrón válido o defecto).")
    shutil.rmtree(destino, ignore_errors=True)


if __name__ == "__main__":
    main()
