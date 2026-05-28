# parser.py — Análisis Sintáctico con mensajes de error mejorados para RadarScript

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.errores = []

    def token_actual(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    # ── Helpers de consumo ────────────────────────────────────────────────────

    def _consumir(self, tipo_esperado, contexto=""):
        t = self.token_actual()
        if t and t['tipo'] == tipo_esperado:
            self.pos += 1
            return t
        encontrado = f"'{t['valor']}'" if t else "fin de archivo"
        linea = t['linea'] if t else '?'
        sufijo = f" (en {contexto})" if contexto else ""
        self.errores.append(
            f"ERROR SINTÁCTICO en línea {linea}: "
            f"se esperaba '{tipo_esperado}'{sufijo}, pero se encontró {encontrado}"
        )
        return None

    def _consumir_palabra(self, palabra, contexto=""):
        t = self.token_actual()
        if t and t['tipo'] == 'PALABRA_RESERVADA' and t['valor'] == palabra:
            self.pos += 1
            return t
        encontrado = f"'{t['valor']}'" if t else "fin de archivo"
        linea = t['linea'] if t else '?'
        mensajes = {
            'entonces': "falta 'entonces' después de la condición del 'si'",
            'hacer'   : "falta 'hacer' después de la condición del 'mientras'",
            'fin'     : "falta 'fin' para cerrar el bloque",
            'programa': "el archivo debe comenzar con la palabra 'programa'",
        }
        detalle = mensajes.get(palabra, f"se esperaba '{palabra}'")
        sufijo = f" (en {contexto})" if contexto else ""
        self.errores.append(
            f"ERROR SINTÁCTICO en línea {linea}: {detalle}{sufijo}, "
            f"pero se encontró {encontrado}"
        )
        return None

    # ── Reglas gramaticales ───────────────────────────────────────────────────

    def parsear(self):
        self._consumir_palabra('programa')
        self._consumir('IDENTIFICADOR', 'nombre del programa')
        self._consumir('PUNTO_Y_COMA', 'cabecera del programa')
        self._lista_instrucciones()

    def _lista_instrucciones(self):
        while self.token_actual() and not (
            self.token_actual()['tipo'] == 'PALABRA_RESERVADA' and
            self.token_actual()['valor'] == 'fin'
        ):
            self._instruccion()

    def _instruccion(self):
        t = self.token_actual()
        if not t:
            return
        if t['tipo'] == 'PALABRA_RESERVADA' and t['valor'] in ('entero', 'decimal', 'cadena', 'booleano'):
            self._declaracion()
        elif t['tipo'] == 'IDENTIFICADOR':
            self._asignacion()
        elif t['tipo'] == 'PALABRA_RESERVADA' and t['valor'] == 'si':
            self._condicional()
        elif t['tipo'] == 'PALABRA_RESERVADA' and t['valor'] == 'mientras':
            self._ciclo()
        elif t['tipo'] == 'PALABRA_RESERVADA' and t['valor'] == 'alerta':
            self._llamada('alerta')
        elif t['tipo'] == 'PALABRA_RESERVADA' and t['valor'] == 'reporte':
            self._llamada('reporte')
        else:
            self.errores.append(
                f"ERROR SINTÁCTICO en línea {t['linea']}: "
                f"instrucción desconocida o fuera de lugar: '{t['valor']}'. "
                f"Se esperaba una declaración, asignación, si, mientras, alerta o reporte"
            )
            self.pos += 1

    def _declaracion(self):
        tipo = self.token_actual()['valor']
        self.pos += 1
        nombre = self.token_actual()
        self._consumir('IDENTIFICADOR', f"declaración de variable tipo '{tipo}'")
        self._consumir('PUNTO_Y_COMA',  f"declaración de '{nombre['valor'] if nombre else '?'}'")

    def _asignacion(self):
        nombre = self.token_actual()['valor']
        self._consumir('IDENTIFICADOR', 'asignación')
        self._consumir('ASIGNACION', f"asignación a '{nombre}' — falta el signo '='")
        self._expresion()
        self._consumir('PUNTO_Y_COMA', f"asignación a '{nombre}' — falta el ';' al final")

    def _condicional(self):
        linea = self.token_actual()['linea']
        self._consumir_palabra('si')
        self._expresion()
        self._consumir_palabra('entonces', f"estructura 'si' que comienza en línea {linea}")
        self._lista_instrucciones()
        self._consumir_palabra('fin', f"bloque 'si' que comienza en línea {linea}")

    def _ciclo(self):
        linea = self.token_actual()['linea']
        self._consumir_palabra('mientras')
        self._expresion()
        self._consumir_palabra('hacer', f"estructura 'mientras' que comienza en línea {linea}")
        self._lista_instrucciones()
        self._consumir_palabra('fin', f"bloque 'mientras' que comienza en línea {linea}")

    def _llamada(self, nombre):
        linea = self.token_actual()['linea']
        self.pos += 1
        self._consumir('PAREN_IZQUIERDO', f"llamada a '{nombre}()' en línea {linea}")
        self._expresion()
        self._consumir('PAREN_DERECHO',   f"llamada a '{nombre}()' — falta el paréntesis de cierre")
        self._consumir('PUNTO_Y_COMA',    f"llamada a '{nombre}()' — falta el ';' al final")

    def _expresion(self):
        self._termino()
        while self.token_actual() and self.token_actual()['tipo'] in ('OP_ARITMETICO', 'OP_RELACIONAL'):
            self.pos += 1
            self._termino()

    def _termino(self):
        t = self.token_actual()
        if not t:
            return
        if t['tipo'] in ('IDENTIFICADOR', 'ENTERO', 'DECIMAL', 'CADENA'):
            self.pos += 1
        elif t['tipo'] == 'PALABRA_RESERVADA' and t['valor'] in ('verdadero', 'falso'):
            self.pos += 1
        else:
            self.errores.append(
                f"ERROR SINTÁCTICO en línea {t['linea']}: "
                f"se esperaba un valor (variable, número, cadena o booleano) "
                f"en la expresión, pero se encontró '{t['valor']}'"
            )
            self.pos += 1
