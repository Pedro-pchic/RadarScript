# codegen.py — Generación de Código Objeto para RadarScript

class GeneradorCodigo:
    def __init__(self, cuadruplos):
        self.cuadruplos = cuadruplos
        self.instrucciones = []

    def generar(self):
        for (op, a1, a2, res) in self.cuadruplos:
            if op == '=':
                self.instrucciones.append(f"MOV {res}, {a1}")
            elif op == 'CONCAT_O_SUMA':
                self.instrucciones += [f"LOAD {a1}", f"LOAD {a2}", "ADD_OR_CONCAT", f"STORE {res}"]
            elif op in ('+', '-', '*', '/'):
                m = {'+':'ADD','-':'SUB','*':'MUL','/':'DIV'}
                self.instrucciones += [f"LOAD {a1}", f"LOAD {a2}", m[op], f"STORE {res}"]
            elif op in ('>', '<', '==', '>=', '<=', '!='):
                m = {'>':'GT','<':'LT','==':'EQ','>=':'GTE','<=':'LTE','!=':'NEQ'}
                self.instrucciones += [f"LOAD {a1}", f"LOAD {a2}", m[op], f"STORE {res}"]
            elif op == 'JF':
                self.instrucciones += [f"LOAD {a1}", f"JMPF {res}"]
            elif op == 'JMP':
                self.instrucciones.append(f"JMP {res}")
            elif op == 'LABEL':
                self.instrucciones.append(f"{res}:")
            elif op == 'ALERTA':
                self.instrucciones += [f"LOAD {a1}", "ALERTA"]
            elif op == 'REPORTE':
                self.instrucciones += [f"LOAD {a1}", "REPORTE"]
        self.instrucciones.append("HALT")
        return '\n'.join(self.instrucciones)
