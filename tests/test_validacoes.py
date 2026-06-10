from controller.cliente_controller import ClienteController
from controller.veiculo_controller import VeiculoController
from controller.financeiro_controller import FinanceiroController


def test_cliente_cpf_invalido():
    controller = ClienteController()
    ok, msg = controller.validate({"nome": "Teste", "cpf": "123"})
    assert ok is False
    assert "CPF" in msg


def test_veiculo_preco_invalido():
    controller = VeiculoController()
    ok, msg = controller.validate({
        "marca_id": 1,
        "categoria_id": 1,
        "modelo": "Modelo",
        "ano": 2024,
        "placa": "ABC1D23",
        "preco_venda": 0,
        "estoque": 1,
        "status": "DISPONIVEL",
    })
    assert ok is False
    assert "Preço" in msg


def test_financeiro_valor_invalido():
    controller = FinanceiroController()
    ok, msg = controller.validate({"tipo": "ENTRADA", "descricao": "Teste", "valor": 0})
    assert ok is False
    assert "Valor" in msg
