from controller.base_controller import BaseController
from model.item_venda_model import ItemVendaModel


class ItemVendaController(BaseController):
    def __init__(self):
        super().__init__(ItemVendaModel())

    def validate(self, data, updating=False):
        try:
            for field in ["venda_id", "veiculo_id", "quantidade", "preco_unitario", "subtotal"]:
                if data.get(field) in [None, ""]:
                    return False, f"Campo obrigatório não informado: {field}."
            data["venda_id"] = int(data["venda_id"])
            data["veiculo_id"] = int(data["veiculo_id"])
            data["quantidade"] = int(data["quantidade"])
            data["preco_unitario"] = float(data["preco_unitario"])
            data["subtotal"] = float(data["subtotal"])
            if data["quantidade"] <= 0:
                return False, "Quantidade deve ser maior que zero."
            if data["preco_unitario"] <= 0:
                return False, "Preço unitário deve ser maior que zero."
            return True, "OK"
        except Exception as erro:
            return False, f"Erro na validação do item da venda: {erro}"

    def listar_por_venda(self, venda_id):
        try:
            return True, self.model.list_by_venda(venda_id)
        except Exception as erro:
            return False, str(erro)
