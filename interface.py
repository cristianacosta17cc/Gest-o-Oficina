"""Interface gráfica simples do Auto-Expert, construída com Tkinter."""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime

from main import carregar_dados, guardar_dados
from funcoes_oficina import (
    adicionar_veiculo, calcular_orcamento, atualizar_mao_obra,
    adicionar_peca_ao_veiculo, procurar_artigo, alterar_estado,
    concluir_veiculo, editar_dados_veiculo, gerar_numero_orcamento,
)


class AutoExpertApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Auto-Expert | Gestão de Oficina")
        self.geometry("1050x680")
        self.minsize(900, 600)
        self.configure(bg="#f1f4f8")
        self.dados = carregar_dados()
        self._estilo()
        self._construir()
        self.mostrar_inicio()

    def _estilo(self):
        estilo = ttk.Style(self)
        try:
            estilo.theme_use("clam")
        except tk.TclError:
            pass
        estilo.configure("Treeview", rowheight=32, font=("Arial", 10), background="white", fieldbackground="white")
        estilo.configure("Treeview.Heading", font=("Arial", 10, "bold"), background="#e8eef6", foreground="#172b4d", padding=9)
        estilo.map("Treeview", background=[("selected", "#d8f1f2")], foreground=[("selected", "#123047")])
        estilo.configure("TButton", font=("Arial", 10, "bold"), padding=(12, 9))
        estilo.map("TButton", background=[("active", "#d7eef0")], foreground=[("active", "#123047")])
        estilo.configure("TLabel", background="#f1f4f8", font=("Arial", 10))

    def _construir(self):
        topo = tk.Frame(self, bg="#142b49", height=82)
        topo.pack(fill="x")
        topo.pack_propagate(False)
        tk.Label(topo, text="⚙  AUTO-EXPERT", fg="white", bg="#142b49",
                 font=("Arial", 22, "bold")).pack(side="left", padx=26, pady=18)
        tk.Label(topo, text="GESTÃO INTELIGENTE DE OFICINA", fg="#9bdde0", bg="#142b49",
                 font=("Arial", 10, "bold")).pack(side="left", pady=27)
        tk.Label(topo, text="●  SISTEMA LOCAL", fg="#a7f3d0", bg="#142b49",
                 font=("Arial", 9, "bold")).pack(side="right", padx=25)

        corpo = tk.Frame(self, bg="#f1f4f8")
        corpo.pack(fill="both", expand=True)
        self.menu = tk.Frame(corpo, bg="#1b3555", width=230)
        self.menu.pack(side="left", fill="y")
        self.menu.pack_propagate(False)
        tk.Label(self.menu, text="MENU PRINCIPAL", bg="#1b3555", fg="#8fa9c5",
                 font=("Arial", 9, "bold")).pack(anchor="w", padx=22, pady=(25, 12))
        # No macOS, os botões nativos do Tk podem ignorar as cores definidas
        # e apresentar texto branco sobre fundo claro. Usamos cartões clicáveis
        # (Frame + Label) para garantir contraste em Mac e Windows.
        self.nav_buttons = {}
        opcoes = [
            ("⌂", "Início", self.mostrar_inicio),
            ("▣", "Veículos", self.mostrar_veiculos),
            ("◷", "Agenda", self.mostrar_agenda),
            ("▤", "Catálogo", self.mostrar_catalogo),
            ("€", "Orçamentos", self.mostrar_orcamentos),
            ("◴", "Histórico", self.mostrar_historico),
        ]
        for icone, texto, comando in opcoes:
            item = tk.Frame(self.menu, bg="#1b3555", cursor="hand2", height=52)
            item.pack(fill="x", padx=12, pady=4)
            item.pack_propagate(False)
            lbl = tk.Label(item, text=f"{icone}     {texto}", anchor="w",
                           bg="#1b3555", fg="#ffffff",
                           font=("Arial", 12, "bold"), padx=18, cursor="hand2")
            lbl.pack(fill="both", expand=True)
            self.nav_buttons[texto] = (item, lbl)
            for widget in (item, lbl):
                widget.bind("<Button-1>", lambda e, t=texto, c=comando: self._navegar(t, c))
                widget.bind("<Enter>", lambda e, t=texto: self._hover_nav(t, True))
                widget.bind("<Leave>", lambda e, t=texto: self._hover_nav(t, False))
        tk.Frame(self.menu, bg="#35516f", height=1).pack(fill="x", padx=18, pady=16)
        sair_box = tk.Frame(self.menu, bg="#087f8c", cursor="hand2", height=52)
        sair_box.pack(side="bottom", fill="x", padx=12, pady=12)
        sair_lbl = tk.Label(sair_box, text="⏻   Guardar e sair", bg="#087f8c",
                            fg="#ffffff", font=("Arial", 11, "bold"), cursor="hand2")
        sair_lbl.pack(fill="both", expand=True)
        for widget in (sair_box, sair_lbl):
            widget.bind("<Button-1>", lambda e: self.sair())
            widget.bind("<Enter>", lambda e: (sair_box.configure(bg="#0a96a5"), sair_lbl.configure(bg="#0a96a5")))
            widget.bind("<Leave>", lambda e: (sair_box.configure(bg="#087f8c"), sair_lbl.configure(bg="#087f8c")))
        self.area = tk.Frame(corpo, bg="#f1f4f8")
        self.area.pack(side="left", fill="both", expand=True, padx=28, pady=25)

    def _navegar(self, texto, comando):
        self._secao_ativa = texto
        for nome, (item, lbl) in self.nav_buttons.items():
            ativo = nome == texto
            cor = "#087f8c" if ativo else "#1b3555"
            item.configure(bg=cor)
            lbl.configure(bg=cor, fg="#ffffff")
        comando()

    def _hover_nav(self, texto, entrar):
        item, lbl = self.nav_buttons[texto]
        if getattr(self, "_secao_ativa", None) == texto:
            return
        cor = "#294967" if entrar else "#1b3555"
        item.configure(bg=cor)
        lbl.configure(bg=cor, fg="#ffffff")

    def limpar(self):
        for w in self.area.winfo_children():
            w.destroy()

    def titulo(self, texto, subtitulo=None):
        tk.Label(self.area, text=texto, bg="#f1f4f8", fg="#172b4d",
                 font=("Arial", 23, "bold")).pack(anchor="w", pady=(0, 5))
        if subtitulo:
            tk.Label(self.area, text=subtitulo, bg="#f1f4f8", fg="#64748b",
                     font=("Arial", 10)).pack(anchor="w", pady=(0, 18))

    def tabela(self, colunas, larguras=None):
        caixa = tk.Frame(self.area, bg="white")
        caixa.pack(fill="both", expand=True, pady=12)
        tree = ttk.Treeview(caixa, columns=colunas, show="headings")
        for i, col in enumerate(colunas):
            tree.heading(col, text=col)
            tree.column(col, width=(larguras[i] if larguras else 130), anchor="w")
        scroll = ttk.Scrollbar(caixa, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        return tree

    def guardar(self):
        guardar_dados(self.dados)

    def mostrar_inicio(self):
        self._navegar("Início", lambda: None) if hasattr(self, "nav_buttons") else None
        self.limpar()
        self.titulo("Painel principal", "Visão geral da atividade e indicadores da oficina")
        oficina = self.dados.get("oficina", {})
        agenda = self.dados.get("agenda", [])
        historico = self.dados.get("historico", [])
        catalogo = self.dados.get("catalogo_artigos", {})
        pendentes = len([a for a in agenda if a.get("estado") != "Realizada"])
        cards = tk.Frame(self.area, bg="#f1f4f8")
        cards.pack(fill="x", pady=(16, 18))
        dados = [("▣", len(oficina), "Veículos ativos", "#147d92"),
                 ("◷", pendentes, "Revisões agendadas", "#b7791f"),
                 ("✓", len(historico), "Reparações concluídas", "#21865b"),
                 ("▤", len(catalogo), "Artigos no catálogo", "#6754a5")]
        for icone, numero, texto, cor in dados:
            card = tk.Frame(cards, bg="white", padx=18, pady=15,
                            highlightbackground="#dce5ef", highlightthickness=1)
            card.pack(side="left", fill="both", expand=True, padx=(0, 12))
            tk.Label(card, text=icone, bg="#eaf4f6", fg=cor,
                     font=("Arial", 17, "bold"), padx=9, pady=5).pack(anchor="w")
            tk.Label(card, text=str(numero), bg="white", fg="#172b4d",
                     font=("Arial", 27, "bold")).pack(anchor="w", pady=(7, 0))
            tk.Label(card, text=texto, bg="white", fg="#64748b",
                     font=("Arial", 9, "bold")).pack(anchor="w", pady=(2, 0))

        linha = tk.Frame(self.area, bg="#f1f4f8")
        linha.pack(fill="both", expand=True, pady=(3, 0))
        graf1 = tk.Frame(linha, bg="white", highlightbackground="#dce5ef", highlightthickness=1)
        graf1.pack(side="left", fill="both", expand=True, padx=(0, 12))
        graf2 = tk.Frame(linha, bg="white", highlightbackground="#dce5ef", highlightthickness=1)
        graf2.pack(side="left", fill="both", expand=True)
        tk.Label(graf1, text="Estado das reparações", bg="white", fg="#172b4d",
                 font=("Arial", 13, "bold")).pack(anchor="w", padx=18, pady=(15, 2))
        tk.Label(graf1, text="Distribuição dos veículos atualmente na oficina", bg="white", fg="#64748b",
                 font=("Arial", 9)).pack(anchor="w", padx=18)
        self._grafico_estados(graf1, oficina)
        tk.Label(graf2, text="Peças mais utilizadas", bg="white", fg="#172b4d",
                 font=("Arial", 13, "bold")).pack(anchor="w", padx=18, pady=(15, 2))
        tk.Label(graf2, text="Com base nas reparações registadas", bg="white", fg="#64748b",
                 font=("Arial", 9)).pack(anchor="w", padx=18)
        self._grafico_pecas(graf2, oficina, historico)

        tk.Label(self.area, text="Acesso rápido", bg="#f1f4f8", fg="#172b4d",
                 font=("Arial", 13, "bold")).pack(anchor="w", pady=(17, 8))
        linha_botoes = tk.Frame(self.area, bg="#f1f4f8")
        linha_botoes.pack(anchor="w")
        for texto, cmd in [("＋  Registar veículo", self.registar_veiculo),
                           ("◷  Nova marcação", self.nova_marcacao),
                           ("€  Consultar orçamentos", self.mostrar_orcamentos)]:
            self._botao_rapido(linha_botoes, texto, cmd)

    def _botao_rapido(self, parent, texto, comando):
        """Botão gráfico com contraste consistente em macOS e Windows."""
        fundo = "#087f8c"
        fundo_hover = "#0a96a5"
        caixa = tk.Frame(parent, bg=fundo, cursor="hand2",
                         highlightthickness=0, height=46)
        caixa.pack(side="left", padx=(0, 12))
        caixa.pack_propagate(False)
        largura = 24 if "orçamentos" in texto.lower() else 20
        caixa.configure(width=largura * 9)
        rotulo = tk.Label(
            caixa, text=texto, bg=fundo, fg="#ffffff",
            font=("Arial", 10, "bold"), padx=15, cursor="hand2",
            anchor="center"
        )
        rotulo.pack(fill="both", expand=True)

        def entrar(_evento=None):
            caixa.configure(bg=fundo_hover)
            rotulo.configure(bg=fundo_hover)

        def sair(_evento=None):
            caixa.configure(bg=fundo)
            rotulo.configure(bg=fundo)

        for widget in (caixa, rotulo):
            widget.bind("<Button-1>", lambda _e: comando())
            widget.bind("<Enter>", entrar)
            widget.bind("<Leave>", sair)

    def _grafico_estados(self, parent, oficina):
        estados = {}
        for veiculo in oficina.values():
            estado = veiculo.get("estado", "Sem estado")
            estados[estado] = estados.get(estado, 0) + 1
        canvas = tk.Canvas(parent, height=175, bg="white", highlightthickness=0)
        canvas.pack(fill="x", padx=14, pady=8)
        if not estados:
            canvas.create_text(190, 75, text="Ainda não existem reparações ativas", fill="#94a3b8", font=("Arial", 10))
            return
        cores = ["#087f8c", "#e5a13a", "#6583b5", "#21865b"]
        maximo = max(estados.values()) or 1
        y = 16
        for i, (estado, valor) in enumerate(sorted(estados.items(), key=lambda x: -x[1])):
            canvas.create_text(8, y+8, text=estado[:23], anchor="w", fill="#475569", font=("Arial", 9))
            x0, x1 = 125, 365
            canvas.create_rectangle(x0, y, x1, y+17, fill="#edf1f5", outline="")
            canvas.create_rectangle(x0, y, x0+(x1-x0)*valor/maximo, y+17, fill=cores[i % len(cores)], outline="")
            canvas.create_text(382, y+8, text=str(valor), anchor="e", fill="#172b4d", font=("Arial", 9, "bold"))
            y += 37

    def _grafico_pecas(self, parent, oficina, historico):
        contagem = {}
        for veiculo in list(oficina.values()) + list(historico):
            for peca in veiculo.get("pecas", []):
                nome = peca.get("descricao") or peca.get("codigo", "Artigo")
                contagem[nome] = contagem.get(nome, 0) + float(peca.get("quantidade", 1) or 1)
        canvas = tk.Canvas(parent, height=175, bg="white", highlightthickness=0)
        canvas.pack(fill="x", padx=14, pady=8)
        if not contagem:
            canvas.create_text(190, 75, text="Ainda não existem peças associadas", fill="#94a3b8", font=("Arial", 10))
            return
        top = sorted(contagem.items(), key=lambda x: -x[1])[:4]
        maximo = max(v for _, v in top) or 1
        y = 12
        for nome, valor in top:
            canvas.create_text(8, y+8, text=nome[:20], anchor="w", fill="#475569", font=("Arial", 9))
            x0, x1 = 125, 365
            canvas.create_rectangle(x0, y, x1, y+17, fill="#edf1f5", outline="")
            canvas.create_rectangle(x0, y, x0+(x1-x0)*valor/maximo, y+17, fill="#168ca0", outline="")
            canvas.create_text(382, y+8, text=f"{valor:g}", anchor="e", fill="#172b4d", font=("Arial", 9, "bold"))
            y += 37

    def mostrar_veiculos(self):
        self._navegar("Veículos", lambda: None) if hasattr(self, "nav_buttons") else None
        self.limpar(); self.titulo("Veículos", "Veículos atualmente registados na oficina")
        barra = tk.Frame(self.area, bg="#f1f4f8"); barra.pack(fill="x")
        ttk.Button(barra, text="+ Registar veículo", command=self.registar_veiculo).pack(side="left")
        ttk.Button(barra, text="Adicionar peça", command=self.adicionar_peca).pack(side="left", padx=8)
        ttk.Button(barra, text="Mão de obra", command=self.definir_mao_obra).pack(side="left")
        ttk.Button(barra, text="Alterar estado", command=self.alterar_estado_ui).pack(side="left", padx=8)
        ttk.Button(barra, text="Concluir reparação", command=self.concluir_ui).pack(side="left")
        tree = self.tabela(("Matrícula", "Marca", "Modelo", "Cliente", "KM", "Estado", "Total (€)"), (110, 100, 120, 160, 80, 120, 100))
        for mat, v in self.dados.get("oficina", {}).items():
            total = calcular_orcamento(v.get("pecas", []), v.get("mao_obra_hora", 0), v.get("horas_trabalho", 0))[-1]
            tree.insert("", "end", iid=mat, values=(mat, v.get("marca", ""), v.get("modelo", ""), v.get("cliente", ""), v.get("km", ""), v.get("estado", ""), f"{total:.2f}"))
        tree.bind("<Double-1>", lambda e: self.detalhe_veiculo(tree))
        self._tree_veiculos = tree

    def registar_veiculo(self):
        campos = [("Matrícula (XX-XX-XX)", "matricula"), ("Marca", "marca"), ("Modelo", "modelo"), ("Versão", "versao"), ("Quilómetros", "km"), ("Nome do cliente", "cliente")]
        valores = self.formulario("Registar veículo", campos)
        if not valores: return
        mat, marca, modelo, versao, km, cliente = valores
        mat = mat.strip().upper()
        try:
            if not (len(mat) == 8 and mat[2] == "-" and mat[5] == "-"):
                raise ValueError("A matrícula deve ter o formato XX-XX-XX.")
            km = int(km)
            if km < 0: raise ValueError("Os quilómetros não podem ser negativos.")
            if not all(x.strip() for x in (marca, modelo, cliente)):
                raise ValueError("Preencha os campos obrigatórios.")
            if not adicionar_veiculo(self.dados["oficina"], mat, marca.strip(), modelo.strip(), versao.strip(), km, cliente.strip()):
                raise ValueError("Já existe um veículo com essa matrícula.")
            self.guardar(); self.mostrar_veiculos(); messagebox.showinfo("Auto-Expert", "Veículo registado com sucesso.")
        except ValueError as exc: messagebox.showerror("Dados inválidos", str(exc))

    def formulario(self, titulo, campos):
        win = tk.Toplevel(self); win.title(titulo); win.resizable(False, False); win.transient(self); win.grab_set()
        entradas = []
        for i, (rotulo, _) in enumerate(campos):
            tk.Label(win, text=rotulo).grid(row=i, column=0, padx=12, pady=7, sticky="e")
            ent = ttk.Entry(win, width=34); ent.grid(row=i, column=1, padx=12, pady=7); entradas.append(ent)
        resultado = []
        def aceitar():
            resultado.extend(e.get() for e in entradas); win.destroy()
        ttk.Button(win, text="Guardar", command=aceitar).grid(row=len(campos), column=0, columnspan=2, pady=12)
        self.wait_window(win)
        return resultado if resultado else None

    def selecionada(self):
        tree = getattr(self, "_tree_veiculos", None)
        sel = tree.selection() if tree else ()
        if not sel:
            messagebox.showwarning("Selecionar veículo", "Selecione primeiro um veículo na tabela."); return None
        return sel[0]

    def adicionar_peca(self):
        mat = self.selecionada()
        if not mat: return
        valores = self.formulario("Adicionar peça", [("Código do artigo", "codigo"), ("Quantidade", "quantidade"), ("Desconto (%)", "desconto")])
        if not valores: return
        codigo, quantidade, desconto = valores
        artigo = procurar_artigo(self.dados.get("catalogo_artigos", {}), codigo.strip())
        if not artigo:
            messagebox.showerror("Artigo não encontrado", "O código não existe no catálogo. Adicione-o primeiro no separador Catálogo."); return
        try:
            quantidade = float(quantidade); desconto = float(desconto)
            if quantidade <= 0 or not 0 <= desconto <= 100: raise ValueError("Quantidade deve ser positiva e desconto entre 0 e 100%.")
            adicionar_peca_ao_veiculo(self.dados["oficina"], mat, codigo.strip(), artigo["descricao"], quantidade, artigo["preco_unitario"], desconto)
            self.guardar(); self.mostrar_veiculos(); messagebox.showinfo("Auto-Expert", "Peça adicionada.")
        except ValueError as exc: messagebox.showerror("Dados inválidos", str(exc))

    def definir_mao_obra(self):
        mat = self.selecionada()
        if not mat: return
        valores = self.formulario("Mão de obra", [("Valor por hora (€)", "valor"), ("Horas de trabalho", "horas")])
        if not valores: return
        try:
            valor, horas = map(float, valores)
            if valor < 0 or horas < 0: raise ValueError("Os valores não podem ser negativos.")
            atualizar_mao_obra(self.dados["oficina"], mat, valor, horas); self.guardar(); self.mostrar_veiculos()
        except ValueError as exc: messagebox.showerror("Dados inválidos", str(exc))

    def alterar_estado_ui(self):
        mat = self.selecionada()
        if not mat: return
        estado = simpledialog.askstring("Estado da reparação", "Novo estado (A aguardar / Em reparação / Concluído):", parent=self)
        if estado:
            alterar_estado(self.dados["oficina"], mat, estado.strip()); self.guardar(); self.mostrar_veiculos()

    def concluir_ui(self):
        mat = self.selecionada()
        if not mat: return
        if messagebox.askyesno("Concluir reparação", f"Pretende arquivar a reparação de {mat}?"):
            concluir_veiculo(self.dados["oficina"], self.dados.setdefault("historico", []), mat); self.guardar(); self.mostrar_veiculos()

    def detalhe_veiculo(self, tree):
        mat = tree.focus(); v = self.dados["oficina"].get(mat)
        if not v: return
        total = calcular_orcamento(v.get("pecas", []), v.get("mao_obra_hora", 0), v.get("horas_trabalho", 0))
        messagebox.showinfo("Detalhes e orçamento", f"{mat} — {v.get('marca','')} {v.get('modelo','')}\nCliente: {v.get('cliente','')}\nPeças: {total[0]:.2f} €\nDescontos: {total[1]:.2f} €\nMão de obra: {total[2]:.2f} €\nSubtotal: {total[3]:.2f} €\nIVA: {total[4]:.2f} €\nTOTAL: {total[5]:.2f} €")

    def mostrar_agenda(self):
        self._navegar("Agenda", lambda: None) if hasattr(self, "nav_buttons") else None
        self.limpar(); self.titulo("Agenda de revisões", "Marcações ordenadas por data")
        barra = tk.Frame(self.area, bg="#f1f4f8"); barra.pack(fill="x")
        ttk.Button(barra, text="+ Nova marcação", command=self.nova_marcacao).pack(side="left")
        ttk.Button(barra, text="Marcar como realizada", command=self.marcar_realizada).pack(side="left", padx=8)
        ttk.Button(barra, text="Eliminar marcação", command=self.eliminar_marcacao).pack(side="left")
        tree = self.tabela(("Data", "Matrícula", "Nota", "Estado"), (110, 120, 400, 130))
        marcacoes = sorted(enumerate(self.dados.setdefault("agenda", [])), key=lambda x: (x[1].get("data", ""), x[1].get("matricula", "")))
        for idx, item in marcacoes:
            try: data = datetime.strptime(item.get("data", ""), "%Y-%m-%d").strftime("%d/%m/%Y")
            except ValueError: data = item.get("data", "")
            tree.insert("", "end", iid=str(idx), values=(data, item.get("matricula", ""), item.get("nota", ""), item.get("estado", "Agendada")))
        self._tree_agenda = tree

    def nova_marcacao(self):
        valores = self.formulario("Nova marcação", [("Data (DD/MM/AAAA)", "data"), ("Matrícula", "matricula"), ("O que é necessário fazer?", "nota")])
        if not valores: return
        data, mat, nota = valores
        try:
            data_iso = datetime.strptime(data, "%d/%m/%Y").date().isoformat()
            if not mat.strip() or not nota.strip(): raise ValueError("Preencha a matrícula e a nota.")
            self.dados.setdefault("agenda", []).append({"data": data_iso, "matricula": mat.strip().upper(), "nota": nota.strip(), "estado": "Agendada", "criada_em": datetime.now().isoformat(timespec="minutes")})
            self.guardar(); self.mostrar_agenda()
        except ValueError as exc: messagebox.showerror("Dados inválidos", str(exc))

    def _indice_agenda(self):
        tree = getattr(self, "_tree_agenda", None); sel = tree.selection() if tree else ()
        if not sel: messagebox.showwarning("Agenda", "Selecione uma marcação."); return None
        return int(sel[0])

    def marcar_realizada(self):
        idx = self._indice_agenda()
        if idx is not None:
            self.dados["agenda"][idx]["estado"] = "Realizada"; self.guardar(); self.mostrar_agenda()

    def eliminar_marcacao(self):
        idx = self._indice_agenda()
        if idx is not None and messagebox.askyesno("Agenda", "Eliminar a marcação selecionada?"):
            self.dados["agenda"].pop(idx); self.guardar(); self.mostrar_agenda()

    def mostrar_catalogo(self):
        self._navegar("Catálogo", lambda: None) if hasattr(self, "nav_buttons") else None
        self.limpar(); self.titulo("Catálogo de peças e serviços", "Artigos disponíveis para associar às reparações")
        ttk.Button(self.area, text="+ Adicionar artigo", command=self.novo_artigo).pack(anchor="w")
        tree = self.tabela(("Código", "Descrição", "Preço unitário (€)"), (150, 400, 160))
        for cod, art in self.dados.get("catalogo_artigos", {}).items():
            tree.insert("", "end", values=(cod, art.get("descricao", ""), f"{art.get('preco_unitario', 0):.2f}"))

    def novo_artigo(self):
        valores = self.formulario("Novo artigo", [("Código", "codigo"), ("Descrição", "descricao"), ("Preço unitário (€)", "preco")])
        if not valores: return
        cod, desc, preco = valores
        try:
            preco = float(preco)
            if not cod.strip() or not desc.strip() or preco < 0: raise ValueError("Preencha os campos e indique um preço válido.")
            catalogo = self.dados.setdefault("catalogo_artigos", {})
            if cod.strip() in catalogo: raise ValueError("Esse código já existe.")
            catalogo[cod.strip()] = {"descricao": desc.strip(), "preco_unitario": preco}
            self.guardar(); self.mostrar_catalogo()
        except ValueError as exc: messagebox.showerror("Dados inválidos", str(exc))

    def mostrar_orcamentos(self):
        self._navegar("Orçamentos", lambda: None) if hasattr(self, "nav_buttons") else None
        self.limpar(); self.titulo("Orçamentos", "Resumo dos valores calculados para cada veículo ativo")
        tree = self.tabela(("Matrícula", "Cliente", "Peças (€)", "Mão de obra (€)", "IVA (€)", "Total (€)"), (110, 180, 110, 130, 100, 110))
        for mat, v in self.dados.get("oficina", {}).items():
            vals = calcular_orcamento(v.get("pecas", []), v.get("mao_obra_hora", 0), v.get("horas_trabalho", 0))
            tree.insert("", "end", values=(mat, v.get("cliente", ""), f"{vals[0]:.2f}", f"{vals[2]:.2f}", f"{vals[4]:.2f}", f"{vals[5]:.2f}"))
        ttk.Button(self.area, text="Atualizar", command=self.mostrar_orcamentos).pack(anchor="w")

    def mostrar_historico(self):
        self._navegar("Histórico", lambda: None) if hasattr(self, "nav_buttons") else None
        self.limpar(); self.titulo("Histórico", "Reparações concluídas e arquivadas")
        tree = self.tabela(("Matrícula", "Marca", "Modelo", "Cliente", "Estado"), (120, 120, 140, 180, 130))
        for v in self.dados.get("historico", []):
            tree.insert("", "end", values=(v.get("matricula", ""), v.get("marca", ""), v.get("modelo", ""), v.get("cliente", ""), v.get("estado", "Concluído")))

    def sair(self):
        self.guardar(); self.destroy()


if __name__ == "__main__":
    app = AutoExpertApp()
    app.mainloop()
