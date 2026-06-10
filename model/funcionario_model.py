from model.base_model import BaseModel
from model.db import Database


class FuncionarioModel(BaseModel):
    table_name = "funcionarios"
    columns = ["nome", "cargo", "cpf", "telefone", "email", "comissao_percentual", "ativo"]

    def list_active(self):
        try:
            sql = "SELECT * FROM funcionarios WHERE ativo = 1 ORDER BY nome"
            return Database.execute(sql, fetchall=True)
        except Exception as erro:
            raise Exception(f"Erro ao listar funcionários ativos: {erro}")
