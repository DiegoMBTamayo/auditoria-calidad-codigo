# AUDITORÍA DE CÓDIGO: muestras/muestra_2_errores_y_malas_practicas.py  (77 líneas)

## PILAR 1 - Indicios de generación con IA
**Puntaje: 0/100  ->  probabilidad BAJO**
  - Sin indicadores relevantes.
  Nota: estimación estadística; no constituye prueba de autoría.

## PILAR 2 - Errores y vulnerabilidades  (13 hallazgo/s)
  [ALTA ] L6    V07-secreto-en-codigo: Credencial incrustada en el código ('password').
          -> Leerla de variables de entorno o de un gestor de secretos.
  [ALTA ] L19   V06-inyeccion-sql: Consulta SQL construida por concatenación/formato: vulnerable a inyección SQL.
          -> Usar consultas parametrizadas: execute(sql, (valor,)).
  [ALTA ] L25   E02-uso-antes-de-asignar: En 'calcular', la variable 'total' se lee (línea 25) antes de asignarse (línea 26): posible UnboundLocalError / variable sin inicializar.
          -> Inicializar la variable antes de usarla.
  [ALTA ] L27   E05-division-por-cero: División entre la constante 0: ZeroDivisionError seguro.
  [ALTA ] L30   V02-inyeccion-de-comandos: Ejecución de comandos mediante shell: riesgo de inyección de comandos.
          -> subprocess.run([...], shell=False) con lista de argumentos.
  [ALTA ] L31   V01-eval-exec: Uso de eval(): permite ejecución arbitraria de código.
          -> Usar ast.literal_eval o una estructura de despacho.
  [ALTA ] L48   E02-uso-antes-de-asignar: En 'calcular2', la variable 'total' se lee (línea 48) antes de asignarse (línea 49): posible UnboundLocalError / variable sin inicializar.
          -> Inicializar la variable antes de usarla.
  [ALTA ] L50   E05-division-por-cero: División entre la constante 0: ZeroDivisionError seguro.
  [ALTA ] L74   E01-nombre-no-definido: El nombre 'usuario_actual' se usa pero nunca se define: provocará NameError.
          -> Definirlo, importarlo o corregir el error tipográfico.
  [MEDIA] L9    E03-argumento-mutable-por-defecto: La función 'procesarDatos' usa un valor mutable por defecto; se comparte entre llamadas.
          -> Usar None y crear la estructura dentro de la función.
  [MEDIA] L33   E09-codigo-inalcanzable: Código posterior a return/raise/break/continue: nunca se ejecuta.
  [MEDIA] L39   E04-except-desnudo: 'except:' captura todo (incluso KeyboardInterrupt/SystemExit) y oculta fallos.
          -> Capturar excepciones concretas.
  [MEDIA] L67   E08-bucle-infinito: 'while True' sin break/return/raise: bucle infinito.

