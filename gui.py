# gui.py - Interfaz Grafica del Compilador RadarScript
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import os, sys, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lexer import tokenizar
from parser import Parser
from semantic import AnalizadorSemantico
from intermediate import GeneradorIntermedio
from codegen import GeneradorCodigo
from vm import MaquinaVirtual

BG_MAIN="#120425"; BG_EDITOR="#09011a"; BG_RESULTS="#09011a"
BG_PANEL="#1b1133"; BG_SIDEBAR="#160628"; BG_HEADER="#21083d"; BG_TAB="#2d1b4f"
BG_TAB_ACT="#ff2bd6"; BG_BTN_LOAD="#00a8ff"; BG_BTN_COMP="#ff2bd6"
BG_BTN_RUN="#18f2b2"; BG_BTN_CLEAR="#ff9f1c"; BG_STATUS="#140321"
BORDER="#6441a5"; BG_HOVER="#3d2a66"; BG_GUTTER="#160628"; BG_SHADOW="#05000d"
FG_MAIN="#fff7ff"; FG_DIM="#b8a6d9"; FG_ACCENT="#ff66e5"
FG_GREEN="#18f2b2"; FG_YELLOW="#ffe66d"; FG_RED="#ff4d6d"
FG_CYAN="#37f5ff"; FG_WHITE="#ffffff"
TAB_COLORS={"LÃ©xico":"#00a8ff","SÃ­mbolos":"#ff2bd6","Intermedio":"#37f5ff",
            "Objeto":"#ff9f1c","EjecuciÃ³n":"#18f2b2"}
FONT_MONO=("Consolas",11); FONT_SM=("Segoe UI",9)
FONT_LG=("Consolas",14); FONT_TITLE=("Segoe UI",20,"bold")
FONT_BTN=("Segoe UI",10,"bold"); FONT_LBL=("Segoe UI",10,"bold")
FONT_SUB=("Segoe UI",9); FONT_STATUS=("Segoe UI",9)

EJEMPLO='''\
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

mientras distancia > 0 hacer
    distancia = distancia - 30;
fin

reporte("Proceso finalizado");
'''

