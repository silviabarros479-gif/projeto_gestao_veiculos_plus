import os
import subprocess
from datetime import datetime
from model.db import DB_CONFIG


class BackupService:
    """Cria backup do banco usando mysqldump quando disponível no computador."""

    @staticmethod
    def criar_backup():
        try:
            os.makedirs("backup", exist_ok=True)
            filename = os.path.join("backup", f"backup_{DB_CONFIG['database']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.sql")
            comando = [
                "mysqldump",
                "-h", DB_CONFIG["host"],
                "-P", str(DB_CONFIG["port"]),
                "-u", DB_CONFIG["user"],
                f"-p{DB_CONFIG['password']}",
                DB_CONFIG["database"],
            ]
            with open(filename, "w", encoding="utf-8") as arquivo:
                subprocess.run(comando, stdout=arquivo, stderr=subprocess.PIPE, text=True, check=True)
            return True, filename
        except FileNotFoundError:
            return False, "mysqldump não encontrado. Instale o MySQL Server completo ou adicione o caminho do MySQL ao PATH."
        except Exception as erro:
            return False, f"Erro ao criar backup: {erro}"
