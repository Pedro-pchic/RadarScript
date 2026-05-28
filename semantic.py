# semantic.py — Análisis Semántico con verificación de tipos para RadarScript

class AnalizadorSemantico:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.tabla_simbolos = {}   # { nombre: tipo }
        self.errores = []

    # ── Helpers de tipo ───────────────────────────────────────────────────────

    BOOL_VALORES = ('verdadero', 'falso')

    def _tipo_de_token(self, token):
        """Devuelve el tipo semántico de un token."""
        if token['tipo'] == 'ENTERO':   return 'entero'
        if token['tipo'] == 'DECIMAL':  return 'decimal'
        if token['tipo'] == 'CADENA':   return 'cadena'
        if token['tipo'] == 'PALABRA_RESERVADA' and token['valor'] in self.BOOL_VALORES:
            return 'booleano'
        if token['tipo'] == 'IDENTIFICADOR':
            return self.tabla_simbolos.get(token['valor'])
        return None

    def _compatibles(self, tipo_var, tipo_valor):
        """Dos tipos son compatibles si son iguales o ambos numéricos."""
        if tipo_var is None or tipo_valor is None:
            return True
        if tipo_var == tipo_valor:
            return True
        if tipo_var in ('entero', 'decimal') and tipo_valor in ('entero', 'decimal'):
            return True
        return False

    # ── Navegación ────────────────────────────────────────────────────────────

    def token_actual(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    # ── Análisis principal ────────────────────────────────────────────────────

    def analizar(self):
        saltar_nombre = False
        while self.pos < len(self.tokens):
            t = self.token_actual()

            # Saltar "programa nombre"
            if t['tipo'] == 'PALABRA_RESERVADA' and t['valor'] == 'programa':
                self.pos += 1; saltar_nombre = True; continue
            if saltar_nombre:
                self.pos += 1; saltar_nombre = False; continue

            # ── Declaración ───────────────────────────────────────────────────
            if t['tipo'] == 'PALABRA_RESERVADA' and t['valor'] in ('entero', 'decimal', 'cadena', 'booleano'):
                tipo_dec = t['valor']
                self.pos += 1
                nom = self.token_actual()
                if nom and nom['tipo'] == 'IDENTIFICADOR':
                    if nom['valor'] in self.tabla_simbolos:
                        self.errores.append(
                            f"ERROR SEMÁNTICO en línea {nom['linea']}: "
                            f"la variable '{nom['valor']}' ya fue declarada "
                            f"como '{self.tabla_simbolos[nom['valor']]}'"
                        )
                    else:
                        self.tabla_simbolos[nom['valor']] = tipo_dec
                self.pos += 1

            # ── Asignación ────────────────────────────────────────────────────
            elif t['tipo'] == 'IDENTIFICADOR':
                nombre = t['valor']
                linea  = t['linea']
                self.pos += 1
                sig = self.token_actual()

                if sig and sig['tipo'] == 'ASIGNACION':
                    self.pos += 1   # consumir '='
                    if nombre not in self.tabla_simbolos:
                        self.errores.append(
                            f"ERROR SEMÁNTICO en línea {linea}: "
                            f"la variable '{nombre}' se usa sin haber sido declarada"
                        )
                    self._verificar_asignacion(nombre, linea)
                else:
                    # Uso en expresión
                    if nombre not in self.tabla_simbolos:
                        prev = self.tokens[self.pos - 2] if self.pos >= 2 else None
                        if not (prev and prev['valor'] == 'programa'):
                            self.errores.append(
                                f"ERROR SEMÁNTICO en línea {linea}: "
                                f"la variable '{nombre}' se usa sin haber sido declarada"
                            )
            else:
                self.pos += 1

    def _verificar_asignacion(self, nombre_var, linea):
        """Lee la expresión derecha y verifica compatibilidad de tipos."""
        tipo_var = self.tabla_simbolos.get(nombre_var)
        expr = []

        # Recolectar tokens hasta ';' o fin
        while self.token_actual() and self.token_actual()['tipo'] != 'PUNTO_Y_COMA':
            expr.append(self.token_actual())
            self.pos += 1

        if not expr:
            return

        operadores = [t for t in expr if t['tipo'] in ('OP_ARITMETICO', 'OP_RELACIONAL')]
        operadores_relacionales = [t for t in operadores if t['tipo'] == 'OP_RELACIONAL']
        operadores_aritmeticos = [t for t in operadores if t['tipo'] == 'OP_ARITMETICO']
        operandos  = [t for t in expr if t['tipo'] not in ('OP_ARITMETICO', 'OP_RELACIONAL')]

        # Verificar que los identificadores usados estén declarados
        for op in operandos:
            if op['tipo'] == 'IDENTIFICADOR' and op['valor'] not in self.tabla_simbolos:
                self.errores.append(
                    f"ERROR SEMÁNTICO en línea {op['linea']}: "
                    f"la variable '{op['valor']}' se usa sin haber sido declarada"
                )

        # Verificar mezcla inválida: cadena en operación aritmética sin concatenación
        hay_suma = any(op['valor'] == '+' for op in operadores_aritmeticos)
        hay_cadena_en_expr = any(
            t['tipo'] == 'CADENA' or
            (t['tipo'] == 'IDENTIFICADOR' and self.tabla_simbolos.get(t['valor']) == 'cadena')
            for t in operandos
        )
        hay_op_no_suma = any(op['valor'] in ('-', '*', '/') for op in operadores_aritmeticos)

        if hay_cadena_en_expr and hay_op_no_suma:
            self.errores.append(
                f"ERROR SEMÁNTICO en línea {linea}: "
                f"no se puede usar una cadena con los operadores -, *, / — "
                f"solo se permite la concatenación con '+'"
            )
            return

        # Determinar tipo resultante de la expresión
        if operadores_relacionales:
            tipo_resultado = 'booleano'
        elif hay_suma and hay_cadena_en_expr:
            tipo_resultado = 'cadena'
        elif operadores_aritmeticos:
            # Operación numérica — resultado es numérico
            tipos_operandos = [self._tipo_de_token(op) for op in operandos if self._tipo_de_token(op)]
            if all(tp == 'entero' for tp in tipos_operandos):
                tipo_resultado = 'entero'
            elif any(tp in ('entero', 'decimal') for tp in tipos_operandos):
                tipo_resultado = 'decimal'
            else:
                tipo_resultado = None
        else:
            # Asignación simple
            tipo_resultado = self._tipo_de_token(operandos[0]) if operandos else None

        # Comparar tipo resultado con tipo de la variable
        if tipo_var and tipo_resultado and not self._compatibles(tipo_var, tipo_resultado):
            self.errores.append(
                f"ERROR SEMÁNTICO en línea {linea}: "
                f"tipo incompatible — la variable '{nombre_var}' es '{tipo_var}' "
                f"pero se intenta asignar un valor de tipo '{tipo_resultado}'"
            )

    def generar_sym(self):
        if not self.tabla_simbolos:
            return "(sin variables declaradas)"
        return '\n'.join(f"{n:<20} : {t}" for n, t in self.tabla_simbolos.items())
