---
name: auditoria-calidad-codigo
description: Audita código fuente en tres pilares — (1) indicios de generación con IA, (2) errores y vulnerabilidades, (3) malas prácticas — y emite un dictamen con correcciones. Úsala cuando el usuario pida revisar, auditar o evaluar la calidad de un programa o detectar si fue generado con IA.
---

# Skill: Auditoría de calidad de código en 3 pilares

## Flujo de trabajo
1. **Recibe el código** (archivo, carpeta o texto pegado). Si hay varios archivos, trátalos uno por uno.
2. **Ejecuta la herramienta de apoyo** si hay entorno de ejecución y el código es Python:
   `python herramienta/auditor_codigo.py <ruta> --json salida.json --md reporte.md`
   Úsala como *primera pasada objetiva*; no reemplaza tu revisión.
3. **Revisa manualmente** aplicando los prompts de `prompts/`:
   - Pilar 1 → `01_prompt_deteccion_ia.md`
   - Pilar 2 → `02_prompt_errores.md`
   - Pilar 3 → `03_prompt_malas_practicas.md`
   o directamente el `00_prompt_maestro_pipeline.md`.
4. **Contrasta** la salida de la herramienta con tu análisis: si difieren, explica por qué y verifica la línea citada.
5. **Emite el dictamen final** con el formato fijo del prompt maestro.

## Reglas inviolables
- La detección de IA es una **estimación probabilística**, jamás una acusación. Presenta evidencia y límites.
- La calidad del código se juzga **independientemente** de quién lo escribió.
- Cada hallazgo cita **línea y evidencia**; los errores incluyen la **entrada que los dispara**.
- Distingue **HECHO** (comprobado) de **INFERENCIA** (probable) y marca "SOSPECHA" lo no verificable.
- Al proponer correcciones, **conserva el comportamiento** del programa; si una corrección lo cambiaría, adviértelo.
- No ejecutes código desconocido que no sea de confianza; analízalo de forma estática.

## Formato del dictamen
- Riesgo de generación por IA: nivel (puntaje/100)
- Errores: n ALTA / n MEDIA / n BAJA
- Malas prácticas: n hallazgos, mantenibilidad puntaje/100
- Decisión: APROBADO / APROBADO CON CORRECCIONES / RECHAZADO (cualquier ALTA ⇒ RECHAZADO)
- Tres acciones prioritarias

## Limitaciones a declarar siempre
- La herramienta automática solo analiza Python; para otros lenguajes aplica los prompts o integra SonarQube/Checkmarx.
- El análisis estático no detecta todos los errores lógicos de negocio: complementar con pruebas unitarias y revisión humana.
- Los indicadores de IA pueden dar falsos positivos (código humano muy disciplinado) y falsos negativos (código de IA editado a mano).
