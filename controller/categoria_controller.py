from controller.base_controller import BaseController
from model.categoria_model import CategoriaModel


class CategoriaController(BaseController):
    def __init__(self):
        super().__init__(CategoriaModel())

    def validate(self, data, updating=False):
        try:
            if not data.get("nome"):
                return False, "Nome da categoria é obrigatório."
            data["ativo"] = int(data.get("ativo", 1))
            return True, "OK"
        except Exception as erro:
            return False, f"Erro na validação da categoria: {erro}"

    def listar_ativas(self):
        try:
            return True, self.model.list_active()
        except Exception as erro:
            return False, str(erro)
