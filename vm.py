# vm.py — Máquina Virtual para RadarScript

class MaquinaVirtual:
    def __init__(self, codigo_objeto):
        self.instrucciones = []
        self.etiquetas = {}
        self.memoria = {}
        self.pila = []
        self.pc = 0
        self.salida = []
        for linea in codigo_objeto.strip().split('\n'):
            linea = linea.strip()
            if not linea: continue
            if linea.endswith(':'):
                self.etiquetas[linea[:-1]] = len(self.instrucciones)
            else:
                self.instrucciones.append(linea)

    def ejecutar(self):
        self.salida = []; self.pila = []; self.pc = 0
        while self.pc < len(self.instrucciones):
            raw = self.instrucciones[self.pc]; self.pc += 1
            partes = raw.split(None, 1)
            op = partes[0]
            args = partes[1].strip() if len(partes) > 1 else ''

            if op == 'MOV':
                idx = args.index(',')
                self.memoria[args[:idx].strip()] = self._conv(args[idx+1:].strip())
            elif op == 'LOAD':
                n = args.strip()
                self.pila.append(self.memoria[n] if n in self.memoria else self._conv(n))
            elif op == 'PUSH':
                self.pila.append(self._conv(args))
            elif op == 'STORE':
                if self.pila: self.memoria[args.strip()] = self.pila.pop()
            elif op == 'ADD':
                b, a = self.pila.pop(), self.pila.pop(); self.pila.append(a + b)
            elif op == 'SUB':
                b, a = self.pila.pop(), self.pila.pop(); self.pila.append(a - b)
            elif op == 'MUL':
                b, a = self.pila.pop(), self.pila.pop(); self.pila.append(a * b)
            elif op == 'DIV':
                b, a = self.pila.pop(), self.pila.pop()
                if b == 0: self.salida.append("ERROR DE EJECUCIÓN: División entre cero"); break
                self.pila.append(a / b)
            elif op == 'ADD_OR_CONCAT':
                b, a = self.pila.pop(), self.pila.pop()
                self.pila.append(str(a)+str(b) if isinstance(a,str) or isinstance(b,str) else a+b)
            elif op == 'CONCAT':
                b, a = self.pila.pop(), self.pila.pop(); self.pila.append(str(a)+str(b))
            elif op == 'GT':
                b, a = self.pila.pop(), self.pila.pop(); self.pila.append(a > b)
            elif op == 'LT':
                b, a = self.pila.pop(), self.pila.pop(); self.pila.append(a < b)
            elif op == 'EQ':
                b, a = self.pila.pop(), self.pila.pop(); self.pila.append(a == b)
            elif op == 'GTE':
                b, a = self.pila.pop(), self.pila.pop(); self.pila.append(a >= b)
            elif op == 'LTE':
                b, a = self.pila.pop(), self.pila.pop(); self.pila.append(a <= b)
            elif op == 'NEQ':
                b, a = self.pila.pop(), self.pila.pop(); self.pila.append(a != b)
            elif op == 'JMPF':
                if self.pila:
                    cond = self.pila.pop()
                    if not cond and args in self.etiquetas: self.pc = self.etiquetas[args]
            elif op == 'JMP':
                if args in self.etiquetas: self.pc = self.etiquetas[args]
            elif op == 'ALERTA':
                if self.pila: self.salida.append(f"ALERTA: {self.pila.pop()}")
            elif op == 'REPORTE':
                if self.pila: self.salida.append(f"REPORTE: {self.pila.pop()}")
            elif op == 'HALT':
                break
        return self.salida

    def _conv(self, val):
        if val == 'verdadero': return True
        if val == 'falso': return False
        if val.startswith('"') and val.endswith('"'): return val[1:-1]
        try: return int(val)
        except: pass
        try: return float(val)
        except: pass
        return self.memoria.get(val, val)
