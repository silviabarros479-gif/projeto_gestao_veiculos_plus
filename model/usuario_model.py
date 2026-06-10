from model.base_model import BaseModel
from model.db import Database


class UsuarioModel(BaseModel):
    table_name = "usuarios"
    columns = ["nome", "usuario", "senha_hash", "perfil", "ativo"]

    def find_by_username(self, usuario):
        try:
            sql = "SELECT * FROM usuarios WHERE usuario = %s"
            return Database.execute(sql, (usuario,), fetchone=True)
        except Exception as erro:
            raise Exception(f"Erro ao buscar usuário: {erro}")

    def list_active(self):
        try:
            sql = "SELECT * FROM usuarios WHERE ativo = 1 ORDER BY nome"
            return Database.execute(sql, fetchall=True)
        except Exception as erro:
            raise Exception(f"Erro ao listar usuários ativos: {erro}")
