# lexer.py — Análisis Léxico para RadarScript
import re

TOKEN_SPEC = [
    ('COMENTARIO',        r'//[^\n]*'),
    ('DECIMAL',           r'\d+\.\d+'),
    ('ENTERO',            r'\d+'),
    ('CADENA',            r'"[^"]*"'),
    ('PALABRA_RESERVADA', r'\b(programa|si|entonces|fin|mientras|hacer|entero|decimal|cadena|booleano|verdadero|falso|alerta|reporte)\b'),
    ('IDENTIFICADOR',     r'[a-zA-Z_][a-zA-Z0-9_]*'),
    ('OP_RELACIONAL',     r'>=|<=|==|!=|>|<'),
    ('OP_ARITMETICO',     r'[+\-*/]'),
    ('ASIGNACION',        r'='),
    ('PUNTO_Y_COMA',      r';'),
    ('COMA',              r','),
    ('PAREN_IZQUIERDO',   r'\('),
    ('PAREN_DERECHO',     r'\)'),
    ('NUEVA_LINEA',       r'\n'),
    ('ESPACIO',           r'[ \t]+'),
    ('DESCONOCIDO',       r'.'),
]

master_pattern = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in TOKEN_SPEC)

def tokenizar(codigo):
    tokens, errores = [], []
    linea = columna = 1
    for match in re.finditer(master_pattern, codigo):
        tipo  = match.lastgroup
        valor = match.group()
        if tipo == 'NUEVA_LINEA':
            linea += 1; columna = 1; continue
        elif tipo in ('ESPACIO', 'COMENTARIO'):
            columna += len(valor); continue
        elif tipo == 'DESCONOCIDO':
            errores.append(f"ERROR LÉXICO en línea {linea}, columna {columna}: símbolo inválido '{valor}'")
            columna += len(valor); continue
        tokens.append({'tipo': tipo, 'valor': valor, 'linea': linea, 'columna': columna})
        columna += len(valor)
    return tokens, errores
