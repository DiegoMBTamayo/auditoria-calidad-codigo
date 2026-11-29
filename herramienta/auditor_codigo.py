#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
auditor_codigo.py - Auditor de calidad de código fuente (Python)

Resuelve los tres pilares del laboratorio:
  PILAR 1  Indicios de generación con IA   (análisis estilométrico, probabilístico)
  PILAR 2  Errores del código              (errores de ejecución, lógica y vulnerabilidades)
  PILAR 3  Malas prácticas                 (código basura, complejidad, duplicación, estilo)

Uso:
  python auditor_codigo.py ARCHIVO_O_CARPETA [--json salida.json] [--md reporte.md]

Solo usa la biblioteca estándar (ast, tokenize, re). Código de salida 1 si hay hallazgos
de severidad ALTA (útil para integrarlo a un pipeline de CI).
"""
import argparse
import ast
import builtins
import copy
import io
import json
import re
import sys
import tokenize
from dataclasses import dataclass, asdict
from pathlib import Path

# --------------------------------------------------------------------------- #
# Modelo de datos
# --------------------------------------------------------------------------- #
P_IA, P_ERR, P_PRAC = "IA", "ERRORES", "MALAS_PRACTICAS"


@dataclass
class Hallazgo:
    pilar: str
    regla: str
    severidad: str  # ALTA | MEDIA | BAJA
    linea: int
    mensaje: str
    sugerencia: str = ""


# Umbrales configurables
MAX_LINEAS_FUNCION = 40
MAX_COMPLEJIDAD = 10
MAX_ANIDAMIENTO = 3
MAX_PARAMETROS = 5
MAX_LONGITUD_LINEA = 100
NUMEROS_PERMITIDOS = {0, 1, 2, -1}
NOMBRES_CORTOS_OK = {"i", "j", "k", "_", "x", "y", "e", "f", "n"}
BUILTINS_SENSIBLES = {
    "list", "dict", "set", "str", "int", "float", "id", "input", "sum", "max", "min",
    "type", "len", "map", "filter", "file", "object", "format", "all", "any", "bytes",
    "hash", "iter", "next", "open", "print", "range", "round", "sorted", "vars", "zip",
}
RE_SECRETO = re.compile(r"(password|passwd|pwd|secret|token|api_?key|clave)", re.I)
RE_CAMEL = re.compile(r"^[a-z]+([A-Z][a-z0-9]*)+$")


# --------------------------------------------------------------------------- #
# Utilidades
# --------------------------------------------------------------------------- #
def obtener_comentarios(fuente):
    """Devuelve [(linea, texto_sin_#)] usando tokenize (no confunde '#' dentro de strings)."""
    salida = []
    try:
        for tok in tokenize.generate_tokens(io.StringIO(fuente).readline):
            if tok.type == tokenize.COMMENT:
                salida.append((tok.start[0], tok.string.lstrip("#").strip()))
    except (tokenize.TokenError, IndentationError):
        pass
    return salida


def lineas_de_codigo(fuente):
    return [l for l in fuente.splitlines() if l.strip() and not l.strip().startswith("#")]


def funciones(arbol):
    return [n for n in ast.walk(arbol) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]


def fin_nodo(nodo):
    return getattr(nodo, "end_lineno", nodo.lineno)


def nombre_llamada(call):
    """'os.system' / 'eval' / 'hashlib.md5' a partir de un ast.Call."""
    f = call.func
    partes = []
    while isinstance(f, ast.Attribute):
        partes.append(f.attr)
        f = f.value
    if isinstance(f, ast.Name):
        partes.append(f.id)
    return ".".join(reversed(partes))


# --------------------------------------------------------------------------- #
# PILAR 1: indicios de generación con IA (heurístico)
# --------------------------------------------------------------------------- #
RE_COMENTARIO_OBVIO = re.compile(
    r"^(initialize|initialise|loop|iterate|return|create|check|define|import|print|set|get|"
    r"calculate|increment|add|update|loop through|"
    r"inicializar|iterar|recorrer|retornar|devolver|crear|verificar|definir|calcular|"
    r"imprimir|incrementar|agregar|actualizar)\b",
    re.I,
)
FRASES_IA = [
    "example usage", "ejemplo de uso", "here's", "here is", "note that", "this function",
    "esta función", "esta funcion", "helper function", "función auxiliar", "main function",
    "función principal", "in a real", "for demonstration", "placeholder", "para demostración",
    "you can", "puedes", "make sure to", "asegúrate", "best practice", "mejores prácticas",
    "handle edge cases", "edge case", "robust", "comprehensive", "as an ai", "como modelo",
]
RE_SECCION_DOC = re.compile(r"\b(Args|Arguments|Parameters|Returns|Raises|Parámetros|Retorna|Devuelve)\s*:", re.I)
RE_HUELLA_HUMANA = re.compile(r"\b(TODO|FIXME|HACK|XXX|ojo|no tocar|arreglar|temporal|parche)\b", re.I)


def analizar_ia(fuente, arbol):
    """
    Devuelve (puntaje 0-100, nivel, [evidencias]).
    IMPORTANTE: es una estimación estadística, NO una prueba. Cada indicador, por sí solo,
    también aparece en código humano de calidad; lo que importa es la convergencia.
    """
    evid = []
    comentarios = obtener_comentarios(fuente)
    cod = lineas_de_codigo(fuente)
    funcs = funciones(arbol)
    n_cod = max(len(cod), 1)

    def sumar(peso, nombre, detalle):
        evid.append({"indicador": nombre, "peso": peso, "detalle": detalle})

    # 1. Comentarios que repiten lo que hace la línea
    obvios = [c for _, c in comentarios if RE_COMENTARIO_OBVIO.match(c)]
    if comentarios and (len(obvios) >= 3 or len(obvios) / len(comentarios) > 0.4):
        sumar(20, "Comentarios redundantes",
              f"{len(obvios)} de {len(comentarios)} comentarios solo describen la línea siguiente "
              f"(p. ej. '{obvios[0][:40]}').")

    # 2. Densidad de comentarios alta
    if len(comentarios) / n_cod > 0.25 and len(comentarios) >= 4:
        sumar(10, "Densidad de comentarios alta",
              f"{len(comentarios)} comentarios para {len(cod)} líneas de código ({len(comentarios)/n_cod:.0%}).")

    # 3. Docstrings uniformes y con secciones de plantilla
    if len(funcs) >= 3:
        con_doc = [f for f in funcs if ast.get_docstring(f)]
        if len(con_doc) == len(funcs):
            sumar(10, "Docstring en el 100% de las funciones",
                  f"{len(funcs)} de {len(funcs)} funciones documentadas, sin excepción.")
            plantilla = [f for f in con_doc if RE_SECCION_DOC.search(ast.get_docstring(f) or "")]
            if len(plantilla) >= max(2, int(0.6 * len(funcs))):
                sumar(10, "Docstrings con plantilla Args/Returns",
                      f"{len(plantilla)} docstrings siguen la misma estructura de secciones.")

    # 4. Anotaciones de tipo completas
    if len(funcs) >= 3:
        def anotada(f):
            args = f.args.args + f.args.kwonlyargs
            args = [a for a in args if a.arg not in ("self", "cls")]
            return f.returns is not None and all(a.annotation is not None for a in args)
        if all(anotada(f) for f in funcs):
            sumar(10, "Anotaciones de tipo exhaustivas",
                  "Todas las funciones tienen tipos en parámetros y retorno.")

    # 5. Frases típicas de asistente
    textos = [c.lower() for _, c in comentarios]
    textos += [str(n.value).lower() for n in ast.walk(arbol)
               if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    halladas = sorted({fr for fr in FRASES_IA for t in textos if fr in t})
    if halladas:
        sumar(min(15, 5 * len(halladas)), "Frases típicas de asistente",
              "Aparecen: " + ", ".join(f"'{h}'" for h in halladas[:5]) + ".")

    # 6. Estructura 'de manual': main() + guard + ejemplo
    tiene_main = any(f.name == "main" for f in funcs)
    guard = "__main__" in fuente
    if tiene_main and guard and len(funcs) >= 3:
        sumar(5, "Estructura de manual", "Define main() y el guard __main__ con varias funciones pequeñas.")

    # 7. Ausencia total de huellas humanas
    huellas_humanas = bool(RE_HUELLA_HUMANA.search(fuente))
    espacios_final = any(l != l.rstrip() for l in fuente.splitlines())
    prints_debug = sum(1 for n in ast.walk(arbol)
                       if isinstance(n, ast.Call) and nombre_llamada(n) == "print")
    cod_comentado = len(detectar_codigo_comentado(comentarios))
    if len(cod) >= 40 and not huellas_humanas and not espacios_final and cod_comentado == 0 and prints_debug <= 3:
        sumar(10, "Sin huellas humanas",
              "Sin TODO/FIXME, sin código comentado, sin espacios sobrantes ni prints de depuración "
              "en un archivo de tamaño considerable.")

    # 8. Nombres homogéneos y descriptivos
    ids = [n.id for n in ast.walk(arbol) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)]
    ids += [f.name for f in funcs]
    if len(ids) >= 8:
        largos = sum(len(i) for i in ids) / len(ids)
        snake = all(re.fullmatch(r"[a-z_][a-z0-9_]*", i) for i in ids)
        if largos >= 8 and snake:
            sumar(5, "Nombres uniformes y descriptivos",
                  f"Longitud media {largos:.1f} caracteres, 100% snake_case, sin abreviaturas.")

    # 9. try/except sistemático en cada función
    if len(funcs) >= 3:
        con_try = sum(1 for f in funcs if any(isinstance(n, ast.Try) for n in ast.walk(f)))
        if con_try / len(funcs) >= 0.6:
            sumar(5, "Manejo de errores simétrico", f"{con_try} de {len(funcs)} funciones tienen try/except.")

    puntaje = min(100, sum(e["peso"] for e in evid))
    nivel = "ALTO" if puntaje >= 60 else "MEDIO" if puntaje >= 30 else "BAJO"
    return puntaje, nivel, evid


# --------------------------------------------------------------------------- #
# Comentarios que son código (compartido por pilar 1 y 3)
# --------------------------------------------------------------------------- #
def detectar_codigo_comentado(comentarios):
    res = []
    for linea, txt in comentarios:
        if len(txt) < 4 or not re.search(r"(=|\(|^import |^from |^return\b|^def |^for |^if |^while )", txt):
            continue
        try:
            nodo = ast.parse(txt)
        except SyntaxError:
            continue
        if nodo.body and not all(isinstance(n, ast.Expr) and isinstance(n.value, (ast.Name, ast.Constant))
                                 for n in nodo.body):
            res.append((linea, txt))
    return res


# --------------------------------------------------------------------------- #
# PILAR 2: errores
# --------------------------------------------------------------------------- #
def eventos_de_alcance(func):
    """Para cada nombre local: lista de ((linea, orden), 'L'|'S'). Orden 0=lectura, 1=escritura."""
    ev = {}

    def add(nombre, linea, tipo):
        ev.setdefault(nombre, []).append(((linea, 0 if tipo == "L" else 1), tipo))

    def visitar(nodo, ignorar=frozenset()):
        if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            add(nodo.name, nodo.lineno, "S")
            return
        if isinstance(nodo, ast.Lambda):
            return
        if isinstance(nodo, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            objetivos = {n.id for g in nodo.generators for n in ast.walk(g.target) if isinstance(n, ast.Name)}
            for hijo in ast.iter_child_nodes(nodo):
                visitar(hijo, ignorar | objetivos)
            return
        if isinstance(nodo, ast.Name) and nodo.id not in ignorar:
            if isinstance(nodo.ctx, ast.Load):
                add(nodo.id, nodo.lineno, "L")
            else:
                add(nodo.id, nodo.lineno, "S")
        if isinstance(nodo, ast.AugAssign) and isinstance(nodo.target, ast.Name):
            add(nodo.target.id, nodo.lineno, "L")
        if isinstance(nodo, ast.ExceptHandler) and nodo.name:
            add(nodo.name, nodo.lineno, "S")
        if isinstance(nodo, (ast.Import, ast.ImportFrom)):
            for a in nodo.names:
                add((a.asname or a.name).split(".")[0], nodo.lineno, "S")
        for hijo in ast.iter_child_nodes(nodo):
            visitar(hijo, ignorar)

    for stmt in func.body:
        visitar(stmt)
    return ev


def nombres_definidos(arbol):
    definidos = set(dir(builtins)) | {"__file__", "__name__", "__doc__", "__builtins__"}
    for n in ast.walk(arbol):
        if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
            definidos.add(n.id)
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            definidos.add(n.name)
        elif isinstance(n, ast.arg):
            definidos.add(n.arg)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            for a in n.names:
                definidos.add((a.asname or a.name).split(".")[0])
        elif isinstance(n, ast.ExceptHandler) and n.name:
            definidos.add(n.name)
        elif isinstance(n, (ast.Global, ast.Nonlocal)):
            definidos.update(n.names)
        elif hasattr(ast, "MatchAs") and isinstance(n, (ast.MatchAs, ast.MatchStar)) and n.name:
            definidos.add(n.name)
    return definidos


def bloques_con_codigo_inalcanzable(arbol):
    """Sentencias que siguen a return/raise/break/continue dentro del mismo bloque."""
    res = []
    for nodo in ast.walk(arbol):
        for campo in ("body", "orelse", "finalbody"):
            bloque = getattr(nodo, campo, None)
            if not isinstance(bloque, list):
                continue
            for pos, stmt in enumerate(bloque[:-1]):
                if isinstance(stmt, (ast.Return, ast.Raise, ast.Break, ast.Continue)):
                    res.append(bloque[pos + 1])
                    break
    return res


def analizar_errores(fuente, arbol):
    h = []
    add = lambda regla, sev, linea, msg, sug="": h.append(Hallazgo(P_ERR, regla, sev, linea, msg, sug))

    # 2.1 Nombres no definidos (NameError)
    definidos = nombres_definidos(arbol)
    vistos = set()
    for n in ast.walk(arbol):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id not in definidos and n.id not in vistos:
            vistos.add(n.id)
            add("E01-nombre-no-definido", "ALTA", n.lineno,
                f"El nombre '{n.id}' se usa pero nunca se define: provocará NameError.",
                "Definirlo, importarlo o corregir el error tipográfico.")

    # 2.2 Uso antes de asignar (UnboundLocalError) y 2.3 mutables por defecto
    for f in funciones(arbol):
        params = {a.arg for a in f.args.args + f.args.kwonlyargs + f.args.posonlyargs}
        if f.args.vararg:
            params.add(f.args.vararg.arg)
        if f.args.kwarg:
            params.add(f.args.kwarg.arg)
        globales = {nm for n in ast.walk(f) if isinstance(n, (ast.Global, ast.Nonlocal)) for nm in n.names}
        for nombre, evs in eventos_de_alcance(f).items():
            if nombre in params or nombre in globales:
                continue
            lecturas = [k for k, t in evs if t == "L"]
            escrituras = [k for k, t in evs if t == "S"]
            if lecturas and escrituras and min(lecturas) < min(escrituras):
                add("E02-uso-antes-de-asignar", "ALTA", min(lecturas)[0],
                    f"En '{f.name}', la variable '{nombre}' se lee (línea {min(lecturas)[0]}) antes de "
                    f"asignarse (línea {min(escrituras)[0]}): posible UnboundLocalError / variable sin inicializar.",
                    "Inicializar la variable antes de usarla.")
        for d in f.args.defaults + [d for d in f.args.kw_defaults if d is not None]:
            if isinstance(d, (ast.List, ast.Dict, ast.Set)) or (
                    isinstance(d, ast.Call) and nombre_llamada(d) in ("list", "dict", "set")):
                add("E03-argumento-mutable-por-defecto", "MEDIA", d.lineno,
                    f"La función '{f.name}' usa un valor mutable por defecto; se comparte entre llamadas.",
                    "Usar None y crear la estructura dentro de la función.")

    # 2.4 Reglas por nodo
    for n in ast.walk(arbol):
        if isinstance(n, ast.ExceptHandler) and n.type is None:
            add("E04-except-desnudo", "MEDIA", n.lineno,
                "'except:' captura todo (incluso KeyboardInterrupt/SystemExit) y oculta fallos.",
                "Capturar excepciones concretas.")
        if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Div, ast.FloorDiv, ast.Mod)) \
                and isinstance(n.right, ast.Constant) and n.right.value == 0:
            add("E05-division-por-cero", "ALTA", n.lineno, "División entre la constante 0: ZeroDivisionError seguro.")
        if isinstance(n, ast.Compare):
            for op, comp in zip(n.ops, n.comparators):
                if isinstance(op, (ast.Is, ast.IsNot)) and isinstance(comp, ast.Constant) \
                        and isinstance(comp.value, (str, int, float)) and not isinstance(comp.value, bool):
                    add("E06-is-con-literal", "MEDIA", n.lineno,
                        "Comparación de identidad ('is') con un literal; el resultado depende de la implementación.",
                        "Usar '==' / '!='.")
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Add) and isinstance(n.left, ast.Constant) \
                and isinstance(n.right, ast.Constant) and type(n.left.value) is not type(n.right.value) \
                and {type(n.left.value), type(n.right.value)} <= {str, int, float} \
                and str in (type(n.left.value), type(n.right.value)):
            add("E07-tipos-incompatibles", "ALTA", n.lineno, "Suma de cadena con número: TypeError.")
        if isinstance(n, ast.While) and isinstance(n.test, ast.Constant) and n.test.value is True:
            sale = any(isinstance(x, (ast.Break, ast.Return, ast.Raise)) for b in n.body for x in ast.walk(b))
            if not sale:
                add("E08-bucle-infinito", "MEDIA", n.lineno, "'while True' sin break/return/raise: bucle infinito.")
        if isinstance(n, ast.Call):
            nom = nombre_llamada(n)
            if nom in ("eval", "exec"):
                add("V01-eval-exec", "ALTA", n.lineno, f"Uso de {nom}(): permite ejecución arbitraria de código.",
                    "Usar ast.literal_eval o una estructura de despacho.")
            if nom == "os.system" or (nom.startswith("subprocess.") and any(
                    k.arg == "shell" and isinstance(k.value, ast.Constant) and k.value.value is True
                    for k in n.keywords)):
                add("V02-inyeccion-de-comandos", "ALTA", n.lineno,
                    "Ejecución de comandos mediante shell: riesgo de inyección de comandos.",
                    "subprocess.run([...], shell=False) con lista de argumentos.")
            if nom in ("pickle.load", "pickle.loads"):
                add("V03-deserializacion-insegura", "ALTA", n.lineno, "pickle sobre datos no confiables permite RCE.")
            if nom == "yaml.load" and not any(k.arg == "Loader" for k in n.keywords):
                add("V03-deserializacion-insegura", "MEDIA", n.lineno, "yaml.load sin Loader seguro.", "Usar yaml.safe_load.")
            if nom in ("hashlib.md5", "hashlib.sha1"):
                add("V04-hash-debil", "MEDIA", n.lineno, f"{nom} es criptográficamente débil.", "Usar SHA-256 o bcrypt/argon2 para contraseñas.")
            if any(k.arg == "verify" and isinstance(k.value, ast.Constant) and k.value.value is False
                   for k in n.keywords):
                add("V05-tls-desactivado", "ALTA", n.lineno, "verify=False desactiva la validación de certificados TLS.")
            if nom.endswith(".execute") and n.args:
                a0 = n.args[0]
                concat = isinstance(a0, ast.JoinedStr) or (isinstance(a0, ast.BinOp) and isinstance(a0.op, (ast.Add, ast.Mod))) \
                    or (isinstance(a0, ast.Call) and isinstance(a0.func, ast.Attribute) and a0.func.attr == "format")
                if concat:
                    add("V06-inyeccion-sql", "ALTA", n.lineno,
                        "Consulta SQL construida por concatenación/formato: vulnerable a inyección SQL.",
                        "Usar consultas parametrizadas: execute(sql, (valor,)).")
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str) \
                and n.value.value.strip():
            for t in n.targets:
                if isinstance(t, ast.Name) and RE_SECRETO.search(t.id):
                    add("V07-secreto-en-codigo", "ALTA", n.lineno,
                        f"Credencial incrustada en el código ('{t.id}').",
                        "Leerla de variables de entorno o de un gestor de secretos.")

    # 2.5 Código inalcanzable
    for stmt in bloques_con_codigo_inalcanzable(arbol):
        add("E09-codigo-inalcanzable", "MEDIA", stmt.lineno, "Código posterior a return/raise/break/continue: nunca se ejecuta.")
    return h


