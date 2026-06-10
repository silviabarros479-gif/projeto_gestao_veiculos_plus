import os
from datetime import datetime
from openpyxl import Workbook
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm


class ReportService:
    """Serviço para geração de relatórios PDF e Excel."""

    @staticmethod
    def ensure_folder(folder):
        os.makedirs(folder, exist_ok=True)

    @staticmethod
    def export_excel(rows, headers, filename_prefix="relatorio"):
        try:
            ReportService.ensure_folder("relatorios")
            filename = os.path.join("relatorios", f"{filename_prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx")
            wb = Workbook()
            ws = wb.active
            ws.title = "Relatório"
            ws.append(headers)
            for row in rows:
                ws.append([row.get(header, "") for header in headers])
            for col in ws.columns:
                max_length = 0
                letter = col[0].column_letter
                for cell in col:
                    max_length = max(max_length, len(str(cell.value or "")))
                ws.column_dimensions[letter].width = min(max_length + 3, 45)
            wb.save(filename)
            return True, filename
        except Exception as erro:
            return False, f"Erro ao exportar Excel: {erro}"

    @staticmethod
    def gerar_pdf_venda(venda, itens):
        try:
            ReportService.ensure_folder("pdfs")
            filename = os.path.join("pdfs", f"venda_{venda['id']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")
            c = canvas.Canvas(filename, pagesize=A4)
            width, height = A4
            y = height - 2 * cm
            c.setFont("Helvetica-Bold", 16)
            c.drawString(2 * cm, y, "Comprovante de Venda - Gestão de Veículos")
            y -= 1 * cm
            c.setFont("Helvetica", 10)
            c.drawString(2 * cm, y, f"Venda: {venda['id']} | Cliente: {venda.get('cliente', '')}")
            y -= 0.6 * cm
            c.drawString(2 * cm, y, f"Funcionário: {venda.get('funcionario', '')} | Data: {venda.get('data_venda', '')}")
            y -= 0.6 * cm
            c.drawString(2 * cm, y, f"Forma de pagamento: {venda.get('forma_pagamento', '')} | Status: {venda.get('status', '')}")
            y -= 1 * cm
            c.setFont("Helvetica-Bold", 11)
            c.drawString(2 * cm, y, "Itens")
            y -= 0.5 * cm
            c.setFont("Helvetica", 9)
            for item in itens:
                texto = f"{item.get('veiculo', '')} | Qtd: {item.get('quantidade')} | Unit: R$ {float(item.get('preco_unitario', 0)):.2f} | Subtotal: R$ {float(item.get('subtotal', 0)):.2f}"
                c.drawString(2 * cm, y, texto[:120])
                y -= 0.5 * cm
                if y < 3 * cm:
                    c.showPage()
                    y = height - 2 * cm
            y -= 0.5 * cm
            c.setFont("Helvetica-Bold", 12)
            c.drawString(2 * cm, y, f"Total: R$ {float(venda.get('total', 0)):.2f}")
            c.save()
            return True, filename
        except Exception as erro:
            return False, f"Erro ao gerar PDF: {erro}"
