from model.base_model import BaseModel
from model.db import Database


class ClienteModel(BaseModel):
    table_name = "clientes"
    columns = ["nome", "cpf", "telefone", "email", "endereco"]

    def find_by_cpf(self, cpf):
        try:
            sql = "SELECT * FROM clientes WHERE cpf = %s"
            return Database.execute(sql, (cpf,), fetchone=True)
        except Exception as erro:
            raise Exception(f"Erro ao buscar cliente por CPF: {erro}")
