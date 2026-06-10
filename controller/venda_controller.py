from controller.base_controller import BaseController
from model.venda_model import VendaModel
from model.veiculo_model import VeiculoModel
from model.item_venda_model import ItemVendaModel
from service.report_service import ReportService


class VendaController(BaseController):
    def __init__(self):
        super().__init__(VendaModel())
        self.veiculo_model = VeiculoModel()
        self.item_model = ItemVendaModel()

    def validate(self, data, updating=False):
        try:
            for field in ["cliente_id", "funcionario_id", "forma_pagamento"]:
                if data.get(field) in [None, ""]:
                    return False, f"Campo obrigatório não informado: {field}."
            data["cliente_id"] = int(data["cliente_id"])
            data["funcionario_id"] = int(data["funcionario_id"])
            if data.get("usuario_id") not in [None, ""]:
                data["usuario_id"] = int(data["usuario_id"])
            data["total"] = float(data.get("total") or 0)
            data["desconto"] = float(data.get("desconto") or 0)
            if data["total"] < 0:
                return False, "Total não pode ser negativo."
            if data["desconto"] < 0:
                return False, "Desconto não pode ser negativo."
            if data["forma_pagamento"] not in ["DINHEIRO", "PIX", "CARTAO", "FINANCIAMENTO"]:
                return False, "Forma de pagamento inválida."
            return True, "OK"
        except Exception as erro:
            return False, f"Erro na validação da venda: {erro}"

    def listar(self):
        try:
            return True, self.model.list_with_names()
        except Exception as erro:
            return False, str(erro)

    def listar_filtrado(self, data_inicio=None, data_fim=None, status=None, cliente_nome=None):
        try:
            return True, self.model.list_with_filters(data_inicio, data_fim, status, cliente_nome)
        except Exception as erro:
            return False, str(erro)

    def finalizar_venda(self, venda_data, itens):
        try:
            if not itens:
                return False, "Adicione pelo menos um veículo ao carrinho."
            valido, mensagem = self.validate(venda_data, updating=False)
            if not valido:
                return False, mensagem
            total_bruto = 0
            itens_processados = []
            for item in itens:
                veiculo = self.veiculo_model.get_by_id(item["veiculo_id"])
                if not veiculo:
                    return False, "Veículo não encontrado."
                quantidade = int(item["quantidade"])
                if quantidade <= 0:
                    return False, "Quantidade deve ser maior que zero."
                if int(veiculo["estoque"]) < quantidade:
                    return False, f"Estoque insuficiente para {veiculo['modelo']}."
                preco = float(veiculo["preco_venda"])
                subtotal = preco * quantidade
                total_bruto += subtotal
                itens_processados.append({
                    "veiculo_id": veiculo["id"],
                    "quantidade": quantidade,
                    "preco_unitario": preco,
                    "subtotal": subtotal,
                })
            total_final = total_bruto - float(venda_data.get("desconto") or 0)
            if total_final < 0:
                return False, "Desconto não pode ser maior que o total bruto."
            venda_data["total"] = total_final
            venda_id = self.model.create_full_sale(venda_data, itens_processados)
            self.imprimir_cupom_terminal(venda_id)
            return True, venda_id
        except Exception as erro:
            return False, str(erro)

    def cancelar_venda(self, venda_id):
        try:
            self.model.cancel_sale_and_restore_stock(venda_id)
            return True, "Venda cancelada e estoque restaurado."
        except Exception as erro:
            return False, str(erro)

    def imprimir_cupom_terminal(self, venda_id):
        try:
            ok, venda = self.buscar_por_id(venda_id)
            ok2, itens = self.item_model.list_by_venda(venda_id), None
            itens = self.item_model.list_by_venda(venda_id)
            print("\n" + "=" * 50)
            print("CUPOM SIMULADO - GESTÃO DE VEÍCULOS")
            print(f"Venda nº: {venda_id}")
            if venda:
                print(f"Cliente ID: {venda.get('cliente_id')} | Funcionário ID: {venda.get('funcionario_id')}")
                print(f"Total: R$ {float(venda.get('total', 0)):.2f}")
            print("Itens:")
            for item in itens:
                print(f"- {item['veiculo']} | Qtd {item['quantidade']} | Subtotal R$ {float(item['subtotal']):.2f}")
            print("=" * 50 + "\n")
        except Exception as erro:
            print(f"Erro ao imprimir cupom: {erro}")

    def gerar_pdf_venda(self, venda_id):
        try:
            vendas = self.model.list_with_filters()
            venda = next((v for v in vendas if int(v["id"]) == int(venda_id)), None)
            if not venda:
                return False, "Venda não encontrada."
            itens = self.item_model.list_by_venda(venda_id)
            return ReportService.gerar_pdf_venda(venda, itens)
        except Exception as erro:
            return False, str(erro)

    def total_vendido(self):
        try:
            return True, self.model.total_sales_value()
        except Exception as erro:
            return False, str(erro)

    def vendas_por_pagamento(self):
        try:
            return True, self.model.sales_by_payment()
        except Exception as erro:
            return False, str(erro)

    def vendas_por_mes(self):
        try:
            return True, self.model.sales_by_month()
        except Exception as erro:
            return False, str(erro)

    def veiculos_mais_vendidos(self):
        try:
            return True, self.model.top_selling_vehicles()
        except Exception as erro:
            return False, str(erro)