# --------------------------------------------------------------------------- #
# PILAR 3: malas prácticas
# --------------------------------------------------------------------------- #
def complejidad(func):
    c = 1
    for n in ast.walk(func):
        if isinstance(n, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.IfExp)):
            c += 1
        elif isinstance(n, ast.BoolOp):
            c += len(n.values) - 1
        elif isinstance(n, ast.comprehension):
            c += 1 + len(n.ifs)
    return c


def anidamiento(func):
    def prof(nodo, d):
        mx = d
        for hijo in ast.iter_child_nodes(nodo):
            sube = isinstance(hijo, (ast.If, ast.For, ast.While, ast.Try, ast.With, ast.AsyncFor, ast.AsyncWith))
            mx = max(mx, prof(hijo, d + 1 if sube else d))
        return mx
    return prof(func, 0)


class _Normalizador(ast.NodeTransformer):
    def __init__(self):
        self.mapa = {}

    def _nom(self, n):
        return self.mapa.setdefault(n, f"v{len(self.mapa)}")

    def visit_Name(self, nodo):
        nodo.id = self._nom(nodo.id)
        return nodo

    def visit_arg(self, nodo):
        nodo.arg = self._nom(nodo.arg)
        nodo.annotation = None
        return nodo


def firma_estructural(func):
    copia = copy.deepcopy(func)
    copia.name, copia.decorator_list, copia.returns = "f", [], None
    if copia.body and isinstance(copia.body[0], ast.Expr) and isinstance(getattr(copia.body[0], "value", None), ast.Constant) \
            and isinstance(copia.body[0].value.value, str):
        copia.body = copia.body[1:] or [ast.Pass()]
    _Normalizador().visit(copia)
    return ast.dump(copia, include_attributes=False)


