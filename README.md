# Auditoría de calidad de código fuente: herramienta + prompts + skill

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Dependencias](https://img.shields.io/badge/dependencias-ninguna-brightgreen)
![Licencia](https://img.shields.io/badge/licencia-MIT-lightgrey)
![Estado](https://img.shields.io/badge/estado-prototipo%20acad%C3%A9mico-orange)

Sistema híbrido que, dado el código fuente de un programa, responde tres preguntas:

1. **¿Fue generado con IA?** (indicios estadísticos, nunca una prueba de autoría)
2. **¿Tiene errores o vulnerabilidades?**
3. **¿Contiene malas prácticas de programación?**

Proyecto del curso *Desarrollo Adaptativo de Software* — Universidad Nacional de Ingeniería (UNI), Facultad de Ingeniería Industrial y de Sistemas. Autor: Diego Miguel Bernal Tamayo.

> 📄 **Artículo técnico completo:** [`docs/Articulo_Propuesta_Auditoria_Calidad_Codigo.pdf`](docs/Articulo_Propuesta_Auditoria_Calidad_Codigo.pdf) (marco teórico, definición de la propuesta, protocolo de mediciones y resultados piloto).

## Contenido
- [¿Qué es la propuesta?](#qué-es-la-propuesta)
- [Inicio rápido](#inicio-rápido)
- [Modos de uso](#modos-de-uso)
- [Ejemplo de salida](#ejemplo-de-salida)
- [Resultados de las mediciones piloto](#resultados-de-las-mediciones-piloto)
- [Limitaciones](#limitaciones)
- [Estructura del repositorio](#estructura-del-repositorio)
- [Reproducir el piloto B](#reproducir-el-piloto-b)
- [Mejoras previstas](#mejoras-previstas)
- [Cómo citar](#cómo-citar) · [Licencia](#licencia)

## ¿Qué es la propuesta?

No es solo una herramienta ni solo un conjunto de prompts: es un **sistema de tres capas que se usan en conjunto**. Cada capa puede usarse sola, pero con límites declarados.

```mermaid
flowchart LR
    A[Código fuente] --> B[Capa 1: herramienta<br/>auditor_codigo.py]
    A --> C[Capa 2: prompts<br/>revisión semántica]
    B --> D{Regla de contraste}
    C --> D
    D --> E[Capa 3: skill<br/>dictamen final]
    E --> F[APROBADO / APROBADO CON CORRECCIONES / RECHAZADO]
```

| Capa | Componente | Aporta |
|---|---|---|
| 1 | [`herramienta/auditor_codigo.py`](herramienta/auditor_codigo.py) | Análisis estático repetible sobre el AST de Python: 10 indicadores de IA, 17 reglas de errores y vulnerabilidades, 23 reglas de malas prácticas |
| 2 | [`prompts/`](prompts) | Revisión semántica con rúbricas, evidencia citada y entrada que dispara cada fallo; funciona con cualquier lenguaje |
| 3 | [`skill/SKILL.md`](skill/SKILL.md) | Procedimiento fijo, contraste entre herramienta y prompts, y dictamen determinista |

**Regla de decisión:** cualquier hallazgo de severidad ALTA ⇒ RECHAZADO; solo malas prácticas ⇒ APROBADO CON CORRECCIONES; ninguno ⇒ APROBADO. El resultado del pilar 1 (IA) **nunca** modifica los pilares 2 y 3: el código se juzga por su calidad, sin importar quién lo escribió.

## Inicio rápido

Requisito: **Python 3.8 o superior**. No hay que instalar nada más (solo usa la biblioteca estándar).

```bash
git clone https://github.com/<TU_USUARIO>/auditoria-calidad-codigo.git
cd auditoria-calidad-codigo
python herramienta/auditor_codigo.py muestras/muestra_2_errores_y_malas_practicas.py
```

En Mac/Linux usa `python3`. Para analizar tu propio código (archivo o carpeta) y guardar reportes:

```bash
python herramienta/auditor_codigo.py ruta/a/mi_proyecto --json salida.json --md reporte.md
```

El código de salida es `0` si no hay hallazgos ALTA y `1` si los hay, lo que permite usarlo como compuerta en integración continua.

## Modos de uso

| Modo | Cuándo usarlo | Cómo |
|---|---|---|
| **A. Solo herramienta** | Código Python, revisión rápida, CI, sin enviar el código a un servicio externo | Comando de arriba |
| **B. Solo prompts** | Otros lenguajes o revisión de intención y diseño | Copiar [`prompts/00_prompt_maestro_pipeline.md`](prompts/00_prompt_maestro_pipeline.md) en un asistente de IA y pegar el código donde dice `{{PEGAR_CODIGO_AQUI}}` |
| **C. Conjunto (recomendado)** | Auditoría completa con dictamen formal | Ejecutar A, luego B, aplicar la regla de contraste y emitir el dictamen (o cargar [`skill/SKILL.md`](skill/SKILL.md)) |

Prompts disponibles: `00` maestro (3 pilares), `01` indicios de IA, `02` errores, `03` malas prácticas, `04` generar código sin patrones evidentes de IA (enfoque inverso).

**Problemas frecuentes:** *"python no se reconoce"* → reinstalar marcando "Add Python to PATH" o usar `py`/`python3`. *Tildes extrañas en Windows* → `chcp 65001` antes del comando. *Código que no es Python* → usar el Modo B.

## Ejemplo de salida

```text
AUDITORÍA DE CÓDIGO: muestras/muestra_2_errores_y_malas_practicas.py  (77 líneas)

PILAR 1 - Indicios de generación con IA
Puntaje: 0/100  ->  probabilidad BAJO

PILAR 2 - Errores y vulnerabilidades  (13 hallazgo/s)
  [ALTA ] L19  V06-inyeccion-sql: Consulta SQL construida por concatenación/formato...
          -> Usar consultas parametrizadas: execute(sql, (valor,)).
  [ALTA ] L27  E05-division-por-cero: División entre la constante 0: ZeroDivisionError seguro.
  ...
PILAR 3 - Malas prácticas  (43 hallazgo/s)
  ...
```

Las salidas completas de las tres muestras están en [`resultados/`](resultados).

## Resultados de las mediciones piloto

**Piloto A: tres muestras controladas** (`muestras/`)

| Muestra | Pilar 1: IA | Pilar 2: errores (A/M/B) | Pilar 3 | Salida |
|---|---|---|---|---|
| `muestra_1` estilo asistente | 80/100 (ALTO) | 0 / 0 / 0 | 4 | 0 |
| `muestra_2` fallos sembrados | 0/100 (BAJO) | 9 / 4 / 0 | 43 | 1 |
| `muestra_3` humano correcto | 5/100 (BAJO) | 0 / 0 / 0 | 2 | 0 |

Detectó **13 de 13** defectos sembrados (IC 95 % de Wilson: 77–100 %). Los defectos los sembró el propio autor, así que esto valida el funcionamiento de las reglas, no una precisión estadística.

**Piloto B: código humano real** (72 archivos de la biblioteca estándar de Python 3.13, 20 805 líneas)

| Pilar | Resultado |
|---|---|
| 1. IA | 63 BAJO · 9 MEDIO · **0 ALTO** (FPR en ALTO: 0/72; IC 95 %: 0–5,1 %). Puntaje medio 16,9 |
| 2. Errores | 37 alertas ALTA en 15 archivos: **28 falsos positivos** (E01 por `import *`, E02), 9 patrones válidos con riesgo contextual (`eval`, `os.system`, `pickle`), **0 defectos reales** |
| 3. Malas prácticas | 1 045 avisos (14,5 por archivo); sin contrastar aún con evaluadores humanos |

Detalle, interpretación y protocolo completo de mediciones (métricas por pilar, corpus, umbrales propuestos) en el [artículo](docs/Articulo_Propuesta_Auditoria_Calidad_Codigo.pdf).

## Limitaciones

- La detección de IA es una **estimación probabilística**, no una prueba de autoría; no debe usarse como único argumento para sancionar.
- **No se ha medido el TPR** sobre código de IA real: falta un corpus etiquetado (ver protocolo en el artículo, sección 6.2).
- Es análisis estático: tiene falsos positivos y negativos inherentes (teorema de Rice). Solo analiza **Python**.
- La regla E01 genera falsos positivos con `from X import *` (ver piloto B); la regla P03 se infla en bibliotecas.
- Los prompts dependen del modelo y de la versión usados; verificar siempre cada línea citada.

## Estructura del repositorio

```text
├── herramienta/       auditor_codigo.py (analizador estático, solo biblioteca estándar)
├── prompts/           prompt maestro y prompts por pilar, con su justificación
├── skill/             SKILL.md (procedimiento y dictamen)
├── muestras/          3 programas de prueba
├── resultados/        salidas reales de la herramienta sobre las muestras
├── piloto_b/          script y resultados del piloto sobre código humano real
└── docs/              artículo (PDF y Word), informe del laboratorio, presentación y guion
```

## Reproducir el piloto B

```bash
python piloto_b/reproducir_piloto_b.py
```

Copia los archivos `.py` de primer nivel de la biblioteca estándar con 80 a 600 líneas, ejecuta el auditor y resume los resultados (con Python 3.13 da 72 archivos y 20 805 líneas). La clasificación de las alertas ALTA se hizo **a mano**, abriendo cada archivo en la línea indicada. Con otra versión de Python los números pueden variar.

## Mejoras previstas

- No reportar E01 cuando el módulo usa `from X import *`; reconocer variables asignadas en la misma sentencia `with`/`for`.
- Degradar V01–V03 a "revisar contexto" cuando el argumento es constante o proviene de un módulo interno.
- Bajar el peso del indicador I6 (frases de asistente) y no activar I8 en archivos con documentación extensa.
- Construir el corpus etiquetado de IA y humano y ejecutar las configuraciones: solo herramienta, solo prompts y conjunto.

## Cómo citar

```text
Bernal Tamayo, D. M. (2026). Auditoría de calidad de código fuente: un sistema híbrido
de herramienta, prompts y skill. Universidad Nacional de Ingeniería.
https://github.com/<TU_USUARIO>/auditoria-calidad-codigo
```

GitHub también ofrece el botón **"Cite this repository"** a partir de [`CITATION.cff`](CITATION.cff).

## Licencia

[MIT](LICENSE). Uso académico y educativo.
