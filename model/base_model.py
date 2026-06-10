from model.db import Database


class BaseModel:
    """Model genérico com CRUD completo para evitar repetição de SQL."""

    table_name = ""
    columns = []

    def create(self, data):
        try:
            clean_data = {key: data[key] for key in self.columns if key in data}
            if not clean_data:
                raise ValueError("Nenhum campo válido informado para cadastro.")
            fields = ", ".join(clean_data.keys())
            placeholders = ", ".join(["%s"] * len(clean_data))
            sql = f"INSERT INTO {self.table_name} ({fields}) VALUES ({placeholders})"
            return Database.execute(sql, tuple(clean_data.values()), commit=True)
        except Exception as erro:
            raise Exception(f"Erro ao inserir em {self.table_name}: {erro}")

    def list_all(self, order_by="id DESC"):
        try:
            sql = f"SELECT * FROM {self.table_name} ORDER BY {order_by}"
            return Database.execute(sql, fetchall=True)
        except Exception as erro:
            raise Exception(f"Erro ao listar {self.table_name}: {erro}")

    def get_by_id(self, record_id):
        try:
            sql = f"SELECT * FROM {self.table_name} WHERE id = %s"
            return Database.execute(sql, (record_id,), fetchone=True)
        except Exception as erro:
            raise Exception(f"Erro ao buscar por ID em {self.table_name}: {erro}")

    def update(self, record_id, data):
        try:
            clean_data = {key: data[key] for key in self.columns if key in data}
            if not clean_data:
                raise ValueError("Nenhum campo válido informado para atualização.")
            assignments = ", ".join([f"{key} = %s" for key in clean_data.keys()])
            sql = f"UPDATE {self.table_name} SET {assignments} WHERE id = %s"
            params = tuple(clean_data.values()) + (record_id,)
            return Database.execute(sql, params, commit=True)
        except Exception as erro:
            raise Exception(f"Erro ao atualizar {self.table_name}: {erro}")

    def delete(self, record_id):
        try:
            sql = f"DELETE FROM {self.table_name} WHERE id = %s"
            return Database.execute(sql, (record_id,), commit=True)
        except Exception as erro:
            raise Exception(f"Erro ao excluir de {self.table_name}: {erro}")

    def search_like(self, field, term):
        try:
            allowed_fields = ["id"] + self.columns
            if field not in allowed_fields:
                raise ValueError("Campo de busca não permitido.")
            sql = f"SELECT * FROM {self.table_name} WHERE {field} LIKE %s ORDER BY id DESC"
            return Database.execute(sql, (f"%{term}%",), fetchall=True)
        except Exception as erro:
            raise Exception(f"Erro ao pesquisar em {self.table_name}: {erro}")

    def count(self):
        try:
            sql = f"SELECT COUNT(*) AS total FROM {self.table_name}"
            row = Database.execute(sql, fetchone=True)
            return row["total"] if row else 0
        except Exception as erro:
            raise Exception(f"Erro ao contar {self.table_name}: {erro}")
