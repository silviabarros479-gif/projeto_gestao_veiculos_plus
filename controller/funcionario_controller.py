from controller.base_controller import BaseController
from model.funcionario_model import FuncionarioModel


class FuncionarioController(BaseController):
    def __init__(self):
        super().__init__(FuncionarioModel())

    def validate(self, data, updating=False):
        try:
            if not data.get("nome"):
                return False, "Nome do funcionário é obrigatório."
            if not data.get("cargo"):
                return False, "Cargo é obrigatório."
            if not data.get("cpf"):
                return False, "CPF é obrigatório."
            cpf_limpo = ''.join(ch for ch in str(data.get("cpf")) if ch.isdigit())
            if len(cpf_limpo) != 11:
                return False, "CPF deve ter 11 números."
            data["cpf"] = cpf_limpo
            try:
                data["comissao_percentual"] = float(data.get("comissao_percentual") or 0)
            except ValueError:
                return False, "Comissão deve ser um número."
            if data["comissao_percentual"] < 0 or data["comissao_percentual"] > 100:
                return False, "Comissão deve estar entre 0 e 100."
            data["ativo"] = int(data.get("ativo", 1))
            return True, "OK"
        except Exception as erro:
            return False, f"Erro na validação do funcionário: {erro}"

    def listar_ativos(self):
        try:
            return True, self.model.list_active()
        except Exception as erro:
            return False, str(erro)
