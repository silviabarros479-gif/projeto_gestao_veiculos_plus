from controller.base_controller import BaseController
from model.financeiro_model import FinanceiroModel


class FinanceiroController(BaseController):
    def __init__(self):
        super().__init__(FinanceiroModel())

    def validate(self, data, updating=False):
        try:
            if data.get("tipo") not in ["ENTRADA", "SAIDA"]:
                return False, "Tipo deve ser ENTRADA ou SAIDA."
            if not data.get("descricao"):
                return False, "Descrição é obrigatória."
            data["valor"] = float(data.get("valor") or 0)
            if data["valor"] <= 0:
                return False, "Valor deve ser maior que zero."
            if not data.get("categoria"):
                data["categoria"] = "Geral"
            return True, "OK"
        except Exception as erro:
            return False, f"Erro na validação financeira: {erro}"

    def listar_filtrado(self, data_inicio=None, data_fim=None, tipo=None):
        try:
            return True, self.model.list_with_filters(data_inicio, data_fim, tipo)
        except Exception as erro:
            return False, str(erro)

    def saldo(self):
        try:
            return True, self.model.saldo()
        except Exception as erro:
            return False, str(erro)
