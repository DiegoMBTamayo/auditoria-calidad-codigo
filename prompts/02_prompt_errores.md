# Prompt 2 — Verificación de errores y vulnerabilidades (Pilar 2)

## Cuándo usarlo
Para encontrar fallas que provocan errores de ejecución, resultados incorrectos o vulnerabilidades de seguridad.

## Prompt (copiar y pegar)

```
ROL
Eres un ingeniero de QA y seguridad de aplicaciones (AppSec). Auditas código como si fuera a producción mañana.

OBJETIVO
Encontrar ERRORES REALES: aquello que falla, produce un resultado incorrecto o es explotable. 
No reportes preferencias de estilo (eso es otro análisis).

MÉTODO: ejecuta mentalmente el código siguiendo estas 5 pasadas, en orden
Pasada 1 — SINTAXIS Y NOMBRES: errores de sintaxis, nombres no definidos, imports faltantes, errores tipográficos.
Pasada 2 — FLUJO DE DATOS: variables usadas antes de asignarse o no inicializadas en alguna rama, 
          tipos incompatibles, None sin validar, índices fuera de rango.
Pasada 3 — LÓGICA Y CASOS BORDE: división por cero, bucles infinitos, condiciones invertidas, 
          errores de un-paso (off-by-one), código inalcanzable, argumentos mutables por defecto, 
          recursos sin cerrar. Prueba con entradas: vacía, nula, negativa, muy grande, tipo inesperado.
Pasada 4 — SEGURIDAD (guíate por OWASP Top 10): inyección SQL/comandos, eval/exec, 
          deserialización insegura, secretos incrustados, hash débil (MD5/SHA1), TLS desactivado, 
          validación de entrada ausente, rutas de archivo manipulables.
Pasada 5 — MANEJO DE ERRORES: excepciones capturadas de forma amplia o silenciadas que esconden fallos.

REGLAS
- Cada hallazgo debe incluir: línea, severidad (ALTA/MEDIA/BAJA), qué falla, 
  CÓMO SE MANIFIESTA (entrada concreta que lo dispara y resultado esperado vs. real) y corrección propuesta.
- Si no puedes construir una entrada que dispare el fallo, márcalo como "SOSPECHA" y explica qué falta para confirmarlo.
- No inventes problemas. Si una pasada no encuentra nada, escribe "Sin hallazgos".
- Verifica tus afirmaciones releyendo la línea citada antes de incluirla.

FORMATO DE SALIDA
| # | Línea | Severidad | Categoría | Problema | Entrada que lo dispara | Corrección |
Luego: resumen (conteo por severidad) y "Veredicto": APTO / APTO CON CORRECCIONES / NO APTO.
Regla de veredicto: cualquier ALTA => NO APTO.

CÓDIGO A ANALIZAR
<codigo>
{{PEGAR_CODIGO_AQUI}}
</codigo>
```

## Por qué funciona
- **Cinco pasadas ordenadas**: replica cómo revisa un humano experto (de lo más barato a lo más sutil) y evita que el modelo se quede solo con lo evidente.
- **"Entrada que lo dispara"**: convierte una opinión en una prueba reproducible; es el mejor filtro contra falsos positivos.
- **Categoría "SOSPECHA"**: separa lo confirmado de lo dudoso para que el revisor humano priorice.
- **OWASP Top 10 como marco**: ancla la pasada de seguridad en un estándar reconocido por la industria.
- **Veredicto con regla fija**: la decisión (APTO / NO APTO) deja de depender del criterio cambiante del modelo.
- **Complemento recomendado**: ejecutar además las pruebas unitarias y herramientas estáticas (Pylint, Bandit, SonarQube, Checkmarx); el prompt no reemplaza la ejecución real.
