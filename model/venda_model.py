from model.base_model import BaseModel
from model.db import Database


class VendaModel(BaseModel):
    table_name = "vendas"
    columns = ["cliente_id", "funcionario_id", "usuario_id", "data_venda", "total", "desconto", "forma_pagamento", "status", "observacao"]

    def list_with_names(self):
        try:
            return self.list_with_filters()
        except Exception as erro:
            raise Exception(f"Erro ao listar vendas: {erro}")

    def list_with_filters(self, data_inicio=None, data_fim=None, status=None, cliente_nome=None):
        try:
            sql = """
                SELECT v.id, c.nome AS cliente, f.nome AS funcionario,
                       DATE_FORMAT(v.data_venda, '%%d/%%m/%%Y %%H:%%i') AS data_venda,
                       v.total, v.desconto, v.forma_pagamento, v.status, v.observacao
                FROM vendas v
                INNER JOIN clientes c ON c.id = v.cliente_id
                INNER JOIN funcionarios f ON f.id = v.funcionario_id
                WHERE 1=1
            """
            params = []
            if data_inicio:
                sql += " AND DATE(v.data_venda) >= %s"
                params.append(data_inicio)
            if data_fim:
                sql += " AND DATE(v.data_venda) <= %s"
                params.append(data_fim)
            if status:
                sql += " AND v.status = %s"
                params.append(status)
            if cliente_nome:
                sql += " AND c.nome LIKE %s"
                params.append(f"%{cliente_nome}%")
            sql += " ORDER BY v.id DESC"
            return Database.execute(sql, tuple(params), fetchall=True)
        except Exception as erro:
            raise Exception(f"Erro ao consultar vendas por filtros: {erro}")

    def total_sales_value(self):
        try:
            sql = "SELECT COALESCE(SUM(total), 0) AS total FROM vendas WHERE status = 'FINALIZADA'"
            row = Database.execute(sql, fetchone=True)
            return float(row["total"] or 0)
        except Exception as erro:
            raise Exception(f"Erro ao somar vendas: {erro}")

    def sales_by_payment(self):
        try:
            sql = """
                SELECT forma_pagamento, COUNT(*) AS total
                FROM vendas
                WHERE status = 'FINALIZADA'
                GROUP BY forma_pagamento
            """
            return Database.execute(sql, fetchall=True)
        except Exception as erro:
            raise Exception(f"Erro ao consultar vendas por pagamento: {erro}")

    def sales_by_month(self):
        try:
            sql = """
                SELECT DATE_FORMAT(data_venda, '%%Y-%%m') AS mes, SUM(total) AS total
                FROM vendas
                WHERE status = 'FINALIZADA'
                GROUP BY DATE_FORMAT(data_venda, '%%Y-%%m')
                ORDER BY mes
            """
            return Database.execute(sql, fetchall=True)
        except Exception as erro:
            raise Exception(f"Erro ao consultar vendas por mês: {erro}")

    def top_selling_vehicles(self):
        try:
            sql = """
                SELECT CONCAT(m.nome, ' ', ve.modelo) AS veiculo, SUM(iv.quantidade) AS quantidade
                FROM itens_venda iv
                INNER JOIN vendas v ON v.id = iv.venda_id
                INNER JOIN veiculos ve ON ve.id = iv.veiculo_id
                INNER JOIN marcas m ON m.id = ve.marca_id
                WHERE v.status = 'FINALIZADA'
                GROUP BY CONCAT(m.nome, ' ', ve.modelo)
                ORDER BY quantidade DESC
                LIMIT 10
            """
            return Database.execute(sql, fetchall=True)
        except Exception as erro:
            raise Exception(f"Erro ao consultar veículos mais vendidos: {erro}")

    def create_full_sale(self, venda_data, itens):
        conexao = None
        try:
            conexao = Database.get_connection()
            with conexao.cursor() as cursor:
                for item in itens:
                    cursor.execute("SELECT estoque, preco_venda FROM veiculos WHERE id = %s FOR UPDATE", (item["veiculo_id"],))
                    veiculo = cursor.fetchone()
                    if not veiculo:
                        raise ValueError("Veículo não encontrado.")
                    if int(veiculo["estoque"]) < int(item["quantidade"]):
                        raise ValueError("Estoque insuficiente para um dos veículos selecionados.")

                sql_venda = """
                    INSERT INTO vendas
                    (cliente_id, funcionario_id, usuario_id, data_venda, total, desconto, forma_pagamento, status, observacao)
                    VALUES (%s, %s, %s, NOW(), %s, %s, %s, 'FINALIZADA', %s)
                """
                cursor.execute(
                    sql_venda,
                    (
                        venda_data["cliente_id"], venda_data["funcionario_id"], venda_data.get("usuario_id"),
                        venda_data["total"], venda_data.get("desconto", 0), venda_data["forma_pagamento"],
                        venda_data.get("observacao", ""),
                    ),
                )
                venda_id = cursor.lastrowid

                for item in itens:
                    subtotal = float(item["quantidade"]) * float(item["preco_unitario"])
                    cursor.execute(
                        """
                        INSERT INTO itens_venda (venda_id, veiculo_id, quantidade, preco_unitario, subtotal)
                        VALUES (%s, %s, %s, %s, %s)
                        """,
                        (venda_id, item["veiculo_id"], item["quantidade"], item["preco_unitario"], subtotal),
                    )
                    cursor.execute(
                        """
                        UPDATE veiculos
                        SET estoque = estoque - %s,
                            status = CASE WHEN estoque - %s <= 0 THEN 'VENDIDO' ELSE 'DISPONIVEL' END
                        WHERE id = %s
                        """,
                        (item["quantidade"], item["quantidade"], item["veiculo_id"]),
                    )

                cursor.execute(
                    """
                    INSERT INTO movimentos_financeiros (venda_id, tipo, descricao, valor, data_movimento, categoria)
                    VALUES (%s, 'ENTRADA', %s, %s, NOW(), 'Venda de veículo')
                    """,
                    (venda_id, f"Recebimento da venda #{venda_id}", venda_data["total"]),
                )

                conexao.commit()
                return venda_id
        except Exception as erro:
            if conexao:
                conexao.rollback()
            raise Exception(f"Erro ao finalizar venda: {erro}")
        finally:
            if conexao:
                conexao.close()

    def cancel_sale_and_restore_stock(self, venda_id):
        conexao = None
        try:
            conexao = Database.get_connection()
            with conexao.cursor() as cursor:
                cursor.execute("SELECT status, total FROM vendas WHERE id = %s FOR UPDATE", (venda_id,))
                venda = cursor.fetchone()
                if not venda:
                    raise ValueError("Venda não encontrada.")
                if venda["status"] == "CANCELADA":
                    raise ValueError("Venda já está cancelada.")

                cursor.execute("SELECT veiculo_id, quantidade FROM itens_venda WHERE venda_id = %s", (venda_id,))
                itens = cursor.fetchall()
                for item in itens:
                    cursor.execute(
                        "UPDATE veiculos SET estoque = estoque + %s, status = 'DISPONIVEL' WHERE id = %s",
                        (item["quantidade"], item["veiculo_id"]),
                    )

                cursor.execute("UPDATE vendas SET status = 'CANCELADA' WHERE id = %s", (venda_id,))
                cursor.execute(
                    """
                    INSERT INTO movimentos_financeiros (venda_id, tipo, descricao, valor, data_movimento, categoria)
                    VALUES (%s, 'SAIDA', %s, %s, NOW(), 'Cancelamento')
                    """,
                    (venda_id, f"Estorno da venda #{venda_id}", venda["total"]),
                )
                conexao.commit()
                return True
        except Exception as erro:
            if conexao:
                conexao.rollback()
            raise Exception(f"Erro ao cancelar venda: {erro}")
        finally:
            if conexao:
                conexao.close()
