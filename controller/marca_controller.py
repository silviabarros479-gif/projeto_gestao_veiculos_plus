from controller.base_controller import BaseController
from model.marca_model import MarcaModel


class MarcaController(BaseController):
    def __init__(self):
        super().__init__(MarcaModel())

    def validate(self, data, updating=False):
        try:
            if not data.get("nome"):
                return False, "Nome da marca é obrigatório."
            data["ativo"] = int(data.get("ativo", 1))
            return True, "OK"
        except Exception as erro:
            return False, f"Erro na validação da marca: {erro}"

    def listar_ativas(self):
        try:
            return True, self.model.list_active()
        except Exception as erro:
            return False, str(erro)
