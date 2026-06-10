from model.base_model import BaseModel
from model.db import Database


class FinanceiroModel(BaseModel):
    table_name = "movimentos_financeiros"
    columns = ["venda_id", "tipo", "descricao", "valor", "data_movimento", "categoria"]

    def list_with_filters(self, data_inicio=None, data_fim=None, tipo=None):
        try:
            sql = "SELECT * FROM movimentos_financeiros WHERE 1=1"
            params = []
            if data_inicio:
                sql += " AND DATE(data_movimento) >= %s"
                params.append(data_inicio)
            if data_fim:
                sql += " AND DATE(data_movimento) <= %s"
                params.append(data_fim)
            if tipo:
                sql += " AND tipo = %s"
                params.append(tipo)
            sql += " ORDER BY data_movimento DESC"
            return Database.execute(sql, tuple(params), fetchall=True)
        except Exception as erro:
            raise Exception(f"Erro ao listar movimentos financeiros: {erro}")

    def saldo(self):
        try:
            sql = """
                SELECT
                    COALESCE(SUM(CASE WHEN tipo='ENTRADA' THEN valor ELSE 0 END), 0) AS entradas,
                    COALESCE(SUM(CASE WHEN tipo='SAIDA' THEN valor ELSE 0 END), 0) AS saidas
                FROM movimentos_financeiros
            """
            row = Database.execute(sql, fetchone=True)
            entradas = float(row["entradas"] or 0)
            saidas = float(row["saidas"] or 0)
            return {"entradas": entradas, "saidas": saidas, "saldo": entradas - saidas}
        except Exception as erro:
            raise Exception(f"Erro ao calcular saldo financeiro: {erro}")
