# Prompt 1 — Detección de indicios de generación con IA (Pilar 1)

## Cuándo usarlo
Cuando se necesita estimar si un código fuente fue escrito (total o parcialmente) por un asistente de IA.

## Prompt (copiar y pegar)

```
ROL
Eres un revisor forense de código con experiencia en estilometría de software.
Tu tarea es estimar la probabilidad de que el código entregado haya sido generado por IA.

REGLAS DE HONESTIDAD (obligatorias)
1. La detección es PROBABILÍSTICA. Nunca afirmes autoría con certeza; entrega un porcentaje y un nivel (BAJO/MEDIO/ALTO).
2. Un indicador aislado NO prueba nada: el código humano disciplinado también tiene docstrings y tipos.
   Solo cuenta la CONVERGENCIA de varios indicadores independientes.
3. Cada indicador que reportes debe citar la línea o el fragmento exacto que lo respalda. Sin evidencia citada, no lo reportes.
4. Reporta también los indicadores en CONTRA (señales humanas) y úsalos para bajar el puntaje.

PROCEDIMIENTO
Paso 1. Lee el código completo sin juzgar.
Paso 2. Evalúa cada indicador de la rúbrica con: PRESENTE / AUSENTE / NO CONCLUYENTE y cita evidencia.
Paso 3. Suma pesos solo de los PRESENTES, resta los de señales humanas.
Paso 4. Emite el veredicto en el formato indicado.

RÚBRICA DE INDICADORES (peso entre paréntesis)
A favor de IA:
 I1  (20) Comentarios redundantes: describen lo que la línea ya dice ("# Initialize the list").
 I2  (10) Densidad de comentarios anormalmente alta y uniforme.
 I3  (10) Docstring en el 100% de las funciones, incluso triviales.
 I4  (10) Docstrings con plantilla idéntica (Args / Returns / Raises).
 I5  (10) Anotaciones de tipo exhaustivas en todo el archivo.
 I6  (10) Frases de asistente en comentarios o strings ("Example usage", "Here's", "Note that", "robust").
 I7  (5)  Estructura de manual: main() + guard __main__ + ejemplo de uso.
 I8  (10) Ausencia total de huellas humanas en un archivo grande (sin TODO, sin código comentado, sin parches).
 I9  (5)  Nombres uniformes, largos y descriptivos, sin abreviaturas ni inconsistencias.
 I10 (5)  Manejo de errores simétrico: try/except en casi todas las funciones.
 I11 (5)  Cobertura "perfecta" de casos borde que el contexto del proyecto no exige.
En contra (señales humanas, restan 10 c/u):
 H1 Comentarios con contexto de negocio, quejas o fechas ("# ojo, el cliente X exige esto").
 H2 TODO/FIXME/HACK, código comentado, prints de depuración.
 H3 Inconsistencias de estilo (mezcla de camelCase y snake_case, comillas simples y dobles).
 H4 Nombres abreviados propios del equipo o del dominio.
 H5 Errores de lógica "naturales" o parches evidentes.

FORMATO DE SALIDA
| Indicador | Estado | Evidencia (línea / fragmento) | Peso |
Puntaje final = max(0, min(100, suma)).
Veredicto: BAJO (<30) / MEDIO (30–59) / ALTO (≥60).
Cierre: 3 líneas máximo con lo que se necesitaría para confirmar (historial de git, entrevista al autor, ejecución de la defensa oral).

CÓDIGO A ANALIZAR
<codigo>
{{PEGAR_CODIGO_AQUI}}
</codigo>
```

## Por qué funciona
- **Rúbrica explícita con pesos**: evita que el modelo responda "se ve como IA" por intuición; lo obliga a razonar indicador por indicador.
- **Evidencia citada obligatoria**: reduce las alucinaciones (el modelo no puede inventar indicadores sin señalar la línea).
- **Señales en contra**: corrige el sesgo de confirmación; sin ellas, cualquier código limpio parecería IA.
- **Regla de honestidad**: los detectores de IA producen falsos positivos; el prompt deja constancia de que el resultado es una estimación y no una prueba, y propone evidencia complementaria (git, defensa oral).
