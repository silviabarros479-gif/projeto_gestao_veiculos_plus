from controller.base_controller import BaseController
from model.cliente_model import ClienteModel


class ClienteController(BaseController):
    def __init__(self):
        super().__init__(ClienteModel())

    def validate(self, data, updating=False):
        try:
            if not data.get("nome"):
                return False, "Nome do cliente é obrigatório."
            if not data.get("cpf"):
                return False, "CPF do cliente é obrigatório."
            cpf_limpo = ''.join(ch for ch in str(data.get("cpf")) if ch.isdigit())
            if len(cpf_limpo) != 11:
                return False, "CPF deve ter 11 números."
            if data.get("email") and "@" not in data.get("email"):
                return False, "E-mail inválido."
            data["cpf"] = cpf_limpo
            return True, "OK"
        except Exception as erro:
            return False, f"Erro na validação do cliente: {erro}"

    def buscar_por_cpf(self, cpf):
        try:
            return True, self.model.find_by_cpf(cpf)
        except Exception as erro:
            return False, str(erro)
