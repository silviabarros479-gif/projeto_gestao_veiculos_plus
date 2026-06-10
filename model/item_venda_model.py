from model.base_model import BaseModel
from model.db import Database


class ItemVendaModel(BaseModel):
    table_name = "itens_venda"
    columns = ["venda_id", "veiculo_id", "quantidade", "preco_unitario", "subtotal"]

    def list_by_venda(self, venda_id):
        try:
            sql = """
                SELECT iv.id, iv.venda_id, iv.veiculo_id,
                       CONCAT(m.nome, ' ', v.modelo, ' ', v.ano, ' - ', v.placa) AS veiculo,
                       iv.quantidade, iv.preco_unitario, iv.subtotal
                FROM itens_venda iv
                INNER JOIN veiculos v ON v.id = iv.veiculo_id
                INNER JOIN marcas m ON m.id = v.marca_id
                WHERE iv.venda_id = %s
                ORDER BY iv.id
            """
            return Database.execute(sql, (venda_id,), fetchall=True)
        except Exception as erro:
            raise Exception(f"Erro ao listar itens da venda: {erro}")
