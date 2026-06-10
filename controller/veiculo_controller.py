from controller.base_controller import BaseController
from model.veiculo_model import VeiculoModel
from service.fipe_service import FipeService


class VeiculoController(BaseController):
    def __init__(self):
        super().__init__(VeiculoModel())

    def validate(self, data, updating=False):
        try:
            required = ["marca_id", "categoria_id", "modelo", "ano", "placa", "preco_venda", "estoque", "status"]
            for field in required:
                if data.get(field) in [None, ""]:
                    return False, f"Campo obrigatório não informado: {field}."
            data["marca_id"] = int(data["marca_id"])
            data["categoria_id"] = int(data["categoria_id"])
            data["ano"] = int(data["ano"])
            data["preco_compra"] = float(data.get("preco_compra") or 0)
            data["preco_venda"] = float(data.get("preco_venda") or 0)
            data["estoque"] = int(data.get("estoque") or 0)
            data["placa"] = str(data["placa"]).upper().strip()
            if data["ano"] < 1900 or data["ano"] > 2100:
                return False, "Ano inválido."
            if data["preco_venda"] <= 0:
                return False, "Preço de venda deve ser maior que zero."
            if data["estoque"] < 0:
                return False, "Estoque não pode ser negativo."
            if data["status"] not in ["DISPONIVEL", "VENDIDO", "INATIVO"]:
                return False, "Status inválido."
            return True, "OK"
        except Exception as erro:
            return False, f"Erro na validação do veículo: {erro}"

    def listar_com_detalhes(self):
        try:
            return True, self.model.list_with_details()
        except Exception as erro:
            return False, str(erro)

    def listar_disponiveis(self):
        try:
            return True, self.model.list_available()
        except Exception as erro:
            return False, str(erro)

    def busca_avancada(self, termo="", status="", marca_id=None, categoria_id=None):
        try:
            return True, self.model.search_advanced(termo, status, marca_id, categoria_id)
        except Exception as erro:
            return False, str(erro)

    def estoque_por_marca(self):
        try:
            return True, self.model.stock_by_brand()
        except Exception as erro:
            return False, str(erro)

    def consultar_fipe(self, codigo_fipe):
        try:
            return FipeService.consultar_preco_por_codigo(codigo_fipe)
        except Exception as erro:
            return False, str(erro)
