from controller.base_controller import BaseController
from model.log_model import LogModel


class LogController(BaseController):
    def __init__(self):
        super().__init__(LogModel())

    def validate(self, data, updating=False):
        try:
            if not data.get("acao"):
                return False, "Ação do log é obrigatória."
            return True, "OK"
        except Exception as erro:
            return False, f"Erro na validação de log: {erro}"
