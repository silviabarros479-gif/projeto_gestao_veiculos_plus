import os
import pymysql
from pymysql.cursors import DictCursor

# As variáveis de ambiente permitem trocar usuário/senha sem alterar o código.
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "gestao_veiculos"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "charset": "utf8mb4",
    "cursorclass": DictCursor,
    "autocommit": False,
}


class Database:
    """Classe central de conexão. O Model usa essa classe para falar com o MySQL."""

    @staticmethod
    def get_connection():
        try:
            return pymysql.connect(**DB_CONFIG)
        except Exception as erro:
            raise ConnectionError(f"Não foi possível conectar ao MySQL: {erro}")

    @staticmethod
    def test_connection():
        try:
            conexao = Database.get_connection()
            conexao.close()
            return True, "Conexão com o banco realizada com sucesso."
        except Exception as erro:
            return False, str(erro)

    @staticmethod
    def execute(sql, params=None, fetchone=False, fetchall=False, commit=False):
        conexao = None
        try:
            conexao = Database.get_connection()
            with conexao.cursor() as cursor:
                cursor.execute(sql, params or ())
                if commit:
                    conexao.commit()
                    return cursor.lastrowid if cursor.lastrowid else cursor.rowcount
                if fetchone:
                    return cursor.fetchone()
                if fetchall:
                    return cursor.fetchall()
                return None
        except Exception as erro:
            if conexao:
                conexao.rollback()
            raise Exception(f"Erro ao executar SQL: {erro}")
        finally:
            if conexao:
                conexao.close()
