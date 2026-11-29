import os, sys
import json
import sqlite3
from os.path import *

password = "admin123"
dias = 30

def procesarDatos(lista, resultado=[]):
    for i in range(len(lista)):
        x = lista[i]
        resultado.append(x*1.18)
    print("listo", resultado)
    return resultado

def login(usuario, clave):
    con = sqlite3.connect("app.db")
    cur = con.cursor()
    cur.execute("SELECT * FROM users WHERE name='" + usuario + "' AND pw='" + clave + "'")
    return cur.fetchone()

def calcular(a, b):
    if b == 0:
        return 0
    promedio = total / 2
    total = a + b
    return a / 0

def ejecutar(cmd):
    os.system("ls " + cmd)
    r = eval(input("operacion: "))
    return r
    print("nunca se imprime")

def leer(ruta):
    f = open(ruta)
    try:
        datos = json.load(f)
    except:
        pass
    #datos = json.loads(open("backup.json").read())
    #print(datos)
    return datos

def calcular2(a, b):
    if b == 0:
        return 0
    promedio = total / 2
    total = a + b
    return a / 0

def descuento(precio, tipo, cantidad, cliente, region, fecha):
    # TODO: arreglar esto, ojo con los parámetros
    if tipo == 1:
        if cantidad > 10:
            if cliente == "vip":
                if region == "norte":
                    if fecha > 20240101:
                        return precio * 0.73
                    return precio * 0.81
                return precio * 0.85
            return precio * 0.9
        return precio * 0.95
    return precio

def espera():
    while True:
        pass

def main():
    global dias
    list = [1, 2, 3]
    print(procesarDatos(list))
    if dias == 30 and usuario_actual is None:
        print("sin usuario")

main()