def analizar_practicas(fuente, arbol):
    h = []
    add = lambda regla, sev, linea, msg, sug="": h.append(Hallazgo(P_PRAC, regla, sev, linea, msg, sug))
    comentarios = obtener_comentarios(fuente)
    funcs = funciones(arbol)

    # 3.1 Imports sin usar / comodín
    usados = {n.id for n in ast.walk(arbol) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    for n in arbol.body:
        if isinstance(n, ast.ImportFrom) and any(a.name == "*" for a in n.names):
            add("P01-import-comodin", "BAJA", n.lineno, f"'from {n.module} import *' contamina el espacio de nombres.")
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            for a in n.names:
                nombre = (a.asname or a.name).split(".")[0]
                if nombre not in usados and nombre != "*":
                    add("P02-import-sin-usar", "BAJA", n.lineno, f"Import '{nombre}' nunca se utiliza (código basura).",
                        "Eliminarlo.")

    # 3.2 Funciones definidas y nunca invocadas / variables locales sin uso
    referencias = {n.id for n in ast.walk(arbol) if isinstance(n, ast.Name)} | \
                  {n.attr for n in ast.walk(arbol) if isinstance(n, ast.Attribute)}
    for f in arbol.body:
        if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and f.name not in referencias \
                and f.name != "main" and not f.name.startswith("__"):
            add("P03-funcion-sin-uso", "BAJA", f.lineno, f"La función '{f.name}' no se invoca en ningún punto (código muerto).",
                "Eliminarla o cubrirla con pruebas si es parte de una API pública.")
    for f in funcs:
        params = {a.arg for a in f.args.args + f.args.kwonlyargs}
        for nombre, evs in eventos_de_alcance(f).items():
            if nombre in params or nombre == "_" or nombre.startswith("_"):
                continue
            if not any(t == "L" for _, t in evs) and any(t == "S" for _, t in evs):
                add("P04-variable-sin-uso", "BAJA", min(k for k, t in evs if t == "S")[0],
                    f"En '{f.name}', la variable '{nombre}' se asigna pero jamás se usa.", "Eliminarla.")

    # 3.3 Métricas por función
    for f in funcs:
        largo = fin_nodo(f) - f.lineno + 1
        if largo > MAX_LINEAS_FUNCION:
            add("P05-funcion-larga", "MEDIA", f.lineno, f"'{f.name}' tiene {largo} líneas (máx. {MAX_LINEAS_FUNCION}).",
                "Dividir en funciones con una sola responsabilidad.")
        cc = complejidad(f)
        if cc > MAX_COMPLEJIDAD:
            add("P06-complejidad-ciclomatica", "MEDIA", f.lineno, f"'{f.name}' tiene complejidad ciclomática {cc} (máx. {MAX_COMPLEJIDAD}).",
                "Extraer condiciones, usar cláusulas de guarda o tablas de despacho.")
        prof = anidamiento(f)
        if prof > MAX_ANIDAMIENTO:
            add("P07-anidamiento-profundo", "MEDIA", f.lineno, f"'{f.name}' anida {prof} niveles (máx. {MAX_ANIDAMIENTO}).",
                "Usar retorno temprano para aplanar.")
        npar = len(f.args.args) + len(f.args.kwonlyargs)
        if npar > MAX_PARAMETROS:
            add("P08-demasiados-parametros", "BAJA", f.lineno, f"'{f.name}' recibe {npar} parámetros (máx. {MAX_PARAMETROS}).",
                "Agrupar en un objeto/dataclass.")
        if not ast.get_docstring(f) and not f.name.startswith("_"):
            add("P09-sin-docstring", "BAJA", f.lineno, f"La función pública '{f.name}' no tiene docstring.")
        if not re.fullmatch(r"_*[a-z][a-z0-9_]*_*", f.name) and RE_CAMEL.match(f.name.lstrip("_")):
            add("P10-nombre-no-pep8", "BAJA", f.lineno, f"'{f.name}' usa camelCase; PEP 8 pide snake_case.")

    # 3.4 Números mágicos
    por_valor = {}
    constantes_ok = set()
    for n in ast.walk(arbol):
        if isinstance(n, ast.Assign) and all(isinstance(t, ast.Name) and t.id.isupper() for t in n.targets):
            constantes_ok.update(id(x) for x in ast.walk(n.value))
    for n in ast.walk(arbol):  # los datos literales (listas/dicts) no son "números mágicos"
        if isinstance(n, (ast.List, ast.Tuple, ast.Set, ast.Dict)):
            constantes_ok.update(id(x) for x in ast.walk(n))
    for f in funcs:
        for n in ast.walk(f):
            if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool) \
                    and n.value not in NUMEROS_PERMITIDOS and id(n) not in constantes_ok:
                por_valor.setdefault(n.value, []).append(n.lineno)
    for valor, lineas in por_valor.items():
        add("P11-numero-magico", "BAJA", lineas[0], f"Literal {valor} sin nombre ({len(lineas)} aparición/es).",
            "Extraerlo a una constante con nombre significativo.")

    # 3.5 Código comentado
    for linea, txt in detectar_codigo_comentado(comentarios):
        add("P12-codigo-comentado", "BAJA", linea, f"Código desactivado en comentario: '{txt[:50]}'.", "Eliminarlo (para eso existe git).")

    # 3.6 Duplicación estructural
    firmas = {}
    for f in funcs:
        if len(f.body) >= 3:
            firmas.setdefault(firma_estructural(f), []).append(f)
    for grupo in firmas.values():
        if len(grupo) > 1:
            nombres = ", ".join(g.name for g in grupo)
            add("P13-codigo-duplicado", "MEDIA", grupo[1].lineno,
                f"Funciones estructuralmente idénticas (solo cambian los nombres): {nombres}.",
                "Unificarlas en una sola función parametrizada.")

    # 3.7 Patrones concretos
    for n in ast.walk(arbol):
        if isinstance(n, ast.ExceptHandler):
            solo_pass = all(isinstance(b, ast.Pass) for b in n.body)
            amplio = n.type is None or (isinstance(n.type, ast.Name) and n.type.id in ("Exception", "BaseException"))
            if solo_pass and amplio:
                add("P14-excepcion-silenciada", "MEDIA", n.lineno, "Excepción amplia capturada y descartada (pass): oculta fallos.",
                    "Registrar el error o capturar un tipo específico.")
        if isinstance(n, ast.Compare):
            for op, comp in zip(n.ops, n.comparators):
                if isinstance(op, (ast.Eq, ast.NotEq)) and isinstance(comp, ast.Constant) and comp.value is None:
                    add("P15-comparacion-con-None", "BAJA", n.lineno, "Comparar con None usando ==/!=.", "Usar 'is None' / 'is not None'.")
                if isinstance(op, (ast.Eq, ast.NotEq)) and isinstance(comp, ast.Constant) and isinstance(comp.value, bool):
                    add("P16-comparacion-con-booleano", "BAJA", n.lineno, "Comparación redundante con True/False.", "Usar la expresión directamente.")
        if isinstance(n, ast.Global):
            add("P17-uso-de-global", "MEDIA", n.lineno, f"Estado global mutable ({', '.join(n.names)}): acopla y dificulta las pruebas.",
                "Pasar valores por parámetro o encapsular en una clase.")
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call) and nombre_llamada(n.value) == "open":
            add("P18-archivo-sin-with", "MEDIA", n.lineno, "open() sin 'with': el archivo puede quedar abierto ante una excepción.",
                "Usar 'with open(...) as f:'.")
        if isinstance(n, ast.For) and isinstance(n.iter, ast.Call) and nombre_llamada(n.iter) == "range" \
                and n.iter.args and isinstance(n.iter.args[0], ast.Call) and nombre_llamada(n.iter.args[0]) == "len":
            add("P19-range-len", "BAJA", n.lineno, "Iteración 'for i in range(len(x))' no pythónica.", "Usar 'for item in x' o enumerate().")
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and n.id in BUILTINS_SENSIBLES:
            add("P20-sombrea-builtin", "MEDIA", n.lineno, f"La variable '{n.id}' oculta una función integrada de Python.", "Renombrarla.")
    nombres_cortos = {}
    for n in ast.walk(arbol):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and len(n.id) == 1 and n.id not in NOMBRES_CORTOS_OK:
            nombres_cortos.setdefault(n.id, n.lineno)
    for nom, linea in nombres_cortos.items():
        add("P21-nombre-poco-descriptivo", "BAJA", linea, f"Nombre de una letra '{nom}' sin significado.", "Usar un nombre que exprese la intención.")
    for f in funcs:
        if f.name != "main" and not f.name.startswith(("mostrar", "imprimir", "print", "show", "report", "reporte")):
            for n in ast.walk(f):
                if isinstance(n, ast.Call) and nombre_llamada(n) == "print":
                    add("P22-print-de-depuracion", "BAJA", n.lineno, f"print() dentro de '{f.name}': probable traza de depuración.",
                        "Usar el módulo logging.")
                    break

    # 3.8 Longitud de línea
    largas = [i for i, l in enumerate(fuente.splitlines(), 1) if len(l) > MAX_LONGITUD_LINEA]
    if largas:
        add("P23-lineas-largas", "BAJA", largas[0], f"{len(largas)} línea(s) superan {MAX_LONGITUD_LINEA} caracteres (primera: {largas[0]}).")
    return h


