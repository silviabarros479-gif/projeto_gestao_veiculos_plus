from service.report_service import ReportService


class ReportController:
    def exportar_excel(self, rows, headers, filename_prefix="relatorio"):
        try:
            return ReportService.export_excel(rows, headers, filename_prefix)
        except Exception as erro:
            return False, str(erro)
