🚀 RadarScript Compiler

RadarScript Compiler es un compilador académico desarrollado en Python que implementa las principales fases de compilación mediante un lenguaje propio denominado RadarScript.

El proyecto permite analizar programas escritos en RadarScript, realizando:

Análisis léxico
Análisis sintáctico
Análisis semántico
Generación de código intermedio
Generación de código objeto
Ejecución mediante máquina virtual
Generación automática de reportes HTML

La aplicación incluye una interfaz gráfica moderna desarrollada con Tkinter que facilita la edición, compilación y ejecución de programas, además de visualizar tokens, símbolos, código intermedio, código objeto y resultados de ejecución en tiempo real.

Características principales

Editor de código integrado

Resaltado de sintaxis

 Análisis léxico automático

Detección de errores sintácticos

Validación semántica

Tabla de símbolos

Generación de código intermedio

Generación de código objeto

Máquina virtual para ejecución
Generación de reportes HTML

Interfaz gráfica moderna tipo IDE

Estructura del proyecto
radarscript/
│
├── lexer.py
├── parser.py
├── semantic.py
├── intermediate.py
├── codegen.py
├── vm.py
├── gui.py
├── abrir_obj_html.py
│
├── salida.lex
├── salida.sym
├── salida.int
├── salida.obj
│
└── ejemplos/
Flujo de compilación
Código Fuente (.rdr)
        │
        ▼
Análisis Léxico
        │
        ▼
Análisis Sintáctico
        │
        ▼
Análisis Semántico
        │
        ▼
Tabla de Símbolos
        │
        ▼
Código Intermedio
        │
        ▼
Código Objeto
        │
        ▼
Máquina Virtual
        │
        ▼
Reporte HTML
Ejemplo de código RadarScript
programa monitoreo_clima;

entero distancia;
decimal viento;
cadena zona;
booleano alerta_activa;

distancia = 120;
viento = 85.5;
zona = "NORTE";
alerta_activa = verdadero;

si viento > 70 entonces
    alerta("Tormenta detectada en " + zona);
fin

reporte("Proceso finalizado");
Tecnologías utilizadas
Python 3
Tkinter
HTML5
Expresiones regulares
Programación orientada a compiladores
Objetivo académico

