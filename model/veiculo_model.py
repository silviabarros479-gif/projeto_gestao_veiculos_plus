from model.base_model import BaseModel
from model.db import Database


class VeiculoModel(BaseModel):
    table_name = "veiculos"
    columns = [
        "marca_id", "categoria_id", "modelo", "ano", "placa", "cor", "codigo_fipe",
        "preco_compra", "preco_venda", "estoque", "status"
    ]

    def list_with_details(self):
        try:
            sql = """
                SELECT v.id, m.nome AS marca, c.nome AS categoria, v.modelo, v.ano, v.placa,
                       v.cor, v.codigo_fipe, v.preco_compra, v.preco_venda, v.estoque, v.status
                FROM veiculos v
                INNER JOIN marcas m ON m.id = v.marca_id
                INNER JOIN categorias c ON c.id = v.categoria_id
                ORDER BY v.id DESC
            """
            return Database.execute(sql, fetchall=True)
        except Exception as erro:
            raise Exception(f"Erro ao listar veículos com detalhes: {erro}")

    def list_available(self):
        try:
            sql = """
                SELECT v.id, CONCAT(m.nome, ' ', v.modelo, ' ', v.ano, ' - ', v.placa) AS nome_completo,
                       m.nome AS marca, c.nome AS categoria, v.modelo, v.ano, v.placa,
                       v.preco_venda, v.estoque, v.status
                FROM veiculos v
                INNER JOIN marcas m ON m.id = v.marca_id
                INNER JOIN categorias c ON c.id = v.categoria_id
                WHERE v.status = 'DISPONIVEL' AND v.estoque > 0
                ORDER BY m.nome, v.modelo
            """
            return Database.execute(sql, fetchall=True)
        except Exception as erro:
            raise Exception(f"Erro ao listar veículos disponíveis: {erro}")

    def search_advanced(self, termo="", status="", marca_id=None, categoria_id=None):
        try:
            sql = """
                SELECT v.id, m.nome AS marca, c.nome AS categoria, v.modelo, v.ano, v.placa,
                       v.cor, v.codigo_fipe, v.preco_compra, v.preco_venda, v.estoque, v.status
                FROM veiculos v
                INNER JOIN marcas m ON m.id = v.marca_id
                INNER JOIN categorias c ON c.id = v.categoria_id
                WHERE 1 = 1
            """
            params = []
            if termo:
                sql += " AND (v.modelo LIKE %s OR v.placa LIKE %s OR m.nome LIKE %s)"
                like = f"%{termo}%"
                params.extend([like, like, like])
            if status:
                sql += " AND v.status = %s"
                params.append(status)
            if marca_id:
                sql += " AND v.marca_id = %s"
                params.append(marca_id)
            if categoria_id:
                sql += " AND v.categoria_id = %s"
                params.append(categoria_id)
            sql += " ORDER BY v.id DESC"
            return Database.execute(sql, tuple(params), fetchall=True)
        except Exception as erro:
            raise Exception(f"Erro na busca avançada de veículos: {erro}")

    def stock_by_brand(self):
        try:
            sql = """
                SELECT m.nome AS marca, SUM(v.estoque) AS total
                FROM veiculos v
                INNER JOIN marcas m ON m.id = v.marca_id
                GROUP BY m.nome
                ORDER BY m.nome
            """
            return Database.execute(sql, fetchall=True)
        except Exception as erro:
            raise Exception(f"Erro ao consultar estoque por marca: {erro}")

    def low_stock(self, limit=1):
        try:
            sql = """
                SELECT v.id, m.nome AS marca, v.modelo, v.placa, v.estoque
                FROM veiculos v
                INNER JOIN marcas m ON m.id = v.marca_id
                WHERE v.estoque <= %s
                ORDER BY v.estoque ASC
            """
            return Database.execute(sql, (limit,), fetchall=True)
        except Exception as erro:
            raise Exception(f"Erro ao consultar estoque baixo: {erro}")
