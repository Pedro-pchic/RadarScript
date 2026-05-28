# intermediate.py — Generación de Código Intermedio para RadarScript

class GeneradorIntermedio:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.cuadruplos = []
        self.temp_count = 0
        self.label_count = 0

    def nuevo_temp(self):
        self.temp_count += 1
        return f"t{self.temp_count}"

    def nueva_etiqueta(self):
        self.label_count += 1
        return f"L{self.label_count}"

    def token_actual(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def generar(self):
        while self.token_actual() and self.token_actual()['valor'] != ';':
            self.pos += 1
        if self.token_actual(): self.pos += 1
        while self.pos < len(self.tokens):
            self._instruccion()

    def _instruccion(self):
        t = self.token_actual()
        if not t: return

        if t['tipo'] == 'PALABRA_RESERVADA' and t['valor'] in ('entero','decimal','cadena','booleano'):
            self.pos += 3  # tipo nombre ;

        elif t['tipo'] == 'IDENTIFICADOR':
            nombre = t['valor']
            self.pos += 2  # nombre =
            val = self._expresion()
            if self.token_actual() and self.token_actual()['tipo'] == 'PUNTO_Y_COMA': self.pos += 1
            self.cuadruplos.append(('=', val, '-', nombre))

        elif t['tipo'] == 'PALABRA_RESERVADA' and t['valor'] == 'si':
            self.pos += 1
            cond = self._expresion()
            if self.token_actual() and self.token_actual()['valor'] == 'entonces': self.pos += 1
            lf = self.nueva_etiqueta()
            self.cuadruplos.append(('JF', cond, '-', lf))
            self._bloque()
            self.cuadruplos.append(('LABEL', '-', '-', lf))

        elif t['tipo'] == 'PALABRA_RESERVADA' and t['valor'] == 'mientras':
            self.pos += 1
            li = self.nueva_etiqueta()
            lf = self.nueva_etiqueta()
            self.cuadruplos.append(('LABEL', '-', '-', li))
            cond = self._expresion()
            if self.token_actual() and self.token_actual()['valor'] == 'hacer': self.pos += 1
            self.cuadruplos.append(('JF', cond, '-', lf))
            self._bloque()
            self.cuadruplos.append(('JMP', '-', '-', li))
            self.cuadruplos.append(('LABEL', '-', '-', lf))

        elif t['tipo'] == 'PALABRA_RESERVADA' and t['valor'] == 'alerta':
            self.pos += 2
            val = self._expresion()
            self.pos += 1
            if self.token_actual() and self.token_actual()['tipo'] == 'PUNTO_Y_COMA': self.pos += 1
            self.cuadruplos.append(('ALERTA', val, '-', '-'))

        elif t['tipo'] == 'PALABRA_RESERVADA' and t['valor'] == 'reporte':
            self.pos += 2
            val = self._expresion()
            self.pos += 1
            if self.token_actual() and self.token_actual()['tipo'] == 'PUNTO_Y_COMA': self.pos += 1
            self.cuadruplos.append(('REPORTE', val, '-', '-'))

        else:
            self.pos += 1

    def _bloque(self):
        while self.token_actual() and not (
            self.token_actual()['tipo'] == 'PALABRA_RESERVADA' and
            self.token_actual()['valor'] == 'fin'
        ):
            self._instruccion()
        if self.token_actual(): self.pos += 1

    def _expresion(self):
        izq = self._termino()
        while self.token_actual() and self.token_actual()['tipo'] in ('OP_ARITMETICO', 'OP_RELACIONAL'):
            op = self.token_actual()['valor']
            self.pos += 1
            der = self._termino()
            temp = self.nuevo_temp()
            cuad_op = 'CONCAT_O_SUMA' if op == '+' else op
            self.cuadruplos.append((cuad_op, izq, der, temp))
            izq = temp
        return izq

    def _termino(self):
        t = self.token_actual()
        if t:
            self.pos += 1
            return t['valor']
        return '-'

    def generar_int(self):
        return '\n'.join(f"({c[0]}, {c[1]}, {c[2]}, {c[3]})" for c in self.cuadruplos)
