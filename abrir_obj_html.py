#!/usr/bin/env python3
from pathlib import Path
import webbrowser
import html
import sys


def ejecutar_obj(ruta_obj):
    ruta_obj = Path(ruta_obj).resolve()

    if not ruta_obj.exists():
        print("No existe el archivo:", ruta_obj)
        return

    lineas = ruta_obj.read_text(
        encoding="utf-8",
        errors="replace"
    ).splitlines()

    variables = {}
    pila = []
    salida = []

    for linea in lineas:
        linea = linea.strip()

        if not linea or linea.startswith(";"):
            continue

        partes = linea.split(maxsplit=1)
        instruccion = partes[0].upper()
        argumento = partes[1] if len(partes) > 1 else ""

        if instruccion == "MOV":
            nombre, valor = argumento.split(",", 1)
            nombre = nombre.strip()
            valor = valor.strip()

            if valor.startswith('"') and valor.endswith('"'):
                valor = valor[1:-1]
            else:
                try:
                    valor = int(valor)
                except ValueError:
                    valor = variables.get(valor, valor)

            variables[nombre] = valor

        elif instruccion == "LOAD":
            valor = argumento.strip()

            if valor.startswith('"') and valor.endswith('"'):
                pila.append(valor[1:-1])
            else:
                try:
                    pila.append(int(valor))
                except ValueError:
                    pila.append(variables.get(valor, valor))

        elif instruccion == "STORE":
            if pila:
                variables[argumento.strip()] = pila.pop()

        elif instruccion == "ADD_OR_CONCAT":
            if len(pila) >= 2:
                b = pila.pop()
                a = pila.pop()
                pila.append(str(a) + str(b))

        elif instruccion == "REPORTE":
            valor = pila.pop() if pila else ""
            salida.append(f"REPORTE: {valor}")

        elif instruccion == "ALERTA":
            valor = pila.pop() if pila else ""
            salida.append(f"ALERTA: {valor}")

        elif instruccion == "HALT":
            break

    generar_html(ruta_obj, salida)


def generar_html(ruta_obj, salida):
    contenido = ""

    if not salida:
        contenido = '<div class="vacio">No hubo salida de ejecución.</div>'
    else:
        for linea in salida:
            clase = "alerta" if linea.startswith("ALERTA") else "reporte"
            icono = "⚠" if clase == "alerta" else "✓"

            contenido += f"""
            <div class="{clase}">
                {icono} {html.escape(linea)}
            </div>
            """

    html_final = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<title>Reporte OBJ - {ruta_obj.name}</title>

<style>
body {{
    background: #090d1a;
    color: #00ffd5;
    font-family: Consolas, monospace;
    padding: 40px;
}}

.panel {{
    border: 2px solid #7c4dff;
    padding: 35px;
    max-width: 900px;
    margin: auto;
    background: #11152a;
}}

h1 {{
    color: #b388ff;
    font-size: 34px;
}}

.reporte {{
    color: #00ffd5;
    font-size: 22px;
    margin: 12px 0;
}}

.alerta {{
    color: #ffd000;
    font-size: 23px;
    font-weight: bold;
    margin: 12px 0;
}}

.vacio {{
    color: #ff8080;
    font-size: 20px;
}}
</style>
</head>

<body>
<div class="panel">
<h1>Salida de la Máquina Virtual</h1>
{contenido}
</div>
</body>
</html>
"""

    ruta_html = ruta_obj.with_suffix(".html")
    ruta_html.write_text(html_final, encoding="utf-8")
    webbrowser.open(ruta_html.as_uri())


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python3 abrir_obj_html.py archivo.obj")
    else:
        ejecutar_obj(sys.argv[1])
