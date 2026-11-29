# AUDITORÍA DE CÓDIGO: muestras/muestra_1_estilo_ia.py  (100 líneas)

## PILAR 1 - Indicios de generación con IA
**Puntaje: 80/100  ->  probabilidad ALTO**
  - [+20] Comentarios redundantes: 10 de 11 comentarios solo describen la línea siguiente (p. ej. 'Check if the list is empty').
  - [+10] Docstring en el 100% de las funciones: 5 de 5 funciones documentadas, sin excepción.
  - [+10] Docstrings con plantilla Args/Returns: 4 docstrings siguen la misma estructura de secciones.
  - [+10] Anotaciones de tipo exhaustivas: Todas las funciones tienen tipos en parámetros y retorno.
  - [+10] Frases típicas de asistente: Aparecen: 'example usage', 'main function'.
  - [+5] Estructura de manual: Define main() y el guard __main__ con varias funciones pequeñas.
  - [+10] Sin huellas humanas: Sin TODO/FIXME, sin código comentado, sin espacios sobrantes ni prints de depuración en un archivo de tamaño considerable.
  - [+5] Nombres uniformes y descriptivos: Longitud media 13.1 caracteres, 100% snake_case, sin abreviaturas.
  Nota: estimación estadística; no constituye prueba de autoría.

## PILAR 2 - Errores y vulnerabilidades  (0 hallazgo/s)
  - Sin hallazgos.

## PILAR 3 - Malas prácticas  (4 hallazgo/s)
  [BAJA ] L26   P03-funcion-sin-uso: La función 'find_highest_grade' no se invoca en ningún punto (código muerto).
          -> Eliminarla o cubrirla con pruebas si es parte de una API pública.
  [BAJA ] L56   P11-numero-magico: Literal 18 sin nombre (1 aparición/es).
          -> Extraerlo a una constante con nombre significativo.
  [BAJA ] L58   P11-numero-magico: Literal 14 sin nombre (1 aparición/es).
          -> Extraerlo a una constante con nombre significativo.
  [BAJA ] L60   P11-numero-magico: Literal 11 sin nombre (1 aparición/es).
          -> Extraerlo a una constante con nombre significativo.