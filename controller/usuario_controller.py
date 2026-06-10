from controller.base_controller import BaseController
from model.usuario_model import UsuarioModel
from util.security import hash_password, verify_password


class UsuarioController(BaseController):
    def __init__(self):
        super().__init__(UsuarioModel())

    def validate(self, data, updating=False):
        try:
            if not data.get("nome"):
                return False, "Nome do usuário é obrigatório."
            if not data.get("usuario"):
                return False, "Login do usuário é obrigatório."
            if not updating and not data.get("senha"):
                return False, "Senha é obrigatória."
            if data.get("perfil") not in ["ADMIN", "GERENTE", "VENDEDOR"]:
                return False, "Perfil deve ser ADMIN, GERENTE ou VENDEDOR."
            data["ativo"] = int(data.get("ativo", 1))
            if data.get("senha"):
                data["senha_hash"] = hash_password(data.pop("senha"))
            else:
                data.pop("senha", None)
            return True, "OK"
        except Exception as erro:
            return False, f"Erro na validação do usuário: {erro}"

    def autenticar(self, usuario, senha):
        try:
            if not usuario or not senha:
                return False, "Informe usuário e senha."
            user = self.model.find_by_username(usuario)
            if not user or not int(user.get("ativo", 0)):
                return False, "Usuário inexistente ou inativo."
            if not verify_password(senha, user.get("senha_hash", "")):
                return False, "Senha inválida."
            user.pop("senha_hash", None)
            return True, user
        except Exception as erro:
            return False, str(erro)

    def listar_ativos(self):
        try:
            return True, self.model.list_active()
        except Exception as erro:
            return False, str(erro)
