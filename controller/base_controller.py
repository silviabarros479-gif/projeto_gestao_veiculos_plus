class BaseController:
    """Controller genérico. Cada controller específico herda e customiza validações."""

    def __init__(self, model):
        self.model = model

    def validate(self, data, updating=False):
        return True, "Dados válidos."

    def criar(self, data):
        try:
            valido, mensagem = self.validate(data, updating=False)
            if not valido:
                return False, mensagem
            record_id = self.model.create(data)
            return True, record_id
        except Exception as erro:
            return False, str(erro)

    def listar(self):
        try:
            return True, self.model.list_all()
        except Exception as erro:
            return False, str(erro)

    def buscar_por_id(self, record_id):
        try:
            if not record_id:
                return False, "Informe o ID."
            row = self.model.get_by_id(record_id)
            if not row:
                return False, "Registro não encontrado."
            return True, row
        except Exception as erro:
            return False, str(erro)

    def atualizar(self, record_id, data):
        try:
            if not record_id:
                return False, "Selecione um registro para atualizar."
            valido, mensagem = self.validate(data, updating=True)
            if not valido:
                return False, mensagem
            self.model.update(record_id, data)
            return True, "Registro atualizado com sucesso."
        except Exception as erro:
            return False, str(erro)

    def excluir(self, record_id):
        try:
            if not record_id:
                return False, "Selecione um registro para excluir."
            self.model.delete(record_id)
            return True, "Registro excluído com sucesso."
        except Exception as erro:
            return False, str(erro)

    def pesquisar(self, field, term):
        try:
            return True, self.model.search_like(field, term)
        except Exception as erro:
            return False, str(erro)

    def contar(self):
        try:
            return True, self.model.count()
        except Exception as erro:
            return False, str(erro)
