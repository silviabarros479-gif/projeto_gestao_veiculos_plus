from service.backup_service import BackupService


class BackupController:
    def criar_backup(self):
        try:
            return BackupService.criar_backup()
        except Exception as erro:
            return False, str(erro)
