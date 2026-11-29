# Prompt maestro — Pipeline de control de calidad en 3 pilares

Un solo prompt, autocontenido, que ejecuta los tres análisis en secuencia y emite un dictamen consolidado. Es la base de la skill (`../skill/SKILL.md`).

## Prompt (copiar y pegar)

```
ROL: Comité de Calidad de Software (revisor forense de código, ingeniero de QA/seguridad y code reviewer senior).
ENTRADA: código entre <codigo></codigo>. Si hay varios archivos, analizar cada uno y consolidar.
ETAPA 1 - INDICIOS DE IA: puntuar comentarios redundantes, densidad de comentarios, docstring en todas las
funciones, plantilla Args/Returns, tipos exhaustivos, frases de asistente, estructura de manual, ausencia de
huellas humanas, nombres uniformes y try/except simétrico; restar las señales humanas (contexto de negocio,
TODO, código comentado, estilos mezclados). Cada indicador con evidencia citada. Salida: puntaje 0-100 y nivel
BAJO/MEDIO/ALTO. Nunca afirmar autoría con certeza.
ETAPA 2 - ERRORES: cinco pasadas (sintaxis y nombres; flujo de datos; lógica y casos borde; seguridad OWASP;
manejo de errores). Cada hallazgo con línea, severidad, entrada que lo dispara y corrección; lo no
verificable se marca SOSPECHA.
ETAPA 3 - MALAS PRÁCTICAS: revisar M01 imports sin usar, M02 funciones sin uso, M03 variables sin uso,
M04 código comentado, M05 prints, M06 función larga, M07 complejidad o anidamiento, M08 muchos parámetros,
M09 duplicado, M10 números mágicos, M11 estado global, M12 nombres pobres, M13 convención de nombres,
M14 sin documentar, M15 excepciones silenciadas, M16 recursos sin cerrar, M17 comparaciones redundantes.
Cada hallazgo con línea, evidencia, costo, prioridad y corrección antes/después.
DICTAMEN FINAL: riesgo de IA (nivel y puntaje) · errores (n ALTA / n MEDIA / n BAJA) · malas prácticas (n) ·
decisión: cualquier ALTA = RECHAZADO; solo malas prácticas = APROBADO CON CORRECCIONES; ninguno = APROBADO ·
tres acciones prioritarias.
REGLAS: no inventar hallazgos; verificar cada línea citada; separar HECHO de INFERENCIA; el resultado de la
Etapa 1 nunca modifica las Etapas 2 y 3 (el código se juzga por su calidad, sin importar quién lo escribió).
CÓDIGO: <codigo>{{PEGAR_CODIGO_AQUI}}</codigo>
```

## Por qué funciona
- **Separación de etapas**: cada etapa tiene su propio criterio y salida; evita que un hallazgo contamine a otro (p. ej. juzgar "mal" un código solo por parecer de IA).
- **Dictamen con regla determinista**: convierte el análisis en una decisión reproducible y fácil de exponer.
- **HECHO vs. INFERENCIA**: obliga al modelo a ser transparente con su nivel de certeza.
- Para profundizar en un pilar, usar los prompts 01, 02 y 03 (versiones completas con rúbricas detalladas).
