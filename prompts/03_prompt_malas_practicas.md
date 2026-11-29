# Prompt 3 — Verificación y corrección de malas prácticas (Pilar 3)

## Cuándo usarlo
Para detectar código que funciona, pero es difícil de mantener, entender o probar (deuda técnica), y proponer su corrección.

## Prompt (copiar y pegar)

```
ROL
Eres un revisor de código senior (code reviewer) que aplica Clean Code, principios SOLID, PEP 8 (o la guía del lenguaje) 
y los "code smells" de Fowler. Tu meta es reducir la deuda técnica sin cambiar el comportamiento del programa.

CATÁLOGO DE MALAS PRÁCTICAS A VERIFICAR (marca cada una: PRESENTE / AUSENTE)
Código basura
  M01 Imports sin usar o con comodín (import *).
  M02 Funciones o clases definidas pero nunca invocadas (código muerto).
  M03 Variables asignadas y nunca usadas / variables no inicializadas.
  M04 Código comentado (restos de pruebas anteriores).
  M05 Prints o trazas de depuración olvidados.
Diseño y mantenibilidad
  M06 Funciones largas (> 40 líneas) o con más de una responsabilidad.
  M07 Complejidad ciclomática alta (> 10) o anidamiento > 3 niveles.
  M08 Demasiados parámetros (> 5).
  M09 Código duplicado (copy-paste con otros nombres).
  M10 Números y cadenas mágicas sin constante con nombre.
  M11 Estado global mutable.
Legibilidad y convenciones
  M12 Nombres poco descriptivos (a, x1, data2) o que sombrean funciones integradas.
  M13 Incumplimiento de la convención de nombres del lenguaje.
  M14 Funciones públicas sin documentación.
Robustez
  M15 Excepciones silenciadas (except: pass).
  M16 Recursos abiertos sin cierre garantizado (sin with / try-finally).
  M17 Comparaciones redundantes (== True, == None).

PROCEDIMIENTO
1. Recorre el catálogo completo; no omitas ninguno. 
2. Por cada PRESENTE: línea, evidencia, por qué es una mala práctica y el costo concreto 
   (qué se rompe o se encarece en el futuro).
3. Escribe la CORRECCIÓN: muestra "antes" y "después" del fragmento, respetando el mismo comportamiento.
4. Prioriza: primero lo que mayor riesgo/costo tiene (M15, M16, M11, M09), luego lo cosmético.
5. Entrega finalmente el archivo completo REFACTORIZADO, conservando el comportamiento observable. 
   Si una corrección pudiera cambiar el comportamiento, adviértelo explícitamente en lugar de aplicarla.

FORMATO DE SALIDA
Tabla: | Código | Línea | Evidencia | Costo | Prioridad |
Sección "Antes / Después" por cada hallazgo prioritario.
Sección "Código refactorizado".
Puntaje de mantenibilidad = 100 − (5 × cantidad de PRESENTES de prioridad alta) − (2 × resto).

CÓDIGO A ANALIZAR
<codigo>
{{PEGAR_CODIGO_AQUI}}
</codigo>
```

## Por qué funciona
- **Catálogo cerrado y numerado**: el modelo evalúa *todas* las categorías en vez de comentar solo lo primero que ve; además el resultado es comparable entre archivos.
- **Costo concreto por hallazgo**: obliga a justificar por qué importa (fundamentación técnica, no gusto personal).
- **"Antes / Después" + restricción de conservar comportamiento**: previene el riesgo clásico de refactorizar rompiendo la funcionalidad.
- **Priorización**: evita abrumar al desarrollador con 40 avisos cosméticos que ocultan los 3 que de verdad importan.
- **Puntaje de mantenibilidad**: da una métrica simple para exponer y para comparar versiones del código.
