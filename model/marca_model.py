from model.base_model import BaseModel
from model.db import Database


class MarcaModel(BaseModel):
    table_name = "marcas"
    columns = ["nome", "origem", "ativo"]

    def list_active(self):
        try:
            sql = "SELECT * FROM marcas WHERE ativo = 1 ORDER BY nome"
            return Database.execute(sql, fetchall=True)
        except Exception as erro:
            raise Exception(f"Erro ao listar marcas ativas: {erro}")
