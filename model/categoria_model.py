from model.base_model import BaseModel
from model.db import Database


class CategoriaModel(BaseModel):
    table_name = "categorias"
    columns = ["nome", "descricao", "ativo"]

    def list_active(self):
        try:
            sql = "SELECT * FROM categorias WHERE ativo = 1 ORDER BY nome"
            return Database.execute(sql, fetchall=True)
        except Exception as erro:
            raise Exception(f"Erro ao listar categorias ativas: {erro}")