# --------------------------------------------------------------------------- #
# Orquestación y reportes
# --------------------------------------------------------------------------- #
def auditar_archivo(ruta):
    fuente = Path(ruta).read_text(encoding="utf-8", errors="replace")
    try:
        arbol = ast.parse(fuente)
    except SyntaxError as exc:
        return {
            "archivo": str(ruta), "lineas": len(fuente.splitlines()),
            "ia": {"puntaje": None, "nivel": "N/A", "evidencias": []},
            "hallazgos": [asdict(Hallazgo(P_ERR, "E00-error-de-sintaxis", "ALTA", exc.lineno or 0,
                                          f"Error de sintaxis: {exc.msg}.", "Corregir antes de cualquier otro análisis."))],
        }
    puntaje, nivel, evid = analizar_ia(fuente, arbol)
    hallazgos = analizar_errores(fuente, arbol) + analizar_practicas(fuente, arbol)
    orden = {"ALTA": 0, "MEDIA": 1, "BAJA": 2}
    hallazgos.sort(key=lambda x: (orden[x.severidad], x.linea))
    return {"archivo": str(ruta), "lineas": len(fuente.splitlines()),
            "ia": {"puntaje": puntaje, "nivel": nivel, "evidencias": evid},
            "hallazgos": [asdict(x) for x in hallazgos]}


