import tkinter as tk
from tkinter import messagebox

import ttkbootstrap as ttk
from ttkbootstrap.constants import *

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from model.db import Database
from controller.usuario_controller import UsuarioController
from controller.cliente_controller import ClienteController
from controller.funcionario_controller import FuncionarioController
from controller.marca_controller import MarcaController
from controller.categoria_controller import CategoriaController
from controller.veiculo_controller import VeiculoController
from controller.venda_controller import VendaController
from controller.financeiro_controller import FinanceiroController
from controller.item_venda_controller import ItemVendaController
from controller.report_controller import ReportController
from controller.backup_controller import BackupController


class AppView(ttk.Window):
    """Janela principal. Ela inicia com login e depois carrega o dashboard."""

    def __init__(self):
        super().__init__(themename="superhero")
        self.title("Sistema MVC - Gestão e Vendas de Veículos")
        self.geometry("1280x760")
        self.minsize(1100, 680)

        self.usuario_logado = None
        self.controllers = {
            "usuarios": UsuarioController(),
            "clientes": ClienteController(),
            "funcionarios": FuncionarioController(),
            "marcas": MarcaController(),
            "categorias": CategoriaController(),
            "veiculos": VeiculoController(),
            "vendas": VendaController(),
            "financeiro": FinanceiroController(),
            "itens": ItemVendaController(),
            "relatorios": ReportController(),
            "backup": BackupController(),
        }
        self.main_area = None
        self.show_login()

    def clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()

    def show_login(self):
        self.clear_window()
        frame = ttk.Frame(self, padding=30)
        frame.pack(expand=True)

        card = ttk.Labelframe(frame, text="Acesso ao Sistema", padding=25, bootstyle="primary")
        card.pack()

        ttk.Label(card, text="Gestão de Veículos", font=("Segoe UI", 22, "bold")).grid(row=0, column=0, columnspan=2, pady=(0, 20))
        ttk.Label(card, text="Usuário").grid(row=1, column=0, sticky="w", pady=5)
        self.login_usuario = ttk.Entry(card, width=35)
        self.login_usuario.grid(row=1, column=1, pady=5)
        ttk.Label(card, text="Senha").grid(row=2, column=0, sticky="w", pady=5)
        self.login_senha = ttk.Entry(card, width=35, show="*")
        self.login_senha.grid(row=2, column=1, pady=5)

        ttk.Button(card, text="Entrar", bootstyle="success", command=self.do_login).grid(row=3, column=0, columnspan=2, sticky="ew", pady=15)
        ok, msg = Database.test_connection()
        style = "success" if ok else "danger"
        ttk.Label(card, text=msg, bootstyle=style, wraplength=420).grid(row=4, column=0, columnspan=2)
        ttk.Label(card, text="Usuário inicial: admin | Senha: admin123", bootstyle="secondary").grid(row=5, column=0, columnspan=2, pady=(15, 0))

    def do_login(self):
        ok, result = self.controllers["usuarios"].autenticar(self.login_usuario.get().strip(), self.login_senha.get().strip())
        if not ok:
            messagebox.showerror("Erro de login", result)
            return
        self.usuario_logado = result
        self.build_layout()

    def build_layout(self):
        self.clear_window()
        sidebar = ttk.Frame(self, width=220, padding=10, bootstyle="dark")
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        ttk.Label(sidebar, text="Power Auto Center", font=("Segoe UI", 15, "bold"), bootstyle="inverse-dark").pack(pady=(5, 20))
        ttk.Label(sidebar, text=f"Usuário: {self.usuario_logado['nome']}", bootstyle="inverse-dark", wraplength=180).pack(pady=(0, 5))
        ttk.Label(sidebar, text=f"Perfil: {self.usuario_logado['perfil']}", bootstyle="inverse-dark").pack(pady=(0, 20))

        buttons = [
            ("Dashboard", self.show_dashboard),
            ("Clientes", self.show_clientes),
            ("Funcionários", self.show_funcionarios),
            ("Usuários", self.show_usuarios),
            ("Marcas", self.show_marcas),
            ("Categorias", self.show_categorias),
            ("Veículos", self.show_veiculos),
            ("Vendas", self.show_vendas),
            ("Financeiro", self.show_financeiro),
            ("Relatórios", self.show_relatorios),
            ("Backup", self.do_backup),
            ("Sair", self.show_login),
        ]
        for text, command in buttons:
            ttk.Button(sidebar, text=text, command=command, bootstyle="secondary", width=20).pack(pady=3)

        self.main_area = ttk.Frame(self, padding=15)
        self.main_area.pack(side="left", fill="both", expand=True)
        self.show_dashboard()

    def clear_main(self):
        for widget in self.main_area.winfo_children():
            widget.destroy()

    def show_dashboard(self):
        self.clear_main()
        ttk.Label(self.main_area, text="Dashboard", font=("Segoe UI", 22, "bold")).pack(anchor="w", pady=(0, 10))

        cards = ttk.Frame(self.main_area)
        cards.pack(fill="x", pady=5)

        indicators = []
        for label, key in [("Clientes", "clientes"), ("Funcionários", "funcionarios"), ("Veículos", "veiculos")]:
            ok, value = self.controllers[key].contar()
            indicators.append((label, value if ok else 0))
        ok, total_vendido = self.controllers["vendas"].total_vendido()
        indicators.append(("Total vendido", f"R$ {float(total_vendido if ok else 0):,.2f}"))
        ok, saldo = self.controllers["financeiro"].saldo()
        indicators.append(("Saldo financeiro", f"R$ {float(saldo.get('saldo', 0) if ok else 0):,.2f}"))

        for i, (title, value) in enumerate(indicators):
            card = ttk.Labelframe(cards, text=title, padding=12, bootstyle="info")
            card.grid(row=0, column=i, padx=5, sticky="nsew")
            ttk.Label(card, text=str(value), font=("Segoe UI", 16, "bold")).pack()
            cards.columnconfigure(i, weight=1)

        charts = ttk.Frame(self.main_area)
        charts.pack(fill="both", expand=True, pady=10)
        self._plot_bar(charts)
        self._plot_pie(charts)
        self._plot_line(charts)

    def _embed_chart(self, parent, fig, row, col, title):
        frame = ttk.Labelframe(parent, text=title, padding=5, bootstyle="secondary")
        frame.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
        canvas = FigureCanvasTkAgg(fig, master=frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        parent.columnconfigure(col, weight=1)
        parent.rowconfigure(row, weight=1)

    def _plot_bar(self, parent):
        ok, rows = self.controllers["vendas"].veiculos_mais_vendidos()
        fig = Figure(figsize=(4, 3), dpi=90)
        ax = fig.add_subplot(111)
        if ok and rows:
            ax.bar([r["veiculo"] for r in rows], [float(r["quantidade"] or 0) for r in rows])
            ax.tick_params(axis="x", labelrotation=45)
        else:
            ax.text(0.5, 0.5, "Sem dados", ha="center")
        ax.set_title("Veículos mais vendidos")
        fig.tight_layout()
        self._embed_chart(parent, fig, 0, 0, "Gráfico de Barras")

    def _plot_pie(self, parent):
        ok, rows = self.controllers["vendas"].vendas_por_pagamento()
        fig = Figure(figsize=(4, 3), dpi=90)
        ax = fig.add_subplot(111)
        if ok and rows:
            ax.pie([float(r["total"] or 0) for r in rows], labels=[r["forma_pagamento"] for r in rows], autopct="%1.0f%%")
        else:
            ax.text(0.5, 0.5, "Sem dados", ha="center")
        ax.set_title("Vendas por pagamento")
        fig.tight_layout()
        self._embed_chart(parent, fig, 0, 1, "Gráfico de Pizza")

    def _plot_line(self, parent):
        ok, rows = self.controllers["vendas"].vendas_por_mes()
        fig = Figure(figsize=(4, 3), dpi=90)
        ax = fig.add_subplot(111)
        if ok and rows:
            ax.plot([r["mes"] for r in rows], [float(r["total"] or 0) for r in rows], marker="o")
            ax.tick_params(axis="x", labelrotation=45)
        else:
            ax.text(0.5, 0.5, "Sem dados", ha="center")
        ax.set_title("Vendas por mês")
        fig.tight_layout()
        self._embed_chart(parent, fig, 1, 0, "Gráfico de Linha")

    def show_clientes(self):
        self.clear_main()
        frame = GenericCrudFrame(
            self.main_area,
            title="Clientes",
            controller=self.controllers["clientes"],
            fields=[("nome", "Nome"), ("cpf", "CPF"), ("telefone", "Telefone"), ("email", "E-mail"), ("endereco", "Endereço")],
            columns=["id", "nome", "cpf", "telefone", "email", "endereco"],
            search_field="nome",
        )
        frame.pack(fill="both", expand=True)

    def show_funcionarios(self):
        self.clear_main()
        frame = GenericCrudFrame(
            self.main_area,
            title="Funcionários",
            controller=self.controllers["funcionarios"],
            fields=[("nome", "Nome"), ("cargo", "Cargo"), ("cpf", "CPF"), ("telefone", "Telefone"), ("email", "E-mail"), ("comissao_percentual", "Comissão %"), ("ativo", "Ativo 1/0")],
            columns=["id", "nome", "cargo", "cpf", "telefone", "email", "comissao_percentual", "ativo"],
            search_field="nome",
        )
        frame.pack(fill="both", expand=True)

    def show_usuarios(self):
        self.clear_main()
        frame = UsuarioFrame(self.main_area, self.controllers["usuarios"])
        frame.pack(fill="both", expand=True)

    def show_marcas(self):
        self.clear_main()
        frame = GenericCrudFrame(
            self.main_area,
            title="Marcas",
            controller=self.controllers["marcas"],
            fields=[("nome", "Nome"), ("origem", "Origem"), ("ativo", "Ativo 1/0")],
            columns=["id", "nome", "origem", "ativo"],
            search_field="nome",
        )
        frame.pack(fill="both", expand=True)

    def show_categorias(self):
        self.clear_main()
        frame = GenericCrudFrame(
            self.main_area,
            title="Categorias",
            controller=self.controllers["categorias"],
            fields=[("nome", "Nome"), ("descricao", "Descrição"), ("ativo", "Ativo 1/0")],
            columns=["id", "nome", "descricao", "ativo"],
            search_field="nome",
        )
        frame.pack(fill="both", expand=True)

    def show_veiculos(self):
        self.clear_main()
        frame = VeiculoFrame(
            self.main_area,
            self.controllers["veiculos"],
            self.controllers["marcas"],
            self.controllers["categorias"],
        )
        frame.pack(fill="both", expand=True)

    def show_vendas(self):
        self.clear_main()
        frame = VendaFrame(
            self.main_area,
            self.controllers,
            self.usuario_logado,
        )
        frame.pack(fill="both", expand=True)

    def show_financeiro(self):
        self.clear_main()
        frame = FinanceiroFrame(self.main_area, self.controllers["financeiro"])
        frame.pack(fill="both", expand=True)

    def show_relatorios(self):
        self.clear_main()
        frame = RelatorioFrame(self.main_area, self.controllers)
        frame.pack(fill="both", expand=True)

    def do_backup(self):
        ok, result = self.controllers["backup"].criar_backup()
        if ok:
            messagebox.showinfo("Backup", f"Backup criado com sucesso:\n{result}")
        else:
            messagebox.showerror("Backup", result)


class GenericCrudFrame(ttk.Frame):
    """Tela CRUD reaproveitável para entidades simples."""

    def __init__(self, parent, title, controller, fields, columns, search_field="nome"):
        super().__init__(parent)
        self.controller = controller
        self.fields = fields
        self.columns = columns
        self.search_field = search_field
        self.selected_id = None
        self.vars = {}
        self.title = title
        self.build()
        self.refresh()

    def build(self):
        ttk.Label(self, text=self.title, font=("Segoe UI", 20, "bold")).pack(anchor="w", pady=(0, 10))
        form = ttk.Labelframe(self, text="Formulário", padding=10, bootstyle="primary")
        form.pack(fill="x")
        for i, (name, label) in enumerate(self.fields):
            ttk.Label(form, text=label).grid(row=i // 4, column=(i % 4) * 2, sticky="w", padx=5, pady=4)
            var = tk.StringVar(value="1" if name == "ativo" else "")
            entry = ttk.Entry(form, textvariable=var, width=25)
            entry.grid(row=i // 4, column=(i % 4) * 2 + 1, sticky="ew", padx=5, pady=4)
            self.vars[name] = var

        buttons = ttk.Frame(self)
        buttons.pack(fill="x", pady=8)
        ttk.Button(buttons, text="Salvar", bootstyle="success", command=self.save).pack(side="left", padx=3)
        ttk.Button(buttons, text="Atualizar", bootstyle="warning", command=self.update).pack(side="left", padx=3)
        ttk.Button(buttons, text="Excluir", bootstyle="danger", command=self.delete).pack(side="left", padx=3)
        ttk.Button(buttons, text="Limpar", bootstyle="secondary", command=self.clear).pack(side="left", padx=3)

        ttk.Label(buttons, text="Buscar").pack(side="left", padx=(20, 4))
        self.search_var = tk.StringVar()
        ttk.Entry(buttons, textvariable=self.search_var, width=25).pack(side="left", padx=3)
        ttk.Button(buttons, text="Pesquisar", command=self.search).pack(side="left", padx=3)
        ttk.Button(buttons, text="Recarregar", command=self.refresh).pack(side="left", padx=3)

        table_frame = ttk.Labelframe(self, text="Dados", padding=5, bootstyle="secondary")
        table_frame.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(table_frame, columns=self.columns, show="headings", height=15)
        for col in self.columns:
            self.tree.heading(col, text=col.upper())
            self.tree.column(col, width=120, anchor="w")
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    def get_data(self):
        return {name: var.get().strip() for name, var in self.vars.items()}

    def save(self):
        ok, result = self.controller.criar(self.get_data())
        if ok:
            messagebox.showinfo("Sucesso", "Registro salvo com sucesso.")
            self.clear()
            self.refresh()
        else:
            messagebox.showerror("Erro", result)

    def update(self):
        ok, result = self.controller.atualizar(self.selected_id, self.get_data())
        if ok:
            messagebox.showinfo("Sucesso", result)
            self.clear()
            self.refresh()
        else:
            messagebox.showerror("Erro", result)

    def delete(self):
        if not self.selected_id:
            messagebox.showwarning("Atenção", "Selecione um registro.")
            return
        if not messagebox.askyesno("Confirmar", "Deseja excluir o registro selecionado?"):
            return
        ok, result = self.controller.excluir(self.selected_id)
        if ok:
            messagebox.showinfo("Sucesso", result)
            self.clear()
            self.refresh()
        else:
            messagebox.showerror("Erro", result)

    def clear(self):
        self.selected_id = None
        for name, var in self.vars.items():
            var.set("1" if name == "ativo" else "")
        self.tree.selection_remove(self.tree.selection())

    def refresh(self):
        ok, rows = self.controller.listar()
        if not ok:
            messagebox.showerror("Erro", rows)
            return
        self.fill_table(rows)

    def search(self):
        termo = self.search_var.get().strip()
        if not termo:
            self.refresh()
            return
        ok, rows = self.controller.pesquisar(self.search_field, termo)
        if ok:
            self.fill_table(rows)
        else:
            messagebox.showerror("Erro", rows)

    def fill_table(self, rows):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in rows:
            values = [row.get(col, "") for col in self.columns]
            self.tree.insert("", tk.END, values=values)

    def on_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")
        row = dict(zip(self.columns, values))
        self.selected_id = row.get("id")
        for name, var in self.vars.items():
            var.set(row.get(name, ""))


class UsuarioFrame(GenericCrudFrame):
    def __init__(self, parent, controller):
        super().__init__(
            parent,
            title="Usuários e Perfis",
            controller=controller,
            fields=[("nome", "Nome"), ("usuario", "Login"), ("senha", "Senha"), ("perfil", "Perfil"), ("ativo", "Ativo 1/0")],
            columns=["id", "nome", "usuario", "perfil", "ativo", "criado_em"],
            search_field="usuario",
        )


class VeiculoFrame(ttk.Frame):
    def __init__(self, parent, veiculo_controller, marca_controller, categoria_controller):
        super().__init__(parent)
        self.veiculo_controller = veiculo_controller
        self.marca_controller = marca_controller
        self.categoria_controller = categoria_controller
        self.selected_id = None
        self.vars = {name: tk.StringVar() for name in [
            "marca_id", "categoria_id", "modelo", "ano", "placa", "cor", "codigo_fipe", "preco_compra", "preco_venda", "estoque", "status"
        ]}
        self.marca_map = {}
        self.categoria_map = {}
        self.columns = ["id", "marca", "categoria", "modelo", "ano", "placa", "cor", "codigo_fipe", "preco_compra", "preco_venda", "estoque", "status"]
        self.build()
        self.refresh_combos()
        self.refresh()

    def build(self):
        ttk.Label(self, text="Veículos", font=("Segoe UI", 20, "bold")).pack(anchor="w", pady=(0, 10))
        form = ttk.Labelframe(self, text="Cadastro do veículo", padding=10, bootstyle="primary")
        form.pack(fill="x")

        ttk.Label(form, text="Marca").grid(row=0, column=0, sticky="w", padx=5, pady=4)
        self.combo_marca = ttk.Combobox(form, textvariable=self.vars["marca_id"], width=23, state="readonly")
        self.combo_marca.grid(row=0, column=1, padx=5, pady=4)
        ttk.Label(form, text="Categoria").grid(row=0, column=2, sticky="w", padx=5, pady=4)
        self.combo_categoria = ttk.Combobox(form, textvariable=self.vars["categoria_id"], width=23, state="readonly")
        self.combo_categoria.grid(row=0, column=3, padx=5, pady=4)

        field_layout = [
            ("modelo", "Modelo"), ("ano", "Ano"), ("placa", "Placa"), ("cor", "Cor"),
            ("codigo_fipe", "Código FIPE"), ("preco_compra", "Preço compra"), ("preco_venda", "Preço venda"), ("estoque", "Estoque")
        ]
        for idx, (name, label) in enumerate(field_layout, start=2):
            row = idx // 4
            col = (idx % 4) * 2
            ttk.Label(form, text=label).grid(row=row, column=col, sticky="w", padx=5, pady=4)
            ttk.Entry(form, textvariable=self.vars[name], width=25).grid(row=row, column=col + 1, padx=5, pady=4)

        ttk.Label(form, text="Status").grid(row=3, column=0, sticky="w", padx=5, pady=4)
        self.combo_status = ttk.Combobox(form, textvariable=self.vars["status"], values=["DISPONIVEL", "VENDIDO", "INATIVO"], state="readonly", width=23)
        self.combo_status.grid(row=3, column=1, padx=5, pady=4)
        self.vars["status"].set("DISPONIVEL")

        buttons = ttk.Frame(self)
        buttons.pack(fill="x", pady=8)
        ttk.Button(buttons, text="Salvar", bootstyle="success", command=self.save).pack(side="left", padx=3)
        ttk.Button(buttons, text="Atualizar", bootstyle="warning", command=self.update).pack(side="left", padx=3)
        ttk.Button(buttons, text="Excluir", bootstyle="danger", command=self.delete).pack(side="left", padx=3)
        ttk.Button(buttons, text="Consultar FIPE", bootstyle="info", command=self.consultar_fipe).pack(side="left", padx=3)
        ttk.Button(buttons, text="Limpar", bootstyle="secondary", command=self.clear).pack(side="left", padx=3)
        ttk.Label(buttons, text="Busca").pack(side="left", padx=(20, 4))
        self.search_var = tk.StringVar()
        ttk.Entry(buttons, textvariable=self.search_var, width=25).pack(side="left")
        ttk.Button(buttons, text="Pesquisar", command=self.search).pack(side="left", padx=3)
        ttk.Button(buttons, text="Recarregar", command=self.refresh).pack(side="left", padx=3)

        table_frame = ttk.Labelframe(self, text="Dados", padding=5, bootstyle="secondary")
        table_frame.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(table_frame, columns=self.columns, show="headings", height=15)
        for col in self.columns:
            self.tree.heading(col, text=col.upper())
            self.tree.column(col, width=110, anchor="w")
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    def refresh_combos(self):
        ok, marcas = self.marca_controller.listar_ativas()
        self.marca_map = {f"{m['id']} - {m['nome']}": m["id"] for m in marcas} if ok else {}
        self.combo_marca["values"] = list(self.marca_map.keys())
        ok, categorias = self.categoria_controller.listar_ativas()
        self.categoria_map = {f"{c['id']} - {c['nome']}": c["id"] for c in categorias} if ok else {}
        self.combo_categoria["values"] = list(self.categoria_map.keys())

    def get_data(self):
        return {
            "marca_id": self.marca_map.get(self.vars["marca_id"].get()),
            "categoria_id": self.categoria_map.get(self.vars["categoria_id"].get()),
            "modelo": self.vars["modelo"].get().strip(),
            "ano": self.vars["ano"].get().strip(),
            "placa": self.vars["placa"].get().strip(),
            "cor": self.vars["cor"].get().strip(),
            "codigo_fipe": self.vars["codigo_fipe"].get().strip(),
            "preco_compra": self.vars["preco_compra"].get().strip(),
            "preco_venda": self.vars["preco_venda"].get().strip(),
            "estoque": self.vars["estoque"].get().strip(),
            "status": self.vars["status"].get().strip(),
        }

    def save(self):
        ok, result = self.veiculo_controller.criar(self.get_data())
        if ok:
            messagebox.showinfo("Sucesso", "Veículo salvo.")
            self.clear(); self.refresh()
        else:
            messagebox.showerror("Erro", result)

    def update(self):
        ok, result = self.veiculo_controller.atualizar(self.selected_id, self.get_data())
        if ok:
            messagebox.showinfo("Sucesso", result)
            self.clear(); self.refresh()
        else:
            messagebox.showerror("Erro", result)

    def delete(self):
        if not self.selected_id:
            messagebox.showwarning("Atenção", "Selecione um veículo.")
            return
        if not messagebox.askyesno("Confirmar", "Excluir veículo selecionado?"):
            return
        ok, result = self.veiculo_controller.excluir(self.selected_id)
        if ok:
            messagebox.showinfo("Sucesso", result)
            self.clear(); self.refresh()
        else:
            messagebox.showerror("Erro", result)

    def consultar_fipe(self):
        codigo = self.vars["codigo_fipe"].get().strip()
        ok, result = self.veiculo_controller.consultar_fipe(codigo)
        if ok:
            valor = result.get("valor") or result.get("Valor") or "Não informado"
            modelo = result.get("modelo") or result.get("Modelo") or ""
            messagebox.showinfo("FIPE", f"Modelo: {modelo}\nValor FIPE: {valor}")
        else:
            messagebox.showerror("FIPE", result)

    def clear(self):
        self.selected_id = None
        for var in self.vars.values():
            var.set("")
        self.vars["status"].set("DISPONIVEL")
        if self.tree.selection():
            self.tree.selection_remove(self.tree.selection())

    def refresh(self):
        ok, rows = self.veiculo_controller.listar_com_detalhes()
        if ok:
            self.fill_table(rows)
        else:
            messagebox.showerror("Erro", rows)

    def search(self):
        ok, rows = self.veiculo_controller.busca_avancada(termo=self.search_var.get().strip())
        if ok:
            self.fill_table(rows)
        else:
            messagebox.showerror("Erro", rows)

    def fill_table(self, rows):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in rows:
            self.tree.insert("", tk.END, values=[row.get(col, "") for col in self.columns])

    def on_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        row = dict(zip(self.columns, self.tree.item(selected[0], "values")))
        self.selected_id = row["id"]
        self.vars["modelo"].set(row.get("modelo", ""))
        self.vars["ano"].set(row.get("ano", ""))
        self.vars["placa"].set(row.get("placa", ""))
        self.vars["cor"].set(row.get("cor", ""))
        self.vars["codigo_fipe"].set(row.get("codigo_fipe", ""))
        self.vars["preco_compra"].set(row.get("preco_compra", ""))
        self.vars["preco_venda"].set(row.get("preco_venda", ""))
        self.vars["estoque"].set(row.get("estoque", ""))
        self.vars["status"].set(row.get("status", "DISPONIVEL"))
        for display in self.marca_map:
            if display.endswith(f"- {row.get('marca')}"):
                self.vars["marca_id"].set(display)
        for display in self.categoria_map:
            if display.endswith(f"- {row.get('categoria')}"):
                self.vars["categoria_id"].set(display)


class VendaFrame(ttk.Frame):
    def __init__(self, parent, controllers, usuario_logado):
        super().__init__(parent)
        self.controllers = controllers
        self.usuario_logado = usuario_logado
        self.cart = []
        self.selected_sale_id = None
        self.cliente_map = {}
        self.funcionario_map = {}
        self.veiculo_map = {}
        self.vars = {
            "cliente": tk.StringVar(), "funcionario": tk.StringVar(), "veiculo": tk.StringVar(),
            "quantidade": tk.StringVar(value="1"), "desconto": tk.StringVar(value="0"),
            "forma_pagamento": tk.StringVar(value="PIX"), "observacao": tk.StringVar()
        }
        self.build()
        self.refresh_combos()
        self.refresh_sales()

    def build(self):
        ttk.Label(self, text="Vendas", font=("Segoe UI", 20, "bold")).pack(anchor="w", pady=(0, 10))
        top = ttk.Labelframe(self, text="Nova venda", padding=10, bootstyle="primary")
        top.pack(fill="x")

        ttk.Label(top, text="Cliente").grid(row=0, column=0, sticky="w", padx=5, pady=4)
        self.cb_cliente = ttk.Combobox(top, textvariable=self.vars["cliente"], state="readonly", width=30)
        self.cb_cliente.grid(row=0, column=1, padx=5, pady=4)
        ttk.Label(top, text="Funcionário").grid(row=0, column=2, sticky="w", padx=5, pady=4)
        self.cb_funcionario = ttk.Combobox(top, textvariable=self.vars["funcionario"], state="readonly", width=30)
        self.cb_funcionario.grid(row=0, column=3, padx=5, pady=4)
        ttk.Label(top, text="Pagamento").grid(row=0, column=4, sticky="w", padx=5, pady=4)
        ttk.Combobox(top, textvariable=self.vars["forma_pagamento"], values=["DINHEIRO", "PIX", "CARTAO", "FINANCIAMENTO"], state="readonly", width=18).grid(row=0, column=5, padx=5, pady=4)

        ttk.Label(top, text="Veículo").grid(row=1, column=0, sticky="w", padx=5, pady=4)
        self.cb_veiculo = ttk.Combobox(top, textvariable=self.vars["veiculo"], state="readonly", width=45)
        self.cb_veiculo.grid(row=1, column=1, columnspan=2, padx=5, pady=4, sticky="ew")
        ttk.Label(top, text="Quantidade").grid(row=1, column=3, sticky="w", padx=5, pady=4)
        ttk.Entry(top, textvariable=self.vars["quantidade"], width=10).grid(row=1, column=4, padx=5, pady=4)
        ttk.Button(top, text="Adicionar ao carrinho", bootstyle="success", command=self.add_to_cart).grid(row=1, column=5, padx=5, pady=4)

        ttk.Label(top, text="Desconto").grid(row=2, column=0, sticky="w", padx=5, pady=4)
        ttk.Entry(top, textvariable=self.vars["desconto"], width=15).grid(row=2, column=1, sticky="w", padx=5, pady=4)
        ttk.Label(top, text="Observação").grid(row=2, column=2, sticky="w", padx=5, pady=4)
        ttk.Entry(top, textvariable=self.vars["observacao"], width=50).grid(row=2, column=3, columnspan=3, sticky="ew", padx=5, pady=4)

        cart_frame = ttk.Labelframe(self, text="Carrinho", padding=5, bootstyle="secondary")
        cart_frame.pack(fill="x", pady=8)
        self.cart_tree = ttk.Treeview(cart_frame, columns=["veiculo_id", "veiculo", "quantidade", "preco", "subtotal"], show="headings", height=5)
        for col in ["veiculo_id", "veiculo", "quantidade", "preco", "subtotal"]:
            self.cart_tree.heading(col, text=col.upper())
            self.cart_tree.column(col, width=140)
        self.cart_tree.pack(side="left", fill="x", expand=True)
        cart_buttons = ttk.Frame(cart_frame)
        cart_buttons.pack(side="right", fill="y", padx=5)
        ttk.Button(cart_buttons, text="Remover item", bootstyle="danger", command=self.remove_item).pack(fill="x", pady=2)
        ttk.Button(cart_buttons, text="Finalizar venda", bootstyle="success", command=self.finish_sale).pack(fill="x", pady=2)
        ttk.Button(cart_buttons, text="Limpar carrinho", bootstyle="secondary", command=self.clear_cart).pack(fill="x", pady=2)
        self.total_label = ttk.Label(cart_buttons, text="Total: R$ 0,00", font=("Segoe UI", 12, "bold"))
        self.total_label.pack(pady=8)

        sales_frame = ttk.Labelframe(self, text="Vendas realizadas", padding=5, bootstyle="info")
        sales_frame.pack(fill="both", expand=True)
        self.sales_columns = ["id", "cliente", "funcionario", "data_venda", "total", "desconto", "forma_pagamento", "status", "observacao"]
        self.sales_tree = ttk.Treeview(sales_frame, columns=self.sales_columns, show="headings")
        for col in self.sales_columns:
            self.sales_tree.heading(col, text=col.upper())
            self.sales_tree.column(col, width=120)
        self.sales_tree.pack(side="left", fill="both", expand=True)
        self.sales_tree.bind("<<TreeviewSelect>>", self.on_sale_select)
        sb = ttk.Scrollbar(sales_frame, orient="vertical", command=self.sales_tree.yview)
        sb.pack(side="right", fill="y")
        self.sales_tree.configure(yscrollcommand=sb.set)

        bottom = ttk.Frame(self)
        bottom.pack(fill="x", pady=5)
        ttk.Button(bottom, text="Cancelar venda selecionada", bootstyle="danger", command=self.cancel_sale).pack(side="left", padx=3)
        ttk.Button(bottom, text="Gerar PDF da venda", bootstyle="info", command=self.generate_pdf).pack(side="left", padx=3)
        ttk.Button(bottom, text="Recarregar", command=self.refresh_sales).pack(side="left", padx=3)

    def refresh_combos(self):
        ok, clientes = self.controllers["clientes"].listar()
        self.cliente_map = {f"{c['id']} - {c['nome']}": c["id"] for c in clientes} if ok else {}
        self.cb_cliente["values"] = list(self.cliente_map.keys())
        ok, funcs = self.controllers["funcionarios"].listar_ativos()
        self.funcionario_map = {f"{f['id']} - {f['nome']}": f["id"] for f in funcs} if ok else {}
        self.cb_funcionario["values"] = list(self.funcionario_map.keys())
        ok, veiculos = self.controllers["veiculos"].listar_disponiveis()
        self.veiculo_map = {f"{v['id']} - {v['nome_completo']} | R$ {float(v['preco_venda']):.2f} | Estoque {v['estoque']}": v for v in veiculos} if ok else {}
        self.cb_veiculo["values"] = list(self.veiculo_map.keys())

    def add_to_cart(self):
        display = self.vars["veiculo"].get()
        if display not in self.veiculo_map:
            messagebox.showwarning("Atenção", "Selecione um veículo.")
            return
        try:
            quantidade = int(self.vars["quantidade"].get())
            if quantidade <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Erro", "Quantidade inválida.")
            return
        veiculo = self.veiculo_map[display]
        if quantidade > int(veiculo["estoque"]):
            messagebox.showerror("Erro", "Quantidade maior que o estoque disponível.")
            return
        item = {
            "veiculo_id": veiculo["id"],
            "veiculo": display,
            "quantidade": quantidade,
            "preco": float(veiculo["preco_venda"]),
            "subtotal": quantidade * float(veiculo["preco_venda"]),
        }
        self.cart.append(item)
        self.refresh_cart()

    def refresh_cart(self):
        for item in self.cart_tree.get_children():
            self.cart_tree.delete(item)
        for item in self.cart:
            self.cart_tree.insert("", tk.END, values=[item["veiculo_id"], item["veiculo"], item["quantidade"], f"{item['preco']:.2f}", f"{item['subtotal']:.2f}"])
        total = sum(item["subtotal"] for item in self.cart) - float(self.vars["desconto"].get() or 0)
        self.total_label.config(text=f"Total: R$ {total:.2f}")

    def remove_item(self):
        selected = self.cart_tree.selection()
        if not selected:
            return
        index = self.cart_tree.index(selected[0])
        self.cart.pop(index)
        self.refresh_cart()

    def clear_cart(self):
        self.cart.clear()
        self.refresh_cart()

    def finish_sale(self):
        data = {
            "cliente_id": self.cliente_map.get(self.vars["cliente"].get()),
            "funcionario_id": self.funcionario_map.get(self.vars["funcionario"].get()),
            "usuario_id": self.usuario_logado.get("id"),
            "forma_pagamento": self.vars["forma_pagamento"].get(),
            "desconto": self.vars["desconto"].get() or 0,
            "observacao": self.vars["observacao"].get(),
        }
        itens = [{"veiculo_id": item["veiculo_id"], "quantidade": item["quantidade"]} for item in self.cart]
        ok, result = self.controllers["vendas"].finalizar_venda(data, itens)
        if ok:
            messagebox.showinfo("Sucesso", f"Venda finalizada. Número: {result}")
            self.clear_cart(); self.refresh_combos(); self.refresh_sales()
        else:
            messagebox.showerror("Erro", result)

    def refresh_sales(self):
        ok, rows = self.controllers["vendas"].listar()
        if not ok:
            messagebox.showerror("Erro", rows)
            return
        for item in self.sales_tree.get_children():
            self.sales_tree.delete(item)
        for row in rows:
            self.sales_tree.insert("", tk.END, values=[row.get(col, "") for col in self.sales_columns])

    def on_sale_select(self, event):
        selected = self.sales_tree.selection()
        if selected:
            self.selected_sale_id = self.sales_tree.item(selected[0], "values")[0]

    def cancel_sale(self):
        if not self.selected_sale_id:
            messagebox.showwarning("Atenção", "Selecione uma venda.")
            return
        if not messagebox.askyesno("Confirmar", "Cancelar venda e restaurar estoque?"):
            return
        ok, result = self.controllers["vendas"].cancelar_venda(self.selected_sale_id)
        if ok:
            messagebox.showinfo("Sucesso", result)
            self.refresh_combos(); self.refresh_sales()
        else:
            messagebox.showerror("Erro", result)

    def generate_pdf(self):
        if not self.selected_sale_id:
            messagebox.showwarning("Atenção", "Selecione uma venda.")
            return
        ok, result = self.controllers["vendas"].gerar_pdf_venda(self.selected_sale_id)
        if ok:
            messagebox.showinfo("PDF", f"PDF gerado:\n{result}")
        else:
            messagebox.showerror("Erro", result)


class FinanceiroFrame(GenericCrudFrame):
    def __init__(self, parent, controller):
        super().__init__(
            parent,
            title="Financeiro",
            controller=controller,
            fields=[("tipo", "Tipo ENTRADA/SAIDA"), ("descricao", "Descrição"), ("valor", "Valor"), ("categoria", "Categoria")],
            columns=["id", "venda_id", "tipo", "descricao", "valor", "data_movimento", "categoria"],
            search_field="descricao",
        )


class RelatorioFrame(ttk.Frame):
    def __init__(self, parent, controllers):
        super().__init__(parent)
        self.controllers = controllers
        self.rows = []
        self.columns = ["id", "cliente", "funcionario", "data_venda", "total", "desconto", "forma_pagamento", "status", "observacao"]
        self.vars = {"inicio": tk.StringVar(), "fim": tk.StringVar(), "status": tk.StringVar(), "cliente": tk.StringVar()}
        self.build()
        self.search()

    def build(self):
        ttk.Label(self, text="Relatórios de Vendas", font=("Segoe UI", 20, "bold")).pack(anchor="w", pady=(0, 10))
        form = ttk.Labelframe(self, text="Filtros", padding=10, bootstyle="primary")
        form.pack(fill="x")
        ttk.Label(form, text="Data início AAAA-MM-DD").grid(row=0, column=0, padx=5, pady=4)
        ttk.Entry(form, textvariable=self.vars["inicio"], width=16).grid(row=0, column=1, padx=5, pady=4)
        ttk.Label(form, text="Data fim AAAA-MM-DD").grid(row=0, column=2, padx=5, pady=4)
        ttk.Entry(form, textvariable=self.vars["fim"], width=16).grid(row=0, column=3, padx=5, pady=4)
        ttk.Label(form, text="Status").grid(row=0, column=4, padx=5, pady=4)
        ttk.Combobox(form, textvariable=self.vars["status"], values=["", "FINALIZADA", "CANCELADA"], width=16, state="readonly").grid(row=0, column=5, padx=5, pady=4)
        ttk.Label(form, text="Cliente").grid(row=1, column=0, padx=5, pady=4)
        ttk.Entry(form, textvariable=self.vars["cliente"], width=30).grid(row=1, column=1, padx=5, pady=4)
        ttk.Button(form, text="Buscar", bootstyle="info", command=self.search).grid(row=1, column=2, padx=5, pady=4)
        ttk.Button(form, text="Exportar Excel", bootstyle="success", command=self.export_excel).grid(row=1, column=3, padx=5, pady=4)

        table_frame = ttk.Labelframe(self, text="Resultado", padding=5, bootstyle="secondary")
        table_frame.pack(fill="both", expand=True, pady=8)
        self.tree = ttk.Treeview(table_frame, columns=self.columns, show="headings")
        for col in self.columns:
            self.tree.heading(col, text=col.upper())
            self.tree.column(col, width=120)
        self.tree.pack(side="left", fill="both", expand=True)
        sb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        sb.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=sb.set)

    def search(self):
        ok, rows = self.controllers["vendas"].listar_filtrado(
            data_inicio=self.vars["inicio"].get().strip() or None,
            data_fim=self.vars["fim"].get().strip() or None,
            status=self.vars["status"].get().strip() or None,
            cliente_nome=self.vars["cliente"].get().strip() or None,
        )
        if not ok:
            messagebox.showerror("Erro", rows)
            return
        self.rows = rows
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in rows:
            self.tree.insert("", tk.END, values=[row.get(col, "") for col in self.columns])

    def export_excel(self):
        ok, result = self.controllers["relatorios"].exportar_excel(self.rows, self.columns, "vendas")
        if ok:
            messagebox.showinfo("Excel", f"Relatório exportado:\n{result}")
        else:
            messagebox.showerror("Erro", result)