class RadarScriptIDE:
    def __init__(self, root):
        self.root=root
        self.root.title("RadarScript Compiler - IDE AcadÃ©mico")
        self.root.geometry("1320x800"); self.root.configure(bg=BG_MAIN)
        self.root.minsize(1040,640)
        self.archivo_actual=None; self.resultados={}
        self._obj_codigo=None; self._cuadruplos=[]
        self._build_ui(); self._bind_keys()

    def _build_ui(self):
        self.shell=tk.Frame(self.root,bg=BG_MAIN)
        self.shell.pack(fill='both',expand=True)
        self._sidebar(self.shell)
        self.content=tk.Frame(self.shell,bg=BG_MAIN)
        self.content.pack(side='left',fill='both',expand=True)
        self._header()
        self._main_area()
        self._statusbar()

    def _sidebar(self,parent):
        side=tk.Frame(parent,bg=BG_SIDEBAR,width=255,highlightthickness=1,highlightbackground=BORDER)
        side.pack(side='left',fill='y')
        side.pack_propagate(False)

        brand=tk.Frame(side,bg=BG_SIDEBAR,padx=22,pady=24)
        brand.pack(fill='x')
        tk.Label(brand,text="RS",font=("Segoe UI",18,"bold"),fg=FG_WHITE,bg=BG_BTN_COMP,
                 width=3,height=1).pack(anchor='w',pady=(0,14))
        tk.Label(brand,text="RADARSCRIPT",font=("Segoe UI",18,"bold"),fg=FG_WHITE,
                 bg=BG_SIDEBAR).pack(anchor='w')
        tk.Label(brand,text="Compilador acadÃ©mico",font=FONT_SUB,fg=FG_DIM,
                 bg=BG_SIDEBAR).pack(anchor='w',pady=(4,0))

        tk.Label(side,text="ACCIONES",font=("Segoe UI",8,"bold"),fg=FG_DIM,
                 bg=BG_SIDEBAR).pack(anchor='w',padx=22,pady=(20,8))
        actions=tk.Frame(side,bg=BG_SIDEBAR,padx=16)
        actions.pack(fill='x')
        self._btn(actions,"ðŸ“‚  Cargar .rdr",self._cargar,BG_BTN_LOAD,wide=True).pack(fill='x',pady=(0,10))
        self._btn(actions,"âš™  Compilar  [F5]",self._compilar,BG_BTN_COMP,wide=True).pack(fill='x',pady=(0,10))
        self._btn(actions,"â–¶  Ejecutar  [F6]",self._ejecutar,BG_BTN_RUN,wide=True).pack(fill='x',pady=(0,10))
        self._btn(actions,"ðŸ§¹  Limpiar",self._limpiar,BG_BTN_CLEAR,wide=True).pack(fill='x')

        state=tk.Frame(side,bg=BG_PANEL,highlightthickness=1,highlightbackground=BORDER,padx=14,pady=14)
        state.pack(side='bottom',fill='x',padx=16,pady=18)
        tk.Label(state,text="ESTADO",font=("Segoe UI",8,"bold"),fg=FG_DIM,bg=BG_PANEL).pack(anchor='w',pady=(0,12))
        self.lbl_side_archivo=self._state_row(state,"Archivo actual","sin cargar")
        self.lbl_side_tokens=self._state_row(state,"Tokens","--")
        self.lbl_side_errors=self._state_row(state,"Errores","--",last=True)

    def _state_row(self,parent,label,value,last=False):
        row=tk.Frame(parent,bg=BG_PANEL)
        row.pack(fill='x',pady=(0,0 if last else 10))
        tk.Label(row,text=label,font=FONT_SM,fg=FG_DIM,bg=BG_PANEL).pack(anchor='w')
        val=tk.Label(row,text=value,font=("Segoe UI",10,"bold"),fg=FG_MAIN,bg=BG_PANEL,anchor='w')
        val.pack(fill='x',pady=(2,0))
        return val

    def _header(self):
        header=tk.Frame(self.content,bg=BG_MAIN,padx=22)
        header.pack(fill='x',pady=(20,14))
        copy=tk.Frame(header,bg=BG_MAIN)
        copy.pack(side='left',fill='x',expand=True)
        tk.Label(copy,text="RadarScript IDE",font=FONT_TITLE,fg=FG_WHITE,bg=BG_MAIN).pack(anchor='w')
        tk.Label(copy,text="AnÃ¡lisis lÃ©xico, sintÃ¡ctico, semÃ¡ntico, intermedio, objeto y VM",
                 font=FONT_SUB,fg=FG_DIM,bg=BG_MAIN).pack(anchor='w',pady=(4,0))
        badge=tk.Frame(header,bg=BG_PANEL,highlightthickness=1,highlightbackground=BORDER,padx=13,pady=8)
        badge.pack(side='right')
        tk.Label(badge,text="Python + Tkinter",font=FONT_LBL,fg=FG_CYAN,bg=BG_PANEL).pack()
        self.lbl_header_archivo=tk.Label(header,text="Archivo: sin cargar",font=FONT_SM,fg=FG_DIM,bg=BG_MAIN)
        self.lbl_header_archivo.pack(side='right',padx=(0,14))

    def _main_area(self):
        cont=tk.Frame(self.content,bg=BG_MAIN)
        cont.pack(fill='both',expand=True,padx=22,pady=(0,18))
        split=tk.PanedWindow(cont,orient='horizontal',bg=BG_MAIN,bd=0,sashwidth=14,
                             sashrelief='flat',showhandle=False)
        split.pack(fill='both',expand=True)

        left_shadow=tk.Frame(split,bg=BG_SHADOW)
        split.add(left_shadow,minsize=500,stretch='always',width=720)
        left=tk.Frame(left_shadow,bg=BG_PANEL,highlightthickness=1,highlightbackground=BORDER)
        left.pack(fill='both',expand=True,padx=(0,4),pady=(0,4))
        hdr=tk.Frame(left,bg=BG_PANEL)
        hdr.pack(fill='x',padx=18,pady=(17,13))
        tk.Label(hdr,text="Editor de cÃ³digo fuente",font=("Segoe UI",12,"bold"),fg=FG_MAIN,bg=BG_PANEL).pack(side='left')
        tk.Label(hdr,text=".rdr",font=FONT_LBL,fg="#ffe66d",bg="#3a145c",
                 padx=10,pady=4).pack(side='left',padx=12)
        self.lbl_lineas=tk.Label(hdr,text="LÃ­neas: 1",font=FONT_SM,fg=FG_DIM,bg=BG_PANEL)
        self.lbl_lineas.pack(side='right')

        editor_card=tk.Frame(left,bg=BG_EDITOR,highlightthickness=1,highlightbackground=BORDER)
        editor_card.pack(fill='both',expand=True,padx=18,pady=(0,18))
        self.line_numbers=tk.Canvas(editor_card,width=56,bg=BG_GUTTER,bd=0,highlightthickness=0)
        self.line_numbers.grid(row=0,column=0,sticky='ns')
        tk.Frame(editor_card,bg=BORDER,width=1).grid(row=0,column=1,sticky='ns')
        self.editor=tk.Text(editor_card,font=FONT_LG,bg=BG_EDITOR,fg=FG_MAIN,
            insertbackground=FG_ACCENT,selectbackground=BG_TAB_ACT,selectforeground=FG_WHITE,
            wrap='none',relief='flat',bd=0,padx=18,pady=16,undo=True,
            yscrollcommand=self._on_editor_scroll)
        self.editor.grid(row=0,column=2,sticky='nsew')
        self._editor_scrollbar=tk.Scrollbar(editor_card,orient='vertical',command=self._scroll_editor,
                          bg=BG_PANEL,troughcolor=BG_EDITOR,relief='flat',bd=0)
        self._editor_scrollbar.grid(row=0,column=3,sticky='ns')
        xbar=tk.Scrollbar(editor_card,orient='horizontal',command=self.editor.xview,
                          bg=BG_PANEL,troughcolor=BG_EDITOR,relief='flat',bd=0)
        xbar.grid(row=1,column=2,sticky='ew')
        self.editor.config(xscrollcommand=xbar.set)
        editor_card.grid_rowconfigure(0,weight=1); editor_card.grid_columnconfigure(2,weight=1)
        self.editor.insert('1.0',EJEMPLO)
        self._highlight()
        self.editor.bind('<KeyRelease>',lambda e: self._update_editor_chrome())
        self.editor.bind('<Configure>',lambda e: self._draw_line_numbers())
        self.editor.bind('<MouseWheel>',lambda e: self.root.after_idle(self._draw_line_numbers))
        self.root.after_idle(self._update_editor_chrome)

        right_shadow=tk.Frame(split,bg=BG_SHADOW)
        split.add(right_shadow,minsize=430,stretch='always',width=500)
        right=tk.Frame(right_shadow,bg=BG_PANEL,highlightthickness=1,highlightbackground=BORDER)
        right.pack(fill='both',expand=True,padx=(0,4),pady=(0,4))
        hdr2=tk.Frame(right,bg=BG_PANEL)
        hdr2.pack(fill='x',padx=18,pady=(17,13))
        titles=tk.Frame(hdr2,bg=BG_PANEL)
        titles.pack(side='left')
        tk.Label(titles,text="Resultados de compilaciÃ³n",font=("Segoe UI",12,"bold"),
                 fg=FG_MAIN,bg=BG_PANEL).pack(anchor='w')
        tk.Label(titles,text="Fases del compilador",font=FONT_SUB,fg=FG_DIM,
                 bg=BG_PANEL).pack(anchor='w',pady=(3,0))

        self.fases=["LÃ©xico","SÃ­mbolos","Intermedio","Objeto","EjecuciÃ³n"]
        self.tab_btns={}
        tab_bar=tk.Frame(right,bg=BG_PANEL)
        tab_bar.pack(fill='x',padx=18,pady=(0,13))
        for f in self.fases:
            b=tk.Button(tab_bar,text=f,font=FONT_LBL,relief='flat',bd=0,padx=13,pady=8,
                cursor='hand2',command=lambda x=f: self._tab(x),activeforeground=FG_WHITE)
            b.pack(side='left',padx=(0,6)); self.tab_btns[f]=b
        results_card=tk.Frame(right,bg=BG_RESULTS,highlightthickness=1,highlightbackground=BORDER)
        results_card.pack(fill='both',expand=True,padx=18,pady=(0,18))
        self.resultado=scrolledtext.ScrolledText(results_card,font=FONT_MONO,bg=BG_RESULTS,fg=FG_MAIN,
            insertbackground=FG_ACCENT,selectbackground=BG_TAB_ACT,wrap='none',relief='flat',
            bd=0,padx=15,pady=14,state='disabled')
        self.resultado.pack(fill='both',expand=True)
        for tag,fg,fnt in [('error',FG_RED,FONT_MONO),('ok',FG_GREEN,("Consolas",11,"bold")),
            ('alerta',FG_YELLOW,("Consolas",12,"bold")),('titulo',FG_ACCENT,("Consolas",10,"bold")),
            ('cyan',FG_CYAN,FONT_MONO),('dim',FG_DIM,FONT_MONO)]:
            self.resultado.tag_config(tag,foreground=fg,font=fnt)
        self._tab("LÃ©xico")

    def _statusbar(self):
        bar=tk.Frame(self.content,bg=BG_STATUS,highlightthickness=1,highlightbackground=BORDER,pady=9)
        bar.pack(fill='x',side='bottom')
        status_box=self._status_segment(bar,"ESTADO",expand=True)
        self.lbl_status=tk.Label(status_box,text="Listo.",font=FONT_STATUS,fg=FG_MAIN,
                                 bg=BG_STATUS,anchor='w')
        self.lbl_status.pack(side='left',fill='x',expand=True,padx=(8,18))
        file_box=self._status_segment(bar,"ARCHIVO")
        self.lbl_archivo=tk.Label(file_box,text="sin cargar",font=FONT_STATUS,fg=FG_DIM,bg=BG_STATUS)
        self.lbl_archivo.pack(side='left',padx=(8,18))
        token_box=self._status_segment(bar,"TOKENS")
        self.lbl_tokens=tk.Label(token_box,text="--",font=FONT_STATUS,fg=FG_DIM,bg=BG_STATUS)
        self.lbl_tokens.pack(side='left',padx=(8,18))
        error_box=self._status_segment(bar,"ERRORES",last=True)
        self.lbl_errors=tk.Label(error_box,text="--",font=FONT_STATUS,fg=FG_DIM,bg=BG_STATUS)
        self.lbl_errors.pack(side='left',padx=(8,20))

    # Acciones

    def _cargar(self):
        ruta=filedialog.askopenfilename(title="Abrir programa RadarScript",
            filetypes=[("RadarScript","*.rdr"),("Texto","*.txt"),("Todos","*.*")])
        if not ruta: return
        self.archivo_actual=ruta
        nombre=os.path.basename(ruta)
        self.lbl_archivo.config(text=nombre,fg=FG_MAIN)
        self.lbl_side_archivo.config(text=nombre,fg=FG_MAIN)
        self.lbl_header_archivo.config(text=f"Archivo: {nombre}",fg=FG_MAIN)
        with open(ruta,'r',encoding='utf-8') as f: contenido=f.read()
        self.editor.delete('1.0','end'); self.editor.insert('1.0',contenido)
        self._update_editor_chrome()
        self._status(f"Archivo cargado: {nombre}")

    def _compilar(self):
        codigo=self.editor.get('1.0','end-1c').strip()
        if not codigo: messagebox.showwarning("RadarScript","El editor estÃ¡ vacÃ­o."); return
        self.resultados={}; self._obj_codigo=None
        base=self.archivo_actual.replace('.rdr','') if self.archivo_actual else "salida"
        err_total=[]

        # Fase 1 - LÃ©xico
        tokens, err_lex=tokenizar(codigo); err_total+=err_lex
        lex=[]
        if err_lex:
            lex.append(("âš  ERRORES LÃ‰XICOS:\n",'error'))
            for e in err_lex: lex.append((e+"\n",'error'))
            lex.append(("\n",None))
        lex.append(("TOKENS RECONOCIDOS:\n",'titulo'))
        lex.append(("-"*65+"\n",'dim'))
        lex.append((f"{'TIPO':<28}{'LEXEMA':<22}POSICIÃ“N\n",'titulo'))
        lex.append(("-"*65+"\n",'dim'))
        for t in tokens:
            lex.append((f"{t['tipo']:<28}{t['valor']:<22}lÃ­nea {t['linea']}, col {t['columna']}\n",None))
        self.resultados["LÃ©xico"]=lex
        with open(base+'.lex','w',encoding='utf-8') as f: f.write(''.join(l for l,_ in lex))

        # Fase 2 - SintÃ¡ctico
        p=Parser(tokens); p.parsear(); err_total+=p.errores

        # Fase 3 - SemÃ¡ntico
        s=AnalizadorSemantico(tokens); s.analizar(); err_total+=s.errores
        sym=[]
        for lst,tag in [(p.errores,'error'),(s.errores,'error')]:
            if lst:
                label="SINTÃCTICOS" if lst is p.errores else "SEMÃNTICOS"
                sym.append((f"âš  ERRORES {label}:\n",'error'))
                for e in lst: sym.append((e+"\n",'error'))
                sym.append(("\n",None))
        sym.append(("TABLA DE SÃMBOLOS:\n",'titulo'))
        sym.append(("-"*40+"\n",'dim'))
        sym.append((f"{'IDENTIFICADOR':<22}TIPO\n",'titulo'))
        sym.append(("-"*40+"\n",'dim'))
        for n,t in s.tabla_simbolos.items(): sym.append((f"{n:<22}{t}\n",None))
        self.resultados["SÃ­mbolos"]=sym
        with open(base+'.sym','w',encoding='utf-8') as f: f.write(''.join(l for l,_ in sym))

        # Fase 4 - Intermedio
        gi=GeneradorIntermedio(tokens); gi.generar()
        intl=[("CÃ“DIGO INTERMEDIO - CUÃDRUPLOS:\n",'titulo'),("-"*55+"\n",'dim'),
              (f"{'#':<5}{'OP':<18}{'ARG1':<14}{'ARG2':<10}RESULTADO\n",'titulo'),("-"*55+"\n",'dim')]
        for i,c in enumerate(gi.cuadruplos): intl.append((f"{i+1:<5}({c[0]}, {c[1]}, {c[2]}, {c[3]})\n",None))
        self.resultados["Intermedio"]=intl
        with open(base+'.int','w',encoding='utf-8') as f: f.write(gi.generar_int())

        # Fase 5 - Objeto
        gc=GeneradorCodigo(gi.cuadruplos); obj_txt=gc.generar()
        self._obj_codigo=obj_txt; self._cuadruplos=gi.cuadruplos
        objl=[("CÃ“DIGO OBJETO - PSEUDOENSAMBLADOR:\n",'titulo'),("-"*40+"\n",'dim')]
        for ln in obj_txt.split('\n'):
            tag=None
            if ln.endswith(':'): tag='cyan'
            elif any(ln.startswith(k) for k in ('HALT','ALERTA','REPORTE')): tag='titulo'
            elif any(ln.startswith(k) for k in ('JMP','JMPF')): tag='alerta'
            elif ln.startswith('MOV') or ln.startswith('STORE'): tag='ok'
            objl.append((ln+"\n",tag))
        self.resultados["Objeto"]=objl
        with open(base+'.obj','w',encoding='utf-8') as f: f.write(obj_txt)

        n=len(err_total)
        self.lbl_tokens.config(text=str(len(tokens)),fg=FG_MAIN)
        self.lbl_side_tokens.config(text=str(len(tokens)),fg=FG_MAIN)
        self.lbl_errors.config(text=str(n),fg=FG_GREEN if n==0 else FG_RED)
        self.lbl_side_errors.config(text=str(n),fg=FG_GREEN if n==0 else FG_RED)
        if n==0:
            self._status(f"CompilaciÃ³n exitosa - {len(s.tabla_simbolos)} variables, {len(gi.cuadruplos)} cuÃ¡druplos")
        else:
            self._status(f"CompilaciÃ³n finalizada con {n} error(es)")
        self._tab("LÃ©xico")

    def _ejecutar(self):
        if not self._obj_codigo:
            messagebox.showwarning("RadarScript","Primero compila el programa (F5)."); return
        vm=MaquinaVirtual(self._obj_codigo); vm.ejecutar()
        exl=[("SALIDA DE LA MÃQUINA VIRTUAL:\n",'titulo'),("="*45+"\n",'dim')]
        if vm.salida:
            for ln in vm.salida:
                if ln.startswith("ALERTA:"): exl.append(("â–² "+ln+"\n",'alerta'))
                elif ln.startswith("REPORTE:"): exl.append(("âœ” "+ln+"\n",'ok'))
                elif ln.startswith("ERROR"): exl.append((ln+"\n",'error'))
                else: exl.append((ln+"\n",None))
        else:
            exl.append(("(el programa no produjo salida)\n",'dim'))
        exl+=[("\n"+"="*45+"\n",'dim'),("EjecuciÃ³n finalizada.\n",'dim')]
        self.resultados["EjecuciÃ³n"]=exl
        self._tab("EjecuciÃ³n"); self._status("â–¶ EjecuciÃ³n completada")

    def _limpiar(self):
        self.editor.delete('1.0','end'); self.resultados={}
        self._obj_codigo=None; self.archivo_actual=None
        self.lbl_archivo.config(text="sin cargar",fg=FG_DIM)
        self.lbl_side_archivo.config(text="sin cargar",fg=FG_DIM)
        self.lbl_header_archivo.config(text="Archivo: sin cargar",fg=FG_DIM)
        self.lbl_tokens.config(text="--",fg=FG_DIM)
        self.lbl_side_tokens.config(text="--",fg=FG_DIM)
        self.lbl_errors.config(text="--",fg=FG_DIM)
        self.lbl_side_errors.config(text="--",fg=FG_DIM)
        self._update_editor_chrome(); self._tab("LÃ©xico"); self._status("Editor limpiado.")

    # UI helpers

    def _tab(self,fase):
        for n,b in self.tab_btns.items():
            color=TAB_COLORS[n]
            b.config(bg=color if n==fase else BG_TAB,
                     fg=FG_WHITE if n==fase else FG_DIM,
                     activebackground=color if n==fase else BG_HOVER)
        self.resultado.config(state='normal'); self.resultado.delete('1.0','end')
        data=self.resultados.get(fase)
        if data is None:
            self.resultado.insert('end',"\n  -- Compila primero para ver los resultados --\n",'dim')
        else:
            for txt,tag in data:
                if tag: self.resultado.insert('end',txt,tag)
                else:   self.resultado.insert('end',txt)
        self.resultado.config(state='disabled'); self.resultado.yview_moveto(0)

    def _btn(self,parent,texto,cmd,color,wide=False):
        btn=tk.Button(parent,text=texto,command=cmd,font=FONT_BTN,anchor='w' if wide else 'center',
            bg=color,fg=FG_WHITE,activebackground=color,activeforeground=FG_WHITE,
            relief='flat',bd=0,padx=18,pady=12,cursor='hand2')
        btn.bind('<Enter>',lambda e: btn.config(bg=self._lighten(color)))
        btn.bind('<Leave>',lambda e: btn.config(bg=color))
        return btn

    def _lighten(self,color):
        hover={BG_BTN_LOAD:"#33c7ff",BG_BTN_COMP:"#ff5ee8",
               BG_BTN_RUN:"#43ffd1",BG_BTN_CLEAR:"#ffba55"}
        return hover.get(color,BG_HOVER)

    def _status(self,msg): self.lbl_status.config(text=msg)

    def _status_segment(self,parent,title,expand=False,last=False):
        box=tk.Frame(parent,bg=BG_STATUS)
        box.pack(side='left',fill='x' if expand else 'y',expand=expand,padx=(16 if expand else 0,0))
        tk.Label(box,text=title,font=("Segoe UI",8,"bold"),fg=FG_DIM,bg=BG_STATUS).pack(side='left')
        if not last:
            tk.Frame(box,bg=BORDER,width=1,height=20).pack(side='right',padx=16)
        return box

    def _on_editor_scroll(self,first,last):
        self._editor_scrollbar.set(first,last)
        self._draw_line_numbers()

    def _scroll_editor(self,*args):
        self.editor.yview(*args)
        self._draw_line_numbers()

    def _draw_line_numbers(self):
        self.line_numbers.delete('all')
        index=self.editor.index('@0,0')
        while True:
            info=self.editor.dlineinfo(index)
            if info is None:
                break
            y=info[1]
            line=index.split('.')[0]
            self.line_numbers.create_text(42,y,anchor='ne',text=line,fill=FG_DIM,font=FONT_SM)
            index=self.editor.index(f"{index}+1line")

    def _update_editor_chrome(self):
        self._highlight()
        self._draw_line_numbers()
        total=self.editor.index('end-1c').split('.')[0]
        self.lbl_lineas.config(text=f"LÃ­neas: {total}")

    def _bind_keys(self):
        self.root.bind('<F5>',lambda e: self._compilar())
        self.root.bind('<F6>',lambda e: self._ejecutar())

    def _highlight(self):
        self.editor.tag_remove('kw','1.0','end')
        self.editor.tag_remove('str','1.0','end')
        self.editor.tag_remove('num','1.0','end')
        self.editor.tag_remove('com','1.0','end')
        self.editor.tag_config('kw', foreground="#ff66e5")
        self.editor.tag_config('str',foreground="#ff9fbe")
        self.editor.tag_config('num',foreground="#18f2b2")
        self.editor.tag_config('com',foreground="#7a6ca6",font=("Consolas",13,"italic"))
        txt=self.editor.get('1.0','end-1c')
        kws=r'\b(programa|si|entonces|fin|mientras|hacer|entero|decimal|cadena|booleano|verdadero|falso|alerta|reporte)\b'
        for pat,tag in [(kws,'kw'),(r'"[^"]*"','str'),(r'\b\d+(\.\d+)?\b','num'),(r'//[^\n]*','com')]:
            for m in re.finditer(pat,txt):
                s=self._pos(txt,m.start()); e=self._pos(txt,m.end())
                self.editor.tag_add(tag,s,e)

    def _pos(self,txt,off):
        l=txt[:off].count('\n')+1
        c=off-txt[:off].rfind('\n')-1
        return f"{l}.{c}"

if __name__=='__main__':
    root=tk.Tk()
    try: root.iconbitmap('icon.ico')
    except: pass
    RadarScriptIDE(root)
    root.mainloop()

