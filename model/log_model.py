from model.base_model import BaseModel


class LogModel(BaseModel):
    table_name = "logs_sistema"
    columns = ["usuario_id", "acao", "detalhes", "data_log"]