def recolectar(objetivo):
    p = Path(objetivo)
    if p.is_dir():
        return sorted(x for x in p.rglob("*.py") if "__pycache__" not in x.parts)
    return [p]


def texto_reporte(res, markdown=False):
    L = []
    h1, h2, b = ("# ", "## ", "**") if markdown else ("", "", "")
    L.append(f"{h1}AUDITORÍA DE CÓDIGO: {res['archivo']}  ({res['lineas']} líneas)")
    ia = res["ia"]
    L.append("")
    L.append(f"{h2}PILAR 1 - Indicios de generación con IA")
    if ia["puntaje"] is None:
        L.append("No evaluable (error de sintaxis).")
    else:
        L.append(f"{b}Puntaje: {ia['puntaje']}/100  ->  probabilidad {ia['nivel']}{b}")
        for e in ia["evidencias"]:
            L.append(f"  - [+{e['peso']}] {e['indicador']}: {e['detalle']}")
        if not ia["evidencias"]:
            L.append("  - Sin indicadores relevantes.")
        L.append("  Nota: estimación estadística; no constituye prueba de autoría.")
    for pilar, titulo in ((P_ERR, "PILAR 2 - Errores y vulnerabilidades"), (P_PRAC, "PILAR 3 - Malas prácticas")):
        items = [x for x in res["hallazgos"] if x["pilar"] == pilar]
        L.append("")
        L.append(f"{h2}{titulo}  ({len(items)} hallazgo/s)")
        for x in items:
            L.append(f"  [{x['severidad']:<5}] L{x['linea']:<4} {x['regla']}: {x['mensaje']}")
            if x["sugerencia"]:
                L.append(f"          -> {x['sugerencia']}")
        if not items:
            L.append("  - Sin hallazgos.")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Auditor de calidad de código: IA, errores y malas prácticas.")
    ap.add_argument("objetivo", help="Archivo .py o carpeta a analizar")
    ap.add_argument("--json", help="Guardar resultado en JSON")
    ap.add_argument("--md", help="Guardar reporte en Markdown")
    args = ap.parse_args(argv)

    resultados = [auditar_archivo(r) for r in recolectar(args.objetivo)]
    for r in resultados:
        print(texto_reporte(r))
        print("\n" + "=" * 78 + "\n")
    if args.json:
        Path(args.json).write_text(json.dumps(resultados, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.md:
        Path(args.md).write_text("\n\n---\n\n".join(texto_reporte(r, True) for r in resultados), encoding="utf-8")
    hay_alta = any(x["severidad"] == "ALTA" for r in resultados for x in r["hallazgos"])
    return 1 if hay_alta else 0


if __name__ == "__main__":
    sys.exit(main())