## PILAR 3 - Malas prácticas  (43 hallazgo/s)
  [MEDIA] L36   P18-archivo-sin-with: open() sin 'with': el archivo puede quedar abierto ante una excepción.
          -> Usar 'with open(...) as f:'.
  [MEDIA] L39   P14-excepcion-silenciada: Excepción amplia capturada y descartada (pass): oculta fallos.
          -> Registrar el error o capturar un tipo específico.
  [MEDIA] L45   P13-codigo-duplicado: Funciones estructuralmente idénticas (solo cambian los nombres): calcular, calcular2.
          -> Unificarlas en una sola función parametrizada.
  [MEDIA] L52   P07-anidamiento-profundo: 'descuento' anida 5 niveles (máx. 3).
          -> Usar retorno temprano para aplanar.
  [MEDIA] L71   P17-uso-de-global: Estado global mutable (dias): acopla y dificulta las pruebas.
          -> Pasar valores por parámetro o encapsular en una clase.
  [MEDIA] L72   P20-sombrea-builtin: La variable 'list' oculta una función integrada de Python.
          -> Renombrarla.
  [BAJA ] L1    P02-import-sin-usar: Import 'sys' nunca se utiliza (código basura).
          -> Eliminarlo.
  [BAJA ] L4    P01-import-comodin: 'from os.path import *' contamina el espacio de nombres.
  [BAJA ] L9    P09-sin-docstring: La función pública 'procesarDatos' no tiene docstring.
  [BAJA ] L9    P10-nombre-no-pep8: 'procesarDatos' usa camelCase; PEP 8 pide snake_case.
  [BAJA ] L10   P19-range-len: Iteración 'for i in range(len(x))' no pythónica.
          -> Usar 'for item in x' o enumerate().
  [BAJA ] L12   P11-numero-magico: Literal 1.18 sin nombre (1 aparición/es).
          -> Extraerlo a una constante con nombre significativo.
  [BAJA ] L13   P22-print-de-depuracion: print() dentro de 'procesarDatos': probable traza de depuración.
          -> Usar el módulo logging.
  [BAJA ] L16   P03-funcion-sin-uso: La función 'login' no se invoca en ningún punto (código muerto).
          -> Eliminarla o cubrirla con pruebas si es parte de una API pública.
  [BAJA ] L16   P09-sin-docstring: La función pública 'login' no tiene docstring.
  [BAJA ] L22   P03-funcion-sin-uso: La función 'calcular' no se invoca en ningún punto (código muerto).
          -> Eliminarla o cubrirla con pruebas si es parte de una API pública.
  [BAJA ] L22   P09-sin-docstring: La función pública 'calcular' no tiene docstring.
  [BAJA ] L25   P04-variable-sin-uso: En 'calcular', la variable 'promedio' se asigna pero jamás se usa.
          -> Eliminarla.
  [BAJA ] L29   P03-funcion-sin-uso: La función 'ejecutar' no se invoca en ningún punto (código muerto).
          -> Eliminarla o cubrirla con pruebas si es parte de una API pública.
  [BAJA ] L29   P09-sin-docstring: La función pública 'ejecutar' no tiene docstring.
  [BAJA ] L31   P21-nombre-poco-descriptivo: Nombre de una letra 'r' sin significado.
          -> Usar un nombre que exprese la intención.
  [BAJA ] L33   P22-print-de-depuracion: print() dentro de 'ejecutar': probable traza de depuración.
          -> Usar el módulo logging.
  [BAJA ] L35   P03-funcion-sin-uso: La función 'leer' no se invoca en ningún punto (código muerto).
          -> Eliminarla o cubrirla con pruebas si es parte de una API pública.
  [BAJA ] L35   P09-sin-docstring: La función pública 'leer' no tiene docstring.
  [BAJA ] L41   P12-codigo-comentado: Código desactivado en comentario: 'datos = json.loads(open("backup.json").read())'.
          -> Eliminarlo (para eso existe git).
  [BAJA ] L42   P12-codigo-comentado: Código desactivado en comentario: 'print(datos)'.
          -> Eliminarlo (para eso existe git).
  [BAJA ] L45   P03-funcion-sin-uso: La función 'calcular2' no se invoca en ningún punto (código muerto).
          -> Eliminarla o cubrirla con pruebas si es parte de una API pública.
  [BAJA ] L45   P09-sin-docstring: La función pública 'calcular2' no tiene docstring.
  [BAJA ] L48   P04-variable-sin-uso: En 'calcular2', la variable 'promedio' se asigna pero jamás se usa.
          -> Eliminarla.
  [BAJA ] L52   P03-funcion-sin-uso: La función 'descuento' no se invoca en ningún punto (código muerto).
          -> Eliminarla o cubrirla con pruebas si es parte de una API pública.
  [BAJA ] L52   P08-demasiados-parametros: 'descuento' recibe 6 parámetros (máx. 5).
          -> Agrupar en un objeto/dataclass.
  [BAJA ] L52   P09-sin-docstring: La función pública 'descuento' no tiene docstring.
  [BAJA ] L55   P11-numero-magico: Literal 10 sin nombre (1 aparición/es).
          -> Extraerlo a una constante con nombre significativo.
  [BAJA ] L58   P11-numero-magico: Literal 20240101 sin nombre (1 aparición/es).
          -> Extraerlo a una constante con nombre significativo.
  [BAJA ] L59   P11-numero-magico: Literal 0.73 sin nombre (1 aparición/es).
          -> Extraerlo a una constante con nombre significativo.
  [BAJA ] L60   P11-numero-magico: Literal 0.81 sin nombre (1 aparición/es).
          -> Extraerlo a una constante con nombre significativo.
  [BAJA ] L61   P11-numero-magico: Literal 0.85 sin nombre (1 aparición/es).
          -> Extraerlo a una constante con nombre significativo.
  [BAJA ] L62   P11-numero-magico: Literal 0.9 sin nombre (1 aparición/es).
          -> Extraerlo a una constante con nombre significativo.
  [BAJA ] L63   P11-numero-magico: Literal 0.95 sin nombre (1 aparición/es).
          -> Extraerlo a una constante con nombre significativo.
  [BAJA ] L66   P03-funcion-sin-uso: La función 'espera' no se invoca en ningún punto (código muerto).
          -> Eliminarla o cubrirla con pruebas si es parte de una API pública.
  [BAJA ] L66   P09-sin-docstring: La función pública 'espera' no tiene docstring.
  [BAJA ] L70   P09-sin-docstring: La función pública 'main' no tiene docstring.
  [BAJA ] L74   P11-numero-magico: Literal 30 sin nombre (1 aparición/es).
          -> Extraerlo a una constante con nombre significativo.